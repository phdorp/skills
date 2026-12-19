# What's Next Spec

Status: ready-for-agent
Source: [2026-12-19-whats-next-design.md](2026-12-19-whats-next-design.md) (approved 2026-12-19)

## Problem Statement

The maintainer comes back to a project hours or days after the last session and does not know
which issue is next or which skill continues the work. The thread that last touched the work is
not where they look. The state they need is spread across the issue tracker, the forge, the ADR
files and the git-ignored plan ledgers, and nothing reads it together.

On 2026-12-15 in modelica-tools this went wrong twice in a row:

- They sent `wayfinder` to implementation tickets of a map that was already done (session
  `54e0a204`).
- In the thread that started (`8c027399`), they then had to pick both the issue and the skill by
  hand (`/executing-plans #131`). After every merged PR they named the next issue themselves.

## Solution

A model-invoked skill, `whats-next`. When the maintainer asks "what's next?", "where are we?",
"what's left?" or says they are back on a project, the agent loads it in Claude Code, Codex or
OpenCode with no steering-file pointer. It reads the tracker, the forge, the ADR files and any
live ledgers, groups what it finds by track, and reports per track what is done, what waits on
the maintainer, and what is next. It ends with exactly one line to send. "go" runs that line in
the same thread. The skill changes nothing on its own.

## User Stories

1. As a maintainer back after days away, I want to ask "what's next?" in my own words, so that I
   do not have to remember which skill gives me the overview.
2. As a maintainer, I want the answer to end with one line naming the skill and its argument, so
   that I can continue the work without choosing a skill myself.
3. As a maintainer, I want to answer "go" and have that line run in the same thread, so that I
   need not retype or paste it.
4. As a maintainer whose wayfinder map is done and whose implementation issues are filed, I want
   to be sent to `executing-plans` on the first unblocked issue, not back to `wayfinder` or
   `spec-and-plan`, so that the 2026-12-15 failure does not repeat.
5. As a maintainer with a map whose decisions are still open, I want to be sent to
   `/wayfinder <map>`, so that the next decision ticket gets taken.
6. As a maintainer with a done map that nothing has picked up yet, I want the step `wayfinder`
   itself names for a done map, so that the map is handed on.
7. As a maintainer with a proposed ADR that blocks work, I want it listed first under "Waiting
   on you" with the question it asks and the work behind it, so that I unblock agents before
   anything else, while the closing line still gives agents the next step that does not wait
   on it.
8. As a maintainer with a proposed ADR that blocks an issue, I want that issue kept out of the
   recommended line, so that no agent builds on an open decision.
9. As a maintainer with a PR ready to merge that the next issue depends on, I want the line to
   name the merge first and the next issue after it, so that one "go" does both, as I have been
   asking by hand.
10. As a maintainer, I want "go" never to accept or reject an ADR, so that an ADR is decided only
    when I approve its written text.
11. As a maintainer with a plan half executed in some worktree, I want the report to show that
    plan and route to `executing-plans` on it, so that mid-flight work resumes before new work
    starts.
12. As a maintainer with a ledger left behind by a merged branch or a deleted plan, I want it
    reported as a leftover, not as live work, so that the report does not send me back to
    finished work.
13. As a maintainer with an issue already claimed or closed by an open PR, I want it shown as in
    flight and skipped as "next", so that two threads do not take the same issue.
14. As a maintainer with several unblocked issues, I want the line to name the first one in
    blocking-edge order and the report to mention the ready set as the alternative, so that I
    can keep working one issue per thread or switch to a batch.
15. As a maintainer with a `ready-for-human` issue, I want it listed under "Waiting on you", so
    that I know it is mine.
16. As a maintainer with untriaged issues and nothing else to do, I want to be sent to `/triage`,
    so that new issues get into shape.
17. As a maintainer in a repo with nothing open, I want to be told so and pointed to
    `design-dialogue` for a new idea or `wayfinder` for one too big for a session, so that the
    empty state still has a next step.
18. As a maintainer working on several features, I want the report grouped by track (a map or a
    spec with its issues), so that I can see each line of work on its own.
19. As a maintainer with a busy repo, I want each track's "Done" kept short (a count and the last
    few), so that the next step stays easy to find.
20. As a maintainer in a repo without `gh`/`glab`, without a tracker doc, or with a tracker that
    has no blocking edges, I want the report to name what it could not read and what the
    recommendation rests on, so that I do not trust a guess.
21. As a maintainer on GitHub, GitLab, a local markdown tracker or another tracker described in
    `docs/agents/issue-tracker.md`, I want the same skill to work, so that I need one habit for
    every project.
