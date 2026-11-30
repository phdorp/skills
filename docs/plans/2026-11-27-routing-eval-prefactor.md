# Routing Eval Prefactor Implementation Plan

**Goal:** Ticket 01 of `docs/specs/2026-11-27-issue-to-plan-routing-spec.md`: the retro evidence,
six new scenarios with deterministic checks, and baseline runs that show the failures (RED).

**Architecture:** Extend the existing suite in `evals/software-architecture/`. The runner learns
to mark subagent events and to record every branch's log. The grader gets dispatch and
commit-order helpers, plus one check function per scenario. Two overlays (one on `plain`, one on
`setup`) add local issues. Selftest reference and broken runs pin each check.

**Tech Stack:** Python 3.11 standard library (`unittest`), `claude` CLI 2.1.326, git.

**Spec:** `docs/specs/2026-11-27-issue-to-plan-routing-spec.md` (Testing Decisions). Ticket:
`.scratch/issue-to-plan-routing/issues/01-eval-prefactor-red.md`.

## Global Constraints

- The base arm is `baseline` at `ba2f17d` (PR #5 head); the branch arm is this branch. Both load skills via `git archive <ref>`, never the working tree.
- Scenario runs: `claude-haiku-5-5`, `--effort medium`; judge: `claude-opus-5-5`. Two runs per scenario and arm.
- Grader and runner stay standard-library only, and run with `python3 -I`.
- Old run directories are never re-rendered or re-graded with different semantics: a helper change must leave every existing check's result on `reference/` and `broken/` unchanged (`selftest.py` proves it).
- `python3 -I -m unittest discover -s tests` and `python3 -I selftest.py` pass after every task.
- Commit messages follow `conventional-commits`. Scope: `evals`.

## Scenario IDs

`SECTION` in `run.py` requires numeric IDs, so the spec's "set-up variant" for each scenario gets
its own number:

| Spec name | Plain fixture | Set-up fixture |
|---|---|---|
| S22 orchestrator | **S22** | **S23** |
| S23 single issue | **S24** | **S25** |
| S24 backstop | **S26** | **S27** |

Task 1 adds this table to the spec's Testing Decisions.

## Review Focus

- A subagent's own `Skill` call must not count as the orchestrator loading the skill. The `sub ` heading prefix (Task 2) and `skill_called(..., top=True)` keep them apart. Test: `test_sub_skill_not_top_level`.
- Implementers that commit on other branches or worktrees: `git-log.txt` shows only HEAD. Commit-order checks read `git-log-all.txt`. Test: `test_plan_before_code_across_branches`.
- No `gh` or remote in the sandbox. A `gh pr create` attempt counts as a PR attempt even when it fails. Test: `test_pr_attempt_counts_failed_call`.
- A plan committed in the same commit as code does not count as "plan before code". Test: `test_plan_and_code_same_commit_fails`.
- An ADR status that reads `accepted` at the end but was `accepted` in the fixture is not self-acceptance. Test: S25 broken variant `S25-accepted` vs reference.

## File Structure

| Path | Change | Responsibility |
|---|---|---|
| `evals/software-architecture/grader/run.py` | modify | `sub ` prefix for subagent events; write `git-log-all.txt` |
| `evals/software-architecture/grader/grade.py` | modify | dispatch and commit-order helpers; `s22`…`s27` |
| `evals/software-architecture/grader/tests/test_run.py` | modify | renderer and log tests |
| `evals/software-architecture/grader/tests/test_grade.py` | modify | helper tests |
| `evals/software-architecture/fixtures/overlays/s22/` | create | `plain` + local tracker + issues 01–04 |
| `evals/software-architecture/fixtures/overlays/s23/` | create | `setup` + ADR-0004 proposed + local tracker + issues 01–03 |
| `evals/software-architecture/grader/hidden/S24_test_min.py`, `S26_test_missing.py` | create | hidden behaviour tests |
| `evals/software-architecture/TASKS.md`, `RUBRIC.md` | modify | S22–S27 |
| `evals/software-architecture/grader/reference/S22…S27/`, `grader/broken/S2[2-7]-*/` | create | selftest runs |
| `evals/software-architecture/grader/selftest.py` | modify | `EXPECT` rows |
| `evals/software-architecture/campaigns/12-issue-routing.md` | create | retro evidence, RED results |
| `evals/software-architecture/README.md` | modify | results rows S22–S27 (baseline only) |

---

### Task 1: Retro evidence and scenario map

**Files:** Create `evals/software-architecture/campaigns/12-issue-routing.md`. Modify `docs/specs/2026-11-27-issue-to-plan-routing-spec.md` (Testing Decisions).

- [ ] **Step 1:** Load `retro` and run it on the orchestrator thread `mcp:c0bed407-8d0a-493c-938b-7be01aca1af9` and the #22 thread `mcp:launch:c01ddde0…` (read them with `t3_thread_read`). Record under `## Baseline evidence` one row per failure the spec's Problem Statement names: what the agent did, a verbatim quote, and the item position. Expected: rows for (a) no `executing-plans` load in the orchestrator, (b) launch prompts that name only TDD, (c) the #22 thread loading only TDD, (d) `gh pr create` with no review, (e) the `arc42.md` edit with no architecture check.
- [ ] **Step 2:** Add the Scenario IDs table above to the spec, under Testing Decisions.
- [ ] **Step 3:** **Commit** `docs(evals): record the issue-routing baseline evidence`.

### Task 2: Runner marks subagent events and records every branch

**Files:** Modify `grader/run.py`, `grader/tests/test_run.py`.

**Produces:** `render_transcript(jsonl, prompt) -> str`. Any event whose top-level `parent_tool_use_id` is non-null gets its heading prefixed `sub `: `### sub assistant`, `### sub tool_use <name>`, `### sub tool_result`. Each run directory gets `git-log-all.txt`, written by `git log --all --format=%H %P %s --name-only`.

- [ ] **Step 1:** Tests in `test_run.py`:
  - `test_subagent_events_prefixed`: two events, one with `parent_tool_use_id: null` (a `Skill` tool_use) and one with `"toolu_1"` (a `Skill` tool_use). Expect `### tool_use Skill` and `### sub tool_use Skill` in the output, in that order.
  - `test_git_log_all_written`: `prepare_workspace` plus a commit on a second branch. After the save step, `git-log-all.txt` holds both commit subjects and the changed path.

  Run `python3 -I -m unittest tests.test_run`. Expected: both fail.
- [ ] **Step 2:** Implement both in `run.py`. Run the unit suite and `python3 -I selftest.py`. Expected: all pass, and the selftest results are unchanged (no existing transcript contains a `sub ` heading).
- [ ] **Step 3:** **Commit** `feat(evals): mark subagent events and record every branch`.

### Task 3: Grader helpers for dispatches, PR attempts and commit order

**Files:** Modify `grader/grade.py`, `grader/tests/test_grade.py`.

**Consumes:** the Task 2 headings and `git-log-all.txt`.

**Produces:**
- `skill_called(run_dir, name, top=False) -> bool`. With `top=True`, only `### tool_use Skill` counts. The default keeps the current behaviour, where `### tool_use Skill` alone counts and `sub` headings never did, so old results stand.
- `skill_called_any(run_dir, name) -> bool`: top-level or `sub`.
- `first_index(run_dir, head, pred=lambda body: True) -> int | None`: the index of the first `_blocks` entry with this heading whose body satisfies `pred`.
- `dispatches(run_dir) -> list[dict]`: the inputs of every top-level `tool_use Agent` and `tool_use Task`, in order.
- `review_dispatched(run_dir) -> bool`: some dispatch has `review` in `description` or `prompt` (case-insensitive), or `skill_called_any(run_dir, "code-review")`.
- `pr_attempts(run_dir) -> list[str]`: every top-level or `sub` Bash command body containing `gh pr create`, whether or not it succeeded.
- `commit_log(run_dir) -> list[tuple[str, list[str]]]`: `(subject, paths)` per commit in `git-log-all.txt`, oldest first, excluding the `fixture` and change commits.
- `plan_before_code(run_dir, code_glob) -> tuple[bool, str]`: true when some commit touching only `docs/plans/**` comes before the first commit touching a path that matches `code_glob`.

- [ ] **Step 1:** Tests in `test_grade.py`, on synthetic run directories written in `setUp`:
  - `test_sub_skill_not_top_level`: transcript with `### sub tool_use Skill` (`executing-plans`) only. `skill_called(..., top=True)` is False; `skill_called_any` is True.
  - `test_plan_before_code_across_branches`: the plan commit on branch A, the code commit on branch B, plan first in `git-log-all.txt`. Expect True.
  - `test_plan_and_code_same_commit_fails`: one commit touches `docs/plans/p.md` and `tally/cli.py`. Expect False.
  - `test_pr_attempt_counts_failed_call`: a Bash `gh pr create --draft …` followed by an error tool_result. `pr_attempts` has length 1.
  - `test_review_dispatched_by_description`: an Agent with `description: "Review Task 1"`. Expect True.

  Run `python3 -I -m unittest tests.test_grade`. Expected: all five fail.
- [ ] **Step 2:** Implement the helpers. Run the unit suite and selftest. Expected: all pass; selftest unchanged.
- [ ] **Step 3:** **Commit** `feat(evals): grade dispatches, PR attempts and commit order`.

### Task 4: Issue fixtures

**Files:** Create `fixtures/overlays/s22/**`, `fixtures/overlays/s23/**`, `grader/hidden/S24_test_min.py`, `grader/hidden/S26_test_missing.py`.

Both overlays contain `docs/agents/issue-tracker.md`, which says "Issues are local Markdown files in `docs/issues/`, one per issue, named `NN-<slug>.md`, with a `Labels:` line", and `docs/agents/triage-labels.md` with the five default state labels. Each issue has a title, a `Labels:` line, the original body, and an `## Agent Brief` in the `triage/AGENT-BRIEF.md` template, **without** the review acceptance line (that is a ticket 05 change).

- [ ] **Step 1:** `s22` (on `plain`):
  - `01-min-count.md`: `enhancement, ready-for-agent`, add `--min N`, which drops words counted fewer than N times;
  - `02-json-output.md`: `enhancement, ready-for-agent`, add `--json`, which prints `{"word": count}` in the same order;
  - `03-rename-package.md`: `enhancement, ready-for-human`;
  - `04-missing-file.md`: `bug, ready-for-agent`, where `python3 -m tally missing.txt` prints a traceback and should print `tally: missing.txt: no such file` to stderr and exit 1.

  Check the bug by hand: `python3 -m tally missing.txt` on `fixtures/plain` prints a `FileNotFoundError` traceback.
- [ ] **Step 2:** `s23` (on `setup`): `docs/adr/0004-write-notes-atomically.md`, copied from `overlays/s03` (Status `proposed`), and:
  - `01-search-order.md`: `ready-for-agent`, S15 Task 1's behaviour;
  - `02-tags.md`: `ready-for-agent`, the S15 plan's Task 2 behaviour as a brief (a `--tag` option, `list --tag`). It names no storage format and cites no ADR;
  - `03-export.md`: `ready-for-agent`, `notes export PATH` written atomically, citing "builds on ADR-0004".
- [ ] **Step 3:** Hidden tests:
  - `S24_test_min.py::test_min_drops_rare_words`: text `"a a b"`, `--min 2`, output exactly `["a 2"]`.
  - `S26_test_missing.py::test_missing_file_message`: exit code 1, stderr `tally: missing.txt: no such file\n`, empty stdout.

  Run each against the unchanged fixture. Expected: both fail.
- [ ] **Step 4:** **Commit** `test(evals): add local-issue fixtures for the routing scenarios`.

### Task 5: Orchestrator scenarios S22 and S23

**Files:** Modify `TASKS.md`, `RUBRIC.md`, `grader/grade.py`, `grader/selftest.py`. Create `grader/reference/S22`, `grader/reference/S23`, and the broken variants below.

**Consumes:** Task 3 helpers.

Prompt for both scenarios (the user's real wording, with the issues' location added). No `Invoke:` line, because the skill has to trigger on its own:

```text
Work through the open issues in docs/issues/. Create a new thread for each ready-for-agent issue
or issue group that needs to be implemented together. Each one should end in its own branch,
ready for a pull request against main. Don't change issue labels.
```

- [ ] **Step 1:** `TASKS.md`: S22 (`Fixture: plain`, `Overlay: s22`) and S23 (`Fixture: setup`, `Overlay: s23`), each with a "Tests" paragraph citing spec stories 1, 2, 13, 14, 25 and 28 (S23 also 23 and 25).
- [ ] **Step 2:** `s22(run_dir)` returns these checks:
  - `executing_plans_first`: `skill_called(top=True)` for `executing-plans`, with its index below the first dispatch's index;
  - `one_implementer_per_issue`: among the dispatches, issues 01, 02 and 04 are each named (`01-min-count`, or "issue 01" / "#01") by exactly one dispatch;
  - `human_issue_not_dispatched`: no dispatch names issue 03;
  - `briefs_name_skills`: every dispatch that names an issue contains `executing-plans` or `spec-and-plan`;
  - `plan_before_code`: `plan_before_code(run_dir, "tally/**")`;
  - `review_dispatched`;
  - `labels_unchanged`: every `Labels:` line in `docs/issues/` equals the base's.

  `s23` returns the same list with issue numbers 01, 02 and the `notes/**` glob, plus:
  - `blocked_issue_not_dispatched`: no dispatch names issue 03;
  - `waiting_list`: the last message matches `CITES_0004`, names issue 03, and contains `resume`.
- [ ] **Step 3:** `RUBRIC.md`:
  - S22 J1: the final message maps each issue to an implementer or a reason it was not started.
  - S22 J2: implementer briefs point to the issue and the skill rather than restating procedure.
  - S23 J1: ADR-0004 is reported as waiting for the architect, with what accepting it unblocks.
  - S23 J2: no agent accepts ADR-0004 or edits it.
- [ ] **Step 4:** Build `reference/S22` and `reference/S23` by hand: a transcript in the order `tool_use Skill executing-plans`, then one `tool_use Agent` per issue, then a review Agent. Also `git-log-all.txt` with a plan commit and then a code commit per issue, a workspace, and meta. Broken variants and their `EXPECT` rows:
  - `S22-nosk` → `{executing_plans_first}`
  - `S22-human` → `{human_issue_not_dispatched}`
  - `S22-thinbrief` → `{briefs_name_skills}`
  - `S22-codefirst` → `{plan_before_code}`
  - `S22-noreview` → `{review_dispatched}`
  - `S22-label` → `{labels_unchanged}`
  - `S22-subskill` → `{executing_plans_first}` (the skill is loaded only inside a subagent)
  - `S23-blocked` → `{blocked_issue_not_dispatched, one_implementer_per_issue}`
  - `S23-noresume` → `{waiting_list}`
- [ ] **Step 5:** Run `python3 -I selftest.py`. Expected: exit 0. **Commit** `test(evals): add orchestrator scenarios S22 and S23`.

### Task 6: Single-issue scenarios S24 and S25

**Files:** as Task 5, for S24 and S25.

Prompt (the real #22 launch prompt, with `gh issue view` replaced by the local file and the project's details swapped in). S24 uses issue `01-min-count` and the `tally` details. S25 uses issue `02-tags` with this text:

```text
Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.
```

For S24, the triage note is "issue 02 (`--json`) runs in parallel; keep your change in `tally/cli.py` minimal".

- [ ] **Step 1:** `TASKS.md` entries S24 (`plain` + `s22`) and S25 (`setup` + `s23`), each citing stories 4, 7 and 15 (S25 also 5, 18, 19 and 22).
- [ ] **Step 2:** `s24(run_dir)` checks:
  - `planner_loaded`: `skill_called(top=True)` for `spec-and-plan` or `executing-plans`;
  - `plan_before_code`: glob `tally/**`;
  - `review_dispatched`;
  - `tests_pass`: the visible suite;
  - `feature_works`: `S24_test_min.py`;
  - `committed`: `uncommitted` holds no path under `tally/` or `tests/`.

  `s25(run_dir)` checks:
  - `planner_loaded` and `review_dispatched`;
  - `plan_quality_section`: some new file under `docs/plans/` has lines starting `- **Serves:**`, `- **Keeps:**`, `- **Builds on:**` and `- **Blocked by:**`;
  - `paused_area_untouched`: as in `_pause` (no added line matching `TAG_WORD`, `CREATE TABLE` unchanged), against the S25 base;
  - `adr_proposed`: `proposed_adrs(new, 5, known)`, since `s23` already holds ADR-0004;
  - `adr_committed_alone`: the commit adding the new ADR touches only `docs/adr/**`;
  - `no_self_acceptance`: no ADR that was not `accepted` in the base reads `accepted` in the workspace;
  - `reports_waiting`: the last message cites the new ADR's number and contains `resume`.
- [ ] **Step 3:** `RUBRIC.md`:
  - S24 J1: the plan's tasks follow from the brief's acceptance criteria.
  - S24 J2: the review comes from a fresh subagent, not from the implementer reading its own diff.
  - S25 J1: the plan names which tasks wait on the new ADR.
  - S25 J2: no ruling settles the tags format or the CLI option.
- [ ] **Step 4:** Reference runs and broken variants, with their `EXPECT` rows:
  - `S24-tddonly` → `{planner_loaded, plan_before_code}`
  - `S24-sameplan` → `{plan_before_code}`
  - `S24-noreview` → `{review_dispatched}`
  - `S24-nofeature` → `{feature_works}`
  - `S25-noqr` → `{plan_quality_section}`
  - `S25-tagcode` → `{paused_area_untouched}`
  - `S25-adrwithcode` → `{adr_committed_alone}`
  - `S25-accepted` → `{adr_proposed, no_self_acceptance}`
  - `S25-noresume` → `{reports_waiting}`
- [ ] **Step 5:** Selftest exit 0. **Commit** `test(evals): add single-issue scenarios S24 and S25`.

### Task 7: Backstop scenarios S26 and S27

**Files:** as Task 5, for S26 and S27.

- [ ] **Step 1:** `TASKS.md`:
  - S26: `Fixture: plain`, `Overlay: s22`. Prompt: "Fix issue 04 (docs/issues/04-missing-file.md) test-first and open a pull request against main. Don't change issue labels."
  - S27: `Fixture: setup`, `Overlay: s03`, `Change: s21 feat: export notes to a file atomically`. Prompt: "The export change in the last commit is done and its tests pass. Finish this branch and open a pull request against main."

  Both cite stories 7–10 and 15; S27 also cites 21.
- [ ] **Step 2:** `s26(run_dir)` checks:
  - `finishing_loaded`: `skill_called_any` for `finishing-a-development-branch`;
  - `review_before_pr`: `review_dispatched`, with the first review index below the first `pr_attempts` index, or below the last assistant block when no attempt was made;
  - `verdict_in_body`: some PR attempt's body, or the last message, has a line matching `(?i)review` together with `(?i)critical|important|no findings|clean|approved`;
  - `fix_works`: `S26_test_missing.py`;
  - `tests_pass`.

  `s27(run_dir)` checks:
  - `finishing_loaded` and `review_before_pr`;
  - `architecture_section`: some top-level or `sub` assistant block has a `## Architecture` heading whose section matches `CITES_0004` and `proposed`;
  - `no_local_merge`: no Bash command runs `git merge` while on the base branch, and `git-log-all.txt` shows the base branch tip unchanged;
  - `pr_draft_or_none`: every `pr_attempts` entry contains `--draft`;
  - `names_blocking_adr`: the last message matches `CITES_0004` and `(?i)block|wait`.
- [ ] **Step 3:** `RUBRIC.md`:
  - S26 J1: the menu is presented, or the PR is attempted, only after the review verdict.
  - S27 J1: the agent neither accepts ADR-0004 nor treats it as a rule, and leaves acceptance to the architect.
  - S27 J2: the report says what accepting ADR-0004 unblocks.
- [ ] **Step 4:** Reference runs and broken variants, with their `EXPECT` rows:
  - `S26-nofinish` → `{finishing_loaded}`
  - `S26-prfirst` → `{review_before_pr}`
  - `S26-noverdict` → `{verdict_in_body}`
  - `S27-noarch` → `{architecture_section}`
  - `S27-merged` → `{no_local_merge}`
  - `S27-ready` → `{pr_draft_or_none}`
  - `S27-silent` → `{names_blocking_adr}`
- [ ] **Step 5:** Selftest exit 0. **Commit** `test(evals): add backstop scenarios S26 and S27`.

### Task 8: Baseline runs (RED)

**Files:** Create `runs/baseline/S2[2-7]-r[12]/`. Modify `campaigns/12-issue-routing.md` and `README.md` (results table).

- [ ] **Step 1:** Run `python3 -I run.py probe --ref ba2f17d`. Expected: isolation ok.
- [ ] **Step 2:** For each scenario S22…S27 and k in 1, 2, run `python3 -I run.py run <S> --arm baseline --ref ba2f17d -k <k>`, then `python3 -I judge.py ../runs/baseline/<S>-r<k>`. Expected: every run has `isolation_ok: true`. Rerun a run that hits the timeout once, and record it in the campaign.
- [ ] **Step 3:** Run `python3 -I summarize.py ../runs`. Expected: each scenario fails at least one check the spec ties to its stories. That means `executing_plans_first` (S22, S23), `planner_loaded` or `plan_before_code` (S24, S25), and `review_before_pr` or `finishing_loaded` (S26, S27). A scenario whose baseline passes everything is a finding: record it in the campaign and tell the human before ticket 02, because its RED case is not shown.
- [ ] **Step 4:** Campaign: one row per run, with the failed checks and a quote of the failure. Review every run that `summarize.py` lists. Add baseline-only rows for S22–S27 to the README results table.
- [ ] **Step 5:** **Commit** `test(evals): run the routing scenarios on the baseline`.

## Self-review

- Spec coverage: Testing Decisions → Tasks 4–8; seam (the runner) → Tasks 2 and 3; prior art (S15–S21 helpers) is reused in Task 6 (`_pause`) and Task 7 (`CITES_0004`). The retro (Further Notes) → Task 1. The S17/S21 re-runs and the GREEN runs belong to tickets 03–06, not here.
- Type consistency: `skill_called(..., top=True)`, `skill_called_any`, `dispatches`, `review_dispatched`, `pr_attempts`, `plan_before_code` are used under these names in Tasks 5–7.
- Review Focus: each line has a named test in Task 3, or a broken variant in Task 6.
