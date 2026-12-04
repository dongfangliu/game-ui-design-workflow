#!/usr/bin/env python3
"""One-shot standalone UI asset pipeline: split sprite sheet -> pack atlas -> export engine JSONs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_sprite_atlas import build_atlas_from_manifest  # noqa: E402
from export_engine_manifest import EXPORTERS, export_from_atlas_json  # noqa: E402
from split_sprite_sheet import SplitSettings, split_sprite_sheet  # noqa: E402


def run_standalone_pipeline(
    source: Path,
    output_dir: Path,
    pack_id: str,
    engines: list[str],
    mapping_path: Path | None = None,
    settings: SplitSettings | None = None,
    max_size: tuple[int, int] = (2048, 2048),
    atlas_padding: int = 2,
    power_of_two: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    effective_settings = settings or SplitSettings(prefix=pack_id)
    semantic_items = None
    if mapping_path is not None:
        raw_mapping = yaml.safe_load(mapping_path.read_text(encoding="utf-8"))
        if not isinstance(raw_mapping, dict) or not isinstance(raw_mapping.get("items"), list):
            raise ValueError("mapping YAML requires an 'items' list")
        semantic_items = raw_mapping["items"]

    items_dir = output_dir / "items"
    zip_path = output_dir / "packages" / f"{pack_id}-png.zip"
    split_manifest = split_sprite_sheet(
        source=source,
        output_dir=items_dir,
        zip_path=zip_path,
        settings=effective_settings,
        force=force,
        semantic_items=semantic_items,
    )

    atlas_image = output_dir / "atlases" / f"{pack_id}.png"
    atlas_data_path = output_dir / "atlases" / f"{pack_id}.json"
    atlas_data = build_atlas_from_manifest(
        manifest_path=items_dir / "sprite-manifest.yaml",
        output_image=atlas_image,
        output_data=atlas_data_path,
        atlas_id=pack_id,
        max_size=max_size,
        padding=atlas_padding,
        power_of_two=power_of_two,
        relative_root=output_dir,
        force=force,
    )

    exports_dir = output_dir / "exports"
    exported_paths = export_from_atlas_json(
        atlas_json_path=atlas_data_path,
        output_dir=exports_dir,
        engines=engines,
        force=force,
    )

    summary = {
        "schema_version": 1,
        "pack_id": pack_id,
        "source_sheet": source.name,
        "item_count": split_manifest["item_count"],
        "package_zip": zip_path.relative_to(output_dir).as_posix(),
        "atlas_image": atlas_image.relative_to(output_dir).as_posix(),
        "atlas_json": atlas_data_path.relative_to(output_dir).as_posix(),
        "atlas_size": atlas_data["size"],
        "exports": {
            path.parent.name: path.relative_to(output_dir).as_posix()
            for path in exported_paths
        },
    }
    summary_path = output_dir / "pipeline-summary.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Input UI component sprite sheet PNG.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Destination folder for items/, packages/, atlases/, and exports/. Defaults to <source-stem>-bundle.",
    )
    parser.add_argument(
        "--pack-id",
        help="Semantic pack/atlas ID (kebab-case). Defaults to sanitized source stem.",
    )
    parser.add_argument(
        "--mapping",
        type=Path,
        help="Optional YAML mapping file for semantic names and 9-slice margins.",
    )
    parser.add_argument(
        "--engines",
        default="godot,unity,cocos,urhox,web,generic",
        help=f"Comma-separated target engines ({','.join(EXPORTERS)}).",
    )
    parser.add_argument("--mode", choices=("auto", "alpha", "background"), default="auto")
    parser.add_argument("--alpha-threshold", type=int, default=8)
    parser.add_argument("--background-tolerance", type=int, default=24)
    parser.add_argument("--connect-gap", type=int, default=2)
    parser.add_argument("--min-area", type=int, default=64)
    parser.add_argument("--padding", type=int, default=4)
    parser.add_argument(
        "--max-size",
        nargs=2,
        type=int,
        default=[2048, 2048],
        metavar=("WIDTH", "HEIGHT"),
    )
    parser.add_argument("--atlas-padding", type=int, default=2)
    parser.add_argument("--no-pot", action="store_true")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def sanitize_id(raw: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in raw)
    parts = [part for part in cleaned.split("-") if part]
    return "-".join(parts) or "ui-pack"


def main() -> int:
    args = parse_args()
    source = args.source.resolve()
    pack_id = args.pack_id or sanitize_id(source.stem)
    output_dir = (
        args.output_dir.resolve()
        if args.output_dir
        else source.with_name(f"{pack_id}-bundle")
    )
    settings = SplitSettings(
        mode=args.mode,
        alpha_threshold=args.alpha_threshold,
        background_tolerance=args.background_tolerance,
        connect_gap=max(0, args.connect_gap),
        min_area=max(1, args.min_area),
        padding=max(0, args.padding),
        prefix=pack_id,
    )
    engines = [part.strip() for part in args.engines.split(",") if part.strip()]
    try:
        summary = run_standalone_pipeline(
            source=source,
            output_dir=output_dir,
            pack_id=pack_id,
            engines=engines,
            mapping_path=args.mapping.resolve() if args.mapping else None,
            settings=settings,
            max_size=(args.max_size[0], args.max_size[1]),
            atlas_padding=max(0, args.atlas_padding),
            power_of_two=not args.no_pot,
            force=args.force,
        )
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"ERROR: {error}")
        return 2

    print(
        f"Completed pipeline '{summary['pack_id']}': "
        f"{summary['item_count']} sprites -> {summary['atlas_image']} "
        f"({', '.join(summary['exports'].keys())})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
