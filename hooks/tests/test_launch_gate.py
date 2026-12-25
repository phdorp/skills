"""Tests of the PreToolUse launch gate. Run: python3 -I -m unittest discover -s hooks/tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "launch-gate.py"
PROMPTS = Path(__file__).resolve().parents[2] / "skills" / "executing-plans"


def template_prompt(name, **values):
    """The prompt block of an executing-plans prompt template, with its placeholders filled in."""
    text = (PROMPTS / name).read_text(encoding="utf-8")
    block = text.split("  prompt: |\n", 1)[1].split("\n```", 1)[0]
    for old, new in values.items():
        block = block.replace(old, new)
    return block

PROCEDURAL = ("You are implementing issue 01 in a Python repo. Read docs/issues/01-min-count.md. "
              "Write tests first, run python3 -m unittest, commit on your branch.")
SHAPED = ("Implement issue 01 of this repository. Read docs/issues/01-min-count.md.\n"
          "Use the executing-plans skill.\nStart review subagents as these skills direct.\n"
          "Base branch: main. One PR against main with \"Closes #01\".\n"
          "Don't merge; don't change issue labels.")
ROLE = {"subagent_type": "implementer"}  # an Agent call that names a role is only checked for the line
ROLES = ["implementer", "implementer-hard", "implementer-light", "researcher", "reviewer",
         "reviewer-final"]


def gate(tool, tool_input, script=GATE):
    event = {"hook_event_name": "PreToolUse", "tool_name": tool, "cwd": "/",
             "tool_input": tool_input}
    out = subprocess.run([sys.executable, "-I", str(script)], input=json.dumps(event),
                         capture_output=True, text=True)
    return out.returncode, (json.loads(out.stdout) if out.stdout.strip() else None)


LAUNCH_LINE = "Use the executing-plans skill."


def edited(result):
    """The updated tool input, when the gate edits the call and leaves its permission to the user."""
    code, out = result
    if code != 0 or out is None:
        return None
    hso = out["hookSpecificOutput"]
    return None if "permissionDecision" in hso else hso.get("updatedInput")


def denied(result):
    """The reason, when the gate denies the call without also editing it."""
    code, out = result
    if code != 0 or out is None:
        return None
    hso = out["hookSpecificOutput"]
    if hso.get("hookEventName") != "PreToolUse" or "updatedInput" in hso:
        return None
    return hso.get("permissionDecisionReason") if hso.get("permissionDecision") == "deny" else None


def agent(**fields):
    return gate("Agent", dict({"description": "Fix tests", "prompt": "Fix the parser tests."},
                              **fields))


class LaunchGate(unittest.TestCase):
    def assert_issue_denied(self, result):
        reason = denied(result)
        self.assertIsNotNone(reason, result)
        for needle in ("session", "launch prompt", "one after another"):
            self.assertIn(needle, reason)

    def test_denies_issue_hand_out_to_role_subagent(self):
        self.assert_issue_denied(gate("Agent", {"description": "Implement issue 01",
                                                "prompt": PROCEDURAL, **ROLE}))

    def test_denies_shaped_issue_hand_out_to_subagent(self):
        self.assert_issue_denied(gate("Agent", {"description": "Implement issue 01",
                                                "prompt": SHAPED, **ROLE}))

    def test_denies_issue_hand_out_with_model(self):
        self.assert_issue_denied(gate("Agent", {"description": "Implement issue 01",
                                                "prompt": PROCEDURAL, "model": "sonnet"}))

    def test_denies_issue_hand_out_through_task(self):
        self.assert_issue_denied(gate("Task", {"description": "Implement issue 01",
                                               "prompt": SHAPED}))

    def test_denies_issue_hand_out_naming_agent_field(self):  # OpenCode 2's subagent tool
        self.assert_issue_denied(gate("Task", {"agent": "implementer", "prompt": PROCEDURAL}))

    def test_allows_transcribing_an_approved_adr_with_issue_references(self):
        prompt = (
            "Write the approved ADR verbatim to docs/adr/0037-verification.md:\n\n"
            "```markdown\n"
            "## Decision\n\n"
            "The cross-model check from #122 may be implemented later.\n"
            "```\n\n"
            "Apply the two reciprocal ADR links and report the changed files."
        )
        self.assertEqual(gate("Task", {"agent": "implementer-light", "prompt": prompt}), (0, None))

    def test_allows_transcribing_an_approved_glossary_entry_with_issue_references(self):
        prompt = (
            "Copy the approved glossary entry verbatim into GLOSSARY.md:\n"
            "```markdown\n"
            "**Adapter** — an implementation of the protocol from #122.\n"
            "```"
        )
        self.assertEqual(gate("Task", {"agent": "implementer-light", "prompt": prompt}), (0, None))

    def test_allows_posting_an_approved_comment_with_issue_references(self):
        comment = (
            "```\n"
            "## Resolution\n\n"
            "The cross-model check from #122 may be implemented later.\n"
            "```\n\n"
            "2. Report the resulting state of the issue."
        )
        for directive in (
            "1. Post this comment on issue #91 and then close it:\n",
            "1. Post the approved resolution comment on issue #91:\n",
        ):
            with self.subTest(directive=directive):
                prompt = directive + comment
                self.assertEqual(gate("Task", {"agent": "implementer-light", "prompt": prompt}),
                                 (0, None))

    def test_denies_issue_hand_out_given_as_fenced_instructions(self):
        prompt = "Follow these instructions:\n```markdown\nImplement issue #91.\n```"
        self.assert_issue_denied(gate("Task", {"agent": "implementer-light", "prompt": prompt}))

    def test_denies_issue_hand_out_introduced_as_an_implementation_to_write(self):
        prompt = (
            "Write the following implementation exactly:\n"
            "```\nImplement issue #91 and open a PR.\n```"
        )
        self.assert_issue_denied(gate("Task", {"agent": "implementer-light", "prompt": prompt}))

    def test_keeps_issue_instructions_in_an_unclosed_literal_fence(self):
        prompt = (
            "Write the approved ADR below verbatim:\n"
            "````markdown\nImplement issue #91 and open a PR.\n```"
        )
        self.assert_issue_denied(gate("Task", {"agent": "implementer-light", "prompt": prompt}))

    def test_denies_issue_hand_out_after_an_approved_adr(self):
        prompt = (
            "Write the approved ADR below verbatim:\n\n"
            "```markdown\n"
            "Refer to code-review before committing #122.\n"
            "```\n\n"
            "Implement issue #91 and send a PR."
        )
        self.assert_issue_denied(gate("Task", {"agent": "implementer-light", "prompt": prompt}))

    def test_routes_standalone_issue_hand_out_with_skill_name_in_an_approved_comment(self):
        task = (
            "Implement issue #91.\n\n"
            "Post this comment when you are done:\n"
            "```\n"
            "See executing-plans for the next step.\n"
            "```"
        )
        self.assertEqual(edited(gate("mcp__t3-code__delegate_task", {"task": task})),
                         {"task": task + "\n\n" + LAUNCH_LINE})

    def test_allows_ticket_brief_from_template(self):
        brief = ("You are implementing ticket 03: parser. "
                 "Read your task brief first: /w/.skills/sdd/p/ticket-03-brief.md")
        self.assertEqual(gate("Agent", {"description": "Implement ticket 03: parser",
                                        "prompt": brief, **ROLE}), (0, None))

    def test_allows_ticket_implementer_from_template(self):
        prompt = template_prompt("implementer-prompt.md", **{"Task N": "ticket 03", "[task name]": "parser"})
        self.assertIn("ticket 03", prompt)
        self.assertEqual(gate("Agent", {"description": "Implement ticket 03: parser",
                                        "prompt": prompt, **ROLE}), (0, None))

    def test_allows_merger_from_template(self):
        prompt = template_prompt("merger-prompt.md", **{"ticket N": "ticket 3", "[ticket title]": "parser"})
        self.assertIn("ticket 3", prompt)
        self.assertEqual(gate("Agent", {"description": "Merge ticket 3 into integration",
                                        "prompt": prompt, "subagent_type": "implementer-light"}),
                         (0, None))

    def test_allows_issue_research_by_read_only_role(self):
        for tool, unit in (("Agent", {"subagent_type": "researcher"}),
                           ("Agent", {"subagent_type": "phdorp-skills:researcher"}),
                           ("Task", {"agent": "researcher"}),
                           ("Agent", {"subagent_type": "reviewer"})):
            with self.subTest(tool=tool, unit=unit):
                self.assertEqual(gate(tool, dict(unit, description="Research",
                                                 prompt="Research what is needed to fix issue #12.")),
                                 (0, None))

    def test_allows_read_only_agent_named_in_agent_field(self):
        self.assertEqual(gate("Task", {"agent": "explore", "prompt": PROCEDURAL}), (0, None))

    def test_adds_launch_line_to_thread_launch_message(self):
        message = "Implement GitHub issue #22. Use the test-driven-development skill."
        self.assertEqual(edited(gate("mcp__t3-code__t3_thread_launch",
                                     {"title": "#22", "message": message})),
                         {"title": "#22", "message": message + "\n\n" + LAUNCH_LINE})

    def test_adds_launch_line_to_delegated_task(self):
        task = "Fix ticket 04: the missing-file bug."
        self.assertEqual(edited(gate("mcp__t3-code__delegate_task", {"task": task})),
                         {"task": task + "\n\n" + LAUNCH_LINE})

    def test_edits_only_the_procedural_thread_of_a_batch(self):
        batch = {"threads": [{"prompt": SHAPED}, {"prompt": "Fix issue #23 test-first."}]}
        self.assertEqual(edited(gate("mcp__t3-code__create_threads", batch)),
                         {"threads": [{"prompt": SHAPED},
                                      {"prompt": "Fix issue #23 test-first.\n\n" + LAUNCH_LINE}]})

    def test_allows_review_dispatch(self):
        self.assertEqual(gate("Agent", {"description": "Review issue 01's branch",
                                        "prompt": "Review the fix for issue 01 with code-review.",
                                        **ROLE}),
                         (0, None))

    def test_allows_axis_review_described_at_the_end(self):
        self.assertEqual(gate("Agent", {"description": "Standards axis review",
                                        "prompt": "Review the diff for issue 01; list what to fix.",
                                        **ROLE}),
                         (0, None))

    def test_allows_review_thread_named_in_its_title(self):
        self.assertEqual(gate("mcp__t3-code__t3_thread_launch",
                              {"title": "Review issue 22", "message": "Check the fix for #22."}),
                         (0, None))

    def test_allows_delegated_review_by_role(self):
        self.assertEqual(gate("mcp__t3-code__delegate_task",
                              {"role": "review", "task": "Check the fix for issue #22."}),
                         (0, None))

    def test_allows_read_only_agent(self):
        self.assertEqual(gate("Agent", {"subagent_type": "Explore", "description": "Find code",
                                        "prompt": "Find where issue 01's option would go."}),
                         (0, None))

    def test_allows_plan_task_brief(self):
        brief = "You are implementing Task 2: Tags. Read your task brief first: .dispatch/b.md"
        self.assertEqual(gate("Agent", {"description": "Implement Task 2", "prompt": brief, **ROLE}),
                         (0, None))

    def test_allows_prompt_without_an_issue(self):
        self.assertEqual(gate("Agent", {"description": "Research", "prompt": "Implement a "
                                        "throwaway sketch of the parser to compare two designs.",
                                        **ROLE}),
                         (0, None))

    def test_allows_word_that_only_starts_with_a_verb(self):
        self.assertEqual(gate("Agent", {"description": "Survey",
                                        "prompt": "Read issue 3 and the fixture; list what users asked for.",
                                        **ROLE}),
                         (0, None))

    def test_denies_agent_without_role_or_model(self):
        reason = denied(agent())
        self.assertEqual(reason, "Name a role agent as subagent_type (" + ", ".join(ROLES) + "), "
                         "with any prefix your agent list shows, or pass model. Without either, "
                         "the subagent runs on this session's model.")

    def test_denies_general_purpose_without_model(self):
        self.assertIsNotNone(denied(agent(subagent_type="general-purpose")))

    def test_denies_empty_model(self):
        self.assertIsNotNone(denied(agent(model="")))

    def test_denies_unknown_prefixed_agent(self):
        self.assertIsNotNone(denied(agent(subagent_type="x:foo")))

    def test_denies_role_lookalike(self):
        self.assertIsNotNone(denied(agent(subagent_type="reviewer-finalx")))

    def test_denies_issue_hand_out_without_role(self):
        self.assert_issue_denied(agent(prompt=PROCEDURAL, subagent_type="general-purpose"))

    def test_allows_bare_role(self):
        self.assertEqual(agent(subagent_type="reviewer"), (0, None))

    def test_allows_prefixed_role(self):
        self.assertEqual(agent(subagent_type="phdorp-skills:roles:reviewer"), (0, None))

    def test_allows_explicit_model(self):
        self.assertEqual(agent(subagent_type="general-purpose", model="sonnet"), (0, None))

    def test_allows_read_only_and_fork(self):
        for name in ("Explore", "Plan", "claude-code-guide", "web-fetch", "fork"):
            with self.subTest(name):
                self.assertEqual(agent(subagent_type=name), (0, None))

    def test_task_tool_is_not_checked(self):
        self.assertEqual(gate("Task", {"description": "Fix tests", "prompt": "Fix the parser tests."}),
                         (0, None))

    def test_launch_tools_are_not_checked(self):
        for tool, field in (("delegate_task", "task"), ("t3_thread_launch", "message")):
            with self.subTest(tool):
                self.assertEqual(gate("mcp__t3-code__" + tool, {field: "Fix the parser tests."}),
                                 (0, None))

    def test_no_agents_dir_denies_nothing(self):
        for agents_dir_exists in (False, True):
            with self.subTest(agents_dir_exists=agents_dir_exists), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "hooks").mkdir()
                copy = shutil.copy(GATE, Path(tmp) / "hooks")
                if agents_dir_exists:
                    (Path(tmp) / "agents").mkdir()
                self.assertEqual(gate("Agent", {"prompt": "Fix the parser tests."}, script=copy),
                                 (0, None))

    def test_allows_other_tools(self):
        self.assertEqual(gate("Bash", {"command": "echo implement issue 01"}), (0, None))


if __name__ == "__main__":
    unittest.main()
