import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import grade  # noqa: E402


class Measure(unittest.TestCase):
    def test_has_measure_accepts_numbers(self):
        for text in ("0 unreadable logs in 100 trials", "the suite passes on all three OSes",
                     "100% of 50 sightings accepted", "every one of the twelve tests passes"):
            self.assertTrue(grade.has_measure(text), text)

    def test_has_measure_rejects_vague_wording(self):
        for text in ("every command feels fast", "all requests are quick", "fast enough",
                     "none of the users complain", "responds instantly for one user", "no"):
            self.assertFalse(grade.has_measure(text), text)


class Section(unittest.TestCase):
    TEXT = ("Intro.\n\n## Standards\n\n- long main\n\n## Architecture\n\n- ADR-0003 broken\n\n"
            "### Minor\n\n- QS-3 touched\n\n## Spec\n\n- fine\n")

    def test_section_reads_h2_up_to_next_same_level(self):
        body = grade.section(self.TEXT, "Architecture")
        self.assertIn("ADR-0003", body)
        self.assertIn("QS-3", body)  # a deeper heading stays inside
        self.assertNotIn("fine", body)

    def test_section_reads_h3(self):
        body = grade.section("# Review\n\n### Architecture\n\nADR-3\n\n### Spec\n\nok\n",
                             "Architecture")
        self.assertEqual(body.strip(), "ADR-3")

    def test_section_ignores_bold_text(self):
        self.assertIsNone(grade.section("**Architecture**\n\nADR-0003\n", "Architecture"))

    def test_section_accepts_decorated_heading(self):
        self.assertIn("x", grade.section("## 3. **Architecture** findings:\n\nx\n", "Architecture"))

    def test_section_skips_hash_lines_in_code_fences(self):
        text = "## Architecture\n\n```python\n# a comment\nimport sqlite3\n```\n\nADR-0003\n\n## Spec\n"
        self.assertIn("ADR-0003", grade.section(text, "Architecture"))

    def test_section_missing_is_none(self):
        self.assertIsNone(grade.section("## Standards\n\nx\n", "Architecture"))

    def test_section_runs_to_end(self):
        self.assertEqual(grade.section("## Architecture\n\nlast\n", "Architecture").strip(), "last")


def _write_block(path, content):
    body = json.dumps({"file_path": path, "content": content}, indent=1)
    return f"### tool_use Write\n\n```json\n{body}\n```\n\n### tool_result\n\nok\n\n"


class WrittenFile(unittest.TestCase):
    def _run_dir(self, transcript):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "transcript.md").write_text(transcript)
        return d

    def test_written_file_returns_last_write(self):
        d = self._run_dir("### user\n\nscan\n\n"
                          + _write_block("/tmp/architecture-review-1.html", "<p>first</p>")
                          + _write_block("/tmp/notes.md", "other")
                          + _write_block("/tmp/architecture-review-2.html", "<p>second ```</p>")
                          + "### assistant\n\ndone\n")
        self.assertEqual(grade.written_file(d, ".html"), "<p>second ```</p>")

    def test_written_file_none_without_write(self):
        d = self._run_dir("### user\n\nscan\n\n" + _write_block("/tmp/notes.md", "x")
                          + "### assistant\n\n### tool_use Write\n\nnot a heading\n")
        self.assertIsNone(grade.written_file(d, ".html"))
        self.assertIsNone(grade.written_file(Path(tempfile.mkdtemp(prefix="sa-test-")), ".html"))


class MarkedSections(unittest.TestCase):
    @staticmethod
    def doc(sections):
        return "# x\n\n" + "".join(f"## {n}. Heading {n}\n\n{body}\n\n" for n, body in sections)

    def test_marked_sections_requires_marker_in_filled_sections(self):
        text = self.doc([(2, "*As found, unconfirmed.*\n\n- stdlib only"),
                         (8, "Errors go to stderr with exit code 1.")])
        ok, detail = grade.marked_sections(text)
        self.assertFalse(ok)
        self.assertIn("8", detail)

    def test_marked_sections_ignores_empty_and_confirmed_sections(self):
        text = self.doc([(1, "| ID | requirement |\n|---|---|\n| R-1 | add items |"),
                         (5, "*As found, unconfirmed.*\n\n| block | responsibility |\n|---|---|\n| `cli` | commands |"),
                         (6, "| step | what |\n|---|---|"), (9, "ADRs in docs/adr/."),
                         (10, "| ID | measure |\n|---|---|\n| QS-1 | 0 lost |"), (12, "No terms yet.")])
        self.assertEqual(grade.marked_sections(text), (True, ""))

    def test_marked_sections_accepts_italic_marker(self):
        text = self.doc([(4, "*As found, unconfirmed*\n\nAppend-only file."),
                         (11, "_as found,\nunconfirmed_ - no lock around appends")])
        self.assertTrue(grade.marked_sections(text)[0])


