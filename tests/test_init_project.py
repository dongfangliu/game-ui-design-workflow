from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize  # noqa: E402
from validate_project import validate  # noqa: E402


class InitProjectTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_initializes_from_bundled_skill_templates_into_empty_workspace(self) -> None:
        # Notice: workspace is completely empty (no templates/ copied into workspace!)
        project, written = initialize(self.workspace, "specs", "test-game", False)

        self.assertEqual(project, self.workspace / "specs" / "test-game")
        self.assertGreaterEqual(len(written), 16)
        self.assertTrue((project / "spec.md").is_file())
        self.assertTrue((project / "gdd.md").is_file())
        self.assertTrue((project / "prd.md").is_file())
        self.assertTrue((project / "interaction.md").is_file())
        self.assertTrue((project / "contracts" / "style-contract.yaml").is_file())
        self.assertIn(
            "test-game",
            (project / "contracts" / "style-contract.yaml").read_text(encoding="utf-8"),
        )
        self.assertNotIn("{{PROJECT_ID}}", (project / "spec.md").read_text(encoding="utf-8"))
        self.assertNotIn("{{PROJECT_ID}}", (project / "gdd.md").read_text(encoding="utf-8"))

        report = validate(project, strict=False)
        self.assertEqual(report.errors, [])

    def test_fast_track_records_metadata_in_quickstart(self) -> None:
        project, _ = initialize(
            self.workspace, "specs", "fast-proto", False, track="fast"
        )
        quickstart_text = (project / "quickstart.md").read_text(encoding="utf-8")
        self.assertIn("- track: fast", quickstart_text)
        self.assertIn("- skip_planning_gate: true", quickstart_text)

    def test_rejects_invalid_project_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "project_id"):
            initialize(self.workspace, "specs", "Bad Project", False)

    def test_rejects_unsafe_base_directory(self) -> None:
        with self.assertRaisesRegex(ValueError, "base_dir"):
            initialize(self.workspace, "../outside", "test-game", False)

    def test_force_does_not_remove_generated_assets(self) -> None:
        project, _ = initialize(self.workspace, "specs", "test-game", False)
        asset = project / "assets" / "pages" / "existing.png"
        asset.write_bytes(b"generated")

        initialize(self.workspace, "specs", "test-game", True)

        self.assertEqual(asset.read_bytes(), b"generated")


if __name__ == "__main__":
    unittest.main()
