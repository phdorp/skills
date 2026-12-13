"""Tests of the project-settings hook block. Run: python3 -I -m unittest discover -s hooks/tests"""
import json
import re
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
SCRIPT = re.compile(r"hooks/([\w-]+\.py)")
PROJECT_SCRIPT = '"$CLAUDE_PROJECT_DIR/.claude/skills-src/hooks/'


def _registrations(config):
    """Every (event, matcher, hook script) a Claude Code hooks block registers, sorted."""
    found = []
    for event, groups in config["hooks"].items():
        for group in groups:
            for hook in group["hooks"]:
                found.append((event, group.get("matcher") or "", SCRIPT.search(hook["command"]).group(1)))
    return sorted(found)


class ClaudeSettings(unittest.TestCase):
    def setUp(self):
        self.settings = json.loads((HOOKS / "claude-settings.json").read_text())

    def test_registers_what_the_plugin_registers(self):
        plugin = json.loads((HOOKS / "hooks.json").read_text())
        self.assertEqual(_registrations(self.settings), _registrations(plugin))

    def test_runs_the_scripts_from_the_project_submodule(self):
        for groups in self.settings["hooks"].values():
            for group in groups:
                for hook in group["hooks"]:
                    self.assertIn(PROJECT_SCRIPT, hook["command"])


if __name__ == "__main__":
    unittest.main()