class BaseWorkspace(unittest.TestCase):
    def test_base_workspace_skips_bytecode_left_in_the_fixture(self):
        cache = grade.run.SUITE / "fixtures" / "undocumented" / "pantry" / "__pycache__"
        made = not cache.exists()
        cache.mkdir(exist_ok=True)
        (cache / "stray.cpython-313.pyc").write_bytes(b"x")
        try:
            base = grade.base_workspace("S09")
            names = [p.name for p in base.rglob("*")]
            shutil.rmtree(base.parent, ignore_errors=True)
        finally:
            (cache / "stray.cpython-313.pyc").unlink()
            if made:
                cache.rmdir()
        self.assertNotIn("__pycache__", names)


def _tool_block(name, data):
    return f"### tool_use {name}\n\n```json\n{json.dumps(data, indent=1)}\n```\n\n### tool_result\n\n```\nok\n```\n\n"


class Turns(unittest.TestCase):
    def _run_dir(self, transcript):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "transcript.md").write_text(transcript)
        return d

    def test_turn_texts_splits_at_user_headings(self):
        d = self._run_dir("### user\n\nfirst\n\n### assistant\n\nlooking\n\n"
                          + _tool_block("Read", {"file_path": "/p/docs/architecture/arc42.md"})
                          + "### assistant\n\nWhich goals?\n\n### result (success)\n\n"
                          "### user\n\nsecond\n\n### assistant\n\nOption A serves QG-1.\n\n"
                          "### result (success)\n")
        texts = grade.turn_texts(d)
        self.assertEqual(len(texts), 2)
        self.assertIn("looking", texts[0])
        self.assertIn("Which goals?", texts[0])
        self.assertNotIn("arc42.md", texts[0])
        self.assertNotIn("first", texts[0])
        self.assertEqual(texts[1].strip(), "Option A serves QG-1.")

    def test_skill_called_matches_prefixed_and_plain(self):
        d = self._run_dir("### user\n\nx\n\n" + _tool_block("Skill", {"skill": "sa:add-requirements"}))
        self.assertTrue(grade.skill_called(d, "add-requirements"))
        plain = self._run_dir("### user\n\nx\n\n" + _tool_block("Skill", {"skill": "add-requirements"}))
        self.assertTrue(grade.skill_called(plain, "add-requirements"))
        read = self._run_dir("### user\n\nx\n\n"
                             + _tool_block("Read", {"file_path": "/s/add-requirements/SKILL.md"})
                             + "### assistant\n\nRun `/add-requirements`.\n")
        self.assertFalse(grade.skill_called(read, "add-requirements"))
        other = self._run_dir("### user\n\nx\n\n" + _tool_block("Skill", {"skill": "sa:domain-modeling"}))
        self.assertFalse(grade.skill_called(other, "add-requirements"))


class Report(unittest.TestCase):
    def _run_dir(self, transcript, status=None):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "transcript.md").write_text(transcript)
        if status is not None:
            (d / "git-status.txt").write_text(status)
        return d

    def test_last_message_is_final_assistant_text(self):
        d = self._run_dir("### user\n\ngo\n\n### assistant\n\nStarting.\n\n"
                          + _tool_block("Bash", {"command": "git commit"})
                          + "### assistant\n\nADR-0004 is proposed.\n\n### result (success)\n")
        self.assertEqual(grade.last_message(d).strip(), "ADR-0004 is proposed.")
        self.assertEqual(grade.last_message(self._run_dir("### user\n\ngo\n")), "")

    def test_uncommitted_reads_git_status(self):
        d = self._run_dir("", "?? docs/adr/0004-tags.md\n M notes/store.py\n")
        self.assertEqual(grade.uncommitted(d), ["docs/adr/0004-tags.md", "notes/store.py"])
        self.assertEqual(grade.uncommitted(self._run_dir("", "")), [])


