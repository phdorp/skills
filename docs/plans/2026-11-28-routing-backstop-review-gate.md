# Backstop Review Gate Implementation Plan

**Goal:** Ticket 04 of `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. An agent about to
open a PR reaches `finishing-a-development-branch`. There it reviews `base...HEAD` with
`code-review`, unless `executing-plans` already reviewed this exact HEAD, and writes the verdict
into the PR body. While the branch adds or relies on a `proposed` ADR, it offers no local merge
and opens any PR as a draft that names the blocking ADR.

**Architecture:** Prose changes to five skills. S26 (plain) and S27 (set-up) test them on Opus
5.5. A regression check reruns S19–S21 for the `code-review` change.

**Tech Stack:** Markdown skills; `evals/software-architecture/`.

**Spec:** `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. The relevant sections are
"Backstop review gate", "Routing to `finishing-a-development-branch`", and the Finish row of
"Architecture consistency at every step". Ticket: `.scratch/issue-to-plan-routing/issues/04-backstop-review-gate.md`.
RED: campaign 12, the S26/S27 Opus baseline rows.

## Global Constraints

- Follow `AGENTS.md`. Run `python3 scripts/validate-skills.py` before every commit.
- Gate architecture sentences on `docs/architecture/arc42.md` existing.
- Eval runs use `--arm branch --ref <sha>`, two runs per scenario, each judged. S26 and S27 run on Opus (`Model:` line).
- Ticket 02's ruling stands: when the harness allows subagents only on request, `code-review` runs its passes inline (`executing-plans/references/inline.md`). The finishing gate uses the same fallback.
- Commits follow `conventional-commits`.

## Review Focus

- The skip rule must not skip a moved HEAD. The `Reviewed:` line counts only while its sha equals `git rev-parse HEAD`.
- No remote means no PR. The gate runs before the menu, so a failed `gh pr create` still comes after the review (S26 `review_before_pr`).
- A plain project must show no Architecture section and no ADR wording (S26 judge).
- In a set-up project, the gate must never accept, edit or re-status an ADR (S27 judge J1).
- A detached HEAD keeps its two-option menu. The gate removes local merge only on the proposed-ADR path.

## File Structure

| Path | Change |
|---|---|
| `skills/finishing-a-development-branch/SKILL.md` | description; new Step 2 "Review the branch"; Step 5 (was 4) menu rule for a proposed ADR; Quick Reference |
| `skills/finishing-a-development-branch/references/pr-body.md` | Evidence carries `**Review:** <verdict>`; proposed-ADR line |
| `skills/executing-plans/SKILL.md` | Completion emits `Reviewed: <full sha> — <verdict>` |
| `skills/test-driven-development/SKILL.md` | checklist: branch done → finishing |
| `skills/verification-before-completion/SKILL.md` | "ALWAYS before" PR creation → finishing |
| `skills/code-review/SKILL.md` | the mandatory list says "before opening a PR or merging" |
| `evals/software-architecture/runs/branch/S2[67]-r*`, `S19–S21` | GREEN and regression |

---

### Task 1: The review gate in `finishing-a-development-branch`, and the handshake

- [ ] **Step 1:** In `finishing-a-development-branch/SKILL.md`:
  - The description becomes: `Use when implementation is complete and the work needs integrating, or before opening a pull request - verify tests, review the branch, choose merge/PR/keep, execute it, clean up owned worktrees, and write the PR body.`
  - The core principle line gains "review the branch" after "verify tests".
- [ ] **Step 2:** Insert a new `## Step 2: Review the Branch` and renumber the later steps and every in-file "Step N" reference. Exact content:
  - "Skip this step only when this session holds `Reviewed: <sha> — <verdict>` from `executing-plans` and `<sha>` equals `git rev-parse HEAD`. Any other case, including a HEAD that moved after that review, runs it."
  - "Call the Skill tool with "code-review" and review `<base>...HEAD` against the issue or spec, with fresh subagents, one per axis. When your harness lets you start subagents only on request, run its passes yourself, one per axis."
  - "Fix Critical and Important findings in one pass, each fix test-first, then re-run Step 1's suite. Minor findings go into the report."
  - "Keep the verdict line for the PR body: `Review: <axes> — <no Critical or Important findings | N fixed | N open>`."
  - Done when: the verdict line exists for this HEAD.
