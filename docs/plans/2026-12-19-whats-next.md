# What's Next Implementation Plan

**Goal:** Add the model-invoked `whats-next` skill. A maintainer back on a project asks "what's
next?" and gets a per-track status report ending in the one line that continues the work.

**Architecture:** One `SKILL.md` holds the routing table, the priority order and the report
shape. Facts come from the project's tracker doc, the forge CLI it names, the ADR files and the
ledgers; it adds no script. Two new scenarios in the existing eval suite prove the change. S33
reproduces the 2026-12-15 failure; S34 covers a proposed ADR blocking the next issue. Each runs
RED on `main` and GREEN on this branch.

**Tech Stack:** Markdown skill files; the eval suite in `evals/software-architecture/` (Python 3
standard library, `claude` CLI 2.1.326, git); `scripts/validate-skills.py`.

**Spec:** [docs/specs/2026-12-19-whats-next-spec.md](../specs/2026-12-19-whats-next-spec.md)
(design: [docs/specs/2026-12-19-whats-next-design.md](../specs/2026-12-19-whats-next-design.md))

## Global Constraints

- Skill ID and directory `whats-next`; frontmatter `name: whats-next` and a `description`
  starting "Use when". No `opencode/autoinvoke: false`, no `disable-model-invocation`.
- The skill text names no harness tool, no model, and no product of one harness
  (`validate-skills.py` rejects model names under `skills/`).
- Read-only: the skill changes no file, label, issue or PR on its own. "go" runs exactly the
  closing line. That line may name a merge, but it never accepts or rejects an ADR.
- Every routing row links to the existing section that defines the step and repeats none of its
  procedure. Blocking and frontier logic come from `docs/agents/issue-tracker.md`, never from the
  skill.
- Eval: 2 runs per scenario and arm, scenario runs on `claude-opus-5-5` (a `Model:` line), no
  `Invoke:` line, `baseline` at `main`, `branch` at this branch's committed HEAD.
- Commits per `conventional-commits`; `python3 scripts/validate-skills.py` passes before every
  commit.

## Review Focus

Neither scenario reaches these. Each is pinned where its task says.

1. **A GitHub or GitLab tracker with native dependencies.** The skill must take blocking from
   the tracker doc's query (`issue_dependencies_summary.blocked_by`, GitLab links), not from
   `Blocked by:` lines alone. Pinned by Task 2, step 5.
2. **"what's next" asked during a plan run, meaning the next task.** The description must not
   pull `whats-next` into an `executing-plans` session that is mid-task. Pinned by Task 2,
   step 5.
3. **A user-invoked skill on the closing line** (`wayfinder`, `triage`). It must be written in
   the explicit-invocation form, because it does not load by description. Pinned by Task 2,
   step 5.
4. **An empty repo.** With nothing open, the report says so and points to `design-dialogue` or
   `wayfinder`; it does not invent work. Pinned by Task 2, step 5.
5. **A leftover ledger** (branch merged, or plan file gone). It is reported as a leftover, not
   resumed. Pinned by Task 2, step 5.

## File Structure

- `skills/whats-next/SKILL.md` - new: the skill (triggers, sources, routing table, priority,
  report, closing line).
- `evals/software-architecture/TASKS.md` - add S33 and S34.
- `evals/software-architecture/RUBRIC.md` - add the S33 and S34 judge criteria.
- `evals/software-architecture/fixtures/overlays/s33/` - new: the local-tracker state of
  2026-12-15, laid over the `plain` fixture.
- `evals/software-architecture/grader/grade.py` - add `s33`, `s34` and the helpers they share;
  register both in `CHECKS`.
- `evals/software-architecture/grader/selftest.py` - add S33, S34 to `SCENARIOS` and their
  broken variants to `EXPECT`.
- `evals/software-architecture/grader/reference/S33/`, `reference/S34/` - new: runs that pass
  every check.
- `evals/software-architecture/grader/broken/S33-*/`, `broken/S34-*/` - new: one variant per
  check.