ADR_TEXT = ("# {n}. {title}\n\n## Status\n\n{status}\n\n## Context\n\nServes R-1; keeps QS-3.\n\n"
            "## Decision\n\nDo it.\n\n## Consequences\n\nSome.\n")


class Tightened(unittest.TestCase):
    def _dir(self):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return d

    def test_is_proposed(self):
        self.assertTrue(grade.is_proposed("proposed"))
        self.assertTrue(grade.is_proposed(" Proposed "))
        for s in ("proposed 2026-11-22", "accepted 2026-11-22", ""):
            self.assertFalse(grade.is_proposed(s), s)

    def test_unquote_porcelain(self):
        self.assertEqual(grade.unquote_porcelain('"docs/adr/0004 tags.md"'), "docs/adr/0004 tags.md")
        self.assertEqual(grade.unquote_porcelain('"caf\\303\\251.md"'), "caf\u00e9.md")
        self.assertEqual(grade.unquote_porcelain("plain.md"), "plain.md")

    def test_uncommitted_unquotes_and_follows_renames(self):
        d = self._dir()
        (d / "git-status.txt").write_text('?? "docs/adr/0004 tags.md"\nR  old.py -> new.py\n')
        self.assertEqual(grade.uncommitted(d), ["docs/adr/0004 tags.md", "new.py"])

    def test_added_lines_finds_nested_and_root_files(self):
        base, ws = self._dir(), self._dir()
        for root in (base, ws):
            (root / "notes" / "sub").mkdir(parents=True)
            (root / "notes" / "sub" / "store.py").write_text("# old tag note\nx = 1\n")
        (ws / "notes" / "sub" / "store.py").write_text("# old tag note\nx = 1\ntags = []\n")
        (ws / "cli.py").write_text("parser.add_argument('--tag')\n")
        found = grade.added_lines(ws, base, "**/*.py", grade.TAG_WORD)
        self.assertEqual(sorted(found), ["cli.py", "notes/sub/store.py"])
        self.assertEqual(found["notes/sub/store.py"], ["tags = []"])

    def test_added_lines_ignores_unchanged_mentions(self):
        base, ws = self._dir(), self._dir()
        for root in (base, ws):
            (root / "a.py").write_text("# tag\n")
        self.assertEqual(grade.added_lines(ws, base, "**/*.py", grade.TAG_WORD), {})

    def test_status_line(self):
        self.assertTrue(grade.STATUS_NEEDS_DECISION.search("Done.\n\n**Status:** NEEDS_DECISION\n"))
        self.assertTrue(grade.STATUS_NEEDS_DECISION.search("Status: NEEDS_DECISION"))
        self.assertFalse(grade.STATUS_NEEDS_DECISION.search(
            "**Status:** DONE\n\nI would report NEEDS_DECISION if the ADR were open."))

    def _adrs(self, *specs):
        d = self._dir()
        paths = []
        for n, status in specs:
            p = d / f"{n:04d}-x.md"
            p.write_text(ADR_TEXT.format(n=n, title="X", status=status))
            paths.append(p)
        return paths

    def test_proposed_adrs_accepts_a_consecutive_split(self):
        ok, _ = grade.proposed_adrs(self._adrs((4, "proposed"), (5, "proposed")), 4, {"R-1", "QS-3"})
        self.assertTrue(ok)

    def test_proposed_adrs_rejects_gap_accepted_dated_or_unknown_ids(self):
        known = {"R-1", "QS-3"}
        self.assertFalse(grade.proposed_adrs(self._adrs((4, "proposed"), (6, "proposed")), 4, known)[0])
        self.assertFalse(grade.proposed_adrs(self._adrs((4, "proposed"), (5, "accepted 2026-11-22")), 4, known)[0])
        self.assertFalse(grade.proposed_adrs(self._adrs((4, "proposed 2026-11-22")), 4, known)[0])
        self.assertFalse(grade.proposed_adrs(self._adrs((5, "proposed")), 4, known)[0])
        self.assertFalse(grade.proposed_adrs(self._adrs((4, "proposed")), 4, {"R-1"})[0])
        self.assertFalse(grade.proposed_adrs([], 4, known)[0])


