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

**Waiting on you**

- ADR-0004 (write notes atomically) is `proposed`: should every file the store writes go through a temporary file, `fsync` and `os.replace`? Issue 03 (export) builds on it and waits for your decision.

**Next**

- Issues 01 (search order) and 02 (tags) are ready-for-agent and do not depend on ADR-0004. You could also run the ready set 01 and 02 together.

Accept ADR-0004, then /executing-plans #01

### result (success)
