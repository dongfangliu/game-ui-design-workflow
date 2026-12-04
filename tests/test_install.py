from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALLER_PY = ROOT / "install.py"


class InstallScriptTests(unittest.TestCase):
    def run_installer(
        self, *args: str, env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(INSTALLER_PY), *args],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_installs_self_contained_skills_into_all_modern_agents(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            result = self.run_installer("--project", str(project), "--agent", "all")

            self.assertEqual(result.returncode, 0, result.stderr)
            agents_installed = sorted((project / ".agents" / "skills").glob("*/SKILL.md"))
            claude_installed = sorted((project / ".claude" / "skills").glob("*/SKILL.md"))
            self.assertEqual([p.parent.name for p in agents_installed], [
                "game-ui-asset-pipeline",
                "game-ui-design",
            ])
            self.assertEqual([p.parent.name for p in claude_installed], [
                "game-ui-asset-pipeline",
                "game-ui-design",
            ])
            # Verify bundled scripts & templates travelled with the skill
            self.assertTrue(
                (
                    project
                    / ".agents"
                    / "skills"
                    / "game-ui-design"
                    / "assets"
                    / "templates"
                    / "spec-kit"
                    / "spec.md"
                ).is_file()
            )
            self.assertTrue(
                (
                    project
                    / ".claude"
                    / "skills"
                    / "game-ui-asset-pipeline"
                    / "scripts"
                    / "run_pipeline.py"
                ).is_file()
            )

    def test_existing_skills_are_skipped_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.assertEqual(
                self.run_installer("--project", str(project), "--agent", "claude").returncode,
                0,
            )
            result = self.run_installer("--project", str(project), "--agent", "claude")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("0 installed, 2 skipped", result.stdout)

    def test_force_and_clean_legacy_replace_stale_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.run_installer("--project", str(project), "--agent", "cursor")
            legacy_dir = project / ".cursor" / "skills" / "game-ui-workflow"
            legacy_dir.mkdir(parents=True, exist_ok=True)
            (legacy_dir / "SKILL.md").write_text("legacy", encoding="utf-8")

            stale = (
                project
                / ".cursor"
                / "skills"
                / "game-ui-design"
                / "stale.txt"
            )
            stale.write_text("old", encoding="utf-8")

            result = self.run_installer(
                "--project",
                str(project),
                "--agent",
                "cursor",
                "--force",
                "--clean-legacy",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(stale.exists())
            self.assertFalse(legacy_dir.exists())

    def test_link_mode_creates_and_safely_uninstalls_without_touching_source(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            result = self.run_installer(
                "--project",
                str(project),
                "--agent",
                "antigravity",
                "--mode",
                "link",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            linked_skill = project / ".agents" / "skills" / "game-ui-design" / "SKILL.md"
            self.assertTrue(linked_skill.is_file())

            uninstall_res = self.run_installer(
                "--project",
                str(project),
                "--agent",
                "antigravity",
                "--uninstall",
            )
            self.assertEqual(uninstall_res.returncode, 0, uninstall_res.stderr)
            self.assertFalse((project / ".agents" / "skills" / "game-ui-design").exists())
            # Source skill must remain completely intact!
            self.assertTrue((ROOT / "skills" / "game-ui-design" / "SKILL.md").is_file())

    def test_dry_run_does_not_create_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            result = self.run_installer(
                "--project", str(project), "--agent", "claude", "--dry-run"
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((project / ".claude").exists())
            self.assertIn("WOULD INSTALL", result.stdout)

    def test_global_install_and_antigravity_plugin_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            env = os.environ.copy()
            env["HOME"] = temp
            env["USERPROFILE"] = temp

            result = self.run_installer("--global", "--agent", "all", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                len(list((Path(temp) / ".claude" / "skills").glob("*/SKILL.md"))), 2
            )
            self.assertEqual(
                len(list((Path(temp) / ".gemini" / "config" / "skills").glob("*/SKILL.md"))),
                2,
            )
            self.assertEqual(
                len(list((Path(temp) / ".codex" / "skills").glob("*/SKILL.md"))), 2
            )

            bundle_res = self.run_installer("--global", "--plugin-bundle", env=env)
            self.assertEqual(bundle_res.returncode, 0, bundle_res.stderr)
            plugin_root = (
                Path(temp)
                / ".gemini"
                / "config"
                / "plugins"
                / "game-ui-design-workflow"
            )
            self.assertTrue((plugin_root / "plugin.json").is_file())
            self.assertEqual(len(list((plugin_root / "skills").glob("*/SKILL.md"))), 2)


if __name__ == "__main__":
    unittest.main()
