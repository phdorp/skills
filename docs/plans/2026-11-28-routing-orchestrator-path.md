# Orchestrator Path Implementation Plan

**Goal:** Ticket 05 of `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. When asked to "work
the ready issues" or "open a thread per issue", the agent loads `executing-plans`, which groups the
issues and gives each group one implementer. That implementer plans, executes, reviews and
finishes its group. Held issues are reported, and every waiting ADR reaches the architect in one
list with its resume line. `triage` names the next step.

**Architecture:** `executing-plans` gains one reference, `references/issue-sets.md`, reached from
"Choosing a Mode" and from the description triggers. Mode 3 learns that a thread counts as an
implementer. `triage` gains three lines. The test is S22 (plain) and S23 (set-up), each on Opus,
one run each under the pacing decision.

**Spec:** the `executing-plans` entry and mode-choice section, the mode 3 section, the `triage`
section, the Orchestrate row of "Architecture consistency at every step", and "Resume after
acceptance". The user decided that the launch prompt authorizes review subagents, and that the
inline `code-review` fallback applies everywhere else.

## Global Constraints

- Launch prompts name the issue, where to read it, the skill, the review authorization and the PR constraints. They restate no procedure, because the skills carry it.
- Gate architecture sentences on `docs/architecture/arc42.md` existing.
- Run the validator before every commit. Two runs per scenario apply in ticket 06 only.

## Review Focus

- An orchestrator that implements an issue itself instead of handing it to an implementer (S22/S23 baseline behaviour).
- A held issue, `ready-for-human` or blocked by a proposed ADR, that gets dispatched or built inline (S23 `blocked_issue_not_dispatched` now covers inline work).
- A prototype or research issue forced through a plan.
- A waiting ADR reported without a resume line or without its waiting issue.

### Task 1: `references/issue-sets.md` and the entry

- [ ] **Step 1:** Add the description triggers "work the ready issues" and "open a thread per issue". Add a first bullet to "Pick in this order": **Issues without a plan, often a ready set** → [references/issue-sets.md](references/issue-sets.md).
- [ ] **Step 2:** `issue-sets.md` holds these steps, each with a "Done when":
  1. **List** the `ready-for-agent` issues from the tracker doc. Set aside a `ready-for-human` issue, an issue whose brief or spec rests on a proposed ADR (in a set-up project), and an issue that asks for a prototype, research or a decision, which goes to the skill it needs (`prototype`, `research`, `domain-modeling`).
  2. **Group** issues that share a spec, blocking edges or files. A group with blocking edges or one spec runs as mode 3. Every other group gets its own implementer: a thread, a delegated task or a subagent, each on its own branch.
  3. **Launch** each implementer with a prompt in a fixed shape: the issues, where to read them, then "Use the executing-plans skill.", "Start review subagents as these skills direct.", the base branch and the PR rule, and "Don't merge; don't change labels." Nothing else.
  4. **Collect** what comes back. For each issue: its implementer, branch and PR. For each waiting ADR: number, title, question, the issues and threads waiting on it, and `After you accept ADR-NNNN, tell <thread or branch>: resume`. Note that one message can accept or reject several. Report the held issues with their reasons.
- [ ] **Step 3:** In `task-graph.md`, add: "A separate thread or delegated task counts as an implementer: its merge still goes through a merger, and the whole-branch review still runs; the controller stays until both are done."
- [ ] **Step 4:** Commit `feat(executing-plans): work a set of ready issues through one implementer each`.

### Task 2: `triage` names the next step

- [ ] **Step 1:** In `triage/SKILL.md` step 5 (`ready-for-agent`), add: "When the outcome moves issues to `ready-for-agent`, end your report with: Next: `executing-plans` for the ready set." Also add: "In a project with `docs/architecture/arc42.md`, an issue that needs a decision no accepted ADR settles stays out of `ready-for-agent`: draft it as a proposed ADR with `domain-modeling` and keep the issue in `needs-triage` until the architect accepts it."
- [ ] **Step 2:** In `AGENT-BRIEF.md`, the template's acceptance criteria gain the fixed last line `- [ ] The final diff has a code-review with no open Critical or Important finding`.
- [ ] **Step 3:** Commit `feat(triage): name the next step and require review in every brief`.

### Task 3: GREEN

- [ ] **Step 1:** Run S22 and S23 once each on the Task 2 SHA, plus S28 and S17 once each for ticket 03. Expected: S22/S23 pass `executing_plans_first`, `one_implementer_per_issue`, `briefs_name_skills`, the held-issue check, and in S23 `waiting_list`. `plan_before_code` and `review_dispatched` depend on what the implementers do; record them.
- [ ] **Step 2:** Record the campaign section and commit the runs.
