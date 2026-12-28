#!/usr/bin/env python3
"""Tests of check_skill_names.py: python3 .github/scripts/test_check_skill_names.py"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
import check_skill_names as checker

TOOLS_LIST = {"result": {"tools": [
    {"name": "get_balance", "inputSchema": {"type": "object"},
     "outputSchema": {"properties": {"prices": {"properties": {"geometry": {"additionalProperties": {}}}}}}},
    {"name": "image_to_3d", "inputSchema": {"properties": {
        "ai_model": {"enum": ["latest", "meshy-7.1"]}, "pose_mode": {"enum": ["t-pose"]}, "wait_seconds": {}}}},
    {"name": "show_model", "inputSchema": {"properties": {"card_only": {}}}},
    {"name": "app_image_to_image", "inputSchema": {"properties": {"card_only": {}}}},
]}}


class CheckSkillNames(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / ".github").mkdir()
        (self.root / "skills/meshy").mkdir(parents=True)
        self.write(".github/hosted-tools.json", json.dumps({"card_tools": ["show_model", "app_image_to_image"], "tools": {}}))
        self.write("tools.json", json.dumps(TOOLS_LIST))
        self.config(["show_model", "app_image_to_image"])
        checker.update(self.root, self.root / "tools.json")

    def write(self, path, text):
        (self.root / path).write_text(text, encoding="utf-8")

    def config(self, disabled):
        self.write("mcp_config.json", json.dumps({"mcpServers": {"meshy": {"disabledTools": disabled}}}))

    def problems(self, skill):
        self.write("skills/meshy/SKILL.md", skill)
        return checker.check(self.root)

    def test_known_names_pass(self):
        self.assertEqual(self.problems(
            "Call `image_to_3d` on `meshy` with `ai_model` `meshy-7.1`, `pose_mode` `t-pose` and wait_seconds.\n"
            "Read `prices.geometry`. Meshy-made. See https://docs.meshy.ai/meshy-9/some_page.\n"), [])

    def test_stale_names_fail(self):
        for name in ("`meshy-6-lite`", "meshy-6-lite.", "`meshy-7`", "`image_to_4d`", "image_to_4d", "`prices.rig`", "`a-pose`"):
            with self.subTest(name):
                problems = self.problems(f"fine\nUse {name}\n")
                self.assertEqual(len(problems), 1, problems)
                self.assertIn("SKILL.md:2", problems[0])

    def test_card_tools_are_not_for_the_skill(self):
        self.assertEqual(len(self.problems("Call `show_model`.\n")), 1)
        self.assertEqual(len(self.problems("Call `app_image_to_image`.\n")), 1)

    def test_omitted_card_tool_fails(self):
        self.config(["show_model"])
        problems = self.problems("")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("app_image_to_image", problems[0])

        self.config([])
        self.assertEqual(len(self.problems("")), 2)

    def test_disabled_tools_allow_other_known_tools_not_used_by_skill(self):
        self.config(["show_model", "app_image_to_image", "get_balance"])
        self.assertEqual(self.problems("Call `image_to_3d`.\n"), [])

        problems = self.problems("Call `get_balance`.\n")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("get_balance", problems[0])

        self.config(["show_model", "app_image_to_image", "not_a_tool"])
        problems = self.problems("")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("not_a_tool", problems[0])


if __name__ == "__main__":
    unittest.main()
