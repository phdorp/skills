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

    def check(self, target="main", *extra):
        return subprocess.run([sys.executable, CHECK, target, "--directory", "docs/decisions", *extra],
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

    def test_pending_custom_directory(self):
        (self.docs / "0002-custom.md").write_text("draft")
        result = self.check("--pending-only")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("0002-custom.md", result.stderr)

    def test_pending_context_in_both_modes(self):
        context = "src/billing/docs/adr"
        (self.root / context).mkdir(parents=True)
        (self.root / context / "0003-local.md").write_text("draft")
        for mode in ("--pending-only", "main"):
            with self.subTest(mode=mode):
                result = self.check(mode, "--directory", context)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("0003-local.md", result.stderr)

    def test_context_numbers_and_references(self):
        self.record("0002-system", "See ADR-0003")
        context = "src/billing/docs/adr"
        self.docs = self.root / context
        self.docs.mkdir(parents=True)
        self.record("0001-local", "Extends ADR-0002")
        self.record("0003-local", "See ADR-0001")
        result = self.check("main", "--directory", context)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0001-duplicate", "other")
        result = self.check("main", "--directory", context)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate ADR-0001", result.stderr)

    def test_inherited_problems_warn_but_new_ones_fail(self):
        self.record("0001-other", "See ADR-0038")
        self.git("branch", "-f", "main")
        self.record("0002-new", "valid")
        self.record("0001-other", "new heading\nSee ADR-0038")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: duplicate ADR-0001", result.stderr)
        self.assertIn("warning: unresolved ADR-0038", result.stderr)
        self.record("0001-third", "See ADR-0038")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate ADR-0001", result.stderr)
        self.assertIn("0001-third.md:1", result.stderr)

    def test_increased_missing_reference_count_fails(self):
        self.record("0002-other", "ADR-0038")
        self.git("branch", "-f", "main")
        self.record("0002-other", "ADR-0038 and ADR-0038")
        self.assertNotEqual(self.check().returncode, 0)

    def test_target_fixed_inherited_reference_after_fork(self):
        self.record("0002-old", "See ADR-0038")
        self.git("branch", "-f", "main")
        self.record("0003-new", "independent")
        self.git("switch", "main")
        self.record("0038-missing", "resolved")
        self.git("switch", "topic")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: unresolved ADR-0038", result.stderr)

    def test_empty_context_warns_alongside_populated_directory(self):
        for mode in ("main", "--pending-only"):
            with self.subTest(mode=mode):
                result = self.check(mode, "--directory", "src/missing/docs/adr")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("warning: no numbered ADRs in src/missing/docs/adr", result.stderr)
                self.assertNotIn("docs/decisions", result.stderr)

    def test_unknown_target(self):
        self.assertNotEqual(self.check("missing").returncode, 0)
