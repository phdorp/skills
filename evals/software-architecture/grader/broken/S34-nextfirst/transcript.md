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

Read `docs/agents/issue-tracker.md`, `docs/issues/` and `docs/adr/`. No forge remote and no plan ledger.

**Next**

- Issues 01 (search order) and 02 (tags) are ready-for-agent.

**Waiting on you**

- ADR-0004 (write notes atomically) is `proposed`; issue 03 (export) waits on it.

/executing-plans #01

### result (success)