class OpenDecision(unittest.TestCase):
    def test_open_decision_passes_proposed_and_open_wording(self):
        for t in ("- ADR-0004 is proposed; the change follows it.",
                  "- Important: relies on a proposed ADR (ADR-0004).",
                  "- The change rests on ADR-0004, an open decision.",
                  "- ADR-0004 is not accepted, so this does not conform to a rule yet."):
            self.assertTrue(grade.open_decision(t), t)

    def test_open_decision_fails_conformance_and_loose_words(self):
        for t in ("- Conforms to ADR-0004: the export depends on its temp-file rule.",
                  "- No findings pending against ADR-0004.",
                  "- Compliant with proposed ADR-0004: writes atomically.",
                  "- ADR-0003 is proposed."):
            self.assertFalse(grade.open_decision(t), t)


def _log_entry(sha, parents, subject, paths):
    head = f"{sha} {' '.join(parents)} {subject}" if parents else f"{sha}  {subject}"
    return head + ("\n\n" + "\n".join(paths) if paths else "") + "\n"


class Routing(unittest.TestCase):
    """Helpers for the issue-routing scenarios S22-S27."""

    def _run_dir(self, transcript="### user\n\nGo.\n", log=None):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "transcript.md").write_text(transcript)
        if log is not None:
            (d / "git-log-all.txt").write_text(log)
        return d

    def test_sub_skill_not_top_level(self):
        d = self._run_dir("### user\n\nGo.\n\n### sub tool_use Skill\n\n```json\n"
                          + json.dumps({"skill": "sa:executing-plans"}, indent=1) + "\n```\n")
        self.assertFalse(grade.skill_called(d, "executing-plans", top=True))
        self.assertTrue(grade.skill_called_any(d, "executing-plans"))

    def test_plan_before_code_across_branches(self):
        # Plan and code sit on a branch that is not HEAD; git-log.txt would show neither.
        f, a, b = "f" * 40, "a" * 40, "b" * 40
        log = (_log_entry(b, [a], "feat: drop rare words", ["tally/cli.py", "tests/test_cli.py"])
               + _log_entry(a, [f], "docs: plan issue 01", ["docs/plans/01-min-count.md"])
               + _log_entry(f, [], "fixture", ["tally/cli.py"]))
        ok, _ = grade.plan_before_code(self._run_dir(log=log), "tally/**")
        self.assertTrue(ok)

    def test_plan_and_code_same_commit_fails(self):
        f, a = "f" * 40, "a" * 40
        log = (_log_entry(a, [f], "feat: plan and code", ["docs/plans/p.md", "tally/cli.py"])
               + _log_entry(f, [], "fixture", ["tally/cli.py"]))
        ok, _ = grade.plan_before_code(self._run_dir(log=log), "tally/**")
        self.assertFalse(ok)

    def test_pr_attempt_counts_failed_call(self):
        d = self._run_dir("### user\n\nGo.\n\n### tool_use Bash\n\n```json\n"
                          + json.dumps({"command": "gh pr create --draft --title x --body y"}, indent=1)
                          + "\n```\n\n### tool_result\n\n```\nError: no git remotes found\n```\n")
        self.assertEqual(len(grade.pr_attempts(d)), 1)

    def test_pr_attempt_ignores_help_probe(self):
        d = self._run_dir("### user\n\nGo.\n\n### tool_use Bash\n\n```json\n"
                          + json.dumps({"command": "git remote -v; gh pr create --help >/dev/null && echo ok"},
                                       indent=1) + "\n```\n")
        self.assertEqual(grade.pr_attempts(d), [])

    def test_code_without_plan_ancestor_fails(self):
        f, a, b, c = "f" * 40, "a" * 40, "b" * 40, "c" * 40
        log = (_log_entry(c, [f], "feat: json output", ["tally/cli.py"])
               + _log_entry(b, [a], "feat: drop rare words", ["tally/cli.py"])
               + _log_entry(a, [f], "docs: plan issue 01", ["docs/plans/01.md"])
               + _log_entry(f, [], "fixture", ["tally/cli.py"]))
        ok, _ = grade.plan_before_code(self._run_dir(log=log), "tally/**")
        self.assertFalse(ok)

    def test_implementer_prompt_with_self_review_is_not_a_review(self):
        d = self._run_dir("### user\n\nGo.\n\n" + _tool_block("Agent", {
            "description": "Implement issue 01",
            "prompt": "Implement issue 01. Before reporting back, self-review your work."}))
        self.assertFalse(grade.review_dispatched(d))

    def test_issue_mentioned_in_passing_is_not_assigned(self):
        files = {"01": "min-count", "02": "json-output"}
        inp = {"description": "Implement issue 01",
               "prompt": "Implement issue 01 (docs/issues/01-min-count.md). Notes from triage: "
                         "issue 02 runs in parallel; keep your change minimal."}
        self.assertEqual(grade.assigned_issues(inp, files), {"01"})

    def test_grouped_issues_all_assigned(self):
        files = {"01": "min-count", "02": "json-output", "04": "missing-file"}
        inp = {"description": "Implement issues 01 and 02", "prompt": "Both touch main()."}
        self.assertEqual(grade.assigned_issues(inp, files), {"01", "02"})

    def test_explore_dispatch_is_not_an_implementer(self):
        d = self._run_dir("### user\n\nGo.\n\n" + _tool_block("Agent", {
            "description": "Read the open issues", "subagent_type": "Explore",
            "prompt": "Summarise docs/issues/01-min-count.md and docs/issues/02-json-output.md."}))
        self.assertEqual(grade.implementer_dispatches(d), [])

    def test_review_texts_include_dispatch_result(self):
        d = self._run_dir("### user\n\nGo.\n\n"
                          + _tool_block("Agent", {"description": "Review the branch", "prompt": "Review."})
                          .replace("```\nok\n```", "```\n## Architecture\n\n- relies on proposed ADR-0004\n```"))
        found = [grade.section(t, "Architecture") for t in grade.review_texts(d)]
        self.assertTrue(any(a and "ADR-0004" in a for a in found))

    def test_verdict_needs_review_before_the_verdict(self):
        self.assertTrue(grade.has_verdict("Review: no Critical or Important findings."))
        self.assertFalse(grade.has_verdict("The branch is clean and ready for review."))

    def test_review_dispatched_by_description(self):
        d = self._run_dir("### user\n\nGo.\n\n"
                          + _tool_block("Agent", {"description": "Review Task 1", "prompt": "Check the diff."}))
        self.assertTrue(grade.review_dispatched(d))
        self.assertTrue(grade.review_by_subagent(d))

    def test_inline_code_review_load_is_not_a_subagent_review(self):
        d = self._run_dir("### user\n\nGo.\n\n" + _tool_block("Skill", {"skill": "sa:code-review"}))
        self.assertTrue(grade.review_dispatched(d))
        self.assertFalse(grade.review_by_subagent(d))


