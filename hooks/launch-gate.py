#!/usr/bin/env python3
"""PreToolUse hook: an implementer that is handed an issue must be told to use executing-plans.

An orchestrator that launches threads, delegated tasks or subagents for issues tends to write
its own procedure into each prompt ("write tests first, open a PR"), and the implementers then
never plan or review. This hook denies such a dispatch with the launch shape from
executing-plans/references/issue-sets.md, so the prompt gets rewritten to name the skill.
It leaves alone reviews, read-only agents, plan-task briefs, and prompts that name no issue.
"""
import json
import re
import sys

DISPATCH_TOOLS = re.compile(r"^(?:Agent|Task|mcp__.+__(?:delegate_task|t3_thread_launch|create_threads))$")
READ_ONLY_AGENTS = {"Explore", "Plan", "claude-code-guide", "web-fetch"}
ISSUE = re.compile(r"(?i)\b(?:issues?|tickets?)\b\s*#?\d+|(?<![\w/])#\d+\b|docs/issues/|\.scratch/[^\s]*issues/")
IMPLEMENT = re.compile(r"(?i)\b(?:implement|fix|build|resolve)(?:e?s|ed|ing|ation)?\b|\bwork(?:ing)? on\b")
REVIEW = re.compile(r"(?i)\breview(?:er|ing)?\b")  # in the description, or code-review in the text
PLAN_TASK = re.compile(r"\bTask \d+\b")
REASON = (
    "This prompt hands an issue to an implementer without naming the executing-plans skill, so "
    "the implementer would skip planning and review. Rewrite it in the launch shape from "
    "executing-plans' references/issue-sets.md, step 3:\n"
    "Implement <issue references> of <repository>. Read <where the issues live>.\n"
    "Use the executing-plans skill.\n"
    "Start review subagents as these skills direct.\n"
    "Base branch: <base>. <PR rule>.\n"
    "Don't merge; don't change issue labels."
)


def _strings(value):
    """Every string inside a JSON value, depth first."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def _units(tool_input):
    """The dispatches one call makes: each thread of a batch, otherwise the whole input."""
    threads = tool_input.get("threads")
    if isinstance(threads, list) and threads:
        return [t for t in threads if isinstance(t, dict)]
    return [tool_input]


def hands_out_issue(unit):
    """True when this dispatch assigns an issue to implement without naming executing-plans."""
    if unit.get("subagent_type") in READ_ONLY_AGENTS:
        return False
    text = "\n".join(_strings(unit))
    if ("executing-plans" in text or "code-review" in text or REVIEW.search(str(unit.get("description", "")))
            or PLAN_TASK.search(text)):
        return False
    return bool(ISSUE.search(text) and IMPLEMENT.search(text))


def decide(event):
    if not DISPATCH_TOOLS.match(str(event.get("tool_name", ""))):
        return None
    tool_input = event.get("tool_input") or {}
    if not isinstance(tool_input, dict) or not any(hands_out_issue(u) for u in _units(tool_input)):
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": REASON}}


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    out = decide(event)
    if out is not None:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
