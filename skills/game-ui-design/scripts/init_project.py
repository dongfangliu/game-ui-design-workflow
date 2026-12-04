#!/usr/bin/env python3
"""Initialize a Spec-Kit workspace for a game UI project."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


PROJECT_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DEFAULT_TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "assets" / "templates"
VALID_TRACKS = ("studio", "fast")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create specs/<project-id> from bundled skill templates."
    )
    parser.add_argument("project_id", help="Lowercase letters, numbers, and hyphens.")
    parser.add_argument(
        "--workspace",
        "--root",
        dest="workspace",
        type=Path,
        help="Target workspace root where <base-dir>/<project-id> is created. Defaults to CWD.",
    )
    parser.add_argument(
        "--templates-dir",
        type=Path,
        help="Custom template directory containing spec-kit/ and contracts/. Defaults to bundled skill templates.",
    )
    parser.add_argument(
        "--base-dir",
        default="specs",
        help="Project collection relative to workspace root. Defaults to specs.",
    )
    parser.add_argument(
        "--track",
        choices=VALID_TRACKS,
        default="studio",
        help="Workflow track: 'studio' (full GDD/PRD/interaction gate) or 'fast' (rapid prototype track).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing template files; generated assets are never removed.",
    )
    return parser.parse_args()


def resolve_templates_dir(root: Path, templates_dir: Path | None) -> Path:
    if templates_dir is not None:
        return templates_dir.resolve()
    local_override = root / "templates"
    if (local_override / "spec-kit").is_dir() and (local_override / "contracts").is_dir():
        return local_override
    return DEFAULT_TEMPLATES_DIR


def copy_template(
    source: Path,
    target: Path,
    project_id: str,
    force: bool,
    track: str = "studio",
) -> bool:
    if target.exists() and not force:
        return False
    text = source.read_text(encoding="utf-8").replace("{{PROJECT_ID}}", project_id)
    if track == "fast" and source.name == "quickstart.md" and "track: fast" not in text:
        text = text.rstrip() + (
            "\n\n## 工作流轨道\n\n"
            "- track: fast\n"
            "- skip_planning_gate: true\n"
            "- 说明：当前处于轻量探索轨（Fast-Track），允许基于最小样式与屏幕契约直接探索原型视觉；批量延展或拆解组件定稿前请升级补齐策划契约。\n"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return True


def initialize(
    root: Path,
    base_dir: str = "specs",
    project_id: str = "",
    force: bool = False,
    templates_dir: Path | None = None,
    track: str = "studio",
) -> tuple[Path, list[Path]]:
    if not PROJECT_ID_PATTERN.fullmatch(project_id):
        raise ValueError(
            "project_id must use lowercase letters, numbers, and single hyphens"
        )
    if track not in VALID_TRACKS:
        raise ValueError(f"track must be one of {VALID_TRACKS}, got {track!r}")

    resolved_templates = resolve_templates_dir(root, templates_dir)
    spec_templates = resolved_templates / "spec-kit"
    contract_templates = resolved_templates / "contracts"
    if not spec_templates.is_dir() or not contract_templates.is_dir():
        raise FileNotFoundError(
            f"templates not found under: {resolved_templates}"
        )

    base_path = Path(base_dir)
    if base_path.is_absolute() or ".." in base_path.parts:
        raise ValueError("base_dir must be a safe path relative to the workspace root")
    project_dir = root / base_path / project_id
    for relative in (
        "assets/pages",
        "assets/components",
        "assets/sprites",
        "assets/atlases",
        "packages",
        "exports",
        "mappings",
        "prompts/pages",
        "prompts/components",
        "contracts",
    ):
        (project_dir / relative).mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for source in sorted(spec_templates.glob("*.md")):
        target = project_dir / source.name
        if copy_template(source, target, project_id, force, track=track):
            written.append(target)

    for source in sorted(contract_templates.glob("*.yaml")):
        target = project_dir / "contracts" / source.name
        if copy_template(source, target, project_id, force, track=track):
            written.append(target)

    for keep in (
        project_dir / "assets" / "pages" / ".gitkeep",
        project_dir / "assets" / "components" / ".gitkeep",
        project_dir / "assets" / "sprites" / ".gitkeep",
        project_dir / "assets" / "atlases" / ".gitkeep",
        project_dir / "packages" / ".gitkeep",
        project_dir / "exports" / ".gitkeep",
        project_dir / "mappings" / ".gitkeep",
        project_dir / "prompts" / "pages" / ".gitkeep",
        project_dir / "prompts" / "components" / ".gitkeep",
    ):
        if not keep.exists():
            keep.touch()
            written.append(keep)

    return project_dir, written


def main() -> int:
    args = parse_args()
    workspace = (args.workspace or Path.cwd()).resolve()
    try:
        project_dir, written = initialize(
            workspace,
            args.base_dir,
            args.project_id,
            args.force,
            templates_dir=args.templates_dir,
            track=args.track,
        )
    except (ValueError, FileNotFoundError) as error:
        print(f"ERROR: {error}")
        return 2

    print(f"Initialized ({args.track} track): {project_dir}")
    print(f"Created or updated {len(written)} files.")
    if not written:
        print("No templates overwritten; use --force to refresh them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
