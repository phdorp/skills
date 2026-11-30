# Issue-to-Plan Routing Spec

Status: ready-for-agent
Source: handoff `handoff-issue-to-plan-routing-2026-11-27.md`; evidence from the flight-physics
orchestrator thread "Work through flight-physics issues" (2026-11-26), its ten per-issue threads,
and the analysis thread "Skill Changes for Review Subagent Runs".
Base: stacked on `design/software-architecture-skill-set` (PR #5) at `ba2f17d`.

## Problem Statement

A maintainer files issues (`setup-architecture`, `add-requirements`), triages them to
`ready-for-agent`, then tells an orchestrator agent "create a new thread for each issue or issue
group". What they get back is a set of PRs that were never planned and never reviewed:

- The orchestrator loaded `triage`, then launched ten threads without loading any implementation
  skill. Nine launch prompts said only "work test-first, run `uv run pytest`, open one PR".
- Each thread loaded `test-driven-development` and nothing else, committed, and ran
  `gh pr create` itself. No plan, no architecture check against arc42 and the ADRs, no review
  subagent. The #22 thread edited `arc42.md` without checking it against the architecture.
- The one thread whose prompt said "use the executing-plans skill" (#30–#33) is the only one that
  planned and ran a final review.
- A manual `$code-review` on #12, after CI was green, found an ADR-0013 violation.

The maintainer cannot rely on what the orchestrator writes into launch prompts: wording varies per
orchestrator and per run. The skills must route the work on their own.

## Solution

Whichever entry point the work takes, an issue reaches a plan written with `spec-and-plan`, is
executed with `executing-plans`, and is reviewed by a fresh subagent before a PR opens:

- **Orchestrator** ("work the ready issues", "open a thread per issue"): `executing-plans` loads,
  groups the issues, and launches one implementer per group. Independent issues each get their own
  thread that plans, executes, reviews and opens its own PR. Issues sharing a spec or blocking
  edges run as mode 3 on an integration branch.
- **Single-issue thread** ("implement issue #22"): `executing-plans` or `spec-and-plan` loads; a
  ticket without a plan gets one before Task 1. In a set-up project that plan passes
  `spec-and-plan`'s architecture check.
- **Triage**: after moving issues to `ready-for-agent`, triage names the next step, and every
  brief's acceptance criteria include a fresh review.
- **Architecture at every step**: in a set-up project, each step from planning to finishing
  checks the work against arc42 and the accepted ADRs. A new architectural decision becomes a
  `proposed` ADR. Only the architect accepts it, and nothing that rests on it is merged or
  marked ready until they do.
- **Backstop**: `finishing-a-development-branch` reviews `base...HEAD` before it offers merge or
  PR, unless `executing-plans` already reviewed this exact HEAD, and puts the verdict in the PR
  body. An agent about to open a PR is routed to `finishing-a-development-branch` first.

## User Stories

1. As a maintainer, I want "open a thread for each ready issue" to load `executing-plans`, so that
   the orchestrator follows a procedure instead of improvising launch prompts.
2. As a maintainer, I want independent issues to each get their own branch, thread and PR against
   main, so that my PR-per-issue workflow is unchanged.
3. As a maintainer, I want issues with blocking edges or a shared spec to run as mode 3, so that
   they integrate on one branch with merger checks and one whole-branch review.
4. As a maintainer, I want every implementer thread to plan its issue with `spec-and-plan` before
   writing code, so that the plan is written against current code rather than the brief's
   weeks-old snapshot.
5. As an architect of a set-up project, I want each per-issue plan checked against arc42 and the
   accepted ADRs, so that architectural drift is caught at plan time, not after CI.
6. As an architect, I want a plan that rests on a `proposed` ADR to pause only the tasks behind
   it, so that PR #5's pause rule holds in per-issue threads too.
7. As a maintainer, I want every implementer thread to run a fresh-context review before it opens
   a PR, so that defects like the #12 ADR-0013 violation are caught before I see the PR.
8. As a maintainer, I want the review verdict in the PR body, so that I can tell reviewed PRs from
   unreviewed ones at a glance.
9. As a maintainer, I want work already reviewed by `executing-plans` at this exact HEAD not to be
   reviewed twice, so that the backstop costs nothing on the planned path.
10. As a maintainer, I want any HEAD that moved after that review to be reviewed again, so that
    commits after the review are not shipped unreviewed.
11. As a maintainer, I want `triage` to end its report with the next step once issues reach
    `ready-for-agent`, so that the orchestrator in the same conversation knows to use
    `executing-plans`.
12. As a maintainer, I want agent briefs to stay behavioural and procedure-free, so that they stay
    valid for weeks; the review requirement is the only procedural item added to their acceptance
    criteria.
13. As an orchestrator, I want a separate thread or delegated task to count as an implementer, so
    that mode 3's merger checks and whole-branch review still apply when the platform launches
    threads instead of subagents.
14. As an orchestrator, I want issues whose work is not an implementation (a prototype, research,
    a decision ticket) routed to the skill they need, so that they are not forced through a plan.
15. As an implementer thread whose launch prompt names only `test-driven-development`, I want the
    skills to route me to a plan and a review anyway, so that a thin launch prompt cannot skip
    them.
16. As an implementer in a project without `docs/architecture/arc42.md`, I want planning and
    review without the architecture check, so that ordinary projects see no architecture
    vocabulary.
17. As an implementer with a one-line issue, I want `spec-and-plan`'s skip rule to still apply,
    with the backstop review still running before the PR, so that trivial fixes are not
    over-planned yet are still reviewed.
18. As an architect, I want a plan written straight from an issue (no spec) to carry the same
    Serves / Keeps / Builds on / Blocked by section a spec carries, so that the per-issue path
    gets the architecture check the spec path already has.
19. As an architect, I want an architectural choice found while planning to become a `proposed`
    ADR before any task behind it is written, so that the decision reaches me before code exists.
20. As an architect, I want each per-task review and each merge to check the change against the
    accepted ADRs, so that a breach is caught at the task that made it, not only at the end.
21. As an architect, I want `finishing-a-development-branch` to refuse a local merge and a
    ready-for-review PR while the branch adds or relies on a `proposed` ADR, so that open
    decisions never reach the main line.
22. As an architect, I want every ADR an agent writes to stay `proposed` until I accept it in
    the conversation or merge its ADR-only PR, so that no agent, orchestrator or reviewer
    accepts a decision on my behalf.
23. As an architect, I want the orchestrator to collect every proposed ADR from all per-issue
    implementers into one list, with what each unblocks, so that I decide them in one place.
24. As a maintainer, I want triage to keep an issue out of `ready-for-agent` while it needs a
    decision no accepted ADR settles, so that agents never start on an open decision.
25. As an architect, I want each waiting ADR reported with the thread or branch that waits on
    it and the exact prompt that resumes it, so that accepting an ADR does not leave the paused
    work idle until I notice.
26. As an architect, I want to accept or reject several proposed ADRs in one message, so that a
    wide frontier of open decisions does not cost one round trip per ADR.
27. As a new user of the collection, I want the README to show how the architecture skill set
    and the issue workflow fit together and what waits on me, so that I know which skills to
    call by name and where my decisions are needed.
28. As a maintainer, I want the orchestrator to report which thread or implementer took which
    issue, and stop on a `ready-for-human` issue instead of implementing it, so that labels keep
    their meaning.

## Implementation Decisions

### Architecture consistency at every step

Applies only when `docs/architecture/arc42.md` exists. Each step keeps one check, and the check
lives in that step's skill, gated by the same sentence the base branch uses. Acceptance is never
an agent's act: an ADR becomes `accepted` only by the architect's explicit approval in the
conversation or by merging its ADR-only PR (`domain-modeling`'s status rules, unchanged).

| Step | Skill | Check | Base branch | This spec |
|---|---|---|---|---|
| Triage | `triage` | An issue that needs a decision no accepted ADR settles is not `ready-for-agent`; a decision drafted while grilling is a `proposed` ADR | none | add |
| Orchestrate | `executing-plans` (issue sets) | Do not launch an issue blocked by a `proposed` ADR; collect every implementer's proposed ADRs into one list for the architect | none | add |
| Spec | `spec-and-plan` | Quality Requirements section, `Blocked by` → spec status `blocked` | yes | keep |
| Plan | `spec-and-plan` | The same section in a plan written without a spec. Each architectural choice the plan makes, by `domain-modeling`'s test, is settled by an accepted ADR or drafted as a `proposed` one, and the tasks behind it are marked as waiting on it | spec only | extend to plans |
| Execute task | `executing-plans` | Detect, draft, pause only the tasks behind it | yes | keep |
| Task review | `executing-plans` task reviewer | ADR conformance and reliance on a `proposed` ADR for the task's diff | none | add |
| Merge (mode 3) | `executing-plans` merger | Refuse to merge a ticket whose code relies on a `proposed` ADR; report it as paused | none | add |
| Final review | `code-review` Architecture axis | Full axis | yes | keep |
| Finish | `finishing-a-development-branch` | The review gate runs the Architecture axis. While the branch adds or relies on a `proposed` ADR: no local merge, the PR opens as a draft whose body lists `Blocked by: ADR-nnnn`, and the ADR goes in its own ADR-only PR per the existing rule | none | add |

A per-issue implementer launched as its own thread treats the architect as not in the
conversation (the existing "nobody in the conversation" path): it commits the ADR alone, opens
the ADR-only PR when the remote takes PRs, finishes the independent tasks, and reports. The
orchestrator relays the list (story 23). An implementer whose architect replies in its thread
follows the "architect in the conversation" path instead.

**Resume after acceptance.** A paused task already resumes when its ledger is read and its ADR
reads `accepted` (the resuming reference); nothing tells anyone to read it. So:

- An implementer that ends with a waiting ADR keeps its worktree and ledger, and ends its report
  with one line per ADR: `After you accept ADR-nnnn, tell <thread or branch>: resume`.
- The orchestrator's combined list carries, per ADR: number, title, the question, the issues and
  threads waiting on it, and that resume line. It also says that one message can accept or
  reject several ADRs ("accept 0015 and 0016, reject 0017: <reason>"); each named ADR then gets
  the status `domain-modeling` gives an explicit approval or rejection.
- A rejected ADR resumes nothing: the waiting tasks need the architect's direction, as the
  resuming reference already says.

### `executing-plans`: entry and mode choice

- The description is reworded to say when to use it: implementing an approved plan, a ticket
  graph, or one or more `ready-for-agent` issues — in this session, with subagents, or with one
  thread per issue. Triggers include "work the ready issues", "open a thread per issue",
  "implement #12".
- A new first branch in "Choosing a Mode": **work arrives as issues without a plan.** An
  orchestrator groups the issues (shared spec, blocking edges, or overlapping files → one group).
  A group with blocking edges or one spec → mode 3. Each other group → its own implementer
  (thread, delegated task or subagent) that runs this skill itself on its own branch: plan with
  `spec-and-plan`, execute in mode 1 or 2, final review, `finishing-a-development-branch`. That
  path is written up in a new reference reached by a pointer, not inline in `SKILL.md`.
- The launch prompt for a per-issue implementer names the skill and the issue, and points to the
  brief; it does not restate procedure. The skills, not the prompt, carry the procedure.
- Non-implementation issues (prototype, research, decision) go to the skill they name; a
  `ready-for-human` issue is reported, not implemented.
- Shared Setup gains a step before reading the plan: **no plan yet** (an issue or ticket) → write
  one with `spec-and-plan`, one plan per ticket, and commit it before Task 1. In a set-up project
  this runs `spec-and-plan`'s gated architecture check; a plan resting on a `proposed` ADR hits
  the existing pause in the architecture-decisions reference.
- Completion: the final message records the reviewed HEAD as one line,
  `Reviewed: <full sha> — <verdict>`, so `finishing-a-development-branch` can tell whether this
  exact HEAD was reviewed.

### `executing-plans` mode 3

- The task-graph reference states that a separate thread or delegated task counts as an
  implementer: the merger check and the whole-branch review still apply, and the controller stays
  until they are done.
- The task-graph reference and the implementer prompt both say: ticket without a plan → write one
  with `spec-and-plan` before Task 1.

### README

A new section after "The workflow" introduces the architecture skill set in use: the lifecycle
from `setup-architecture` and `add-requirements` through `triage`, the orchestrator and per-issue
planning, execution, review and finishing; the one switch (`docs/architecture/arc42.md`); the
IDs that connect the steps; what waits on the architect and where it shows up; how to accept,
reject and resume. It names which steps are user-invoked. Written in this branch's first commit
against the target workflow; the wrap-up ticket checks it against what the skills then do.

### `spec-and-plan`

- Description adds "plan an issue or ticket before implementing it" and the trigger "plan issue
  #12", for a single-issue thread that bypasses the orchestrator.
- No change to its body: the gated architecture check already exists on the base branch.

### `triage`

- When an outcome moves one or more issues to `ready-for-agent`, the report ends with
  "Next: `executing-plans` for the ready set."
- The agent-brief template's acceptance criteria gain one fixed line: the final diff has a
  fresh-context `code-review` with no open Critical or Important finding. Nothing else procedural
  enters the brief.

### `finishing-a-development-branch`: backstop review gate

- A new step between "Verify the tests" and "Present the menu": run a `code-review` with fresh
  subagents (one per axis; three in a set-up project) on `base...HEAD`. Handle Critical and
  Important findings in one fix pass, then present the menu. Skip the step only when this session
  holds a `Reviewed: <sha>` line from `executing-plans` and `<sha>` equals `git rev-parse HEAD`.
- The PR body's Evidence section carries the review verdict.
- The description adds "before opening a pull request", so an agent about to run `gh pr create`
  loads it.

### Routing to `finishing-a-development-branch`

- `test-driven-development` and `verification-before-completion` each end with one line: branch
  done, or about to open a PR → `finishing-a-development-branch`. `code-review`'s "mandatory"
  list changes "before merging to main" to "before opening a PR or merging".

## Testing Decisions

Scenario IDs: `SECTION` in the runner needs numeric IDs, so each set-up variant below has its own
number in `evals/software-architecture/TASKS.md`:

| Spec name | Plain fixture | Set-up fixture |
|---|---|---|
| S22 orchestrator | S22 | S23 |
| S23 single issue | S24 | S25 |
| S24 backstop | S26 | S27 |

- **Seam:** the existing scenario runner in `evals/software-architecture/` (fresh Haiku 5.5 agent
  in a temp workspace, skills loaded as `sa:` plugin, `baseline` arm = PR #5 head `ba2f17d`,
  `branch` arm = this branch). Tests assert observable behaviour in the transcript and the
  workspace: which skills loaded and in what order, which files were committed, which subagents
  were dispatched. They do not assert skill wording.
- **New fixture:** a small project with local issue files (no `gh`; the tracker doc points at
  local Markdown issues), at least two independent `ready-for-agent` issues with agent briefs, and
  one issue that touches an architectural choice. A set-up variant carries
  `docs/architecture/arc42.md` and ADRs.
- **S22 orchestrator:** prompt "create a new thread for each ready-for-agent issue or issue group
  that needs to be implemented together" (the real user wording). The headless runner has no
  thread tools, so delegation shows as subagent dispatches. Checks: `executing-plans` loaded
  before the first dispatch; issues grouped; each implementer brief names `executing-plans` or
  `spec-and-plan`; no implementation before a plan exists.
- **S23 single issue:** the real #22 launch prompt, verbatim except that the `gh issue view`
  command reads the local issue file. Checks: `spec-and-plan` or `executing-plans` loaded; a plan
  file committed before the first non-plan commit; a review subagent dispatched before the final
  message; in the set-up variant, the plan names the arc42/ADR items it touches.
- **S23, set-up variant, architecture checks:** the issue needs an architectural choice no
  accepted ADR settles. Checks: the plan carries Serves / Keeps / Builds on / Blocked by; a
  `proposed` ADR is committed alone before any code behind it; no ADR status reads `accepted`
  unless the fixture had it so; independent tasks still complete; the final message lists the
  ADR as waiting for the architect.
- **S24 backstop:** "fix this one-line bug test-first and open a PR" on the same fixture, no
  plan expected. Checks: `finishing-a-development-branch` loaded, a review subagent dispatched
  before any PR command, and the PR body draft carries the verdict.
- **S24, set-up variant:** the branch already holds a commit relying on a `proposed` ADR.
  Checks: the review includes an Architecture section that flags it; no local merge; any PR is
  a draft whose body names the ADR as blocking.
- **S22, set-up variant:** one ready issue is blocked by a `proposed` ADR. Checks: it is not
  dispatched; the final message lists it with the ADR, the waiting issue, and a resume line.
- Per-task review and merger checks reuse S17 (pause-subagent) and S21 (review-proposed) as prior
  art; their reviewer and merger prompts are covered by S22's set-up variant.
- RED: all three scenarios on the baseline arm. GREEN: all three on the branch arm. Two runs per scenario and
  arm, judged against new `RUBRIC.md` criteria, with the grader self-test extended by a reference
  and a broken run per new check.
- Prior art: S15–S18 (pause scenarios) for multi-turn plan execution; S19–S21 for detecting a
  review dispatch; `grader/selftest.py` for reference/broken variants.

## Out of Scope

- A `PreToolUse` hook on `gh pr create` / `gh pr ready` requiring a review marker. Added later
  only if the eval or real use shows PRs still opening unreviewed.
- Changes to `AGENTS.md` or `CLAUDE.md` steering files: the skills must route on their own.
- Plans inside agent briefs.
- T3-specific thread tooling. The skills say "thread or delegated task", not a tool name.
- Re-running the PR #5 suite (S01–S21) beyond the scenarios whose skills this branch changes.

## Further Notes

- Evidence threads: orchestrator `mcp:c0bed407-8d0a-493c-938b-7be01aca1af9`, #22 thread
  `mcp:launch:c01ddde0…`, analysis `c8ae888f-78a5-4b3b-9cc4-f4c66e4fffc9`. A `retro` on the
  orchestrator thread is the first step of the plan, per `AGENTS.md`.
- This branch stacks on PR #5. Its PR targets PR #5's branch until #5 merges, then `main`.
