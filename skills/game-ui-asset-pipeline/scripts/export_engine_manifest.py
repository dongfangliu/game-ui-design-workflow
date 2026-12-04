#!/usr/bin/env python3
"""Export deterministic Godot, Unity, Cocos, UrhoX, Web/CSS, or generic JSON atlas manifests.

Supports both Spec-Kit contract mode (<project>/contracts/export-contract.yaml)
and standalone direct mode (--atlas-json <atlas.json> --output-dir <exports/> --engines ...).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"YAML root must be a mapping: {path}")
    return value


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"JSON root must be an object: {path}")
    return value


def normalize_posix(value: Any) -> str:
    return str(value or "").replace("\\", "/")


def slice_type_of(item: dict[str, Any]) -> str:
    slice_value = item.get("slice")
    if isinstance(slice_value, dict) and isinstance(slice_value.get("type"), str):
        return slice_value["type"]
    return "full"


def margins(item: dict[str, Any]) -> list[int]:
    slice_value = item.get("slice", {})
    if isinstance(slice_value, dict) and slice_value.get("type") == "9-slice":
        value = slice_value.get("margins")
        if (
            isinstance(value, list)
            and len(value) == 4
            and all(isinstance(part, int) and part >= 0 for part in value)
        ):
            return value
    return [0, 0, 0, 0]


def export_godot(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    resources = {}
    for name, item in atlas["sprites"].items():
        resources[name] = {
            "texture": texture,
            "region": item["region"],
            "patch_margins": margins(item),
            "component_id": item.get("component_id"),
            "state": item.get("state"),
        }
    return {"texture": texture, "resources": resources}


def export_unity(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    sprites = []
    for name, item in atlas["sprites"].items():
        sprites.append(
            {
                "name": name,
                "rect": item["region"],
                "pivot": item.get("pivot", [0.5, 0.5]),
                "border": margins(item),
                "pixelsPerUnit": 100,
            }
        )
    return {"texture": texture, "spriteMode": "Multiple", "sprites": sprites}


def export_cocos(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    frames = {}
    for name, item in atlas["sprites"].items():
        x, y, width, height = item["region"]
        frames[name] = {
            "rect": {"x": x, "y": y, "width": width, "height": height},
            "offset": {"x": 0, "y": 0},
            "originalSize": {"width": width, "height": height},
            "capInsets": margins(item),
        }
    return {"texture": texture, "frames": frames}


def export_urhox(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    resource_path = texture[7:] if texture.startswith("assets/") else texture
    widgets = {}
    for name, item in atlas["sprites"].items():
        x, y, width, height = item["region"]
        left, right, top, bottom = margins(item)
        widgets[name] = {
            "resource_path": resource_path,
            "rect": [x, y, width, height],
            "size": [width, height],
            "pivot": item.get("pivot", [0.5, 0.5]),
            "slice": {
                "type": slice_type_of(item),
                "margins": {
                    "left": left,
                    "right": right,
                    "top": top,
                    "bottom": bottom,
                },
            },
            "component_id": item.get("component_id"),
            "state": item.get("state", "default"),
        }
    return {
        "texture": texture,
        "resource_path": resource_path,
        "ui_library": "urhox-libs/UI",
        "sprites": widgets,
    }


def export_web(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    atlas_size = atlas.get("size") or [0, 0]
    atlas_w, atlas_h = int(atlas_size[0]), int(atlas_size[1])
    classes = {}
    for name, item in atlas["sprites"].items():
        x, y, width, height = item["region"]
        left, right, top, bottom = margins(item)
        s_type = slice_type_of(item)
        css: dict[str, str] = {
            "width": f"{width}px",
            "height": f"{height}px",
            "backgroundImage": f"url('{texture}')",
            "backgroundPosition": f"-{x}px -{y}px",
            "backgroundSize": f"{atlas_w}px {atlas_h}px",
            "backgroundRepeat": "repeat" if s_type == "tile" else "no-repeat",
        }
        if s_type == "9-slice":
            css["borderImageSlice"] = f"{top} {right} {bottom} {left} fill"
            css["borderImageWidth"] = f"{top}px {right}px {bottom}px {left}px"
        classes[name] = {
            "rect": [x, y, width, height],
            "slice_type": s_type,
            "margins": [left, right, top, bottom],
            "component_id": item.get("component_id"),
            "state": item.get("state", "default"),
            "css": css,
        }
    return {"texture": texture, "sprites": classes}


def export_generic(atlas: dict[str, Any]) -> dict[str, Any]:
    texture = normalize_posix(atlas["image"])
    normalized_sprites = {}
    for name, item in atlas["sprites"].items():
        copied = dict(item)
        if "source_path" in copied:
            copied["source_path"] = normalize_posix(copied["source_path"])
        normalized_sprites[name] = copied
    return {"texture": texture, "sprites": normalized_sprites}


EXPORTERS = {
    "godot": export_godot,
    "unity": export_unity,
    "cocos": export_cocos,
    "urhox": export_urhox,
    "web": export_web,
    "generic": export_generic,
}


def build_payload(engine: str, atlas: dict[str, Any]) -> dict[str, Any]:
    if engine not in EXPORTERS:
        raise ValueError(f"unsupported engine: {engine!r} (choose from {', '.join(EXPORTERS)})")
    return {
        "schema_version": 1,
        "engine": engine,
        "atlas_id": atlas.get("atlas_id"),
        "atlas_size": atlas.get("size"),
        **EXPORTERS[engine](atlas),
    }


def export_manifests(
    project: Path,
    atlas_contract_path: Path,
    export_contract_path: Path,
    force: bool = False,
) -> list[Path]:
    atlas_contract = load_yaml(atlas_contract_path)
    export_contract = load_yaml(export_contract_path)
    atlas_output = atlas_contract.get("output", {})
    if not isinstance(atlas_output, dict):
        raise ValueError("atlas contract requires output mapping")
    atlas_data_path = project / str(atlas_output.get("data_path", ""))
    atlas = load_json(atlas_data_path)
    if not isinstance(atlas.get("sprites"), dict):
        raise ValueError("atlas JSON requires a sprites object")

    targets = export_contract.get("targets")
    if not isinstance(targets, list):
        raise ValueError("export contract requires targets list")
    written: list[Path] = []
    for target in targets:
        if not isinstance(target, dict):
            raise ValueError("every export target must be a mapping")
        engine = target.get("engine")
        if engine not in EXPORTERS:
            raise ValueError(f"unsupported engine: {engine!r}")
        if target.get("native_project_files") is True:
            raise ValueError(
                f"{engine}: built-in exporter only writes JSON handoff manifests"
            )
        path_value = target.get("manifest_path")
        path = project / str(path_value) if path_value else None
        if not path:
            raise ValueError(f"{engine}: manifest_path is required")
        if path.exists() and not force:
            raise FileExistsError(f"output already exists: {path}; use --force")
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = build_payload(engine, atlas)
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        written.append(path)

    export_contract["status"] = "generated"
    export_contract_path.write_text(
        yaml.safe_dump(export_contract, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    return written


def export_from_atlas_json(
    atlas_json_path: Path,
    output_dir: Path,
    engines: list[str],
    force: bool = False,
) -> list[Path]:
    atlas = load_json(atlas_json_path)
    if not isinstance(atlas.get("sprites"), dict):
        raise ValueError("atlas JSON requires a sprites object")
    atlas_id = str(atlas.get("atlas_id") or atlas_json_path.stem)
    written: list[Path] = []
    for raw_engine in engines:
        engine = raw_engine.strip().lower()
        if not engine:
            continue
        payload = build_payload(engine, atlas)
        target_path = output_dir / engine / f"{atlas_id}.json"
        if target_path.exists() and not force:
            raise FileExistsError(f"output already exists: {target_path}; use --force")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        written.append(target_path)
    return written


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        help="Spec-Kit project directory (contract mode). Omit when using --atlas-json.",
    )
    parser.add_argument(
        "--atlas-contract",
        type=Path,
        help="Defaults to <project>/contracts/atlas-contract.yaml.",
    )
    parser.add_argument(
        "--export-contract",
        type=Path,
        help="Defaults to <project>/contracts/export-contract.yaml.",
    )
    parser.add_argument(
        "--atlas-json",
        type=Path,
        help="Standalone mode: path to packed atlas JSON.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Standalone mode: directory where <engine>/<atlas-id>.json files are written.",
    )
    parser.add_argument(
        "--engines",
        default="godot,unity,cocos,urhox,web,generic",
        help="Standalone mode: comma-separated engines (godot,unity,cocos,urhox,web,generic).",
    )
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.atlas_json:
            atlas_json = args.atlas_json.resolve()
            out_dir = (
                args.output_dir.resolve()
                if args.output_dir
                else atlas_json.parent / "exports"
            )
            engine_list = [part.strip() for part in args.engines.split(",") if part.strip()]
            paths = export_from_atlas_json(atlas_json, out_dir, engine_list, force=args.force)
        else:
            if not args.project:
                raise ValueError("provide either <project> or --atlas-json <atlas.json>")
            project = args.project.resolve()
            atlas_contract = (
                args.atlas_contract.resolve()
                if args.atlas_contract
                else project / "contracts" / "atlas-contract.yaml"
            )
            export_contract = (
                args.export_contract.resolve()
                if args.export_contract
                else project / "contracts" / "export-contract.yaml"
            )
            paths = export_manifests(
                project,
                atlas_contract,
                export_contract,
                args.force,
            )
    except (OSError, ValueError, json.JSONDecodeError, yaml.YAMLError) as error:
        print(f"ERROR: {error}")
        return 2
    for path in paths:
        print(f"Exported: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