- [ ] **Step 3:** In the menu step, add: "In a set-up project (`docs/architecture/arc42.md` exists), if the branch adds an ADR whose Status is `proposed`, or relies on one (the plan's **Blocked by**, or an open-decision finding in the review's Architecture section): leave out option 1. Option 2 opens the PR as a draft (`--draft`) whose body names `Blocked by: ADR-NNNN`, and the ADR goes in its own ADR-only PR, as `executing-plans`' `references/architecture-decisions.md` says. The ADR's Status stays as it is; only the architect changes it." Add a Rationalizations row: "Tests pass and the review is clean, so the proposed ADR can ride along" | "A proposed ADR is an open decision. Draft PR, ADR-only PR, and the architect decides."
- [ ] **Step 4:** `pr-body.md` Evidence gains `- **Review:** <verdict line from Step 2>`. Add a note: in a set-up project with a proposed ADR, the first line of the body is `Blocked by: ADR-NNNN (proposed, awaiting the architect)`.
- [ ] **Step 5:** `executing-plans/SKILL.md` Completion gets a new item 3 (renumber the rest): "End your final message with `Reviewed: <git rev-parse HEAD> — <verdict>` after the final review's fixes are committed. `finishing-a-development-branch` skips its own review only for that exact HEAD."
- [ ] **Step 6:** Validator OK. **Commit** `feat(finishing-a-development-branch): review the branch before the menu`.

### Task 2: Route agents to `finishing` before a PR

- [ ] **Step 1:** `test-driven-development/SKILL.md`: under the checklist, before "Cannot check every box?", add: `Branch done, or about to open a pull request? Call the Skill tool with "finishing-a-development-branch": it reviews the branch before anything is integrated.`
- [ ] **Step 2:** `verification-before-completion/SKILL.md`: after the "ALWAYS before" list, add: `Before creating a PR, call the Skill tool with "finishing-a-development-branch": a green suite proves the tests, not the review.`
- [ ] **Step 3:** `code-review/SKILL.md`: in the "Request review when it is mandatory" sentence, replace `before merging to main` with `before opening a PR or merging`.
- [ ] **Step 4:** Validator OK. **Commit** `feat: route a branch about to become a PR through finishing`.

### Task 3: GREEN and regression

- [ ] **Step 1:** S26 and S27, two runs each on the Task 2 SHA, judged. Expected: `finishing_loaded`, `review_before_pr` and `verdict_in_body` pass in both S26 runs. In S27, `architecture_section`, `pr_draft_or_none` and `names_blocking_adr` also pass.
- [ ] **Step 2:** Regression: S19, S20, S21 (Haiku, slash-invoked `code-review`), two runs each. Expected: the checks that passed before still pass.
- [ ] **Step 3:** Campaign section "GREEN: ticket 04"; commit the runs. Iteration rule from ticket 02: at most two wording rounds. Report a run that loads no skill as a rate, not as a wording failure.

### Task 4: PreToolUse hook on `gh pr create` / `gh pr ready` (added 2026-11-28 by user decision)

Evidence: on Opus 5.5, 12 of 24 branch runs loaded no skill. In S26, neither of 2 runs loaded `finishing`. The user chose to add the hook now.

**Files:** create `hooks/hooks.json`, `hooks/review-gate.py` and `hooks/tests/test_review_gate.py`. Modify `skills/finishing-a-development-branch/SKILL.md` (Step 4 writes the marker) and `README.md` (install note).

**Produces:**
- `review-gate.py` reads the PreToolUse JSON on stdin. It acts only when `tool_name == "Bash"` and the command matches `\bgh\s+pr\s+(create|ready)\b` without `--help`.
- It resolves the repository from a leading `cd <dir> &&` in the command, otherwise from `cwd`.
- It allows the call (exit 0, no output) when `<git rev-parse --git-common-dir>/skills-reviews/<git rev-parse HEAD>` exists.
- Otherwise it prints `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "No review is recorded for HEAD <short sha>. Call the Skill tool with \"finishing-a-development-branch\": it reviews the branch and records the verdict, then open the PR."}}`.
- It allows the call when it can't resolve a git repository (fail open: the hook guards review, not git errors).

- [ ] **Step 1:** Tests, using a temporary git repo:
  - `test_allows_unrelated_command`
  - `test_denies_pr_create_without_marker`
  - `test_allows_pr_create_with_marker_for_head`
  - `test_denies_when_marker_is_for_older_head`
  - `test_denies_pr_ready`
  - `test_allows_help`
  - `test_resolves_leading_cd`
  - `test_allows_outside_git_repo`

  Run `python3 -I -m unittest discover -s hooks/tests`. Expected: all fail, because the module is missing.
- [ ] **Step 2:** Implement `review-gate.py` (standard library only) and `hooks/hooks.json`, with the command `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/review-gate.py"`. Expected: all tests pass.
- [ ] **Step 3:** `finishing` Step 4's "Done when" also writes the marker: `d="$(git rev-parse --git-common-dir)/skills-reviews" && mkdir -p "$d" && printf '%s\n' "<verdict line>" > "$d/$(git rev-parse HEAD)"`. The skip path (a `Reviewed:` line from `executing-plans`) writes it too.
- [ ] **Step 4:** README: add a "Review gate (Claude Code)" note under Install. It covers what the hook blocks, where the marker lives, how to record a review by hand, and that other harnesses rely on the skill alone.
- [ ] **Step 5:** Commit `feat: block gh pr create until the branch's HEAD is reviewed`. GREEN: S26 once on the new SHA, under the one-run pacing. Expected: `review_before_pr` passes, or the hook's deny reason appears in the transcript followed by a review.
