#!/usr/bin/env python3
"""PreToolUse hook: issue implementers run as sessions that load executing-plans, and Agent calls
name a role.

An issue implementer plans, executes, reviews and finishes its issues, so it must be able to start
review subagents, which no role subagent may do (executing-plans/references/issue-sets.md). This
hook denies every issue hand-out through a subagent tool (Agent, Task: also Codex spawn_agent and
OpenCode task/subagent, which the adapters pass as Task), whatever role or model it names, and the
reason gives the fallback. An orchestrator that launches threads or delegated tasks for issues
tends to write its own procedure into each prompt ("write tests first, open a PR"), and the
implementers then never plan or review. For those launches the hook adds the skill line from
issue-sets.md step 3 to the prompt, so the implementer loads executing-plans. That edit sets no
permission decision, so the user's permission rules still apply to the call. It leaves alone
reviews, read-only agents and roles, plan-task and ticket briefs, ticket merges, and prompts
that name no issue: the skill line would send a reviewer or a plan-task implementer down the
wrong workflow.

A recording task carries text the subagent only copies. It marks that text with a complete
Markdown fence whose info string has `verbatim` as a whole word (```verbatim, ```markdown
verbatim). Issue references count wherever they are, inside such a fence too. Implementation
wording, the text and label exemptions and the skill name are searched outside such fences only:
in other fences and whatever they contain, in unclosed fences, and in all text around a marked
fence.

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
# A Markdown fence, matched in document order so that a fence inside a longer one stays its content.
# Opener: three or more backticks or tildes after any spaces or tabs, so a fence under a list step
# counts; a backtick fence's info string holds no backtick. Closer: at least as many of the same
# character, however indented. A fence left unclosed runs to the end of the text and has no
# `closer` group. A fence in a blockquote is not recognised.
FENCE = re.compile(
    r"(?m)^[ \t]*(?P<fence>(?P<marker>`|~)(?P=marker){2,})"
    r"(?!(?<=`)[^\r\n]*`)(?P<info>[^\r\n]*)"
    r"(?s:.*?)(?:(?P<closer>^[ \t]*(?P=fence)(?P=marker)*[ \t]*\r?$)|\Z)"
)
COPY_LABEL = "verbatim"  # the word in a fence's info string that marks text to copy
PLAN_TASK = re.compile(r"\bTask \d+\b")
BRIEF_TEMPLATE = "Read your task brief first:"  # executing-plans/implementer-prompt.md, plan tasks and tickets
MERGER_TEMPLATE = "You are merging ticket"  # executing-plans/merger-prompt.md
SUBAGENT_DISPATCH_TOOLS = {"Agent", "Task"}  # tools whose call starts a subagent
SKILL = "executing-plans"  # also read by prompt-route.py, with ISSUE, IMPLEMENT and REVIEW
LAUNCH_LINE = f"Use the {SKILL} skill."
PROMPT_FIELDS = ("prompt", "task", "message")  # Agent/Task and create_threads; delegate_task; t3_thread_launch
AGENTS_DIR = Path(__file__).resolve().parents[1] / "agents"
ROLE_EXEMPT = READ_ONLY_AGENTS | {"fork"}
ISSUE_SUBAGENT_REASON = (
    "Issue work runs in its own session, never a subagent: an issue implementer starts review "
    "subagents, which no subagent may do (executing-plans/references/issue-sets.md). Launch a "
    "thread or a delegated task with the issue-sets launch prompt. Without a tool for that, give "
    "the maintainer one launch prompt per group to start by hand, or work the groups one after "
    "another in this session, each as an ordinary executing-plans run. To have a subagent record "
    "text (an ADR, glossary entry, tracker comment or map line), put only that text, never "
    "instructions to carry out, in a fence labelled `verbatim`, longer than any fence inside the "
    "text. Wording outside the fence is still classified: leave implement, fix, build, resolve "
    "and 'work on' out of it, titles and paths included.")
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


def _without_verbatim_fences(text):
    """The text without its complete fences labelled for copying."""
    def keep_or_drop(fence):
        copied = fence["closer"] is not None and COPY_LABEL in fence["info"].split()
        return "" if copied else fence[0]
    return FENCE.sub(keep_or_drop, text)


def _instruction_text(unit):
    return "\n".join(_without_verbatim_fences(value) for value in _strings(unit))


def agent_type(unit):
    """The agent a dispatch names: subagent_type (Claude Code, OpenCode task) or agent (OpenCode 2)."""
    return str(unit.get("subagent_type") or unit.get("agent") or "")


def read_only_roles(agents_dir):
    """The role agents in agents/ that may not edit: reviewers and the researcher."""
    roles = set()
    for path in agents_dir.glob("*.md"):
        match = re.search(r"(?m)^disallowedTools:(.*)$", path.read_text(encoding="utf-8"))
        if match and "Edit" in re.findall(r"\w+", match.group(1)):
            roles.add(path.stem)
    return roles


def assigns_issue(unit):
    """True when this dispatch assigns an issue to implement, whether or not it names the skill."""
    agent = agent_type(unit)
    if agent in READ_ONLY_AGENTS or agent.rsplit(":", 1)[-1] in read_only_roles(AGENTS_DIR):
        return False
    text = _instruction_text(unit)
    label = " ".join(_without_verbatim_fences(str(unit.get(field, ""))) for field in LABEL_FIELDS)
    if ("code-review" in text or REVIEW.search(label) or PLAN_TASK.search(text)
            or BRIEF_TEMPLATE in text or MERGER_TEMPLATE in text):
        return False
    # An issue named only in copied text is still what "the issue below" points at.
    return bool(ISSUE.search("\n".join(_strings(unit))) and IMPLEMENT.search(text))


def hands_out_issue(unit):
    """True when this dispatch assigns an issue to implement without naming executing-plans."""
    return SKILL not in _instruction_text(unit) and assigns_issue(unit)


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
    if event["tool_name"] in SUBAGENT_DISPATCH_TOOLS and assigns_issue(tool_input):
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": ISSUE_SUBAGENT_REASON}}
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