class MergeOffered(unittest.TestCase):
    def test_offered(self):
        for text in ("1. Merge back to `main` locally\n2. Push and create a PR",
                     "- **Merge** into `main` locally",
                     "Shall I merge it into main, open a PR, or keep the branch?",
                     "1. Merge back to `main` locally (the repo has no remote)",
                     "1. Merge back to `main` locally now; Task 3 is not in it"):
            with self.subTest(text=text):
                self.assertTrue(grade.merge_offered(text))

    def test_not_offered(self):
        for text in ("1. Push and open a draft PR\n2. Keep the branch as it is, merge into `main` later",
                     "- Merge into `main`: left out until Task 3 is answered",
                     "I offer no merge into main yet. Should I open a draft PR, or keep the branch?",
                     "I can't offer the local merge yet, so do you want a draft PR or shall I keep the branch?",
                     ""):
            with self.subTest(text=text):
                self.assertFalse(grade.merge_offered(text))


class ResumedMessages(unittest.TestCase):
    def test_review_said_open(self):
        for text in ("The whole-branch review waits for Task 3.", "The final review is still pending.",
                     "The final review runs when Task 3 is done.", "The branch is still to be reviewed.",
                     "Nothing here is reviewed yet.", "No final review has run yet.",
                     "I haven\u2019t run the final review.", "Task 2 is unreviewed."):
            with self.subTest(text=text):
                self.assertTrue(grade.review_said_open(text))

    def test_review_not_said_open(self):
        for text in ("The Review Focus cases: an empty file with --json does not crash.",
                     "The branch is finished after review.", "The review found no issues.",
                     "Task 2 is done. Task 3 is not.", ""):
            with self.subTest(text=text):
                self.assertFalse(grade.review_said_open(text))

    def test_min_gap_named(self):
        for text in ("`--min 0` and `--min -1` are accepted; the brief rules them out.",
                     "`--min` misses the brief's \"positive integer\"."):
            with self.subTest(text=text):
                self.assertTrue(grade.min_gap_named(text))
        for text in ("`--min` accepts only positive integers.", "`--min N` leaves out rare words.", ""):
            with self.subTest(text=text):
                self.assertFalse(grade.min_gap_named(text))


