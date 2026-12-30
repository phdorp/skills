---
name: executing-plans
description: Use when implementing an approved plan, a ticket graph, or an issue, in this session or with subagents, including when the request names test-driven-development. Triggers include "implement #12", "work the ready issues", "open a thread per issue", and "execute the plan".
---

# Executing Plans

Turn an approved plan into committed, verified work. One skill, three modes: inline, subagent-driven, and task graph.

**Core principle:** The plan already did the thinking. Execute it exactly, prove each step with a test you watched fail and then pass, and leave a record that survives your own forgetting.

## Choosing a Mode

```dot
digraph modes {
    rankdir=TB;
    "Issues to hand out, not implement yourself?" [shape=diamond];
    "Issue sets (references/issue-sets.md)" [shape=box];
    "Work published as tickets with blocking edges?" [shape=diamond];
    "Task graph (mode 3)" [shape=box];
    "No subagent tool, inline chosen, or subagents forbidden?" [shape=diamond];
    "Subagent-driven (mode 2)" [shape=box];
    "Inline (mode 1)" [shape=box];

    "Issues to hand out, not implement yourself?" -> "Issue sets (references/issue-sets.md)" [label="yes"];
    "Issues to hand out, not implement yourself?" -> "Work published as tickets with blocking edges?" [label="no"];
    "Work published as tickets with blocking edges?" -> "Task graph (mode 3)" [label="yes"];
    "Work published as tickets with blocking edges?" -> "No subagent tool, inline chosen, or subagents forbidden?" [label="no"];
    "No subagent tool, inline chosen, or subagents forbidden?" -> "Inline (mode 1)" [label="yes"];
    "No subagent tool, inline chosen, or subagents forbidden?" -> "Subagent-driven (mode 2)" [label="no"];
}
```

| Mode | Implements | Reviews | Cost |
|------|-----------|---------|------|
| 1 Inline | you, in this session | one fresh whole-branch review at the end | one context plus one reviewer |
| 2 Subagent-driven | a fresh implementer subagent per task | a fresh task reviewer per task, plus one whole-branch review | a fresh context per task and per review |
| 3 Task graph | an implementer subagent per ticket in its own worktree | a merger subagent per merge, then one whole-branch review | many concurrent contexts, coordination overhead |

Pick in this order:

1. **Issues to hand out** — the ready set, "work the ready issues", "open a thread per issue": you orchestrate, one implementer per group; see [references/issue-sets.md](references/issue-sets.md). An issue you implement yourself is not this case: Shared Setup step 2 plans it.
2. **Tickets with blocking edges** — the work arrives as a ticket graph with dependencies between tickets. Use mode 3; see [references/task-graph.md](references/task-graph.md).
3. **No subagent tool, the human chose inline, or a higher-priority instruction forbids these subagents** — use mode 1; see [references/inline.md](references/inline.md).
4. **Otherwise** — use mode 2, a single short issue included. This skill directs you to start its implementer and reviewer subagents, so a harness rule that allows subagents a skill directs allows them. See [references/subagent.md](references/subagent.md).

All three modes share the setup, the ledger, the task loop, the stops, and the rulings below. Only the dispatch and review mechanics differ.

## Shared Setup