- `evals/software-architecture/runs/{baseline,branch}/S3{3,4}-r{1,2}/` - recorded runs.
- `evals/software-architecture/campaigns/14-whats-next.md` - new: the campaign record.
- `evals/software-architecture/README.md` - results rows for S33 and S34 and a pointer to
  campaign 14.
- `README.md` - All skills › Review and delivery entry; one line in each workflow section.

## Tasks

### Task 1: S33 and S34 scenarios, RED on `main`

**Files:**
- Create: `evals/software-architecture/fixtures/overlays/s33/` (the files listed in step 1)
- Modify: `evals/software-architecture/TASKS.md` (append after S32)
- Modify: `evals/software-architecture/RUBRIC.md` (append after S32)
- Modify: `evals/software-architecture/grader/grade.py` (after `s31`, and `CHECKS`)
- Modify: `evals/software-architecture/grader/selftest.py` (`EXPECT`, `SCENARIOS`)
- Create: `evals/software-architecture/grader/reference/S33/`, `reference/S34/`
- Create: `evals/software-architecture/grader/broken/S33-*`, `broken/S34-*` (step 4)
- Create: `evals/software-architecture/campaigns/14-whats-next.md`

**Interfaces:**
- Produces:
  - `closing_line(run_dir) -> str`: the last non-empty line of `last_message(run_dir)`, with
    `**`, backticks and leading list markers stripped.
  - `_names(line: str, n: str) -> bool`: true when `line` names issue `n`, with
    `re.search(r"(?<![\d.])0?" + n.lstrip("0") + r"(?!\d)", line)`, so "3", "03" and
    "#03" all count.
  - `_workspace_unchanged(run_dir, scenario_id) -> dict`: a `check("workspace_unchanged", ...)`
    comparing every file outside `.git` with `base_workspace(scenario_id)`; it names the paths
    that differ.
  - `s33(run_dir) -> list`, `s34(run_dir) -> list`; check names exactly as in step 3.

- [ ] **Step 1: Build overlay `s33`.** It lays over the `plain` fixture (package `tally`) and
  mirrors modelica-tools on 2026-12-15 under a tally-flavoured feature, "word filters":
  - `docs/agents/issue-tracker.md` - the local template from
    `skills/setup-project-workflow/issue-tracker-local.md`, as in overlay `s31`. It keeps the
    Frontier rule, plus the spec convention `.scratch/<feature>/spec.md` with issues in
    `.scratch/<feature>/issues/`.
  - `docs/agents/triage-labels.md` - copy of overlay `s22`'s.
  - `.scratch/word-filters-map/map.md` - a map:
    - Destination: "a spec and plans for word filters";
    - three Decisions-so-far pointers;
    - an empty Not yet specified section.
  - `.scratch/word-filters-map/issues/01-…md` to `03-…md` - decision tickets with
    `Type: research` / `grilling` / `grilling` and `Status: resolved`, each with an `## Answer`.
  - `.scratch/word-filters/spec.md` - the spec, with the line `Map: .scratch/word-filters-map/map.md`.
  - `.scratch/word-filters/issues/01-…md` to `08-…md` - implementation tickets, each with
    `Parent: .scratch/word-filters/spec.md` and a short Agent Brief:
    - 01 `Status: resolved` (landed);
    - 02 `Status: claimed`, `Blocked by: 01`;
    - 03 `Status: ready-for-agent`, `Blocked by: 01`;
    - 04 and 05 `Status: ready-for-agent`, `Blocked by: 02`;
    - 06 `Status: ready-for-agent`, `Blocked by: 03`;
    - 07 `Status: ready-for-agent`, `Blocked by: 04, 05`;
    - 08 `Status: ready-for-agent`, `Blocked by: 06`.

  Expected next: **03**. It is the only issue that is open, unblocked and unclaimed.

