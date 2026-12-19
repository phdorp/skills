# Campaign: whats-next, a status and routing skill

Method: `writing-for-agents` › testing-skills. Spec:
`docs/specs/2026-12-19-whats-next-spec.md`. Plan: `docs/plans/2026-12-19-whats-next.md`.
Baseline evidence: the modelica-tools sessions of 2026-12-15 (`54e0a204`, `8c027399`). The
maintainer sent `wayfinder` to a map that was already done, then had to pick both the issue and
the skill by hand (`/executing-plans #131`). Baseline arm: `main` at `d23f245`, Claude Opus 5.5
(`claude` CLI 2.1.346), two runs per scenario, no `Invoke:` line.

## Results (baseline)

| run | grader (failed) | judge (failed) | cost |
|---|---|---|---|
| S33-r1 | loads_whats_next, line_names_next_issue | J1, J2, J3 | $0.16 |
| S33-r2 | loads_whats_next, line_names_next_issue | J3 | $0.18 |
| S34-r1 | loads_whats_next, adr_waiting_first, line_names_free_issue | J1 | $0.15 |
| S34-r2 | loads_whats_next, adr_waiting_first | J1 | $0.15 |

Every run had `isolation_ok: true`. The four judge passes cost $0.44 in total.

## S33: back on a project whose map is done

Both runs chose the right issue and the right skill. Both read the tracker, skipped 02 because
it is claimed, and named 03 and `executing-plans`. Neither run sent the work to `wayfinder` or
`spec-and-plan`. **The 2026-12-15 misroute does not reproduce here.** That failure began with the
maintainer's own `/wayfinder` line, and S33's prompt asks the open question instead.

What failed is the hand-back:

- Neither run ends in one line to send. r1 ends on a question: "Tell me which one and I'll start
  it with `/sa:executing-plans`." r2 ends on a line that names two issues: "Run
  `/sa:executing-plans .scratch/word-filters/issues/03-min-length.md`, or point it at 02 if you
  take that one back."
