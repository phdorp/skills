import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[2] / "skills/domain-modeling/scripts/check-adrs.py"


class AdrCheck(unittest.TestCase):
    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "test")
        self.docs = self.root / "docs" / "decisions"
        self.docs.mkdir(parents=True)
        self.record("0001-base", "original")
        self.git("switch", "-c", "topic")

    def record(self, name, body):
        (self.docs / (name + ".md")).write_text(body)
        self.git("add", ".")
        self.git("commit", "-m", name)

    def check(self, target="main"):
        return subprocess.run([sys.executable, CHECK, target, "docs/decisions"],
                              cwd=self.root, capture_output=True, text=True)

    def test_untracked_then_staged_record(self):
        (self.docs / "0001-other.md").write_text("See ADR-0038")
        for state in ("untracked", "staged"):
            with self.subTest(state=state):
                if state == "staged":
                    self.git("add", ".")
                result = self.check()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("0001-other.md", result.stderr)

    def test_unstaged_record_and_glossaries(self):
        (self.docs / "0001-base.md").write_text("changed")
        (self.root / "GLOSSARY.md").write_text("new")
        (self.root / "billing").mkdir()
        (self.root / "billing/GLOSSARY.md").write_text("terms")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        for path in ("0001-base.md", "?? GLOSSARY.md", "billing/GLOSSARY.md"):
            self.assertIn(path, result.stderr)

    def test_unrelated_changes_are_out_of_scope(self):
        (self.root / "notes.md").write_text("personal")
        (self.docs / "README.md").write_text("draft")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_glossary_only_without_records(self):
        def pending():
            return subprocess.run([sys.executable, CHECK, "--pending-only"],
                                  cwd=self.root, capture_output=True, text=True)

        self.assertEqual(pending().returncode, 0)
        (self.root / "GLOSSARY.md").write_text("new")
        self.assertNotEqual(pending().returncode, 0)

    def test_existing_edit_and_valid_reference(self):
        self.record("0001-base", "See ADR-0002")
        self.record("0002-next", "ADR-0001")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_both_errors(self):
        self.record("0001-other", "See ADR-0038")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate ADR-0001", result.stderr)
        self.assertIn("unresolved ADR-0038", result.stderr)

    def test_parallel_additions(self):
        self.record("0002-service", "service")
        self.git("switch", "main")
        self.record("0002-python", "python")
        self.git("switch", "topic")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("0002-python.md", result.stderr)

    def test_wrong_directory(self):
        self.docs.rename(self.root / "other")
        self.git("add", "-A")
        self.git("commit", "-m", "move")
        self.assertNotEqual(self.check().returncode, 0)

    def test_unknown_target(self):
        self.assertNotEqual(self.check("missing").returncode, 0)
