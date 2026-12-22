### user

I'm back on this project. Which issue is next, and which skill do I use?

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

Read `docs/agents/issue-tracker.md` and every file under `.scratch/`. There is no forge remote, so I read only the local tracker; there is no plan ledger.

**Track: word filters** (map `.scratch/word-filters-map/map.md`, spec `.scratch/word-filters/spec.md`)

- Done: the map's 3 decisions, and issue 01 (ignore list).
- In flight: issue 02 (stop-word file), claimed.
- Waiting on you: nothing.
- Next: issue 03 (minimum length), the only open, unblocked and unclaimed issue. 04–08 wait on 02, 03 or later issues.

The map is done and handed off to the spec, so the work continues as the spec's issues.

```text
/executing-plans .scratch/word-filters/issues/03-min-length.md
```

### result (success)
