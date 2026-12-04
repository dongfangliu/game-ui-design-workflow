#!/usr/bin/env python3
"""Validate multi-agent skill metadata, self-containment, Codex UI configs, and plugin manifests."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import yaml


NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
SKILL_DIR_REF_PATTERN = re.compile(r"<skill-dir>/([A-Za-z0-9_./-]+)")

ANTIGRAVITY_PLUGIN_KEYS = {
    "name",
    "description",
    "logo",
    "suggestedPrompts",
    "displayName",
    "version",
    "author",
    "homepage",
    "repository",
    "disabled",
}
ALLOWED_LOGO_SUFFIXES = {".png", ".svg", ".jpg", ".jpeg", ".webp"}


def is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def check_markdown_links(md_path: Path, skill_root: Path, errors: list[str]) -> None:
    text = md_path.read_text(encoding="utf-8")
    for target in LINK_PATTERN.findall(text):
        if target.startswith(("http://", "https://", "#", "mailto:", "file://", "customization://")):
            continue
        local_target = target.split("#", 1)[0].strip()
        if not local_target or "<" in local_target or ">" in local_target:
            continue
        resolved = (md_path.parent / local_target).resolve()
        if not is_within(resolved, skill_root):
            errors.append(
                f"{md_path}: linked path escapes self-contained skill directory: {target!r}"
            )
        elif not resolved.exists():
            errors.append(f"{md_path}: missing linked file {target!r}")

    for rel_ref in SKILL_DIR_REF_PATTERN.findall(text):
        if "<" in rel_ref or ">" in rel_ref:
            continue
        cleaned = rel_ref.rstrip("`.,:;)\"'")
        resolved = (skill_root / cleaned).resolve()
        if not is_within(resolved, skill_root) or not resolved.exists():
            errors.append(
                f"{md_path}: <skill-dir>/{cleaned} does not exist inside {skill_root.name}"
            )


def validate_openai_yaml(skill_root: Path, errors: list[str]) -> None:
    openai_path = skill_root / "agents" / "openai.yaml"
    if not openai_path.is_file():
        errors.append(f"{skill_root}: missing Codex UI config agents/openai.yaml")
        return
    try:
        data = yaml.safe_load(openai_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        errors.append(f"{openai_path}: invalid YAML: {error}")
        return
    if not isinstance(data, dict) or not isinstance(data.get("interface"), dict):
        errors.append(f"{openai_path}: must contain an 'interface' mapping")
        return
    interface = data["interface"]
    for key in ("display_name", "short_description", "default_prompt"):
        val = interface.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"{openai_path}: interface.{key} must be a non-empty string")


def validate_skill(path: Path, require_openai_yaml: bool = True) -> list[str]:
    errors: list[str] = []
    skill_root = path.parent.resolve()
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        return [f"{path}: missing YAML frontmatter"]
    try:
        metadata = yaml.safe_load(parts[1])
    except yaml.YAMLError as error:
        return [f"{path}: invalid frontmatter: {error}"]
    if not isinstance(metadata, dict):
        return [f"{path}: frontmatter must be a mapping"]

    name = metadata.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        errors.append(f"{path}: invalid skill name {name!r}")
    elif name != skill_root.name:
        errors.append(f"{path}: name must match directory {skill_root.name!r}")

    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{path}: description is required")
    elif len(description) > 1024:
        errors.append(f"{path}: description exceeds 1024 characters ({len(description)})")

    if len(text.splitlines()) >= 500:
        errors.append(f"{path}: SKILL.md must stay under 500 lines")

    check_markdown_links(path, skill_root, errors)
    refs_dir = skill_root / "references"
    if refs_dir.is_dir():
        for ref_md in sorted(refs_dir.glob("*.md")):
            check_markdown_links(ref_md, skill_root, errors)

    if require_openai_yaml:
        validate_openai_yaml(skill_root, errors)

    return errors


def validate_antigravity_plugin(repo_root: Path) -> list[str]:
    errors: list[str] = []
    plugin_path = repo_root / "plugin.json"
    if not plugin_path.is_file():
        return [f"{repo_root}: missing Antigravity plugin.json"]
    try:
        data: Any = json.loads(plugin_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"{plugin_path}: invalid JSON: {error}"]
    if not isinstance(data, dict):
        return [f"{plugin_path}: root must be a JSON object"]

    unknown = sorted(set(data.keys()) - ANTIGRAVITY_PLUGIN_KEYS)
    if unknown:
        errors.append(
            f"{plugin_path}: unknown top-level field(s) rejected by Antigravity: {', '.join(unknown)}"
        )

    name = data.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        errors.append(f"{plugin_path}: invalid kebab-case plugin name {name!r}")
    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{plugin_path}: description must be a non-empty string")

    logo = data.get("logo")
    if logo is not None:
        if not isinstance(logo, str) or logo.startswith(("http://", "https://", "/")):
            errors.append(f"{plugin_path}: logo must be a relative file path")
        else:
            logo_path = (repo_root / logo).resolve()
            if not is_within(logo_path, repo_root) or not logo_path.is_file():
                errors.append(f"{plugin_path}: logo file not found: {logo!r}")
            elif logo_path.suffix.lower() not in ALLOWED_LOGO_SUFFIXES:
                errors.append(f"{plugin_path}: unsupported logo suffix {logo_path.suffix!r}")

    prompts = data.get("suggestedPrompts")
    if prompts is not None:
        if (
            not isinstance(prompts, list)
            or len(prompts) > 3
            or not all(isinstance(item, str) and item.strip() for item in prompts)
        ):
            errors.append(
                f"{plugin_path}: suggestedPrompts must be a list of 1-3 non-empty strings"
            )
    return errors


def validate_claude_plugin(repo_root: Path) -> list[str]:
    errors: list[str] = []
    claude_dir = repo_root / ".claude-plugin"
    plugin_json = claude_dir / "plugin.json"
    marketplace_json = claude_dir / "marketplace.json"
    if not plugin_json.is_file():
        errors.append(f"{repo_root}: missing .claude-plugin/plugin.json")
    else:
        try:
            p_data = json.loads(plugin_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            errors.append(f"{plugin_json}: invalid JSON: {error}")
            p_data = None
        if isinstance(p_data, dict):
            if not NAME_PATTERN.fullmatch(str(p_data.get("name", ""))):
                errors.append(f"{plugin_json}: invalid name {p_data.get('name')!r}")
        elif p_data is not None:
            errors.append(f"{plugin_json}: root must be an object")

    if not marketplace_json.is_file():
        errors.append(f"{repo_root}: missing .claude-plugin/marketplace.json")
    else:
        try:
            m_data = json.loads(marketplace_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            errors.append(f"{marketplace_json}: invalid JSON: {error}")
            m_data = None
        if isinstance(m_data, dict):
            plugins = m_data.get("plugins")
            if not isinstance(plugins, list) or not plugins:
                errors.append(f"{marketplace_json}: plugins must be a non-empty list")
        elif m_data is not None:
            errors.append(f"{marketplace_json}: root must be an object")
    return errors


def validate_repository(
    skills_dir: Path,
    check_manifests: bool = True,
    require_openai_yaml: bool = True,
) -> tuple[int, list[str]]:
    paths = sorted(skills_dir.glob("*/SKILL.md"))
    if not paths:
        return 0, [f"no skills found under {skills_dir}"]

    errors = [
        error
        for path in paths
        for error in validate_skill(path, require_openai_yaml=require_openai_yaml)
    ]
    repo_root = skills_dir.resolve().parent
    if check_manifests and (
        (repo_root / "plugin.json").exists() or (repo_root / ".claude-plugin").exists()
    ):
        errors.extend(validate_antigravity_plugin(repo_root))
        errors.extend(validate_claude_plugin(repo_root))
    return len(paths), errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "skills_dir",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "skills",
    )
    parser.add_argument(
        "--skip-manifests",
        action="store_true",
        help="Skip root plugin.json and .claude-plugin checks.",
    )
    args = parser.parse_args()
    count, errors = validate_repository(
        args.skills_dir,
        check_manifests=not args.skip_manifests,
    )
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAILED: {len(errors)} error(s)")
        return 1
    print(f"OK: validated {count} self-contained skill(s) and multi-agent manifests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
