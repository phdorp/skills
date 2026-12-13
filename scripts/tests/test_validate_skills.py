"""Tests of the collection validator. Run: python3 -I -m unittest discover -s scripts/tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = REPO_ROOT / "scripts" / "validate-skills.py"

GOOD_REVIEWER = ("---\nname: reviewer\ndescription: Reviews.\nmodel: sonnet\neffort: high\n"
                 "disallowedTools: Edit, Write, NotebookEdit\n---\nReport; never edit.\n")
GOOD_IMPL = ("---\nname: implementer\ndescription: Implements.\nmodel: sonnet\neffort: medium\n"
             "---\nStay in scope.\n")


def tree(tmp, agents: dict[str, str], skill_text: str = "") -> Path:
    root = Path(tmp)
    skill = root / "skills" / "demo" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: demo\ndescription: Use when testing.\n---\n" + skill_text,
                     encoding="utf-8")
    for stem, text in agents.items():
        (root / "agents").mkdir(exist_ok=True)
        (root / "agents" / f"{stem}.md").write_text(text, encoding="utf-8")
    return root


def run(root: Path) -> tuple[int, str]:
    out = subprocess.run([sys.executable, "-I", str(VALIDATOR), str(root)],
                         capture_output=True, text=True)
    return out.returncode, out.stdout


class ValidateSkills(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def assert_fails(self, result: tuple[int, str], *needles: str):
        code, out = result
        self.assertEqual(code, 1, out)
        for needle in needles:
            self.assertIn(needle, out)

    def assert_passes(self, result: tuple[int, str]):
        code, out = result
        self.assertEqual(code, 0, out)

    def test_good_tree_passes(self):
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        skill_text = "role: reviewer\n  role: implementer or reviewer\n"
        self.assert_passes(run(tree(self.tmp, agents, skill_text)))

    def test_missing_agents_fails(self):
        self.assert_fails(run(tree(self.tmp, {})), "agents/: no role agents found")

    def test_agent_name_must_match_stem(self):
        bad = GOOD_REVIEWER.replace("name: reviewer", "name: reviewr")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "agents/reviewer.md", "name")

    def test_agent_description_required(self):
        bad = GOOD_IMPL.replace("description: Implements.\n", "")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "description")

    def test_agent_model_must_be_alias(self):
        bad = GOOD_IMPL.replace("model: sonnet", "model: claude-sonnet-5-5")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "model")

    def test_agent_effort_required(self):
        bad = GOOD_IMPL.replace("effort: medium\n", "")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "effort")

    def test_reviewer_must_disallow_edits(self):
        bad = GOOD_REVIEWER.replace("disallowedTools: Edit, Write, NotebookEdit\n", "")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "disallowedTools")

    def test_notebook_edit_does_not_stand_in_for_edit(self):
        bad = GOOD_REVIEWER.replace("Edit, Write, NotebookEdit", "Write, NotebookEdit")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "disallowedTools")

    def test_unknown_role_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "  role: reviewer-precise\n")),
                          "skills/demo/SKILL.md: unknown role 'reviewer-precise'")

    def test_unknown_second_role_fails(self):
        agents = {"implementer": GOOD_IMPL}
        self.assert_fails(run(tree(self.tmp, agents, "role: implementer or implementor\n")),
                          "unknown role 'implementor'")

    def test_bad_role_line_fails_as_a_whole(self):
        cases = {
            "role: reviewer_final": ["reviewer_final"],
            "role: reviewerFinal": ["reviewerFinal"],
            "role: reviewer:final": ["reviewer:final"],
            "role: implementer / implementor": ["implementer / implementor"],
            "role: implementer, or implementor": ["implementer,", "implementor"],
            "role: Reviewr": ["Reviewr"],
            "role: `reviewer`": ["`reviewer`"],
            "role: reviewer (a) and reviewr (b)": ["reviewer (a) and reviewr"],
            'Subagent (role: implementor): "Fix it"': ["implementor"],
        }
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        for number, (line, unknown) in enumerate(cases.items()):
            with self.subTest(line=line):
                root = tree(Path(self.tmp) / str(number), agents, line + "\n")
                self.assert_fails(run(root), *[f"unknown role {name!r}" for name in unknown])

    def test_role_notes_and_prose_pass(self):
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        skill_text = ("  role: implementer or reviewer (per SKILL.md Roles)\n"
                      "role: reviewer (per [Roles](SKILL.md#roles))\n"
                      'Subagent (role: implementer): "Fix it (all of it)"\n'
                      "Pick the role that fits. Every role: one agent file.\n")
        self.assert_passes(run(tree(self.tmp, agents, skill_text)))

    def test_model_name_in_skill_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "Dispatch on Opus.\n")),
                          "skills/demo/SKILL.md: names a model ('Opus'); name a role instead")

    def test_model_id_in_skill_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "use claude-haiku-5-5\n")),
                          "skills/demo/SKILL.md", "names a model ('claude-haiku-5')")

    def test_model_name_in_reference_file_fails(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER})
        reference = root / "skills" / "demo" / "references" / "notes.md"
        reference.parent.mkdir()
        reference.write_text("Run it on sonnet.\n", encoding="utf-8")
        self.assert_fails(run(root), "skills/demo/references/notes.md: names a model")

    def test_model_name_in_non_markdown_file_fails(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER})
        scripts = root / "skills" / "demo" / "scripts"
        scripts.mkdir()
        (scripts / "dispatch").write_bytes(b"#!/bin/sh\n\xff\nrun --model opus\n")
        self.assert_fails(run(root), "skills/demo/scripts/dispatch: names a model ('opus')")

    def test_claude_code_words_pass(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_passes(run(tree(self.tmp, agents, "In Claude Code, edit CLAUDE.md.\n")))

    def test_repo_passes(self):
        self.assert_passes(run(REPO_ROOT))


if __name__ == "__main__":
    unittest.main()
