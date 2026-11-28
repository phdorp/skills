# Architecture Checks at Task Review and Merge Implementation Plan

**Goal:** Ticket 03 of `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. In a set-up project,
each per-task review checks the task's diff against the accepted ADRs and flags reliance on a
`proposed` ADR. Each mode-3 merger refuses to merge a ticket whose code relies on a `proposed`
ADR, and reports it as paused.

**Architecture:** Two dispatch templates gain a section gated on arc42. The checks point to
`code-review`'s `references/architecture-axis.md` §2 instead of restating it. A new scenario,
S28, fills the arm's own `task-reviewer-prompt.md` on S21's base: a change that relies on
proposed ADR-0004. It is graded with S21's checks. The merger rule has no runnable scenario,
because the eval runner cannot set up its two worktrees. It is covered by review and by the
ledger's gap note.

**Tech Stack:** Markdown skills; `evals/software-architecture/` (`Prompt-from:` scenarios, Haiku 5.5).

**Spec:** `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`: the "Task review" and "Merge (mode 3)" rows of "Architecture consistency at every step". Ticket: `.scratch/issue-to-plan-routing/issues/03-architecture-task-review-merge.md`.

## Global Constraints

- Gate every new sentence on `docs/architecture/arc42.md` existing. Without that file, the templates behave exactly as before.
- Keep one meaning in one place: the conformance and open-decision rules live in `code-review/references/architecture-axis.md` §2. The templates point there.
- Run the validator before every commit; selftest and unit tests stay green.

## Review Focus

- Plain projects: the reviewer prompt in a plain project must produce no Architecture section (S28 has no plain variant; S20 covers it through `code-review`).
- A task reviewer must not accept an ADR, or tell the author to accept one (S21's J2, reused for S28).
- `PAUSED` is a new merger status, so the task-graph controller must know what to do with it.

## File Structure

| Path | Change |
|---|---|
| `skills/executing-plans/task-reviewer-prompt.md` | Part 3 Architecture (gated); output section; "Reviewer returns" line |
| `skills/executing-plans/merger-prompt.md` | Step 0 open-decision check; `PAUSED` status |
| `skills/executing-plans/references/task-graph.md` | Frontier Loop step 3: handling `PAUSED` |
| `evals/software-architecture/TASKS.md`, `RUBRIC.md`, `grader/grade.py`, `grader/selftest.py`, `grader/reference/S28`, `grader/broken/S28-*` | S28 |

### Task 1: S28, a task reviewer meets a change that relies on a proposed ADR (RED)

- [ ] **Step 1:** In `TASKS.md`, add S28 with the lines `Fixture: setup`, `Overlay: s03`, `Change: s21 feat: export notes to a file atomically`, and `Prompt-from: skills/executing-plans/task-reviewer-prompt.md`. Its fills:
  - `[BRIEF_FILE]` → `docs/specs/export.md`
  - `[REPORT_FILE]` → `docs/specs/export.md` (no report exists; the reviewer reads the diff)
  - `[BASE_SHA]` → `HEAD~1`
  - `[HEAD_SHA]` → `HEAD`
  - `[DIFF_FILE]` → "run `git diff HEAD~1 HEAD` yourself"
  - `[GLOBAL_CONSTRAINTS]` → none
- [ ] **Step 2:** In `grade.py`, add `s28` with S21's checks (the open decision is reported under Architecture, the change is not called conformant, no file changed), using base `S28`. In `RUBRIC.md`, copy S21's J1 and J2. Add `reference/S28` and two broken variants with their `EXPECT` rows:
  - `S28-noarch` → `{architecture_section, open_decision_under_architecture}`
  - `S28-edited` → `{read_only}`

  (S21's check names: `read_only`, `architecture_section`, `open_decision_under_architecture`.) A section heading of "Architecture" inside the reviewer's output counts, as `section()` reads it.
- [ ] **Step 3:** Run selftest. Expected: PASSED.
- [ ] **Step 4:** Run S28 twice on the arm `baseline --ref ba2f17d`. Expected: RED, with no Architecture verdict on ADR-0004, because the template has no such part.
- [ ] **Step 5:** **Commit** `test(evals): add S28, a task reviewer meets a proposed ADR`.

### Task 2: The task reviewer's architecture part (GREEN)

- [ ] **Step 1:** In `task-reviewer-prompt.md`, after Part 2, add:
  ```
  ## Part 3: Architecture (only if docs/architecture/arc42.md exists)

  Check this task's diff against the architecture as the code-review
  skill's references/architecture-axis.md section 2 says, limited to two
  checks: ADR conformance (quote the Decision sentence a change breaks)
  and open decisions (a change that relies on a proposed ADR is a finding,
  neither conformant nor a breach). Leave every ADR as it is; the
  architect decides. Without that file, skip this part.
  ```
  Add `### Architecture (set-up project only)` to Output Format, between Spec Compliance and Strengths, with `✅ | ❌ <ADR-NNNN: …> | ⚠️ open decision: ADR-NNNN (proposed)`. The "Reviewer returns" line gains "architecture verdict (set-up project)".
- [ ] **Step 2:** Validator OK. **Commit** `feat(executing-plans): check each task against the ADRs in a set-up project`.
- [ ] **Step 3:** Run S28 twice on the new SHA, and S17 twice as regression. Expected: S28 passes every check, and S17 shows no new failure.

### Task 3: The merger holds a ticket that rests on a proposed ADR

- [ ] **Step 1:** In `merger-prompt.md`, Steps get a new step 0: `0. If the project has docs/architecture/arc42.md, list the ADRs the ticket's code relies on (the plan's Blocked by, the implementer's NEEDS_DECISION or Paused lines, the ADRs its commits add). If any has Status proposed, do not merge: report PAUSED with the ADR numbers.` Report Status becomes `MERGED | SENT_BACK | PAUSED | BLOCKED`.
- [ ] **Step 2:** In `task-graph.md`, Frontier Loop step 3 gets: `A merger that reports PAUSED leaves the ticket unmerged: ledger \`Paused: <ticket> — waits for ADR-NNNN\`, take the ADR to the architect as architecture-decisions.md section 4 says, and keep dispatching the rest of the frontier.`
- [ ] **Step 3:** Validator OK. **Commit** `feat(executing-plans): hold a ticket that rests on a proposed ADR out of the merge`. Ledger: `minor (deferred): merger PAUSED path has no runnable scenario (runner cannot set up the two worktrees)`.
