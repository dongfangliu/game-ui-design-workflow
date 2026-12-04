from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_skills import (  # noqa: E402
    validate_antigravity_plugin,
    validate_repository,
    validate_skill,
)


class ValidateSkillsTests(unittest.TestCase):
    def test_repository_skills_and_manifests_pass_validation(self) -> None:
        count, errors = validate_repository(ROOT / "skills", check_manifests=True)
        self.assertEqual(count, 2)
        self.assertEqual(errors, [])

    def test_rejects_escaped_link_outside_skill_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "outside.md").write_text("outside", encoding="utf-8")
            skill_dir = root / "skills" / "bad-skill"
            (skill_dir / "agents").mkdir(parents=True)
            (skill_dir / "agents" / "openai.yaml").write_text(
                'interface:\n  display_name: "Bad"\n  short_description: "Bad"\n  default_prompt: "Bad"\n',
                encoding="utf-8",
            )
            skill_md = skill_dir / "SKILL.md"
            skill_md.write_text(
                "---\nname: bad-skill\ndescription: test\n---\n\nSee [outside](../../outside.md).\n",
                encoding="utf-8",
            )
            errors = validate_skill(skill_md)
            self.assertTrue(
                any("escapes self-contained skill directory" in err for err in errors),
                errors,
            )

    def test_rejects_unknown_antigravity_plugin_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            (repo / "plugin.json").write_text(
                json.dumps(
                    {
                        "name": "test-plugin",
                        "description": "Valid description",
                        "illegalTopLevelKey": True,
                    }
                ),
                encoding="utf-8",
            )
            errors = validate_antigravity_plugin(repo)
            self.assertTrue(
                any("illegalTopLevelKey" in err for err in errors),
                errors,
            )


if __name__ == "__main__":
    unittest.main()