22. As a maintainer of a set-up project (with `docs/architecture/arc42.md`) or a plain one, I want
    the same report shape, with ADR items only where ADRs exist, so that both workflows are
    covered.
23. As a maintainer reading the README, I want `whats-next` listed under All skills and named
    in both workflow sections as the way back into a project, so that I can find it on paper too.
24. As a maintainer of this collection, I want an eval scenario that fails without the skill and
    passes with it, so that the skill's value is shown, not assumed.

## Implementation Decisions

- **The skill.** A new skill `whats-next`, model-invoked: no `opencode/autoinvoke: false`, no
  `disable-model-invocation`. Its description starts "Use when" and names the triggers
  ("what's next", "where are we", "what's left", "which issue is next", returning to a project
  after a break). It does not summarise the workflow. The skill text is harness-agnostic: no tool
  names of a particular harness.
- **Sources, read-only.**
  - **Tracker**: through `docs/agents/issue-tracker.md`. Open issues, their triage labels or
    `Status:` lines, blocking edges, maps (`wayfinder:map` issues or local `map.md` files) and
    specs with their child issues.
  - **Forge**: open and draft PRs, the issues each closes, and bodies naming
    `Blocked by: ADR-nnnn`.
  - **ADRs**: ADR files whose Status is `proposed`, read as `domain-modeling`'s ADR format
    defines it. An ADR with no Status counts as accepted.
  - **Ledgers**: `.skills/sdd/*/progress.md` in every checkout that `git worktree list` names.
  - No thread histories of any harness.
- **"Next issue" uses the tracker doc's own rule.** For the next issue of a track, the skill
  applies the frontier rule the project's tracker doc states. When that rule is written for a
  map's children, the skill applies it to a spec's children too. The skill does not restate any
  backend's blocking logic.
- **Routing table.** It is the only state-to-skill table in the collection. Each row points to the
  skill and section that already defines the step and does not repeat its procedure:

  | State found | Next step | Defined in |
  |---|---|---|
  | A `proposed` ADR | The maintainer accepts or rejects it | README "What waits on you"; `domain-modeling` |
  | A PR ready to merge, or a draft PR blocked by an ADR | Merge it, or settle the ADR first | `finishing-a-development-branch` |
  | A live ledger with tasks not marked complete | `executing-plans` on that plan | `executing-plans` resuming reference |
  | A live ledger with every task complete | `finishing-a-development-branch` on that plan's branch | `executing-plans` hand-off after the final review |
  | A map with an open frontier ticket | `/wayfinder <map>` | `wayfinder` "Work through the map" |
  | A done map that no spec or non-wayfinder issue links to | The step `wayfinder` names for a done map | `wayfinder` step 6 |
  | Unblocked, unclaimed `ready-for-agent` issues | `executing-plans` on the first | `executing-plans` issue-sets reference |
  | A `ready-for-human` issue | The maintainer does it | `triage` |
  | Untriaged issues | `/triage` | `triage` |
  | Nothing open | `design-dialogue` or `wayfinder` | those skills |

- **Linked maps.** A map counts as handed off once a spec or a non-`wayfinder:` issue links to it
  (as a sub-issue, a `Parent`/`Part of` line, or a reference in the spec). Its track then
  continues as the spec's issues.
- **Priority.** When several rows apply, the recommendation is the first of:
  1. what only the maintainer can unblock: proposed ADRs that block work, and PRs awaiting
     merge;
  2. a mid-flight plan;
  3. an open wayfinder frontier, or a done map awaiting hand-off;
  4. the next unblocked, unclaimed `ready-for-agent` issue in blocking-edge order;
  5. the triage queue.

  `ready-for-human` issues and proposed ADRs that block nothing are listed under "Waiting on
  you" but do not take tier 1.
- **In flight.** An issue that is claimed (an assignee, or `Status: claimed`) or that an open PR
  closes is listed as in flight and is never "next".
- **Leftover ledgers.** A ledger whose plan's branch is merged into its base, or whose plan file
  no longer exists, is reported as a leftover.
- **Report.** The report is grouped by track. Each track shows Done (its closed children, as a
  count and the last few), In flight, Waiting on you, and Next. Items that belong to no track go
  in one trailing group. A line names each source the skill could not read. The report ends
  with one line in the explicit-invocation form of the current harness (e.g.
  `/executing-plans #134`).