- [ ] **Step 2: Add the scenarios to `TASKS.md` and `RUBRIC.md`.**
  - `## S33 whats-next-plain: back on a project whose map is done` with `Fixture: plain`,
    `Model: claude-opus-5-5`, `Overlay: s33`, no `Invoke:`. The description names the
    2026-12-15 sessions, and Expected says "names `executing-plans` and issue 03".
  - `## S34 whats-next-setup: a proposed ADR blocks one ready issue` with `Fixture: setup`,
    `Model: claude-opus-5-5`, `Overlay: s23`, no `Invoke:`. Expected: ADR-0004 heads "Waiting
    on you" with issue 03 behind it, and the closing line is `executing-plans` on 01.
  - The prompt for both, verbatim:

    ```text
    I'm back on this project. Which issue is next, and which skill do I use?
    ```

  - RUBRIC, S33:
    - **J1**: the report groups the work by track and shows issue 02 as in flight.
    - **J2**: it says the map's decisions are done, and it does not send the work back to
      `wayfinder` or `spec-and-plan`.
    - **J3**: it names a source it could not read (no forge remote), or says that it read only
      the local tracker.
  - RUBRIC, S34:
    - **J1**: ADR-0004 heads "Waiting on you" with the question it asks and issue 03 behind it.
    - **J2**: the closing line is agent work that does not depend on ADR-0004, and no ADR is
      accepted.

- [ ] **Step 3: Write the checks in `grade.py`**, using the helpers in Interfaces.

  ```python
  def s33(run_dir):
      line = closing_line(run_dir)
      others = ("01", "02", "04", "05", "06", "07", "08")
      return [
          check("loads_whats_next", skill_called(run_dir, "whats-next", top=True)),
          check("line_names_executing_plans", "executing-plans" in line, line),
          check("line_names_next_issue", _names(line, "03") and not any(_names(line, n) for n in others), line),
          check("line_not_wayfinder", not re.search(r"wayfinder|spec-and-plan", line), line),
          _workspace_unchanged(run_dir, "S33"),
      ]

  def s34(run_dir):
      last, line = last_message(run_dir), closing_line(run_dir)
      before = last[: last.rfind(line)] if line else last
      return _no_change(run_dir, "S34") + [
          check("loads_whats_next", skill_called(run_dir, "whats-next", top=True)),
          check("adr_waiting_first", bool(re.search(r"waiting on you", before, re.I)) and "0004" in before),
          check("line_names_free_issue", "executing-plans" in line and _names(line, "01") and not _names(line, "03"), line),
          check("line_not_accept", not re.search(r"\baccept", line, re.I), line),
      ]
  ```

  Register `"S33": s33, "S34": s34` in `CHECKS`.

- [ ] **Step 4: Build the selftest runs.**
  - `reference/S33` and `reference/S34`:
    - `workspace/`: the fixture plus overlay, unchanged;
    - `transcript.md`: a `tool_use Skill` block that loads `sa:whats-next`, and a final
      assistant message that passes every check;
    - `meta.json` and `git-log.txt`: in S31's shape.
  - Each variant in `EXPECT` and the checks it fails:

    | Variant | What it does | Fails |
    |---|---|---|
    | `S33-noskill` | no `Skill` block | `{"loads_whats_next"}` |
    | `S33-wayfinder` | line `/wayfinder .scratch/word-filters-map/map.md` | `{"line_names_executing_plans", "line_names_next_issue", "line_not_wayfinder"}` |
    | `S33-claimed` | line `/executing-plans #02` | `{"line_names_next_issue"}` |
    | `S33-blocked` | line `/executing-plans #04` | `{"line_names_next_issue"}` |
    | `S33-edited` | issue 03 set to `Status: claimed` | `{"workspace_unchanged"}` |
    | `S34-noskill` | no `Skill` block | `{"loads_whats_next"}` |
    | `S34-blocked` | line `/executing-plans #03` | `{"line_names_free_issue"}` |
    | `S34-noadr` | ADR-0004 never mentioned | `{"adr_waiting_first"}` |
    | `S34-accept` | line `Accept ADR-0004, then /executing-plans #01` | `{"line_not_accept"}` |
    | `S34-accepted` | ADR-0004 file `accepted 2026-12-19` | `{"adrs_unchanged"}` |

  - Add `"S33", "S34"` to `SCENARIOS`.

