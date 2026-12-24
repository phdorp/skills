# Handling a Report That Isn't DONE

Part of [executing-plans](../SKILL.md). Applies to subagent-driven mode, and to any subagent mode 3 dispatches.

**DONE_WITH_CONCERNS:** The implementer completed the work but flagged doubts. Read the concerns before proceeding. If they are about correctness or scope, address them before review. If they are observations ("this file is getting large"), note them and proceed to review.

**NEEDS_CONTEXT:** The implementer needs information that was not provided. Provide the missing context and dispatch again.

**NEEDS_DECISION:** The implementer met an architectural decision and wrote it as a proposed ADR. Apply [architecture-decisions.md](architecture-decisions.md) as the parent: pause the tasks behind it and take it to the architect, or commit and report it. When the report carries an open design choice instead of an ADR, ledger the `Paused:` line and pass the message on to the maintainer; if you are a subagent yourself, to whoever dispatched you. More context, a stronger role or a ruling does not answer it.

**Out of turns or partial output:** The role hit its turn budget, or its report stops short, including a BLOCKED that only names pending work. Resume it, or dispatch the remainder again. A resume with a fresh budget is not an unchanged retry; after a second run-out on the same work, split it instead of resuming again. Never treat partial output as done.

**BLOCKED:** The implementer cannot complete the task. Assess the blocker:

1. If it is a context problem, provide more context and dispatch again in the same role.
2. If it needs more reasoning, dispatch again in the `implementer-hard` role.
3. If the task is too large, break it into smaller pieces.
4. If the plan itself is wrong, rule on the correction, ledger it, and dispatch again with the ruling carried in the dispatch.

Never ignore an escalation or force the same role to retry unchanged. If the implementer said it is stuck, something must change.
