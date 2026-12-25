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
        for needle in ("session", "launch prompt", "one after another", "`verbatim`"):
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

    def record(self, prompt):
        return gate("Task", {"agent": "implementer-light", "prompt": prompt})

    def test_allows_recording_text_in_a_verbatim_fence_however_it_is_introduced(self):
        for intro, content in (
            ("Record the approved ADR verbatim in docs/adr/0037-verification.md:",
             "The cross-model check from #122 may be implemented later."),
            ("Add this glossary entry to GLOSSARY.md.",
             "**Adapter**: an implementation of the protocol from #122."),
            ("Append this line to the Decisions so far section of map issue #88:",
             "- #91: build the adapter against the protocol."),
            ("Post the resolution comment on #91:",
             "We will implement the check from #122 later."),
        ):
            with self.subTest(intro=intro):
                prompt = f"{intro}\n\n```markdown verbatim\n{content}\n```\n\nReport the files."
                self.assertEqual(self.record(prompt), (0, None))

    def test_allows_recording_comment_close_and_map_line_together(self):
        prompt = ("1. Post this on issue #91.\n"
                  "```verbatim\n## Resolution\n\nImplement the check from #122 later.\n```\n"
                  "2. Close issue #91.\n"
                  "3. Add this to the map, issue #88.\n"
                  "```verbatim\n- #91: fix the frame at the boundary.\n```\n")
        self.assertEqual(self.record(prompt), (0, None))

    def test_allows_each_form_of_a_verbatim_fence(self):
        task = "Implement issue #91."
        for name, fenced in (
            ("tilde", f"~~~verbatim\n{task}\n~~~"),
            ("label among other words", f"``` text verbatim title\n{task}\n```"),
            ("indented three spaces", f"   ```verbatim\n{task}\n   ```"),
            ("indented under a list step", f"1. Save:\n\n    ```verbatim\n    {task}\n    ```"),
            ("indented with tabs", f"\t```verbatim\n\t{task}\n\t```"),
            ("longer closer, trailing blanks", f"```verbatim\n{task}\n````  "),
            ("CRLF", f"```verbatim\r\n{task}\r\n```\r\n"),
            ("shorter inner fence", f"````verbatim\n```\nx\n```\n{task}\n````"),
            ("shorter inner tildes", f"~~~~verbatim\n~~~\nx\n~~~\n{task}\n~~~~"),
            ("backtick in a tilde fence's info", f"~~~verbatim `x`\n{task}\n~~~"),
        ):
            with self.subTest(name):
                self.assertEqual(self.record(f"Save this file.\n{fenced}"), (0, None))

    def test_denies_assignments_outside_a_complete_verbatim_fence(self):
        task = "Implement issue #91."
        for name, prompt in (
            ("unmarked fence", f"Follow these instructions:\n```markdown\n{task}\n```"),
            ("verbatim only in the prose",
             f"Write the approved ADR below verbatim:\n```markdown\n{task}\n```"),
            ("unclosed", f"````verbatim\n{task}\n```"),
            ("unclosed, longer tilde opener", f"~~~~ verbatim\n{task}\n~~~"),
            ("closer of the other character", f"```verbatim\n{task}\n~~~"),
            ("closer followed by text", f"```verbatim\n{task}\n``` done"),
            ("closer inside a line", f"```verbatim\n{task} ```"),
            ("opener inside a line", f"See ```verbatim\n{task}\n```"),
            ("two backticks", f"``verbatim\n{task}\n``"),
            ("nonverbatim", f"```nonverbatim\n{task}\n```"),
            ("verbatim-ish", f"```verbatim-ish\n{task}\n```"),
            ("backtick in a backtick fence's info", f"```verbatim `x`\n{task}\n```"),
            ("nested in an unmarked fence", f"````\n```verbatim\n{task}\n```\n````"),
            ("indented, nested in an unmarked fence",
             f"````\n    ```verbatim\n    {task}\n    ```\n````"),
            ("nested in an unclosed fence", f"````\n```verbatim\n{task}\n```"),
            ("before the fence", f"{task}\n```verbatim\nx\n```"),
            ("after the fence",
             f"```verbatim\nRefer to code-review before committing #122.\n```\n{task}"),
            ("between two fences", f"```verbatim\nx\n```\n{task}\n```verbatim\ny\n```"),
        ):
            with self.subTest(name):
                self.assert_issue_denied(self.record(prompt))

    def test_counts_an_issue_named_only_inside_a_verbatim_fence(self):
        prompt = ("Implement the issue below end to end and open a PR.\n\n"
                  "```verbatim\n#91: Retry uploads\n\nAn upload that fails is lost.\n```")
        self.assert_issue_denied(self.record(prompt))
        for tool, field in (("delegate_task", "task"), ("t3_thread_launch", "message")):
            with self.subTest(tool):
                self.assertEqual(edited(gate("mcp__t3-code__" + tool, {field: prompt})),
                                 {field: prompt + "\n\n" + LAUNCH_LINE})

    def test_denies_hand_out_with_review_only_in_a_verbatim_fence_of_a_label_field(self):
        for field in ("description", "title", "role"):
            with self.subTest(field):
                self.assert_issue_denied(gate("Task", {field: "```verbatim\nreview\n```",
                                                       "prompt": "Implement issue #91."}))

    def test_routes_hand_out_although_a_verbatim_fence_names_the_skill(self):
        task = ("Implement issue #91.\n\nPost this comment when you are done:\n"
                "```verbatim\nSee executing-plans for the next step.\n```")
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
