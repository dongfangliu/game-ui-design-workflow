from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_sprite_atlas import build_atlas  # noqa: E402
from export_engine_manifest import export_manifests  # noqa: E402
from run_pipeline import run_standalone_pipeline  # noqa: E402
from validate_project import validate  # noqa: E402


class AssetPipelineTests(unittest.TestCase):
    def copy_factory_example(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temp_dir = tempfile.TemporaryDirectory()
        project = Path(temp_dir.name) / "factory-v2-shop"
        shutil.copytree(ROOT / "examples" / "factory-v2-shop", project)
        return temp_dir, project

    def test_builds_semantic_atlas_with_posix_paths(self) -> None:
        temp_dir, project = self.copy_factory_example()
        self.addCleanup(temp_dir.cleanup)

        data = build_atlas(
            project,
            project / "contracts" / "sprite-contract.yaml",
            project / "contracts" / "atlas-contract.yaml",
            force=True,
        )

        self.assertEqual(len(data["sprites"]), 9)
        self.assertNotIn("\\", data["image"])
        self.assertEqual(data["image"], "assets/atlases/shop-ui.png")
        self.assertIn("shop-buy-button-normal", data["sprites"])
        self.assertEqual(
            data["sprites"]["shop-buy-button-normal"]["slice"]["type"],
            "9-slice",
        )
        self.assertTrue((project / data["image"]).is_file())

    def test_exports_all_supported_engine_manifests_in_contract_mode(self) -> None:
        temp_dir, project = self.copy_factory_example()
        self.addCleanup(temp_dir.cleanup)

        export_contract_path = project / "contracts" / "export-contract.yaml"
        contract = yaml.safe_load(export_contract_path.read_text(encoding="utf-8"))
        contract["targets"].extend(
            [
                {
                    "engine": "urhox",
                    "format": "json-manifest",
                    "manifest_path": "exports/urhox/shop-ui.json",
                    "native_project_files": False,
                },
                {
                    "engine": "web",
                    "format": "json-manifest",
                    "manifest_path": "exports/web/shop-ui.json",
                    "native_project_files": False,
                },
            ]
        )
        export_contract_path.write_text(
            yaml.safe_dump(contract, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

        paths = export_manifests(
            project,
            project / "contracts" / "atlas-contract.yaml",
            export_contract_path,
            force=True,
        )

        self.assertEqual(len(paths), 5)
        godot = json.loads((project / "exports/godot/shop-ui.json").read_text(encoding="utf-8"))
        unity = json.loads((project / "exports/unity/shop-ui.json").read_text(encoding="utf-8"))
        cocos = json.loads((project / "exports/cocos/shop-ui.json").read_text(encoding="utf-8"))
        urhox = json.loads((project / "exports/urhox/shop-ui.json").read_text(encoding="utf-8"))
        web = json.loads((project / "exports/web/shop-ui.json").read_text(encoding="utf-8"))

        self.assertEqual(godot["engine"], "godot")
        self.assertEqual(
            godot["resources"]["shop-buy-button-normal"]["patch_margins"],
            [36, 36, 28, 28],
        )
        self.assertEqual(unity["spriteMode"], "Multiple")
        self.assertIn("shop-buy-button-normal", cocos["frames"])

        # UrhoX rule #1.5: resource_path strips leading 'assets/'
        self.assertEqual(urhox["engine"], "urhox")
        self.assertEqual(urhox["resource_path"], "atlases/shop-ui.png")
        self.assertEqual(
            urhox["sprites"]["shop-buy-button-normal"]["slice"]["margins"],
            {"left": 36, "right": 36, "top": 28, "bottom": 28},
        )

        # Web CSS border-image-slice uses top right bottom left order
        self.assertEqual(web["engine"], "web")
        self.assertEqual(
            web["sprites"]["shop-buy-button-normal"]["css"]["borderImageSlice"],
            "28 36 28 36 fill",
        )

        # Mark approved and run strict project validator
        exported_contract = yaml.safe_load(export_contract_path.read_text(encoding="utf-8"))
        exported_contract["status"] = "approved"
        export_contract_path.write_text(
            yaml.safe_dump(exported_contract, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        report = validate(project, strict=True)
        self.assertEqual(report.errors, [])

    def test_standalone_one_shot_pipeline_without_spec_kit_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            out_dir = Path(temp) / "standalone-out"
            source_sheet = (
                ROOT
                / "examples"
                / "factory-v2-shop"
                / "assets"
                / "sprites"
                / "shop-components-sheet.png"
            )
            mapping_file = (
                ROOT
                / "examples"
                / "factory-v2-shop"
                / "mappings"
                / "shop-components.yaml"
            )

            summary = run_standalone_pipeline(
                source=source_sheet,
                output_dir=out_dir,
                pack_id="shop-standalone",
                engines=["unity", "urhox", "web", "generic"],
                mapping_path=mapping_file,
                force=True,
            )

            self.assertEqual(summary["item_count"], 9)
            self.assertNotIn("\\", summary["atlas_image"])
            self.assertTrue((out_dir / summary["package_zip"]).is_file())
            self.assertTrue((out_dir / summary["atlas_image"]).is_file())
            self.assertTrue((out_dir / "exports" / "urhox" / "shop-standalone.json").is_file())
            self.assertTrue((out_dir / "exports" / "web" / "shop-standalone.json").is_file())


if __name__ == "__main__":
    unittest.main()