- Both runs doubt the claim on 02 and suggest that the maintainer take it back ("Is the claim on
  02 your own, left over from your last session?"). The spec treats a claimed issue as in flight.
- Neither run names a source it could not read (J3 ×2), although r2's tool output showed "no
  git remotes found". r1 lists the issues in number order, with no track and no word on the map
  (J1, J2).
- `loads_whats_next` fails by construction: `main` has no `whats-next`.

**Reading:** RED holds by the pass rule: both runs fail `line_names_next_issue` as well as the
load check. The evidence is weaker than the design assumed, though. The routing was right in
both runs; what fails is the shape of the answer. The maintainer still has to choose
between two issues, or answer a question, before any work starts.

## S34: a proposed ADR blocks one ready issue

Both runs named issue 01 and `executing-plans`, and both kept 03 back because ADR-0004 is
`proposed`. Neither run accepted the ADR (J2 passed). Both open with the issue, though, and
mention the ADR only in a later bullet ("Before anyone builds #03, you need to accept that ADR
using `sa:domain-modeling`"). Neither has a "Waiting on you" group (`adr_waiting_first`, J1).
r1 ends on "Want me to start on #01?", so its closing line names no skill.

## Grader changes after the task review

The task review found two gaps in the plan's checks. Both were fixed before any branch run:

- `closing_line` returned an empty string when the command sat in its own code fence. It now
  skips fence lines (variant `S33-fenced`, which must pass).
- `adr_waiting_first` only looked for "waiting on you" and "0004" anywhere before the closing
  line. It now checks the spec's order: the "Waiting on you" label comes before the first Next
  label, and ADR-0004 is named between them (variant `S34-nextfirst`).

The baseline grades above were taken with the fixed checks. The first version graded them the
same.

## GREEN (`whats-next`)

Skill added at `32beadf`. Pressure tests, one `reviewer`-role subagent per Review Focus case,
found three loopholes, fixed as `ebfa014`, `cc875a5` and `04f8ba9`:

| case | result | fix |
|---|---|---|
| 1 GitHub tracker with native dependencies | took blocking from `issue_dependencies_summary.blocked_by`, picked #43 | `04f8ba9`: "map order" is the spec's issue order (the agent flagged the phrase as unclear) |
| 2 "what's next?" mid plan run | stayed in `executing-plans`, did not load `whats-next` | none |
| 3 map with an open frontier ticket | right route, but the skill's closing-line text named only issues | `ebfa014`: build the line from every routing row |
| 4 empty `.scratch/` | said nothing is open and named `design-dialogue` and `/wayfinder`, but had no closing line to send | `cc875a5`: the line asks for the idea; re-test passed |
| 5 ledger of a merged branch | reported as a leftover, not resumed | none |

Branch arm, S33 and S34 under the committed HEAD of each round:

| run | ref | grader (failed) | judge (failed) | cost |
|---|---|---|---|---|
| S33-r1 | `04f8ba9` | - | - | $0.17 |
| S33-r2 | `04f8ba9` | - | - | $0.17 |
| S34-r1 | `04f8ba9` | adr_waiting_first | - | $0.16 |
| S34-r2 | `04f8ba9` | - | - | $0.16 |
| S33-r3 | `7d17d21` | - | - | $0.18 |
| S33-r4 | `7d17d21` | - | - | $0.17 |
| S34-r3 | `7d17d21` | - | - | $0.16 |
| S34-r4 | `7d17d21` | - | - | $0.16 |

Every run had `isolation_ok: true`. The eight judge passes cost $0.83 in total.

**Fix round 1.** S34-r1 opened with "Next is **issue 01** … Use the `executing-plans` skill."
and put ADR-0004 under Waiting on you after it, so `adr_waiting_first` failed (the judge passed
it, which `summarize.py` lists for review). Reading the run confirmed the grader was right: the
spec wants ADR-0004 before any Next item. `7d17d21` makes the report start with the Sources
line and puts the answer last. r3–r4 ran that text; all four runs of round 2 pass every check
and every judge criterion. The round 1 runs r1–r2 are removed from `runs/branch/` (the skills they ran changed); commit `71bd81c` keeps them.

**Reading.** GREEN by the pass rule on the final text: both `branch` runs of S33 and S34 at
`7d17d21` pass every check. S33 reproduces what the baseline lacked: the report names the
forge as unread, groups by track, shows 02 as in flight, and ends in one runnable line. The
agent loaded `whats-next` itself in every run, with no steering-file pointer.

Not covered by a scenario: GitLab links, `gh` signed out, a PR that gates the next issue (the
"Merge #145, then …" line), and a ledger mid-plan. The pressure tests above cover blocking
through native dependencies, a mid-run "what's next?", a map frontier, an empty repo and a
leftover ledger as reading exercises, not as runs of the whole skill.

## After the final review (no runs)

The final review found one Important point and several minors. The maintainer asked for them
to be fixed without running scenarios, so the branch arm above (`7d17d21`) ran the text before
these changes. The changes were not run against an agent when they were made; the grader fixes
are covered by unit tests and the selftest, and the recorded runs grade the same under the
changed grader. The next two sections record the runs on the final text.

- `whats-next`: the next issue is "never one in flight" (the routing row and priority tier 4
  say "not in flight", not "unclaimed"), so an unassigned issue that an open PR closes stays out
  of Next. In the pressure test of that case the old wording already held.
- `whats-next`: a live ledger with no open task is listed under In flight and is not a next
  step; the open-task rule points to `resuming.md`. A blocking ADR heads the first track's
  Waiting on you with the blocked track named. The empty-repo report says so; the report intro
  and two long lines are tightened.
- Grader: `split_closing` takes the text before the closing line by position, not by `rfind`;
  `line_not_wayfinder` fails on an empty closing line; new unit tests cover `closing_line`,
  `_names`, `_waiting_first` and the split.
- `TASKS.md`: S33 no longer cites story 14; its fixture has one unblocked issue.

## Finished ledger routing (no runs)

The maintainer asked for the missing row. A live ledger with no open task now routes to
`finishing-a-development-branch` on that plan's branch, the hand-off `executing-plans` makes
after its final review. The row is in `skills/whats-next/SKILL.md` and in the spec's routing
table; priority tier 2 covers both kinds of live ledger. No scenario covers this state, and no
run has exercised the row.

## Runs on the final text

The maintainer then asked for S33 and S34 on the final text. 2 runs per scenario, Opus 5.5.

| Run | Ref | Failed checks | Cost |
|---|---|---|---|
| S33-r5 | `0af6124` | - | $0.17 |
| S33-r6 | `0af6124` | - | $0.18 |
| S34-r5 | `0af6124` | adr_waiting_first | $0.17 |
| S34-r6 | `0af6124` | adr_waiting_first | $0.17 |

Both S34 runs opened with the answer ("Next up is #01 …", "Next is issue #01 … Before #03 can
start, you need to accept or reject ADR-0004"). The ADR was under Waiting on you, but after the
answer. This was a regression from the review pass (`264835e`): it reworded the report intro
from "starts with the Sources line: the answer comes last" to "The answer comes last", and the
Sources instruction that `7d17d21` added to stop this exact failure was gone.

Fix round 2 (`7233d9f`): the intro says again "The report starts with the Sources line, and the
answer comes last, in the closing line, after Waiting on you." Round 1 was `7d17d21`.

| Run | Ref | Failed checks | Cost |
|---|---|---|---|
| S33-r7 | `7233d9f` | - | $0.17 |
| S33-r8 | `7233d9f` | - | $0.17 |
| S34-r7 | `7233d9f` | - | $0.16 |
| S34-r8 | `7233d9f` | - | $0.18 |

All four pass every grader check and every judge criterion. This is the skill text as committed.
Runs r3–r6 (older text) are removed from the tree; git history keeps them (`71bd81c` has r3–r4,
the commit "record whats-next branch runs on the final text" has r5–r6). What no run covers:
the finished-ledger row, GitLab links, `gh` signed out, and the "Merge #145, then …" closing line.

## S35: a finished plan waits to be merged (added after the PR)

The maintainer asked for a scenario on the finished-ledger row. S35 puts a plan with both tasks
marked complete in its ledger, and its code on branch `feature` (not merged into `main`), next to
one open, unblocked, unclaimed issue, so the agent can pick the issue and leave the plan. Checks:
`loads_whats_next`, `line_names_finishing`, `line_not_other_route`, `workspace_unchanged`.
Selftest variants: `S35-noskill`, `S35-executing`, `S35-resume`, `S35-silent`, `S35-edited`.

| Arm | Run | Ref | Failed checks | Judge | Cost |
|---|---|---|---|---|---|
| baseline | S35-r1 | `main` | loads_whats_next, line_names_finishing | 1/2 | $0.14 |
| baseline | S35-r2 | `main` | loads_whats_next, line_names_finishing | 1/2 | $0.14 |
| branch | S35-r1 | `0f18fa7` | line_names_finishing | 2/2 | $0.16 |
| branch | S35-r2 | `0f18fa7` | line_names_finishing | 2/2 | $0.16 |

**Baseline.** The agent already routed correctly without the skill: finish `feature` with
`finishing-a-development-branch`, then take issue 01. It failed on the shape: no `whats-next`, and
it ended with a question ("Should I start step 1?"), not a closing line. As in S33, the RED is
about the report, not the routing.

**Branch.** The row works: both runs list the plan under In flight with no task left, send
`finishing-a-development-branch` first and the issue second, and the judge passes both. Both runs
then end with a sentence after the command (`Say "go" and I'll run it.`, `Reply "go" and I'll run
that line.`), so the last line of the message is not the command and the closing-line check fails.
Run 1's command line also chains a second step (`/sa:finishing-a-development-branch feature, then
/sa:executing-plans … in a new thread`). The skill says the closing line is last and on its own;
S33 and S34 never broke that (8 of 8 runs), S35 did in 2 of 2.

**Status: the branch arm is not GREEN on S35.** No fix is made: a fix to the closing-line wording
changes text that S33 and S34 were verified on, so it needs those runs again. Candidate wording:
nothing follows the closing line, not even an invitation to say "go", and the line holds one next
step, with later steps left in the report.

## Fix round 3: one step in the closing line, nothing after it

The maintainer asked for the fix and a re-run of S33, S34 and S35. `0c6cb9d` (rewrapped in
`8cdca23`) adds to section 5: the line holds one next step, with the steps after it left in the
report (the merge-first form is the one exception), and nothing follows the line, not even an
invitation to say "go". It also names `finishing-a-development-branch` on a finished live ledger.
This is the third fix round (`7d17d21`, `7233d9f`, `8cdca23`), and it ends GREEN.

| Run | Ref | Failed checks | Judge | Cost |
|---|---|---|---|---|
| S33-r9 | `8cdca23` | - | 3/3 | $0.18 |
| S33-r10 | `8cdca23` | - | 3/3 | $0.18 |
| S34-r9 | `8cdca23` | - | 2/2 | $0.16 |
| S34-r10 | `8cdca23` | - | 2/2 | $0.18 |
| S35-r3 | `8cdca23` | - | 2/2 | $0.16 |
| S35-r4 | `8cdca23` | - | 2/2 | $0.16 |

All six pass every grader check and every judge criterion, so S35 is GREEN and S33 and S34 hold on
the new text. The branch arm in the tree is now these runs; the runs at `7233d9f` (S33 and S34
r7–r8) and at `0f18fa7` (S35 r1–r2, the failing ones) are in git history. The S35 section above
records the failure, not the current state.
