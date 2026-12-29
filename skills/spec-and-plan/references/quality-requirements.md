# Quality Requirements in a set-up project

Part of [spec-and-plan](../SKILL.md). A set-up project has `docs/architecture/arc42.md`; the
spec says which of its requirements, quality scenarios and decisions the work rests on.

## Read

The R-list and quality goals in arc42 section 1, the quality scenarios (`QS-n`) in section 10,
and every ADR with its status.

## Write the section

Use [record identity](../../domain-modeling/ADR-FORMAT.md#record-identity) in every spec and plan field, status and task heading.
For example, in a multi-context project write `Status: blocked (billing/ADR-0003)` and
`Builds on: system/ADR-0003` even when the numbers coincide.

Add this section to the spec after Testing Decisions. Cite by ID; arc42 and the ADRs hold the
text, so a scenario's measure stays there.

```markdown
### Quality Requirements

- **Serves:** <R-n, the parent requirements>
- **Keeps:** <QS-n, the quality scenarios the work must still meet>
- **Builds on:** <ADR reference, the accepted ADRs it relies on>
- **Blocked by:** <ADR reference, each proposed ADR that settles a decision the work needs>
```

A proposed ADR is an open decision: list it under **Blocked by**, and say so in your final
message. While **Blocked by** lists an ADR, the spec's status line reads
`Status: blocked (<ADR reference>)`, and the tracker defaults to blocked. A
[maintainer override](../../triage/SKILL.md#quick-state-override) changes the issue label only.
Keep the spec status and **Blocked by** intact and link any implementation permission from the plan. The spec builds on the decision once the architect accepts the ADR.

## In a plan

A plan carries the section in its header, after Global Constraints, when no spec carries it: a
plan written from an issue or ticket, whose brief stands in for the spec. A plan whose spec has
the section cites it instead.

Before you write tasks, apply [domain-modeling](../../domain-modeling/SKILL.md)'s "When a
decision needs an ADR" test, including the list in the ADR titled "Record architecture
decisions", to each choice the plan makes:

- An accepted ADR settles it: list that ADR under **Builds on**.
- Otherwise it is an open decision. Reuse an existing proposal. If none exists, draft it with `domain-modeling` as a `proposed` ADR, commit
  it alone (`docs(adr): propose <title>`). List the proposal under **Blocked by**, and head each task that
  rests on it `Waits on <ADR reference>`. For a task with verified
  [implementation permission](../../executing-plans/references/architecture-decisions.md#implementation-at-risk)
  instead write `Implementation at risk — <ADR reference>, <authorization link>, <limits>`.

Plan the tasks that do not rest on it as usual. Who decides, and how the run pauses, is in
[architecture-decisions.md](../../executing-plans/references/architecture-decisions.md).

Done when every architectural choice the plan makes is under **Builds on** or **Blocked by**.

## Red flags

| Thought | Reality |
|---|---|
| "The design relies on a proposed ADR, so the spec follows it" | A proposed ADR is open. List it under Blocked by until the architect accepts it. |
| "The brief says how to do it, so the plan follows it" | A brief is not an accepted ADR. Draft the ADR. |
| "Blocked is in the notes, so the status can say ready-for-agent" | The status line is what an agent reads first. It says blocked until **Blocked by** is empty. |
