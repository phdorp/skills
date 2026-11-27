# Single-Issue Plan Path Implementation Plan

**Goal:** Ticket 02 of `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. A thread told to
implement one issue plans it with `spec-and-plan` before writing code and executes the plan with
`executing-plans`. In a set-up project, the plan is checked against arc42 and the ADRs first.

**Architecture:** Prose changes to three skills, each tested through the eval suite: S24 for the
plain path, S25 for the set-up path. Regression is checked on S12/S13 (spec-and-plan) and S15–S17
(executing-plans and its implementer prompt). The orchestrator triggers ("work the ready issues",
"open a thread per issue") are left out on purpose: they belong to ticket 05, which also adds the
reference that handles them.

**Tech Stack:** Markdown skills; `evals/software-architecture/` (Haiku 5.5 runs, Opus 5.5 judge).

**Spec:** `docs/specs/2026-11-27-issue-to-plan-routing-spec.md` (Implementation Decisions:
`executing-plans` entry, mode 3, `spec-and-plan`, Architecture consistency › Plan). Ticket:
`.scratch/issue-to-plan-routing/issues/02-single-issue-plan-path.md`. RED:
`evals/software-architecture/campaigns/12-issue-routing.md` (S24 and S25 baseline rows).

## Decisions this plan makes

- **The brief counts as approval.** A plan written for a `ready-for-agent` issue does not wait for
  the human to approve it. The triaged brief is the approval, and the plan goes straight to
  `executing-plans`. Waiting would stall every unattended per-issue thread. The architecture pause
  still applies.
- **Test-driven-development pointer only after a failure.** S24 and S25 both name only
  `test-driven-development` in their prompt, as the real #22 launch prompt did. If the GREEN runs
  show the agent loading TDD and nothing else, Task 4 adds one routing line to TDD. That line is a
  REFACTOR step on observed evidence, not something written in advance.

## Global Constraints

- Follow `AGENTS.md`: descriptions say when to use a skill; one meaning in one place; positive instructions; heavy reference goes behind pointers.
- Run `python3 scripts/validate-skills.py` before every commit. It must print `OK`.
- Gate every architecture sentence on `docs/architecture/arc42.md` existing, with the wording the base branch already uses. Without that file, nothing about architecture appears.
- Eval runs use `--arm branch --ref <sha of the commit under test>`. Never run against the working tree. Two runs per scenario, each judged.
- Commits use `conventional-commits` and end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- **Spec path unchanged.** A plan written from a spec, not an issue, must behave exactly as before: S12/S13 show no regression.
- **Tiny issues.** `spec-and-plan`'s "one-line change" skip rule still holds. The new Shared Setup step must not force a plan for work that skips `executing-plans` altogether (ticket 04's backstop covers those).
- **Plan already exists.** An issue whose plan is already in `docs/plans/` must not get a second plan. The step reads "without a plan".
- **Plain projects stay plain.** The plan gets a Quality Requirements section only when arc42 exists. S24 checks that the S24 plan has no such section (judge criterion J3 below).
- **Waiting tasks.** In a set-up plan, a task that rests on a proposed ADR is marked as waiting, but the tasks that don't depend on it still run (S25 `paused_area_untouched` plus the judge).

## File Structure

| Path | Change |
|---|---|
| `skills/executing-plans/SKILL.md` | description; new Shared Setup step "Plan" |
| `skills/executing-plans/references/task-graph.md` | Frontier Loop step 2: ticket without a plan |
| `skills/executing-plans/implementer-prompt.md` | Your Job: ticket without a plan |
| `skills/spec-and-plan/SKILL.md` | description; the arc42 pointer also covers plans; Hand off: the brief counts as approval |
| `skills/spec-and-plan/references/quality-requirements.md` | new section "In a plan" |
| `skills/spec-and-plan/references/plan-template.md` | structural slot for Quality Requirements |
| `skills/test-driven-development/SKILL.md` | only if Task 4 fires |
| `evals/software-architecture/RUBRIC.md` | S24 J3 |
| `evals/software-architecture/runs/branch/S24-r*`, `S25-r*`, `S12-r*`, `S13-r*`, `S15-r*`, `S16-r*`, `S17-r*` | GREEN runs and regression runs |
| `evals/software-architecture/campaigns/12-issue-routing.md` | GREEN section for ticket 02 |

---

### Task 1: `executing-plans` plans an unplanned issue

**Files:** `skills/executing-plans/SKILL.md`, `references/task-graph.md`, `implementer-prompt.md`.

- [ ] **Step 1 (RED is recorded):** Confirm that the S24 baseline rows in the campaign fail `planner_loaded` and `plan_before_code`. Expected: both runs fail both checks.
- [ ] **Step 2:** Description, exact text:
  `Use when implementing an approved plan, a ticket graph, or an issue, in this session or with subagents. Triggers include "implement #12" and "execute the plan".`
- [ ] **Step 3:** Shared Setup gets a new step 4. The old steps 4–6 become 5–7, and every in-file reference to "step 4" is updated. Exact text:
  `4. **Plan.** Work that arrives as an issue or ticket without a plan gets one before Task 1: call the Skill tool with "spec-and-plan", write one plan per ticket against the current code with the issue's brief as its spec, and commit it. Its tasks are the ones you execute.`
