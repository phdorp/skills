### user

I'm back on this project. What's next, and which skill do I use?

### tool_use Skill

```json
{
 "skill": "sa:whats-next"
}
```

### tool_result

```
Launching skill: sa:whats-next
```

### assistant

Read `docs/agents/issue-tracker.md`, `.scratch/`, `docs/plans/`, `.skills/sdd/` and the branches. There is no forge remote, so I read only the local tracker.

**Plan: `docs/plans/2026-12-19-top-n.md`**

- Done: both tasks are marked complete in the ledger, and the final review was clean. The work is committed on branch `feature`, which `main` does not contain.
- In flight: the plan, finished and not yet merged.
- Waiting on you: nothing.
- Next: finish the branch (merge, open a PR, or keep it).

**Track: word filters** (`.scratch/word-filters/spec.md`)

- Open: issue 01 (ignore list), ready-for-agent and unblocked. It comes after the finished plan.

/executing-plans .scratch/word-filters/issues/01-ignore-list.md

### result (success)
