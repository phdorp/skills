# Architectural decisions during execution

Part of [executing-plans](../SKILL.md). A project with `docs/architecture/arc42.md` has an
architect, and the architecture is theirs to decide. A decision a task needs that no accepted
ADR settles is a fifth stop: it pauses only the tasks behind it.

Use [record identity](../../domain-modeling/ADR-FORMAT.md#record-identity) for every blocker, ledger entry and resume instruction.

## Implementation at risk

Before dispatch, execution or resume, verify the [maintainer's authorization](../../triage/SKILL.md#quick-state-override)
against the issue, current proposal revision, task and conditions. Check every blocking decision.
A label, risk acknowledgment alone, stale approval or ambiguous scope leaves dependent work paused.
A changed proposal needs renewed permission. A rejection requires the architect's direction. Keep unrelated blockers and normal design, test and review checks.

For covered tasks only, link the confirmation and limits in the plan, ledger and implementer brief.
Implement and test the authorized approach on the working branch. Keep the spec blocked, the ADR
proposed and the review finding visible. Record the merge hold below, replacing any pause for that task only.
`Paused: merge of <task or ticket> — waits for <ADR reference> (implementation at risk, <authorization link>)`.
Leave every other dependent task paused. Keep the workspace, allow only a draft PR and hold
integration until the architect accepts the matching decision. Then verify the work against the
accepted text before clearing the merge hold.

## 1. Detect

Outside arc42, check the project’s required ADRs and recorded exceptions only. In arc42 projects, before each task and whenever a step makes a choice its brief does not spell out, apply
[domain-modeling](../../domain-modeling/SKILL.md)'s "When a decision needs an ADR" test,
including the list in the ADR titled "Record architecture decisions". A choice inside one
building block is not architectural: rule on it as usual, unless it is an open design choice
([SKILL.md](../SKILL.md) › Continuous Execution).

An architectural choice an `accepted` ADR settles → follow the ADR and proceed. Otherwise it is
an open decision. The plan and the ticket do not settle it: they are not accepted ADRs.

Apply [implementation at risk](#implementation-at-risk) before drafting or pausing. For a covered
task follow that section and continue. For any other open decision in arc42, reuse the existing proposal
and go to section 3, or draft a new one if needed. Outside arc42 pause unresolved dependencies and report them under the project’s own rules.

## 2. Draft

Call the Skill tool with "domain-modeling" and write the decision as the next ADR in the ADR
directory, Status `proposed`, its Context citing the requirement and quality-goal IDs that
exist. Write the options the plan implies, and put the one you recommend in Decision, marked
"Recommended, awaiting the architect"; the architect chooses.

Done when the ADR file exists with the five Nygard fields, Links, and Status `proposed`.

## 3. Pause and continue

Write one ledger line per task that depends on the decision:

```
Paused: Task N — waits for <ADR reference> (<the question the architect answers>)
```

Leave its code unwritten. List the ADR under **Blocked by** where the plan's Quality
Requirements live: the spec's section, or the plan's own when the plan was written from an issue;
a plan from an issue that has none gets one, with Serves, Keeps and Builds on
([quality-requirements.md](../../spec-and-plan/references/quality-requirements.md) › In a plan).
Then finish, test and commit every task that does not depend on it.

Done when every independent task has its completion line and every dependent task a `Paused:`
line.

## 4. Who decides

- **Architect in the conversation:** in the message that reports the ADR, ask them at once to
  accept or reject it, and say which tasks each answer unblocks. Then keep going on the
  independent tasks.
- **Nobody in the conversation** (an overnight or background run, a ticket, a handoff): commit
  the ADR alone on the working branch (`docs(adr): propose <title>`). When the remote takes pull
  requests, also open one with only the ADR. File no tracker issue: the ADR is the record. End
  with a final report that lists the ADR as proposed, the paused tasks, and what accepting it
  unblocks. Keep the worktree and ledger for the resume, and close the report with one line per
  ADR: `After you accept <ADR reference>, tell <this thread, or the branch name>: resume`. A pull request with only the ADR starts from the default branch; merging it accepts
the ADR and closing it rejects it. When the change serves a need no `R-n` in arc42 section 1 names, add a line
  "New requirement: <need> — suggest running `add-requirements`".
- **You are a subagent:** the architect is not yours to contact. Commit the ADR alone
  (`docs(adr): propose <title>`) so it reaches your parent's branch, then report
  `NEEDS_DECISION` to the agent that dispatched you, with the ADR's path, the question, and the
  part of the task that waits.

When a subagent reports `NEEDS_DECISION`, apply sections 3 and 4 as the parent: ledger the
`Paused:` line and take it to the architect, or commit and report it.

## Red flags

| Thought | Reality |
|---|---|
| "The plan says add a column, so it's decided" | A plan is not an accepted ADR. Draft the ADR. |
| "I'll rule on it, rulings are how this skill works" | Rulings settle plan conflicts. An architectural decision waits for the architect. |
| "Nobody is here, so I'll decide and keep going" | Commit the proposed ADR, finish the independent tasks, report. |
| "The paused feature needs a glossary term" | Name it in the ADR. The term joins the glossary once the decision is accepted. |
| "The whole plan is blocked now" | Only the tasks behind the decision wait. Finish the rest. |
