"""Check both ways a reviewer receives the code-review requirement."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BLOCKED = "If you cannot load it, report BLOCKED without a verdict."


class ReviewerRoles(unittest.TestCase):
    def test_every_reviewer_starts_with_code_review(self):
        roles = sorted((ROOT / "agents").glob("reviewer*.md"))
        self.assertLessEqual({"reviewer", "reviewer-final"}, {role.stem for role in roles})
        for role in roles:
            for path in (role, ROOT / "opencode" / "agents" / role.name,
                         ROOT / "codex" / "agents" / f"{role.stem}.toml"):
                with self.subTest(path=path.relative_to(ROOT)):
                    text = path.read_text(encoding="utf-8")
                    if path.suffix == ".toml":
                        prompt = tomllib.loads(text)["developer_instructions"]
                    else:
                        prompt = text.partition("\n---\n")[2]
                    opening = prompt.strip().partition("\n\n")[0]
                    self.assertEqual(
                        " ".join(opening.split()),
                        "Invoke the `code-review` skill first on every dispatch, even if the brief "
                        "omits it. Use the skill tool if available. Otherwise read its `SKILL.md`. "
                        f"{BLOCKED}",
                    )

    def test_dispatch_covers_project_overrides_and_general_purpose_reviewers(self):
        skill = (ROOT / "skills/executing-plans/SKILL.md").read_text(encoding="utf-8")
        roles = skill.partition("\n## Roles\n")[2].partition("\n## ")[0]
        self.assertIn(
            "Start every `reviewer` and `reviewer-final` brief with the following instruction "
            "so project overrides and general-purpose agents receive it too. "
            "If the reviewer has no skill tool, include the path to [the skill](../code-review/SKILL.md). "
            f"> Invoke the `code-review` skill first. {BLOCKED}",
            " ".join(roles.split()),
        )
