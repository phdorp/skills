import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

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
        self.record("0002-system", "See billing/ADR-0003")
        context = "src/billing/docs/adr"
        self.docs = self.root / context
        self.docs.mkdir(parents=True)
        self.record("0001-local", "Extends system/ADR-0002")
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

    def configured(self, *args):
        return subprocess.run([sys.executable, CHECK, *args], cwd=self.root,
                              capture_output=True, text=True)

    def contexts(self):
        (self.root / ".adr-contexts.json").write_text(json.dumps({
            "system": "docs/decisions", "billing": "src/billing/docs/adr",
            "store": "src/store/docs/adr"}))
        self.docs = self.root / "src/billing/docs/adr"
        self.docs.mkdir(parents=True)
        self.record("0001-local", "Extends system/ADR-0001")
        self.docs = self.root / "src/store/docs/adr"
        self.docs.mkdir(parents=True)

    def test_qualified_and_local_refs(self):
        self.contexts()
        self.record("0002-store", "ADR-0002, billing/ADR-0001 and system/ADR-0001")
        result = self.configured("main")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_ambiguous_and_wrong_context(self):
        self.contexts()
        self.record("0002-store", "ADR-0001, missing/ADR-0001, billing/ADR-0002")
        result = self.configured("main")
        self.assertNotEqual(result.returncode, 0)
        for error in ("ambiguous ADR-0001", "unresolved missing/ADR-0001",
                      "unresolved billing/ADR-0002"):
            self.assertIn(error, result.stderr)

    def test_no_implicit_cross_context_fallback(self):
        self.contexts()
        self.record("0002-store", "local")
        self.docs = self.root / "docs/decisions"
        self.record("0003-new", "See ADR-0002")
        self.assertIn("unresolved ADR-0002", self.configured("main").stderr)

    def test_ci_checks_committed_contexts(self):
        self.contexts()
        self.record("0002-store", "Extends billing/ADR-0001")
        (self.docs / "0003-pending.md").write_text("pending")
        result = self.configured("--ci", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0003-pending", self.configured("--pending-only").stderr)
        self.record("0004-other", "store/ADR-0099")
        for args in (("--ci", "main"), ("--ci",)):
            result = self.configured(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unresolved store/ADR-0099", result.stderr)

    def test_invalid_context_map(self):
        for mapping in ({"system": "docs/decisions", "other": "docs/decisions"},
                        {"system": "../outside"}, {}):
            (self.root / ".adr-contexts.json").write_text(json.dumps(mapping))
            self.assertIn("Invalid", self.configured("main").stderr)

    def test_context_rename_breaking_a_reference(self):
        self.contexts()
        self.record("0002-store", "billing/ADR-0001")
        self.git("branch", "-f", "main")
        config = self.root / ".adr-contexts.json"
        config.write_text(config.read_text().replace('"billing"', '"payments"'))
        self.git("commit", "-am", "rename context")
        result = self.configured("--ci", "main")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unresolved billing/ADR-0001", result.stderr)

    def test_installed_workflow(self):
        workflow = CHECK.parents[2] / "setup-architecture/references/adr-checks.yml"
        job = yaml.safe_load(workflow.read_text())["jobs"]["decisions"]
        command = job["steps"][-1]["run"]
        (self.root / "scripts").mkdir()
        shutil.copy(CHECK, self.root / "scripts/check-adrs.py")
        self.contexts()
        self.record("0002-store", "system/ADR-0001")

        def run(base, branch="main"):
            env = dict(os.environ, GITHUB_EVENT_NAME="push", BASE=base, DEFAULT_BRANCH="main", GITHUB_REF=f"refs/heads/{branch}")
            return subprocess.run(["bash", "-ec", command], cwd=self.root, env=env,
                                  capture_output=True, text=True)

        self.git("update-ref", "refs/remotes/origin/main", "main")
        for branch in ("main", "topic"):
            result = run("f" * 40, branch)
            self.assertEqual(result.returncode, 0, result.stderr)
        for base in ("main", "0" * 40):
            result = run(base)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0003-new", "billing/ADR-0009")
        result = run("main")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unresolved billing/ADR-0009", result.stderr)

    def test_unmapped_context(self):
        self.contexts()
        self.docs = self.root / "src/shipping/docs/adr"
        self.docs.mkdir(parents=True)
        (self.docs / "0001-new.md").write_text("ADR-0077")
        self.assertIn("src/shipping/docs/adr", self.configured("--pending-only").stderr)
        self.record("0001-other", "ADR-0077")
        for args in (("main",), ("--ci", "main")):
            result = self.configured(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unmapped ADR directory: src/shipping/docs/adr", result.stderr)

    def test_slash_separated_references(self):
        self.record("0002-next", "ADR-0001/ADR-0002")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0003-more", "ADR-0001/ADR-0098")
        self.assertIn("unresolved ADR-0098", self.check().stderr)

    def test_path_prefix_is_not_a_context(self):
        self.contexts()
        self.record("0002-next", "src/billing/ADR-0001 and ../billing/ADR-0001")
        result = self.configured("--ci", "main")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unresolved src/billing/ADR-0001", result.stderr)
        self.assertIn("unresolved ../billing/ADR-0001", result.stderr)

    def test_repair_invalid_map(self):
        config = self.root / ".adr-contexts.json"
        config.write_text("{")
        self.record("0002-next", "ADR-0001")
        self.git("branch", "-f", "main")
        self.assertNotEqual(self.configured("--ci", "main").returncode, 0)
        config.write_text(json.dumps({"system": "docs/decisions"}))
        self.git("commit", "-am", "repair")
        result = self.configured("--ci", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: invalid baseline", result.stderr)

    def test_excluded_example_trees(self):
        self.contexts()
        (self.root / ".adrignore").write_text("# Non-project records\nvendor/\ntests/fixtures\n")
        for directory in ("vendor/lib", "tests/fixtures/example"):
            self.docs = self.root / directory / "docs/adr"
            self.docs.mkdir(parents=True)
            self.record("0001-demo", "ADR-0099")
        for args in (("--pending-only",), ("main",), ("--ci",)):
            result = self.configured(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.docs = self.root / "vendor-tools/docs/adr"
        self.docs.mkdir(parents=True)
        self.record("0001-real", "ADR-0099")
        self.assertIn("unmapped ADR directory: vendor-tools/docs/adr", self.configured("--ci").stderr)

    def test_explicit_selection_limits_discovery(self):
        self.contexts()
        result = self.check("--pending-only")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_urls_and_markdown_filenames_are_not_references(self):
        self.record("0002-links", "https://github.com/x/y/ADR-0050-use-x.md "
                    "[old](../archive/ADR-0051-foo.md) <https://example.org/ADR-0052> "
                    "ADR-0053-record.md and ADR-0001")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0003-more", "[old](https://example.org/ADR-0052) and ADR-0098")
        self.assertIn("unresolved ADR-0098", self.check().stderr)

    def test_markdown_slash_separators(self):
        self.record("0002-next", "**ADR-0001**/ADR-0002\n"
                    "[ADR-0001](0001-a.md)/ADR-0002\n"
                    "`ADR-0001`/ADR-0002")
        result = self.check("--ci", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0003-more", "**ADR-0001**/ADR-0098")
        self.assertIn("unresolved ADR-0098", self.check().stderr)

    def test_parentheses_inside_urls(self):
        self.record("0002-links", "https://x.y/a_(b)/ADR-0050\n"
                    "[old](https://x.y/a_(b(c))/ADR-0051)/ADR-0001")
        result = self.check("--ci", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.record("0003-more", "[old](https://x.y/a_(b)/ADR-0052)/ADR-0098")
        self.assertIn("unresolved ADR-0098", self.check().stderr)

    def test_absolute_prefix_is_invalid(self):
        self.contexts()
        self.record("0002-next", "/billing/ADR-0001")
        self.assertIn("unresolved /billing/ADR-0001", self.configured("--ci").stderr)

    def test_unknown_target(self):
        self.assertNotEqual(self.check("missing").returncode, 0)