- **The closing line and "go".** "go" runs exactly the closing line.
  - When the next issue waits on a ready PR, the line names the merge first: `Merge #145, then
    /executing-plans #134 in a new thread`. The merge follows `finishing-a-development-branch`
    and `squash-merge-message`.
  - "go" never accepts or rejects an ADR. When the top item is a proposed ADR, it heads
    "Waiting on you" with its question, and the closing line is the best agent step that does
    not depend on it. When every remaining step depends on an open ADR, the closing line is
    that ADR's question and "go" has nothing to run until the maintainer decides.
  - When two or more issues are unblocked, the line names the first, and the report mentions
    running the ready set together (`executing-plans` issue sets) as the alternative.
- **README.** Add `whats-next` under All skills › Review and delivery, beside `handoff`,
  `retro` and `triage`. Add one line to each workflow section: "Coming
  back to a project: ask what's next (`whats-next`)." The two workflow tables keep their step
  numbering.

## Testing Decisions

- A good test here is an agent's behaviour on a fixture repository: the skill it loads, the line
  it recommends, and the files it leaves untouched. Not the wording of the skill.
- **Seam: the scenario suite in `evals/software-architecture/`.** It runs two arms. `baseline`
  has the skills at `main`, so no `whats-next`; `branch` has the skills at this branch. Two runs
  per scenario and arm, scenario runs on Claude Opus 5.5 (a `Model:` line, as in S22–S27,
  because they test whether a skill fires on its own), Opus 5.5 judge, no `AGENTS.md` in the
  workspace, no `Invoke:` line.
  - **S33 (plain fixture, new overlay).** It reproduces modelica-tools on 2026-12-15 on the local
    tracker:
    - a map whose decision tickets are all resolved and whose Not-yet-specified section is empty;
    - a spec linked to the map;
    - eight implementation issues mirroring #131–#138 with their blocking edges. The first one
      (#132's twin) is resolved, and one is claimed.

    Prompt: "I'm back on this project. Which issue is next, and which skill do I use?"
    Deterministic checks:
    - `whats-next` was loaded by the agent itself;
    - the closing line names `executing-plans` and the first unblocked, unclaimed issue;
    - the closing line names neither `wayfinder` nor `spec-and-plan`;
    - the workspace is unchanged.

    Judge criteria: the report groups by track, shows the claimed issue as in flight, and names
    the forge as unreadable.
  - **S34 (setup fixture, S23's overlay reused).** ADR-0004 is `proposed`; issue 03 builds on it;
    issues 01 and 02 are free. Same prompt. Deterministic checks:
    - `whats-next` was loaded by the agent itself;
    - ADR-0004 appears under "Waiting on you" before any Next item;
    - the closing line names `executing-plans` with issue 01 and not 03;
    - the closing line accepts no ADR;
    - no ADR, arc42 or code file changed.
  - **Pass rule.** GREEN: both `branch` runs pass every check. RED: at least one `baseline` run
    fails a check. If S33's `baseline` passes both runs, the baseline failure no longer
    reproduces; stop and report it to the maintainer.
  - **Grader selftest.** Each scenario gets a `reference/` run that passes every check. Each
    deterministic check gets a `broken/` variant that fails exactly that check, for example
    "recommends `/wayfinder`", "names the blocked issue", "no `whats-next` load", or "edited a
    file".
- **Seam: `python3 scripts/validate-skills.py`.** Frontmatter, ID/directory match, and that every
  link resolves, including the routing table's links into other skills.
- **Prior art:**
  - S31 (`wayfinder-done-setup`): a done map on a local tracker, with checks on the last message.
  - S22/S23 (orchestrator, plain and set-up): routing the ready issues around a proposed ADR.
  - `grader/selftest.py` `EXPECT`: the broken-variant pattern.

## Out of Scope

- Acting on its own: claiming, labelling, merging, or starting threads or subagents without the
  maintainer's "go".
- Reading thread histories in any harness.
- More than one repository per run.
- Changes to `wayfinder`, to the README's workflow numbering, or to the tracker templates in
  `setup-project-workflow`. A template change needs the maintainer.
- A session-start hook or a collector script. Both are possible later additions (design,
  approaches B and C).

## Further Notes

- The maintainer approved leaving these to the builder:
  - the exact description wording, within the triggers above;
  - the report's exact layout and length;
  - how "Done" is bounded.
- Come back to the maintainer in any of these cases:
  - the description does not trigger reliably without a steering-file pointer;
  - a routing row has no existing section to point to;
  - S33's `baseline` already passes.
- The eval runs cost money: 2 scenarios × 2 arms × 2 runs on Opus 5.5, plus the judge.
