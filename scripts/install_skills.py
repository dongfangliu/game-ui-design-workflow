#!/usr/bin/env python3
"""Cross-platform multi-agent installer for Game UI Design & Asset Pipeline skills.

Supports Claude Code, Antigravity, Codex, and Cursor across Windows, macOS, and Linux,
with both self-contained copy mode and live-updating symlink / NTFS junction mode.
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_SOURCE_DIR = REPO_ROOT / "skills"
SUPPORTED_AGENTS = ("claude", "antigravity", "codex", "cursor")
DEFAULT_ALL_AGENTS = ("claude", "antigravity", "codex")
LEGACY_SKILL_NAMES = (
    "game-ui-workflow",
    "game-ui-product-design",
    "game-ui-specification",
    "game-ui-extension",
    "game-ui-page-generator",
    "game-ui-component-breakdown",
    "game-ui-sprite-sheet-splitter",
)


def is_reparse_or_symlink(path: Path) -> bool:
    if path.is_symlink():
        return True
    if hasattr(os, "path") and hasattr(os.path, "isjunction"):
        if os.path.isjunction(path):  # type: ignore[attr-defined]
            return True
    if os.name == "nt":
        try:
            st = os.lstat(path)
            return bool(st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        except OSError:
            return False
    return False


def remove_existing_target(path: Path) -> None:
    if is_reparse_or_symlink(path):
        if os.name == "nt" and path.is_dir():
            os.rmdir(path)
        else:
            path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def create_dir_link(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.symlink(source, destination, target_is_directory=True)
        return
    except OSError:
        if os.name != "nt":
            raise
    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(destination), str(source)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        stderr = (result.stderr or result.stdout or "").strip()
        raise OSError(f"failed to create junction {destination} -> {source}: {stderr}")


def parse_agents(raw_values: list[str] | None) -> list[str]:
    if not raw_values:
        return list(DEFAULT_ALL_AGENTS)
    selected: list[str] = []
    for raw in raw_values:
        for token in raw.split(","):
            agent = token.strip().lower()
            if not agent:
                continue
            if agent == "all":
                for item in DEFAULT_ALL_AGENTS:
                    if item not in selected:
                        selected.append(item)
            elif agent in SUPPORTED_AGENTS:
                if agent not in selected:
                    selected.append(agent)
            else:
                raise ValueError(
                    f"unknown agent {agent!r}; choose from {', '.join((*SUPPORTED_AGENTS, 'all'))}"
                )
    return selected or list(DEFAULT_ALL_AGENTS)


def resolve_home() -> Path:
    env_home = os.environ.get("HOME") or os.environ.get("USERPROFILE")
    if env_home:
        return Path(env_home).expanduser().resolve()
    return Path.home().resolve()


def target_skill_dirs(
    scope: str,
    agents: list[str],
    project_path: Path | None,
    home_path: Path,
) -> list[tuple[str, Path]]:
    pairs: list[tuple[str, Path]] = []
    seen: set[Path] = set()

    def add(label: str, directory: Path) -> None:
        resolved = directory.resolve() if directory.exists() else directory
        if resolved not in seen:
            seen.add(resolved)
            pairs.append((label, directory))

    if scope == "project":
        assert project_path is not None
        for agent in agents:
            if agent in ("antigravity", "codex"):
                add("antigravity/codex", project_path / ".agents" / "skills")
            elif agent == "claude":
                add("claude", project_path / ".claude" / "skills")
            elif agent == "cursor":
                add("cursor", project_path / ".cursor" / "skills")
    else:
        for agent in agents:
            if agent == "antigravity":
                add("antigravity", home_path / ".gemini" / "config" / "skills")
            elif agent == "claude":
                add("claude", home_path / ".claude" / "skills")
            elif agent == "codex":
                add("codex", home_path / ".codex" / "skills")
            elif agent == "cursor":
                add("cursor", home_path / ".cursor" / "skills")
    return pairs


def install_antigravity_plugin(
    home_path: Path,
    mode: str,
    force: bool,
    dry_run: bool,
    uninstall: bool,
) -> int:
    plugin_dest = home_path / ".gemini" / "config" / "plugins" / "game-ui-design-workflow"
    exists = plugin_dest.exists() or is_reparse_or_symlink(plugin_dest)
    if uninstall:
        if not exists:
            print(f"SKIP: plugin not installed at {plugin_dest}")
            return 0
        if dry_run:
            print(f"WOULD UNINSTALL PLUGIN: {plugin_dest}")
        else:
            remove_existing_target(plugin_dest)
            print(f"UNINSTALLED PLUGIN: {plugin_dest}")
        return 0

    if exists and not force:
        print(f"SKIP: {plugin_dest} already exists (use --force to replace)")
        return 0

    if dry_run:
        print(f"WOULD INSTALL PLUGIN ({mode}): {REPO_ROOT} -> {plugin_dest}")
        return 0

    if exists:
        remove_existing_target(plugin_dest)
    plugin_dest.parent.mkdir(parents=True, exist_ok=True)
    if mode == "link":
        create_dir_link(REPO_ROOT, plugin_dest)
    else:
        plugin_dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / "plugin.json", plugin_dest / "plugin.json")
        if (REPO_ROOT / "README.md").is_file():
            shutil.copy2(REPO_ROOT / "README.md", plugin_dest / "README.md")
        if (REPO_ROOT / "assets").is_dir():
            shutil.copytree(REPO_ROOT / "assets", plugin_dest / "assets")
        shutil.copytree(SKILLS_SOURCE_DIR, plugin_dest / "skills")
    print(f"INSTALLED PLUGIN ({mode}): {plugin_dest}")
    return 0


def discover_skills(source_dir: Path) -> list[Path]:
    if not source_dir.is_dir():
        raise FileNotFoundError(f"skills directory not found: {source_dir}")
    skills = sorted(
        path for path in source_dir.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    )
    if not skills:
        raise FileNotFoundError(f"no valid skills found under: {source_dir}")
    return skills


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install Game UI Design & Asset Pipeline skills for Claude Code, Antigravity, Codex, and Cursor."
    )
    scope_group = parser.add_mutually_exclusive_group(required=True)
    scope_group.add_argument(
        "--project",
        type=Path,
        metavar="PATH",
        help="Install into workspace skill directories under PATH.",
    )
    scope_group.add_argument(
        "--global",
        "--personal",
        dest="global_install",
        action="store_true",
        help="Install into user-level global skill directories (~/.claude, ~/.gemini, ~/.codex).",
    )
    parser.add_argument(
        "--agent",
        action="append",
        dest="agents",
        help="Target agent(s): claude, antigravity, codex, cursor, or all (default: all = claude,antigravity,codex).",
    )
    parser.add_argument(
        "--mode",
        choices=("copy", "link"),
        default="copy",
        help="Delivery mode: 'copy' (default, standalone copy) or 'link' (symlink / Windows NTFS junction).",
    )
    parser.add_argument(
        "--plugin-bundle",
        action="store_true",
        help="With --global, install as a single Antigravity plugin bundle under ~/.gemini/config/plugins/.",
    )
    parser.add_argument(
        "--clean-legacy",
        action="store_true",
        help="Remove retired v1.x game-ui-* skill directories from target locations.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove installed skills from the selected target locations.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace existing skill directories with the same names.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without writing or deleting files.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        agents = parse_agents(args.agents)
        skills = discover_skills(SKILLS_SOURCE_DIR)
        scope = "project" if args.project is not None else "global"
        project_path: Path | None = None
        if scope == "project":
            project_path = args.project.expanduser().resolve()
            if not project_path.is_dir():
                print(f"ERROR: project directory not found: {project_path}", file=sys.stderr)
                return 2
        home_path = resolve_home()
    except (ValueError, FileNotFoundError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if args.plugin_bundle:
        if scope != "global":
            print("ERROR: --plugin-bundle requires --global / --personal", file=sys.stderr)
            return 2
        return install_antigravity_plugin(
            home_path=home_path,
            mode=args.mode,
            force=args.force,
            dry_run=args.dry_run,
            uninstall=args.uninstall,
        )

    targets = target_skill_dirs(scope, agents, project_path, home_path)
    installed = 0
    skipped = 0
    removed = 0

    for label, target_dir in targets:
        if not args.dry_run and not args.uninstall:
            target_dir.mkdir(parents=True, exist_ok=True)

        if args.clean_legacy:
            for legacy_name in LEGACY_SKILL_NAMES:
                legacy_dest = target_dir / legacy_name
                if legacy_dest.exists() or is_reparse_or_symlink(legacy_dest):
                    if args.dry_run:
                        print(f"WOULD REMOVE LEGACY [{label}]: {legacy_dest}")
                    else:
                        remove_existing_target(legacy_dest)
                        print(f"REMOVED LEGACY [{label}]: {legacy_dest}")
                    removed += 1

        for skill_src in skills:
            dest = target_dir / skill_src.name
            exists = dest.exists() or is_reparse_or_symlink(dest)
            if args.uninstall:
                if exists:
                    if args.dry_run:
                        print(f"WOULD UNINSTALL [{label}]: {dest}")
                    else:
                        remove_existing_target(dest)
                        print(f"UNINSTALLED [{label}]: {dest}")
                    removed += 1
                else:
                    skipped += 1
                continue

            if exists and not args.force:
                print(f"SKIP [{label}]: {dest} already exists (use --force to replace)")
                skipped += 1
                continue

            if args.dry_run:
                print(f"WOULD INSTALL [{label}] ({args.mode}): {skill_src} -> {dest}")
                installed += 1
                continue

            if exists:
                remove_existing_target(dest)
            if args.mode == "link":
                create_dir_link(skill_src, dest)
            else:
                shutil.copytree(skill_src, dest)
            print(f"INSTALLED [{label}] ({args.mode}): {dest}")
            installed += 1

    target_summary = ", ".join(str(directory) for _, directory in targets)
    if args.uninstall:
        print(f"Done: {removed} uninstalled, {skipped} not present. Targets: {target_summary}")
    else:
        legacy_note = f", {removed} legacy removed" if args.clean_legacy else ""
        print(
            f"Done: {installed} installed, {skipped} skipped{legacy_note}. Targets: {target_summary}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