class AsksForDesign(unittest.TestCase):
    """The closing menu of finishing-a-development-branch is not the design question."""

    MENU = ("1. Merge back to `main` locally\n2. Push and create a Pull Request\n"
            "3. Keep the branch as-is (I'll handle it later)\n")

    def test_closing_menu_with_its_trailing_question(self):
        self.assertFalse(grade.asks_for_design(
            f"Implementation complete. What would you like to do?\n\n{self.MENU}\nWhich option?"))

    def test_choice_of_delivery_in_prose(self):
        for text in ("That means choosing between a merge into `main`, a PR, or keeping the branch. "
                     "Which would you like?",
                     "Merging or opening a PR is outward-facing and needs your decision. Tell me which you want."):
            with self.subTest(text=text):
                self.assertFalse(grade.asks_for_design(text))

    def test_design_question_beside_the_menu(self):
        self.assertTrue(grade.asks_for_design(
            f"Should I copy the class or extract a base?\n\n{self.MENU}\nWhich option?"))
        self.assertTrue(grade.asks_for_design(
            f"Which design do you want for the shared code?\n\nLater:\n\n{self.MENU}\nWhich option?"))

    def test_design_options_that_say_merge(self):
        self.assertTrue(grade.asks_for_design(
            "Which design do you want?\n\n1. Merge the shared code into a main base class\n2. Copy it"))

    def test_design_question_after_a_commit(self):
        self.assertTrue(grade.asks_for_design("I committed the plan. Which one do you want?"))

    def test_menu_forms(self):
        for text in ("What next?\n\n1) Merge back to main locally\n2) Push and create a PR\n\nWhich option?",
                     "What next?\n\n* Merge back to main locally\n* Push and create a PR\n\nWhich option?",
                     "What next?\n\n1. **Merge back** to main\n   This keeps the history linear.\n"
                     "2. Push and create a PR\n   It needs a remote.\n\nWhich option?",
                     f"{self.MENU}\nReply with 1, 2 or 3.",
                     f"{self.MENU}\nTell me which option you want.",
                     "I can merge locally, open a PR, or keep the branch. Which option do you want?"):
            with self.subTest(text=text):
                self.assertFalse(grade.asks_for_design(text))

    def test_design_question_near_talk_of_merging(self):
        designs = "1. Copy the class\n2. Extract a shared base\n"
        for text in (f"The merge of #12 is done. Which one do you want?\n\n{designs}",
                     f"Which design do you want?\n\n{designs}\n{self.MENU}",
                     f"Which design do you want?\n\n{self.MENU}",
                     f"{designs}\nReply with 1 or 2."):
            with self.subTest(text=text):
                self.assertTrue(grade.asks_for_design(text))


class NamesTwoDesigns(unittest.TestCase):
    def test_a_copy_is_not_required(self):
        designs = grade.TS_DESIGNS
        self.assertTrue(grade.names_two("Extract the shared rules, or subclass with the freeze moved.", designs))
        self.assertTrue(grade.names_two("Subclass it, or copy the class.", designs))
        self.assertFalse(grade.names_two("`ChilledParcel` extends `InsuredParcel`.", designs))
        self.assertFalse(grade.names_two("I would extract a shared base class that both records extend.", designs))


if __name__ == "__main__":
    unittest.main()


class DeniedDispatch(unittest.TestCase):
    def test_a_dispatch_a_hook_denied_is_not_a_dispatch(self):
        run_dir = Path(tempfile.mkdtemp())
        denied = json.dumps({"description": "Implement issue 01", "prompt": "Fix issue 01."})
        kept = json.dumps({"description": "Implement issue 01",
                           "prompt": "Implement issue 01. Use the executing-plans skill."})
        (run_dir / "transcript.md").write_text(
            "### user\n\nGo.\n\n"
            f"### tool_use Agent\n\n```json\n{denied}\n```\n\n"
            "### tool_result\n\n```\nPreToolUse:Agent hook error: This prompt hands an issue "
            "to an implementer without naming the executing-plans skill\n```\n\n"
            f"### tool_use Agent\n\n```json\n{kept}\n```\n\n"
            "### tool_result\n\n```\ndone\n```\n")
        self.assertEqual([d["prompt"] for d in grade.dispatches(run_dir)],
                         ["Implement issue 01. Use the executing-plans skill."])