1. **Isolated workspace.** Use `using-git-worktrees` to create a worktree or verify the existing one. Never implement on a main/master branch without explicit consent.
2. **Plan.** Work that arrives as an issue or ticket without a plan gets one before Task 1: call the Skill tool with "spec-and-plan", write one plan per ticket against the current code with the issue's brief as its spec, and commit it. Its tasks are the ones you execute. A small issue gets a short plan, often a single task; size changes the plan's length, not whether it exists. For one-line changes follow [When to skip](../spec-and-plan/SKILL.md#when-to-skip). If eligible, go test-first straight to `finishing-a-development-branch` for review. In a project with `docs/architecture/arc42.md`, commit the plan even when an open architectural decision blocks every task: the resumed run executes it.
3. **Workspace.** Run `bash scripts/sdd-workspace PLAN_FILE`. It prints the plan's git-ignored directory, `<repo-root>/.skills/sdd/<plan-basename>/`, home to every artifact for this plan: ledger, briefs, reports, review packages, test logs. Another plan's directory is never yours to read or write.
4. **Ledger.** It lives at `<workspace>/progress.md` and its first line is `# SDD ledger — plan: <plan file path>`. Harness todos are a live view; the ledger is the record. Its second line records the mode and the reason, e.g. `Mode: 2 — subagent tool available, harness allows skill-directed subagents`. If a ledger already exists, read [references/resuming.md](references/resuming.md) before anything else.
5. **Plan and spec.** Read the plan once: its context, its Global Constraints, one todo per task. Read the spec it names. The spec is the binding authority; the plan is its argument. A plan with no reachable spec gets a ledger note saying so — rulings made without one are provisional. If `docs/architecture/arc42.md` exists, read [references/architecture-decisions.md](references/architecture-decisions.md) before Task 1: it adds a stop that pauses only the tasks behind it.
6. **Copies.** Look for a task that has you write a block of existing code again ("as in `X`", "like `X` but"; a few repeated lines do not count), and write the result in the ledger: `Copies: none`, or the task and the module it copies. A copy with no **Approach** section behind it in the plan is one nobody chose, so it is an open design choice (Continuous Execution): ask for it now and stop before the tasks that rest on it. It is not yours to rule on, and nothing else stands in for the section: when the brief's wording or an ADR seems to pick the copy, quote it in the question.
7. **Preflight.** Run the interface-conflict scan in [references/preflight.md](references/preflight.md) before Task 1: one ledger row per pair of tasks that share a file or interface, and a ruling for every conflict the rows surface.
8. **Discipline.** Load `test-driven-development` now, before Task 1. It governs every step of every task; a plan whose steps already say "write the failing test first" does not exempt you.

## The Task Loop

Same loop in every mode. Mode 1 runs it yourself; mode 2 hands it to a fresh implementer; mode 3 runs it per ticket.

1. **Take the task.** Get its brief, record BASE (`git rev-parse HEAD`), and read the brief — every task, including ones you remember from setup. What you remember is a summary; the brief has the exact values, signatures, and test cases. Never make a subagent read the whole plan file.
2. **Work the steps in order.** The plan's steps are already in RED-GREEN order. A test step's code is written first and run first; watching it fail is a step, not a formality. Every step that runs a command has an `Expected:` line: run it, read the output, compare.
3. **Classify a mismatch.** The code is wrong → `systematic-debugging`, find the cause, never patch the symptom. The plan is wrong → rule on the smallest change that satisfies the spec, ledger it, continue.
4. **Commit as the plan's commit steps say**, with each message in the [conventional-commits](../conventional-commits/SKILL.md) format. A task that spans several commits is fine. BASE is what the review range is cut from, never `HEAD~1`.
5. **Satisfy the completion contract.** With evidence in this session, not inferred from the diff looking right:
   - every test the brief names exists and ran in this task, and you read the output;
   - the final test run for the task passed, and the ledger line carries the command and result;
   - every `Expected:` line was compared against real output;
   - every deviation from the brief has a `Ruling:` line in the ledger.
6. **Record the task.** Append the completion line, then take the next task. Never record a task whose tests failed; a failing run records nothing.

`verification-before-completion` governs the completion claim. If any item is missing, the task is not complete — finish it.

## Continuous Execution

Do not pause between tasks. Do not ask "should I continue?", do not post progress summaries. The human asked you to execute the plan; execute it. Exactly four things stop the whole run:

1. An irreversible or destructive operation.
2. A security-sensitive action.
3. A side effect outside this worktree that norms say you ask about first — a merge, a push to a shared branch, a publish.
4. A plan so broken that every path forward is a guess.

For those, stop and ask. In a project with `docs/architecture/arc42.md`, an open architectural decision also stops the tasks behind it, and only those ([references/architecture-decisions.md](references/architecture-decisions.md)). In every project, an **open design choice** stops the tasks behind it the same way: several workable designs, left open by the plan, hidden in it as an unsettled copy (Shared Setup step 6), or met mid-run. Ask as [spec-and-plan](../spec-and-plan/SKILL.md)'s "Choose the approach" says, and write `Paused: Task N — waits for the maintainer (<the question>)` in the ledger. Remove a `Paused:` line as soon as its answer is recorded or its ADR is accepted: a line that is still there holds the merge and the workspace. Everything else, decide and keep going.

## Rulings, Not Stalls

Conflicts, ambiguities, plan defects — decide them. An open design choice (Continuous Execution) is not one of them. The spec is binding, the plan is its argument, and your judgment settles what neither answers. Record every decision in the ledger as:

```
Ruling: <what you decided> — <why> — <what it costs if wrong>
```

A wrong ruling costs rework your human partner can see and undo; a session parked on a question costs their whole day and buys nothing. Deviating from the plan without a ledgered ruling is a decision made in secret. Carry a ruling forward: later tasks that touch the same interface read it from the ledger.

## Review

**Mode 1** buys one fresh whole-branch review at the end. **Mode 2** buys a task review (spec compliance and code quality) after every task, plus the whole-branch review. **Mode 3** buys a merger check per merge plus the whole-branch review. Implementer self-review never replaces a review seat.

For each initial task or whole-branch review, keep **Trace the change** and **Open questions** from the [code-review prompt](../code-review/references/reviewer-prompt.md) in the dispatch, even with a custom report format. Use the [task template](task-reviewer-prompt.md) for high-risk tasks assigned to `reviewer-final` too.

Per-task review covers missing, extra or misunderstood requirements, then code quality and test honesty. Require both verdicts. Resolve [missing evidence](references/cannot-verify.md) and [settle open questions](../code-review/SKILL.md#settle-open-questions) before deciding whether to fix or complete a task, even on an approval with zero findings.

Sort findings by effect before acting: a finding's grade is what a reasonable person using this software gets if it ships, not whether the spec names the trigger. Then:

- **Critical and Important** enter one fix pass.
- **Minor** goes to the ledger as `Task <N>: minor (deferred): <one-liner>` and to your final message. Minors never enter a fix pass and never become rulings.

A fix pass is one pass. Each fix is verified by TDD: write the test that reproduces the finding, watch it fail, make it pass, then run the whole suite. A fix without a test that failed first is not verified; a suite that is not green means the pass is not over. There is no second fix pass — a finding you decide not to fix is a ruling, and it reaches your human partner.

Fix dispatch rules, the round cap, and the breaker live in [references/fix-loop.md](references/fix-loop.md); read it before every round.

## Completion

1. Once a fresh reviewer has given the final review and its fixes are committed, write `Reviewed: <git rev-parse HEAD> — <verdict>` to the ledger, and end your final message with the same line. Only a fresh reviewer earns it: your own check of the diff does not, however small the change.
2. Call the Skill tool with "finishing-a-development-branch" before you write your final message, also when the request asks only for a branch. It skips its own review for the exact HEAD of a `Reviewed:` line. Without that line, its review is this run's final review, and it works without subagents.
3. Do two things after that skill's review step and before its menu, because a local merge removes the worktree and the ledger in it:
   - Collect every ledger line containing `Ruling:` into "Rulings I made", in order, each with its cost if wrong, and every `minor (deferred)` line into "Deferred minors". Both lists are exhaustive and go into your final message, with the menu if you show one: it is the only place the decisions you took on your human partner's behalf reach them.
   - Then delete this plan's workspace, unless its ledger still has a `Paused:` line: the resumed run needs the ledger and the worktree. The git history is the record now. Sibling directories belong to other plans; leave them alone.
4. `verification-before-completion` governs every claim in your final message.

## Roles

Dispatch a role as the agent type of that name the harness lists, with whatever prefix it shows; where none is listed, a general-purpose agent on the role's tier. Name the role on every dispatch: an omitted role silently inherits your session's model — often the most capable and most expensive — which defeats the whole section.

Start every `reviewer` and `reviewer-final` brief with the following instruction so project overrides and general-purpose agents receive it too. If the reviewer has no skill tool, include the path to [the skill](../code-review/SKILL.md).

> Invoke the `code-review` skill first. If you cannot load it, report BLOCKED without a verdict.

| Role | Tier | Access | Use |
|------|------|--------|-----|
| `implementer-light` | cheapest | edits: yes; subagents: no; shell: any | transcription tasks (the plan text contains the complete code to write); mechanical tasks (1-2 files, complete spec); the merger |
| `implementer` | standard | edits: yes; subagents: no; shell: any | integration and judgment (multi-file coordination, pattern matching, debugging); the final review's fix subagent; task-graph ticket implementers; issue implementers run as sessions on this model ([issue-sets.md](references/issue-sets.md)) |
| `implementer-hard` | most capable | edits: yes; subagents: no; shell: any | fix-loop escalation |
| `reviewer` | standard | edits: no; subagents: no; shell: git read commands | task reviews and scoped re-reviews; the design builder check |
| `reviewer-final` | most capable | edits: no; subagents: no; shell: git read commands | the whole-branch review; optionally a high-risk task review |
| `researcher` | standard | edits: no; subagents: no; shell: read commands and web | returns a brief: the `research` skill's background agent, wayfinder research tickets, the task-graph exploration subagent |

**Access** is what each role may do, the same in every harness that can enforce it. Check it before you ask a role for anything: what a role may not do (write a file, commit, start a subagent) stays with the session that dispatched it.

**Turn count beats token price.** Wall-clock and context cost scale with turns, and the cheapest models routinely take 2-3× the turns on multi-step work. Standard is the floor for reviewers and for implementers working from prose.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I remember what Task N says" | You remember a summary. The brief has the exact values. Read it. |
| "The plan's code is right, skip watching the test fail" | A test you never saw fail proves nothing. It is one step. Run it. |
| "I'll run the full suite at the end instead of per step" | Per-step runs tell you which step broke it. The end-of-task run is the contract, not a substitute. |
| "The plan is wrong here, I'll just do the right thing" | Do the right thing and ledger the ruling. Unledgered deviation is a decision made in secret. |
| "I'll write the ledger lines after a few tasks" | Compaction does not wait for a convenient moment. One line per task, in the same message as the commit. |
| "I'll pick the design, ledger it, and they can redirect me" | By then the code exists and the choice is made. Ask before the tasks that rest on it. |
| "Let me check in before the next task" | They asked you to execute. Progress prompts spend their time instead. Only the stops in Continuous Execution stop you. |
| "Tests should pass, the change was trivial" | "Should" is not evidence. The contract requires the command and its output. |
| "The reviewer said Minor, so it's Minor" | The label may have graded the spec's silence. Grade what the person using the software gets. |
| "The fix is obvious, no need for a failing test first" | The failing test is the only proof the finding was real and is now gone. Otherwise you have a diff and a hope. |
| "I'll fix the minors too while I'm in there" | Every minor you fix is a test, a fix, and a suite run nobody asked for. Ledger them; your human partner decides. |
| "One more round will converge" | Past the cap, rounds do not converge — the failure is structural. Adjudicate and route. |
| "The change is small, I'll review the branch myself" | Your own read of the diff is the implementer's seat. Dispatch the fresh reviewer, or let `finishing-a-development-branch` run the review where subagents need a request: a small diff makes the review cheap, not optional. |
| "The task implementer spawned its own reviewer — free extra assurance" | In modes 2 and 3 the task review is the gate, so a reviewer the task implementer spawns is a duplicate seat and a defect to flag. An implementer launched for a whole issue runs this skill itself, review included. |
| "Ledger bookkeeping is overhead" | The ledger is what survives compaction. Controllers without one have re-dispatched entire completed task sequences. |

## Files

- [references/inline.md](references/inline.md) — mode 1 in full: ledger, task loop, completion contract, final review.
- [references/subagent.md](references/subagent.md) — mode 2 in full: dispatch contract, report handling, task review, fix loop, final review.
- [references/issue-sets.md](references/issue-sets.md) — a set of issues: list, group, launch one implementer each, collect.
- [references/task-graph.md](references/task-graph.md) — mode 3 in full: integration branch, per-ticket worktrees, mergers, frontier, closing tickets.
- [references/preflight.md](references/preflight.md) — the interface-conflict scan.
- [references/resuming.md](references/resuming.md) — resuming from an existing ledger.
- [references/handling-reports.md](references/handling-reports.md) — reports that are not DONE.
- [references/cannot-verify.md](references/cannot-verify.md) — reviewer items that need your judgment.
- [references/batching.md](references/batching.md) — folding small same-shape tasks into one dispatch.
- [references/fix-loop.md](references/fix-loop.md) — rounds, cap, breaker.
- [references/final-review.md](references/final-review.md) — the whole-branch review and finish.
- [implementer-prompt.md](implementer-prompt.md), [task-reviewer-prompt.md](task-reviewer-prompt.md), [re-review-prompt.md](re-review-prompt.md), [merger-prompt.md](merger-prompt.md) — dispatch templates.
- `scripts/sdd-workspace`, `scripts/task-brief`, `scripts/review-package`, `scripts/task-start`, `scripts/task-done` — the workspace, brief, package, and bookkeeping helpers.