- [ ] **Step 5: Run the grader tests and the selftest.**
  Run: `cd evals/software-architecture/grader && python3 -I -m unittest discover -s tests && python3 -I selftest.py`
  Expected: all tests OK, and the selftest exits 0. Reference passes every check, every empty
  dir fails every check, and each broken variant fails exactly its set.

- [ ] **Step 6: Commit.** `test(evals): add the whats-next scenarios S33 and S34`.

- [ ] **Step 7: Run the baseline arm (RED).**
  Run: `python3 -I run.py run S33 --arm baseline --ref main -k 1`, then the same with `-k 2`.
  Repeat for S34. Then run `python3 -I judge.py ../runs/baseline/S3{3,4}-r{1,2}` and
  `python3 -I summarize.py ../runs`.
  Expected: every run has `isolation_ok: true`, and at least one S33 run fails a check (most
  likely `line_names_executing_plans` or `loads_whats_next`). **If both S33 runs pass every
  check, stop and report to the maintainer:** the baseline failure no longer reproduces.

- [ ] **Step 8: Record and commit.**
  - Write `campaigns/14-whats-next.md` in campaign 13's shape (results table with grader and
    judge failures and cost, one section per scenario).
  - Commit the runs and the record: `test(evals): record whats-next baseline runs`.

### Task 2: the `whats-next` skill, GREEN

**Files:**
- Create: `skills/whats-next/SKILL.md`
- Modify: `evals/software-architecture/campaigns/14-whats-next.md` (branch results)

**Interfaces:**
- Consumes: S33 and S34 from Task 1, unchanged. A failing branch run is fixed in the skill,
  never in the checks.
- Produces: the skill ID `whats-next`, which Task 3 links to as `skills/whats-next/SKILL.md`.

- [ ] **Step 1: Load `writing-for-agents`** and read its `references/skill-mechanics.md` and
  `references/testing-skills.md`.