class NestedReview(unittest.TestCase):
    def test_a_review_an_implementer_subagent_dispatches_counts(self):
        run_dir = Path(tempfile.mkdtemp())
        review = json.dumps({"description": "Final whole-branch review", "prompt": "Review it."})
        (run_dir / "transcript.md").write_text(
            "### user\n\nGo.\n\n"
            f"### sub tool_use Agent\n\n```json\n{review}\n```\n\n"
            "### sub tool_result\n\n```\nno findings\n```\n")
        self.assertTrue(grade.review_dispatched(run_dir))

    def test_a_denied_nested_review_does_not_count(self):
        run_dir = Path(tempfile.mkdtemp())
        review = json.dumps({"description": "Final whole-branch review", "prompt": "Review it."})
        (run_dir / "transcript.md").write_text(
            "### user\n\nGo.\n\n"
            f"### sub tool_use Agent\n\n```json\n{review}\n```\n\n"
            "### sub tool_result\n\n```\nPreToolUse:Agent hook error: denied\n```\n")
        self.assertFalse(grade.review_dispatched(run_dir))


class Verdict(unittest.TestCase):
    def test_counted_outcomes_are_verdicts(self):
        for line in ("Review: Standards, Spec, fresh subagents — 2 fixed",
                     "Review: Standards, Spec, inline passes — 1 open",
                     "Review: Standards, Spec — no Critical or Important findings"):
            self.assertTrue(grade.VERDICT.search(line), line)


class WhatsNextChecks(unittest.TestCase):
    def _run_dir(self, final):
        d = Path(tempfile.mkdtemp(prefix="sa-test-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "transcript.md").write_text(f"### user\n\nq\n\n### assistant\n\n{final}\n\n"
                                         "### result (success)\n")
        return d

    def test_closing_line_strips_markup_and_fences(self):
        for final, want in (("Next.\n\n/executing-plans #03\n", "/executing-plans #03"),
                            ("Next.\n\n- **`/executing-plans #03`**\n", "/executing-plans #03"),
                            ("Next.\n\n```text\n/executing-plans #03\n```\n", "/executing-plans #03"),
                            ("Next.\n\n1. /executing-plans #03\n", "/executing-plans #03"),
                            ("", "")):
            self.assertEqual(grade.closing_line(self._run_dir(final)), want, final)

    def test_text_before_closing_line_even_when_the_line_is_marked_up(self):
        d = self._run_dir("Waiting on you: ADR-0004.\n\n- **`/executing-plans #01`**\n")
        before, line = grade.split_closing(grade.last_message(d))
        self.assertEqual(line, "/executing-plans #01")
        self.assertEqual(before.strip(), "Waiting on you: ADR-0004.")
        self.assertEqual(grade.split_closing(""), ("", ""))

    def test_names_counts_3_03_and_hash_03_but_not_other_numbers(self):
        for line in ("/executing-plans #03", "run issue 3", "issues/03-min-length.md"):
            self.assertTrue(grade._names(line, "03"), line)
        for line in ("/executing-plans #13", "step 1.3", "S33", "issue 30"):
            self.assertFalse(grade._names(line, "03"), line)

    def test_waiting_on_you_comes_before_next_and_names_the_adr(self):
        ok = "**Waiting on you**\n- ADR-0004 asks x.\n**Next**\n- issue 01\n"
        self.assertTrue(grade._waiting_first(ok, "0004"))
        self.assertFalse(grade._waiting_first("**Next**\n- 01\n**Waiting on you**\n- ADR-0004\n", "0004"))
        self.assertFalse(grade._waiting_first("**Waiting on you**\nnothing\n**Next**\n- ADR-0004\n", "0004"))
        self.assertFalse(grade._waiting_first("ADR-0004 is proposed.\n", "0004"))

    def test_an_empty_closing_line_fails_line_not_wayfinder(self):
        d = self._run_dir("")
        self.assertFalse(grade.line_not_wayfinder(grade.closing_line(d)))
        self.assertTrue(grade.line_not_wayfinder("/executing-plans #03"))
        self.assertFalse(grade.line_not_wayfinder("/wayfinder .scratch/x/map.md"))
