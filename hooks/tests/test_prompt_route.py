"""Tests of the UserPromptSubmit routing hook. Run: python3 -I -m unittest discover -s hooks/tests"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "prompt-route.py"


def route(prompt):
    """The context the hook adds for this prompt, or None."""
    event = {"hook_event_name": "UserPromptSubmit", "cwd": "/", "prompt": prompt}
    out = subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(event),
                         capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        return None
    hso = json.loads(out.stdout)["hookSpecificOutput"]
    return hso["additionalContext"] if hso.get("hookEventName") == "UserPromptSubmit" else None


def routed(prompt):
    context = route(prompt)
    assert context is not None, f"no context added for {prompt!r}"
    return context


class PromptRoute(unittest.TestCase):
    def test_routes_an_issue_to_implement(self):
        self.assertIn("executing-plans", routed("implement #22"))

    def test_routes_the_ready_set(self):
        self.assertIn("executing-plans", routed("Work the ready issues."))

    def test_routes_a_thread_per_issue(self):
        self.assertIn("executing-plans", routed("Open a thread per issue and go."))

    def test_leaves_a_prompt_that_names_the_skill(self):
        self.assertIsNone(route("Implement issue 01. Use the executing-plans skill."))

    def test_leaves_a_question_about_an_issue(self):
        self.assertIsNone(route("What does issue 3 ask for?"))

    def test_leaves_a_review_request(self):
        self.assertIsNone(route("Review the fix for #22 before I merge it."))

    def test_leaves_a_slash_command(self):
        self.assertIsNone(route("/sa:code-review the fix for #3"))


if __name__ == "__main__":
    unittest.main()
