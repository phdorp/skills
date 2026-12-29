# Issue Sets

Part of [executing-plans](../SKILL.md). Read this when the work arrives as issues without a plan, usually the ready set: "work the ready issues", "open a thread per issue". You are the orchestrator. Each group of issues gets one implementer session, and the implementer, not you, plans, executes, reviews and finishes it; only where no session can be started do you work the groups yourself (step 3).

## 1. List

Read the tracker doc (`docs/agents/issue-tracker.md`) and list every `ready-for-agent` issue. Set aside, each with its reason:

- a `ready-for-human` issue: report it, never implement it;
- in arc42 or ADR readiness opt-in projects, an issue resting on a proposed ADR, unless
  [implementation at risk](architecture-decisions.md#implementation-at-risk) covers work in it.
  Dispatch the authorized scope and independent work, including the authorization link with the issue references. List the
  remaining dependent tasks as waiting for the architect;
- an issue that asks for a prototype, research or a decision: it goes to the skill it needs (`prototype`, `research`, `domain-modeling`), not through a plan.

Done when every open issue is either listed or set aside with its reason.

## 2. Group

Issues that share a spec, blocking edges or files form one group. A group with blocking edges or one spec runs as mode 3 ([task-graph.md](task-graph.md)) on one integration branch. Every other group gets its own implementer **session** on its own branch: a thread, or a delegated task that starts a session, whichever the platform and the human's request give you. A session, because the implementer starts review subagents, which no role may do (the Access column of [Roles](../SKILL.md#roles)): it is a controller for its issues, not a role. Where the launch tool takes a model, launch it on the `implementer` role's model at high effort.

Done when every listed issue is in exactly one group.

## 3. Launch

Give each implementer a prompt in this shape, and nothing else:

```
Implement <issue references> of <repository>. Read <where the issues live>.
Use the executing-plans skill.
Start review subagents as these skills direct.
Base branch: <base>. <PR rule, e.g. one PR against main with "Closes #n">.
Don't merge; don't change issue labels.
```

The skills carry the procedure: planning, test-first work, the architecture checks, review and finishing. The second and third lines are what make them run. The third line is the request that lets the implementer start review subagents in a harness that otherwise waits to be asked. A launch prompt that spells out its own procedure ("work test-first, run the suite, open a PR") is the failure this step replaces.

**No tool that starts a session.** When the harness offers only subagents, choose one per run and say which:

- give the human one launch prompt per group, naming the `implementer` role's model at high effort, to start each thread by hand; or
- work the groups one after another in this session, each as an ordinary `executing-plans` run on its own branch, when the human wants the work done here.

The dispatch hook does not block an issue hand-out to a subagent: it warns when a call looks like one, so keeping issue implementers in sessions is up to you.

Done when every group has an implementer session, a hand-start prompt, or a place in this session's queue, and every prompt names `executing-plans`.

## 4. Collect

When the implementers report back, write one report:

- **Per issue:** its implementer, branch and PR, or why it has none.
- **Set aside:** each issue and its reason, from step 1.
- **Waiting for the architect** applies to arc42 and ADR readiness opt-in projects. Combine decisions
  from [step 1](#1-list), implementer reports and outstanding task pauses and merge holds, including
  decisions raised during execution. Give each waiting decision one entry with its question and the
  issues and threads that wait on it. For an unrecorded decision, name the owner and next step under
  the project’s rules. For an ADR, include its [record identity](../../domain-modeling/ADR-FORMAT.md#record-identity), title and `After you accept <ADR reference>, tell <thread or branch>: resume`. Close the list with: "One message can settle several: accept system/ADR-0015 and system/ADR-0016, reject billing/ADR-0017: <reason>."
- **Waiting for the maintainer:** one entry per open design choice: the options with their costs, the implementer's recommendation, and the thread or branch to answer.

Done when each issue appears once across **Per issue** and **Set aside**. Reference it again under each decision it depends on.
