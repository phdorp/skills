"""A reviewer can receive a brief that never mentions code-review."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class ReviewerRoles(unittest.TestCase):
    def test_every_reviewer_starts_with_code_review(self):
        for role in (ROOT / "agents").glob("reviewer*.md"):
            for path in (role, ROOT / "opencode" / "agents" / role.name,
                         ROOT / "codex" / "agents" / f"{role.stem}.toml"):
                with self.subTest(path=path.relative_to(ROOT)):
                    text = path.read_text(encoding="utf-8")
                    if path.suffix == ".toml":
                        prompt = tomllib.loads(text)["developer_instructions"]
                    else:
                        prompt = text.partition("\n---\n")[2]
                    self.assertRegex(prompt.lstrip(), r"^Invoke the `code-review` skill first\b")
