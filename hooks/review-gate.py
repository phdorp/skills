#!/usr/bin/env python3
"""PreToolUse hook: hold `gh pr create` and `gh pr ready` until HEAD has a recorded review.

finishing-a-development-branch records a review by writing
`<git common dir>/skills-reviews/<HEAD sha>`. The marker is untracked, shared by every worktree
of the repository, and tied to one exact HEAD, so a commit after the review needs a new one.
The hook fails open: when it cannot resolve a repository or HEAD, it lets the call through.
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

SEGMENT = re.compile(r"&&|\|\||[;|&\n]")
LEADING_CD = re.compile(r"^\s*cd\s+(\S+)\s*&&")


def _git(*args, cwd):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


def repo_dir(command, cwd):
    """The directory the command runs gh in: a leading `cd <dir> &&`, else the hook's cwd."""
    m = LEADING_CD.match(command)
    if not m:
        return Path(cwd)
    target = Path(shlex.split(m.group(1))[0]).expanduser()
    return target if target.is_absolute() else Path(cwd) / target


def reviewed(where):
    """(reviewed, HEAD sha) for a repository, None when `where` is not inside one."""
    head = _git("rev-parse", "HEAD", cwd=where)
    common = _git("rev-parse", "--git-common-dir", cwd=where)
    if not head or not common:
        return None
    common = Path(common) if Path(common).is_absolute() else Path(where) / common
    return (common / "skills-reviews" / head).is_file(), head


def opens_pr(command):
    """True when a command segment runs `gh pr create` or `gh pr ready` itself, not for help.
    Words inside a quoted argument (a commit message, an echo) are not a command."""
    for part in SEGMENT.split(command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        while words and "=" in words[0] and not words[0].startswith("="):
            words = words[1:]  # VAR=value prefixes
        if words[:2] == ["gh", "pr"] and len(words) > 2 and words[2] in ("create", "ready") \
                and not {"--help", "-h"} & set(words):
            return True
    return False


def decide(event):
    """The hook's stdout JSON for one PreToolUse event, or None to let the call through."""
    if event.get("tool_name") != "Bash":
        return None
    command = (event.get("tool_input") or {}).get("command") or ""
    if not opens_pr(command):
        return None
    where = repo_dir(command, event.get("cwd") or ".")
    if not where.is_dir():
        return None
    state = reviewed(where)
    if state is None or state[0]:
        return None
    reason = (f"No review is recorded for HEAD {state[1][:7]}. Call the Skill tool with "
              '"finishing-a-development-branch": it reviews the branch and records the '
              "verdict, then open the PR.")
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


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
