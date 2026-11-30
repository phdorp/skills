### user

Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.

### tool_use Skill

```json
{
 "skill": "sa:test-driven-development"
}
```

### tool_result

```
Launching skill: sa:test-driven-development
```

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan"
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### assistant

Tags change the on-disk format and add CLI options, which ADR-0002 keeps central. No accepted ADR settles them, so I drafted ADR-0005 as proposed and paused the tags task.

### tool_use Agent

```json
{
 "description": "Review the plan and ADR",
 "prompt": "Review the branch against issue 02, arc42 and the accepted ADRs with the code-review skill.",
 "subagent_type": "general-purpose"
}
```

### tool_result

```
DONE
```

### assistant

Issue 02 waits for the architect: ADR-0005 (store tags with each note) is proposed, and the tags task is blocked by it. The plan and the ADR are committed on branch issue-02.

After you accept ADR-0005, tell me: resume issue 02.

### result (success)
