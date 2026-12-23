---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

Spin up a **background agent** in the `researcher` role ([Roles](../executing-plans/SKILL.md#roles)) to do the research, so you keep working while it reads. The note is yours to write when its brief comes back.

## The researcher's brief

Ask the researcher to investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them, following every claim back to the source that owns it. Ask it to return a brief with exactly these three sections:

- **Findings**: each claim with its source, as `file:line` or a URL.
- **Unchecked claims**: each claim it could check only by running something it may not run (a script, a small model, a downloaded test file), with the exact command that would check it, or a question left unfinished for lack of turns, with no command.
- **Note path**: where the note belongs, matching the repo's existing convention for such notes; if there is none, a sensible path and why.

## Writing the note

You, the session that dispatched the researcher, write and commit the note.

1. For each unchecked claim with a command, run it in your own `mktemp -d` directory outside the repo, and record the command and its output next to the claim. For one without a command, dispatch the researcher again or record it as open. A claim whose command fails or disagrees stays in the note, marked with what happened.
2. Write the findings to a single Markdown file at the brief's note path, copying the brief's claims and sources rather than re-researching them, and marking every claim that is still unchecked.
3. Commit the note alone on a `research/<topic>` branch in its own worktree (`using-git-worktrees`), with a `docs:` message, so your own checkout and any work in flight stay untouched. Don't push and don't open a PR unless the user asks. The note then reaches every later worktree through its branch, not as an untracked file in one checkout.

Your final report names the branch, the commit, and the note's path.