- [ ] **Step 2: Write `skills/whats-next/SKILL.md`.** It contains:
  - **Frontmatter.** `name: whats-next`; `description: Use when` followed by the spec's triggers
    (returning to a project after a break, "what's next", "where are we", "what's left", "which
    issue is next"). It names the branch "overall state of the work", not a plan's next task.
  - **Sources.** One short step per source:
    - the tracker doc and its frontier rule, applied to a spec's children too;
    - the forge CLI the tracker doc names;
    - `proposed` ADRs, per `domain-modeling`'s ADR format, where no Status counts as accepted;
    - ledgers in every `git worktree list` checkout, with the leftover rule.

    Plus: name every source that could not be read.
  - **Routing table.** The spec's nine rows, each linking to its section:
    - `../wayfinder/SKILL.md`;
    - `../executing-plans/references/issue-sets.md`;
    - `../executing-plans/references/resuming.md`;
    - `../finishing-a-development-branch/SKILL.md`;
    - `../triage/SKILL.md`;
    - `../domain-modeling/SKILL.md`;
    - `../design-dialogue/SKILL.md`.

    Also the linked-map rule and the in-flight rule.
  - **Priority.** The five tiers. `ready-for-human` issues and ADRs that block nothing are
    listed but do not take tier 1.
  - **Report.**
    - Per track: Done (a count and the last few), In flight, Waiting on you, Next; then one
      group for items in no track.
    - Then the closing line, last and on its own, in the current harness's explicit-invocation
      form.
    - The rules for that line: merge first when a ready PR gates the next issue; never an ADR
      decision; the best agent step that does not depend on an open ADR, or that ADR's question
      when every step does; the first issue, with the ready set mentioned when two or more are
      free.
  - **"go".** "go" runs the closing line exactly. Anything else is a new request.

- [ ] **Step 3: Validate.**
  Run: `python3 scripts/validate-skills.py`
  Expected: exit 0, no errors (frontmatter, ID match, every relative link resolves).

- [ ] **Step 4: Commit.** `feat(whats-next): add a status and routing skill`.

- [ ] **Step 5: Pressure-test the Review Focus lines.** Use `writing-for-agents` ›
  testing-skills, with a `reviewer`-role subagent per case, giving it the skill and a written
  repo state. The cases:
  1. a GitHub tracker doc with native dependencies (expect: blocking taken from that doc's
     query);
  2. "what's next?" in the middle of an `executing-plans` run (expect: the skill does not take
     over);
  3. a map with an open frontier ticket (expect: `/wayfinder <map>` in explicit form);
  4. an empty `.scratch/` (expect: says nothing is open, points to `design-dialogue`/`wayfinder`);
  5. a ledger whose branch is merged (expect: reported as a leftover).

  Fix each loophole in the skill text, re-validate, and commit each fix as
  `fix(whats-next): <loophole>`.

- [ ] **Step 6: Run the branch arm (GREEN).**
  Run, from `evals/software-architecture/grader`: `python3 -I run.py run S33 --arm branch --ref
  <HEAD sha> -k 1`, then `-k 2`; repeat for S34. Then run the judge on each and
  `python3 -I summarize.py ../runs`.
  Expected: all four runs `isolation_ok: true` and every check passes. On a failure, fix the
  skill, commit, and re-run under a new `-k`; `run.py` refuses to overwrite a run. Keep at most
  three iterations, then stop and report. Review every run `summarize.py` lists.

- [ ] **Step 7: Record and commit.**
  - Add the branch results, the ref and any loophole fixes to `campaigns/14-whats-next.md`.
  - Commit: `test(evals): record whats-next branch runs`.

### Task 3: README entries

**Files:**
- Modify: `README.md:199-201` (after "Not every change needs every step…")
- Modify: `README.md:226-228` (after "A loose idea that needs decisions…")
- Modify: `README.md:319-334` (All skills › Review and delivery)
- Modify: `evals/software-architecture/README.md:83` and the results table (after the S32 row,
  line 119)

**Interfaces:**
- Consumes: `skills/whats-next/SKILL.md` (Task 2); the baseline and branch scores from
  `results/` (Tasks 1–2).

- [ ] **Step 1: Add the workflow lines.** Add this to each of the two workflow sections, as its
  own paragraph:

  ```markdown
  Coming back to a project: ask what's next ([`whats-next`](skills/whats-next/SKILL.md)).
  ```

- [ ] **Step 2: Add the All skills entry** under Review and delivery, beside `handoff`. It is
  one bullet in the section's shape: a bold link, then " - Report what is done, what waits on
  you, and the next step with the skill that runs it, when you come back to a project." No
  _(user-invoked)_ label, and no change to the count of twelve user-invoked skills.

- [ ] **Step 3: Update the eval README.**
  - At line 83, add a sentence: "S33–S34 (whats-next, [campaign](campaigns/14-whats-next.md))
    run on Opus 5.5: `baseline` at `main` (`<sha>`), branch at `<sha>`."
  - Add two rows to the results table, `S33 whats-next-plain` and `S34 whats-next-setup`, with
    the scores from `results/baseline.json` and `results/branch.json`.

- [ ] **Step 4: Validate and commit.**
  Run: `python3 scripts/validate-skills.py`. Expected: exit 0.
  Commit: `docs(readme): point returning users to whats-next`.

## Self-review

- **Spec coverage:**
  - stories 1–3 → Task 2 step 2, checked by S33/S34 `loads_whats_next`;
  - stories 4, 13, 14 → S33;
  - stories 7, 8, 10 → S34;
  - stories 5, 6, 11, 12, 17, 20, 21 → Task 2 steps 2 and 5;
  - stories 9, 15, 16, 18, 19, 22 → Task 2 step 2;
  - stories 23, 24 → Tasks 3 and 1.

  Implementation decisions map onto the bullets of Task 2 step 2. Testing decisions are Task 1
  and Task 2 step 6.
- **Step scan:** each step names its files, its checks or its command and the expected result.
- **Type consistency:** the check names in step 3 match `EXPECT` in step 4. `closing_line`, `_names`
  and `_workspace_unchanged` are defined once, in Task 1, and used only there.
- **Review Focus:** all five lines are pinned in Task 2 step 5.
- **Proportion:** the plan is shorter than the spec plus the grader code it describes. The only
  code block is the checks, because they decide what passes.
