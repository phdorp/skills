"""Tests of the PreToolUse review gate. Run: python3 -I -m unittest discover -s hooks/tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "review-gate.py"


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                          text=True).stdout.strip()


def gate(command, cwd, tool="Bash"):
    """(exit code, parsed stdout or None) of the hook for one tool call."""
    event = {"hook_event_name": "PreToolUse", "tool_name": tool, "cwd": str(cwd),
             "tool_input": {"command": command}}
    out = subprocess.run([sys.executable, "-I", str(GATE)], input=json.dumps(event),
                         capture_output=True, text=True, cwd=cwd)
    return out.returncode, (json.loads(out.stdout) if out.stdout.strip() else None)


def denied(result):
    code, out = result
    return code == 0 and out is not None and \
        out["hookSpecificOutput"]["permissionDecision"] == "deny"


class ReviewGate(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix="gate-"))
        git("init", "-q", "-b", "main", cwd=self.repo)
        (self.repo / "a.txt").write_text("a\n")
        self.commit("first")

    def commit(self, subject):
        git("add", "-A", cwd=self.repo)
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q",
            "-m", subject, cwd=self.repo)
        return git("rev-parse", "HEAD", cwd=self.repo)

    def mark(self, sha):
        d = Path(git("rev-parse", "--git-common-dir", cwd=self.repo))
        d = d if d.is_absolute() else self.repo / d
        (d / "skills-reviews").mkdir(exist_ok=True)
        (d / "skills-reviews" / sha).write_text("Review: Standards, Spec - no findings\n")

    def test_allows_unrelated_command(self):
        self.assertEqual(gate("git status", self.repo), (0, None))

    def test_allows_other_tools(self):
        self.assertEqual(gate("gh pr create", self.repo, tool="Read"), (0, None))

    def test_denies_pr_create_without_marker(self):
        result = gate('gh pr create --title "x" --body "y"', self.repo)
        self.assertTrue(denied(result))
        self.assertIn("finishing-a-development-branch",
                      result[1]["hookSpecificOutput"]["permissionDecisionReason"])

    def test_allows_pr_create_with_marker_for_head(self):
        self.mark(git("rev-parse", "HEAD", cwd=self.repo))
        self.assertEqual(gate("gh pr create --fill", self.repo), (0, None))

    def test_denies_when_marker_is_for_older_head(self):
        self.mark(git("rev-parse", "HEAD", cwd=self.repo))
        (self.repo / "a.txt").write_text("b\n")
        self.commit("second")
        self.assertTrue(denied(gate("gh pr create --fill", self.repo)))

    def test_denies_pr_ready(self):
        self.assertTrue(denied(gate("gh pr ready 12", self.repo)))

    def test_allows_commit_message_that_mentions_pr_create(self):
        self.assertEqual(gate('git commit -m "feat: hold gh pr create until reviewed"', self.repo),
                         (0, None))

    def test_help_on_another_command_does_not_exempt(self):
        self.assertTrue(denied(gate("gh pr create --fill; gh pr view --help", self.repo)))

    def test_allows_quoted_separator_before_pr_create(self):
        self.assertEqual(gate('git commit -m "x; gh pr create y"', self.repo), (0, None))
        self.assertEqual(gate("echo 'a; gh pr create now'", self.repo), (0, None))

    def test_denies_wrapped_and_flagged_gh(self):
        for command in ("sudo gh pr create --fill", "env X=1 gh pr create", "command gh pr create",
                        "/usr/bin/gh pr create", "gh -R o/r pr create", "gh --repo o/r pr create",
                        "(gh pr create)", "{ gh pr create; }", "echo $(gh pr create)",
                        "if true; then gh pr create; fi", "bash -c 'gh pr create --fill'",
                        "gh pr create --title -h"):
            self.assertTrue(denied(gate(command, self.repo)), command)

    def test_allows_help(self):
        self.assertEqual(gate("gh pr create --help", self.repo), (0, None))

    def test_resolves_leading_cd(self):
        other = Path(tempfile.mkdtemp(prefix="gate-other-"))
        self.mark(git("rev-parse", "HEAD", cwd=self.repo))
        self.assertEqual(gate(f"cd {self.repo} && gh pr create --fill", other), (0, None))
        unmarked = self._fresh_repo()
        self.assertTrue(denied(gate(f"cd {unmarked} && gh pr create --fill", self.repo)))

    def _fresh_repo(self):
        r = Path(tempfile.mkdtemp(prefix="gate-fresh-"))
        git("init", "-q", "-b", "main", cwd=r)
        (r / "x").write_text("x\n")
        git("add", "-A", cwd=r)
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m",
            "x", cwd=r)
        return r

    def test_marker_shared_by_worktrees(self):
        wt = Path(tempfile.mkdtemp(prefix="gate-wt-")) / "wt"
        git("worktree", "add", "-q", "-b", "feature", str(wt), cwd=self.repo)
        self.mark(git("rev-parse", "HEAD", cwd=wt))
        self.assertEqual(gate("gh pr create --fill", wt), (0, None))

    def test_allows_outside_git_repo(self):
        plain = Path(tempfile.mkdtemp(prefix="gate-plain-"))
        self.assertEqual(gate("gh pr create --fill", plain), (0, None))


if __name__ == "__main__":
    unittest.main()
