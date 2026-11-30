#!/usr/bin/env python3
"""UserPromptSubmit hook: a prompt that hands out issue work routes the agent to executing-plans.

A thread started by hand ("implement #22", "work the ready issues") often loads no skill, so the
issue skips its plan and its review. This hook adds one line of context naming the skill. It uses
launch-gate.py's issue, verb and review patterns; ISSUE_SET holds the issue-set phrases from
executing-plans/references/issue-sets.md. It leaves alone slash commands, review requests and
prompts that name executing-plans already.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("launch_gate", Path(__file__).with_name("launch-gate.py"))
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)

ISSUE_SET = re.compile(r"(?i)\bready(?:-for-agent)? issues\b|\b(?:thread|agent|branch) (?:per|for each) issue\b")
CONTEXT = (f"If this prompt asks you to implement an issue, call the Skill tool with {gate.SKILL} "
           "before anything else: it routes each issue through a plan and a review.")


def routes(prompt):
    """True when the prompt asks for issue work without naming executing-plans."""
    if prompt.lstrip().startswith("/") or gate.SKILL in prompt or gate.REVIEW.match(prompt.lstrip()):
        return False
    return bool(ISSUE_SET.search(prompt)
                or (gate.ISSUE.search(prompt) and gate.IMPLEMENT.search(prompt)))


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if routes(str(event.get("prompt", ""))):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": CONTEXT}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