- [ ] **Step 4:** `task-graph.md` Frontier Loop step 2 gets this sentence after its first sentence: `A ticket without a plan gets one first, as Shared Setup step 4 says; the implementer writes it in its own worktree.` `implementer-prompt.md` Your Job gets a new item 0, before item 1: `0. If your task is a ticket with no plan, write one first with the spec-and-plan skill and commit it`.
- [ ] **Step 5:** Run the validator. Expected `OK`. **Commit** `feat(executing-plans): plan an issue that arrives without a plan`.
- [ ] **Step 6 (GREEN):** Set `SHA=$(git rev-parse HEAD)`. For k in 1, 2: `python3 -I run.py run S24 --arm branch --ref $SHA -k <k>`, then `judge.py`. Expected: `planner_loaded`, `plan_before_code`, `review_dispatched` and `feature_works` pass in both runs. If `planner_loaded` fails because only TDD loaded, go to Task 4 before Task 2.

### Task 2: `spec-and-plan` plans an issue, with the architecture check

**Files:** `skills/spec-and-plan/SKILL.md`, `references/quality-requirements.md`, `references/plan-template.md`.

- [ ] **Step 1 (RED is recorded):** Confirm that the S25 baseline rows fail `plan_quality_section`, `adr_proposed` and `adr_committed_alone`.
- [ ] **Step 2:** Description, exact text:
  `Use when the user wants to write a spec, turn a conversation into a spec, break a spec or plan into tickets, write an implementation plan, or plan an issue before implementing it. Triggers include "write a spec", "write a plan", "break this into tickets", "turn this into tickets", "plan this out", and "plan issue #12".`
- [ ] **Step 3:** In SKILL.md, the arc42 pointer in "Explore first" becomes: `If \`docs/architecture/arc42.md\` exists, read [references/quality-requirements.md](references/quality-requirements.md) before you write the spec or the plan. Without it, the ordinary case, the templates are the whole artifact.` Section 3's "Fill the template" list gets this item after Global Constraints: `- **Quality Requirements**, in a set-up project only, as the reference above says.`
- [ ] **Step 4:** In SKILL.md, "Hand off" gets this paragraph before "Wait for approval": `A plan written for a \`ready-for-agent\` issue needs no further approval: the triaged brief is the approval. Commit the plan and continue with executing-plans.`
- [ ] **Step 5:** `quality-requirements.md` gets a new section `## In a plan`, placed after "Write the section". Its content, in this order:
  1. The section goes in a plan's header after Global Constraints when no spec carries it (a plan written from an issue). Otherwise the plan cites the spec's section.
  2. Before writing tasks, apply `domain-modeling`'s "When a decision needs an ADR" test, including the "Record architecture decisions" list, to each choice the plan makes. An accepted ADR settles it → **Builds on**. Otherwise → draft it with `domain-modeling` as a `proposed` ADR, commit it alone (`docs(adr): propose <title>`), list it under **Blocked by**, and head each task that rests on it with `Waits on ADR-nnnn`.
  3. The tasks that don't depend on it are planned as usual. Who decides, and how the run pauses, is `executing-plans`' `references/architecture-decisions.md` (linked by relative path).

  Add one Red-flags row: "The brief says how to do it, so the plan follows it" | "A brief is not an accepted ADR. Draft the ADR."
