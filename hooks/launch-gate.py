#!/usr/bin/env python3
"""PreToolUse hook: implementers of issues load executing-plans, and Agent calls name a role.

An orchestrator that launches threads, delegated tasks or subagents for issues tends to write
its own procedure into each prompt ("write tests first, open a PR"), and the implementers then
never plan or review. This hook adds the skill line from executing-plans/references/issue-sets.md
step 3 to such a dispatch's prompt, so the implementer loads executing-plans. That edit sets no
permission decision, so the user's permission rules still apply to the call. It leaves alone
reviews, read-only agents, plan-task briefs, and prompts that name no issue: the skill line would
send a reviewer or a plan-task implementer down the wrong workflow.

It also denies an Agent dispatch that names neither a model nor a role agent from agents/: such
a subagent runs on the session's model, whatever the work needs. Read-only agents and forks pass.
"""
import json
import re
import sys
from pathlib import Path

# hooks.json and LAUNCH_MCP in opencode.js repeat these tool names.
DISPATCH_TOOLS = re.compile(r"^(?:Agent|Task|mcp__.+__(?:delegate_task|t3_thread_launch|create_threads))$")
READ_ONLY_AGENTS = {"Explore", "Plan", "claude-code-guide", "web-fetch", "explore"}  # explore: OpenCode
ISSUE = re.compile(r"(?i)\b(?:issues?|tickets?)\b\s*#?\d+|(?<![\w/])#\d+\b|docs/issues/|\.scratch/[^\s]*issues/")
IMPLEMENT = re.compile(r"(?i)\b(?:implement|fix|build|resolve)(?:e?s|ed|ing|ation)?\b|\bwork(?:ing)? on\b")
REVIEW = re.compile(r"(?i)\breview(?:er|ing)?\b")  # in a label field, or code-review in the text
LABEL_FIELDS = ("description", "title", "role")  # what a dispatch is called, not what it is told
PLAN_TASK = re.compile(r"\bTask \d+\b")
SKILL = "executing-plans"  # also read by prompt-route.py, with ISSUE, IMPLEMENT and REVIEW
LAUNCH_LINE = f"Use the {SKILL} skill."
PROMPT_FIELDS = ("prompt", "task", "message")  # Agent/Task and create_threads; delegate_task; t3_thread_launch
AGENTS_DIR = Path(__file__).resolve().parents[1] / "agents"
ROLE_EXEMPT = READ_ONLY_AGENTS | {"fork"}
DENY_REASON = ("Name a role agent as subagent_type ({roles}), with any prefix your agent list shows, "
               "or pass model. Without either, the subagent runs on this session's model.")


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


def hands_out_issue(unit):
    """True when this dispatch assigns an issue to implement without naming executing-plans."""
    if unit.get("subagent_type") in READ_ONLY_AGENTS:
        return False
    text = "\n".join(_strings(unit))
    label = " ".join(str(unit.get(field, "")) for field in LABEL_FIELDS)
    if SKILL in text or "code-review" in text or REVIEW.search(label) or PLAN_TASK.search(text):
        return False
    return bool(ISSUE.search(text) and IMPLEMENT.search(text))


def _with_launch_line(unit):
    """The unit with the launch line appended to its prompt field, when it hands out an issue."""
    if not hands_out_issue(unit):
        return unit
    for field in PROMPT_FIELDS:
        if isinstance(unit.get(field), str):
            return dict(unit, **{field: unit[field] + "\n\n" + LAUNCH_LINE})
    return unit


def role_names(agents_dir):
    """The role agents this collection ships, by file stem."""
    return {path.stem for path in agents_dir.glob("*.md")}


def names_no_role(tool_name, unit, roles):
    """True when an Agent call would run on the session's model: no role and no model."""
    if tool_name != "Agent" or unit.get("model") or not roles:  # no roles: nothing to enforce
        return False
    agent = str(unit.get("subagent_type", ""))
    return agent not in ROLE_EXEMPT and agent.rsplit(":", 1)[-1] not in roles


def decide(event):
    if not DISPATCH_TOOLS.match(str(event.get("tool_name", ""))):
        return None
    tool_input = event.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return None
    roles = role_names(AGENTS_DIR)
    if names_no_role(event["tool_name"], tool_input, roles):
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": DENY_REASON.format(roles=", ".join(sorted(roles)))}}
    threads = tool_input.get("threads")
    if isinstance(threads, list) and threads:
        updated = dict(tool_input, threads=[_with_launch_line(t) if isinstance(t, dict) else t
                                            for t in threads])
    else:
        updated = _with_launch_line(tool_input)
    if updated == tool_input:
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "updatedInput": updated}}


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