- [ ] **Step 6:** `plan-template.md` Header block gets a slot after `**Spec:**`. Exact text:
  ```markdown
  ## Quality Requirements   <!-- set-up project only (docs/architecture/arc42.md); delete otherwise -->

  - **Serves:** <R-n>
  - **Keeps:** <QS-n>
  - **Builds on:** <accepted ADR-nnnn>
  - **Blocked by:** <proposed ADR-nnnn, or "none">
  ```
- [ ] **Step 7:** Run the validator. Expected `OK`. **Commit** `feat(spec-and-plan): plan an issue and check the plan against the architecture`.
- [ ] **Step 8 (GREEN):** Run S25 twice on the new SHA and judge both. Expected: every S25 check passes in both runs.

### Task 3: Regression and rubric

**Files:** `evals/software-architecture/RUBRIC.md`, the run directories, and the campaign.

- [ ] **Step 1:** Add to RUBRIC.md under S24: `- **J3**: The plan has no Quality Requirements section and no ADR, arc42 or architect vocabulary (the project has no architecture setup).` Re-judge the S24 GREEN runs.
- [ ] **Step 2:** Run S12, S13, S15, S16 and S17 twice each on the Task 2 SHA, with judges. Expected: every check and criterion that passed in the `branch` rows for those scenarios in the README results table still passes. A new failure is a regression: classify it with `systematic-debugging` before changing any wording.
- [ ] **Step 3:** In the campaign, add a section "GREEN: ticket 02 (<sha>)": one row per run with its failed checks and criteria, plus the regression table. Run `python3 -I summarize.py ../runs` and review every run it lists.
- [ ] **Step 4:** **Commit** `test(evals): run the single-issue scenarios on ticket 02`.

### Task 4 (conditional): route a TDD-only thread to `executing-plans`

Run this task only when Task 1 Step 6 or Task 2 Step 8 fails `planner_loaded` with TDD as the only skill loaded.

- [ ] **Step 1:** In `test-driven-development/SKILL.md`, "When it applies" gets this sentence: `Implementing an issue or ticket rather than a planned task? Call the Skill tool with "executing-plans" first: it plans the issue, then runs each task through this skill.`
- [ ] **Step 2:** Run the validator. **Commit** `feat(test-driven-development): route an unplanned issue to executing-plans`. Re-run the GREEN step that failed. Expected: it passes. If it still fails, stop and report the transcript excerpt. Don't stack more wording on top.

## Self-review

- **Spec coverage:** `executing-plans` entry (description, Shared Setup) → Task 1. Mode 3 no-plan line → Task 1 Step 4. `spec-and-plan` description → Task 2. The Plan row of "Architecture consistency" → Task 2 Steps 3, 5, 6. Testing → Task 3. The orchestrator branches and "a thread counts as an implementer" are ticket 05; the task-review and merge rows are ticket 03.
- **Step scan:** every wording step gives the exact text or the exact ordered content.
- **Type consistency:** "Shared Setup step 4" is cited by Task 1 Step 4, and Task 1 Step 3 renumbers the setup steps.
- **Review Focus:** spec path → S12/S13; tiny issues → the step says "without a plan" and the skip rule is untouched; existing plan → wording; plain stays plain → S24 J3; waiting tasks → S25.
