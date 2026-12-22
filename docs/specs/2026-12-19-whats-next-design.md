# What's Next: a Status and Routing Skill

Agreed 2026-12-19. Base: `main` at `d23f245`, branch `design/status-skill`.

## Intent and why

The maintainer comes back to a project hours or days after the last session and does not know
which issue is next or which skill continues the work. The thread that last touched the work is
not where they look, so a line at the end of that thread does not help. The state of the work is
durable, but it is spread across the issue tracker, the forge, the ADR files and, mid-plan, the
git-ignored ledger. Nothing reads those sources together and names the next step.

The baseline failure, from the modelica-tools transcripts of 2026-12-15:

- Session `54e0a204`: the maintainer sent `/wayfinder to next tickets therefore open a new
  thread`. Every decision ticket of map #120 was already closed; the next work was implementation
  tickets #131 and #133–#138 (`ready-for-agent`, with blocking edges). The agent launched a
  wayfinder thread without checking.
- Session `8c027399`: that wayfinder thread found nothing to take ("the map has no open ticket to
  take… that would be a separate run with `executing-plans`… Which ticket do you want first?").
  The maintainer chose both issue and skill by hand: `/executing-plans #131`. From then on, they
  steered each step with "next ticket" or "merge pr and work on next issue in new thread"
  (2026-12-16, two sessions), and each time the agent worked out "next" ad hoc from `blocked-by`
  edges with `gh`.

The tracker held every fact needed. What was missing was a reader of that state that knows which
skill each state hands to. If nothing is built, the maintainer keeps guessing a skill and naming
the next issue by hand after every pull request.

## Goals

- Asked "what's next?" (or "where are we", "what's left", "I'm back on this project") in a repo
  that uses this collection, an agent in Claude Code, Codex or OpenCode loads `whats-next` without
  being told its name and without any `AGENTS.md`/`CLAUDE.md` pointer.
- The report ends with exactly one line to send next, naming the skill and its argument, e.g.
  `/executing-plans #131`. Answering "go" runs that line in the same thread.
- On the 2026-12-15 modelica-tools state, the recommended line names `executing-plans` and the
  first unblocked implementation issue, not `wayfinder`. Without the skill (RED), an agent on the
  same fixture does not reliably do so.
- The report names every source it could not read instead of guessing past it.

## Non-goals

- Acting on the state on its own: claiming issues, changing labels, merging, starting threads or
  subagents. The skill reads and recommends; only the maintainer's "go" runs the line it
  recommends (decision 3).
- Reading harness thread histories (Claude Code transcripts, Codex sessions, OpenCode sessions,
  T3 threads). They differ in each harness and are what a cold return cannot reach.
- More than one repository per run.
- Explaining the workflow. The README's two workflow tables (the plain one and the architecture
  one, with deliberately different step numbers) stay as they are.
- Changing `wayfinder`. In `8c027399` it caught the finished map itself.
- A session-start hook that prints status. It may come later on top of this skill.

## Anti-goals

- A second copy of any skill's procedure. Each routing row points to the skill and section that
  already defines the step.
- A second copy of the blocking or frontier logic. That lives in each project's
  `docs/agents/issue-tracker.md` ("Frontier query" / "Frontier"), written from the templates in
  `skills/setup-project-workflow/`.
- A report so long that finding the next step takes reading. On a busy repo it stays bounded.
- A confident recommendation built on a source it failed to read.

## Constraints

- Harness-agnostic: no harness-specific tool names or commands in the skill text. The same file
  must read correctly in Claude Code, Codex and OpenCode.
- Model-invoked: no `opencode/autoinvoke: false`, no `disable-model-invocation`. Discovery rests
  on the description alone (see the maintainer's memory: skills must work without `AGENTS.md`).
- Skill ID and directory `skills/whats-next/`; frontmatter per `AGENTS.md` (`name: whats-next`,
  `description: Use when ...` stating triggers, not the workflow). `status` is not usable: it
  collides with the built-in `/status` of Claude Code and Codex.
- Tracker access only through `docs/agents/issue-tracker.md` (GitHub, GitLab, local markdown, or
  an "other" tracker described there). Local trackers: specs and issues under `.scratch/`, maps at
  `.scratch/<effort>/map.md`, `Status:` and `Blocked by:` lines.
- ADR status as `skills/domain-modeling/ADR-FORMAT.md` defines it; an ADR without a Status counts
  as accepted (legacy).
- Ledgers at `<repo-root>/.skills/sdd/<plan>/progress.md`, first line
  `# SDD ledger — plan: <plan file path>`, done tasks marked `Task <N>: complete`
  (`skills/executing-plans/SKILL.md`, `references/resuming.md`).
- `python3 scripts/validate-skills.py` passes; README updated per `AGENTS.md`.

## Approaches

- **A. Skill only, querying through the tracker doc (chosen).** `SKILL.md` holds the routing
  table, the priority order and the report shape. It uses the tracker doc's own frontier rule for
  "which issue next" and reads the forge, ADR files and ledgers directly. Works on every tracker
  backend with no new code; the trade is some run-to-run variance in how the agent gathers facts,
  held in check by the eval scenario.
- **B. Skill plus a collector script.** A script dumps a normalized state snapshot. More
  deterministic and cheaper in tokens, but it needs three backends plus an "other" fallback and
  duplicates the frontier logic already in the tracker docs. Rejected for that duplication.
- **C. A plus a session-start hook.** Proactive, but hooks are per-harness installs with uneven
  Codex coverage, cost a forge call on every session start, fail offline, and cannot route. Left
  as a possible later addition.

Dropped earlier: a committed state file written at session end (drifts, and depends on every
session ending cleanly, which is the gap); extending `wayfinder` or `handoff` (one knows only its
map, the other writes state at the end of a session, which a cold return does not have).

The maintainer picked A.

## Decisions

The maintainer's decisions:

1. A new skill, `whats-next`, not a mode of `wayfinder` or `handoff`.
2. Model-invoked. Its description triggers on "what's next", "where are we", "what's left", and
   returning to a project.
3. Read-only. It ends with one line to send; "go" runs it in the same thread. When the next
   step waits on a ready PR, the line may name the merge first (`Merge #145, then
   /executing-plans #134 in a new thread`) and "go" runs both, following
   `finishing-a-development-branch` and `squash-merge-message` for the merge. "go" never
   accepts or rejects an ADR: that needs the maintainer's approval of its written text.
4. Sources: the tracker (open issues, labels, blocking edges, `wayfinder:map` issues or local
   maps), the forge (open and draft PRs, bodies naming `Blocked by: ADR-nnnn`), ADR files with
   status `proposed`, and any `.skills/sdd/*/progress.md` that exists. No thread histories.
5. One routing table, owned by this skill, mapping a state to the skill that continues it. Each
   row links to the section that already defines the step:

   | State found | Next step | Defined in |
   |---|---|---|
   | A `proposed` ADR | You accept or reject it | README "What waits on you"; `domain-modeling` |
   | A PR reviewed and ready, or a draft PR blocked by an ADR | You merge it, or settle the ADR first | `finishing-a-development-branch` |
   | A ledger whose plan has tasks without `Task <N>: complete` | `executing-plans` on that plan (it resumes) | `executing-plans/references/resuming.md` |
   | A map with an open frontier ticket | `/wayfinder <map>` | `wayfinder` "Work through the map" |
   | A map with no open ticket, empty "Not yet specified", and no spec or issue linked to it yet | The step `wayfinder` names for a done map | `wayfinder` step 6 |
   | Unblocked `ready-for-agent` issues | `executing-plans` on the first one (or on the ready set) | `executing-plans/references/issue-sets.md` |
   | A `ready-for-human` issue | You do it | `triage` |
   | Issues awaiting triage | `/triage` | `triage` |

6. When several rows apply, recommend the first in this order: what only the maintainer can
   unblock (proposed ADRs blocking work, PRs awaiting merge); a mid-flight plan; an open wayfinder
   frontier; the next unblocked `ready-for-agent` issue in blocking-edge order; the triage queue.
7. When two or more `ready-for-agent` issues are unblocked, the line names the first one
   (`/executing-plans #131`), one issue per thread, in blocking-edge order; the report mentions
   that the ready set can run together instead (`issue-sets.md`).
8. The report groups by **track**: a map or spec with its child issues. Each track gets **Done**
   (its closed children), **Waiting on you**, and **Next**. Items in no track go in one trailing
   group. The report closes with the single line to send.
9. A source it cannot read (no forge CLI, no tracker doc, a tracker without blocking edges) is
   named in the report; the recommendation states what it rests on.
10. Acceptance is a RED/GREEN scenario on a fixture of the 2026-12-15 modelica-tools state: a map
   whose decisions are all resolved, a spec, and implementation issues 131, 133–138 with their
   blocking edges, some open. GREEN names `executing-plans` and the first unblocked issue.

Calls made by the designer, each with its reason:

- **README.** Add `whats-next` under "All skills" (Design and planning or Implementation is the
  builder's call) and one line to each workflow section: "Coming back to a project: ask what's
  next (`whats-next`)." Reason: `AGENTS.md` asks for the README when a skill is added; the line
  helps a maintainer who reads the README first.
- **Eval home.** Add the scenario to `evals/software-architecture/` (next free S-number, with a
  `Model:` line for Opus 5.5, like S22–S27, because it tests whether a skill triggers on its own)
  and a fixture on the local markdown tracker, since `gh` finds no host there. Reason: the suite
  already runs baseline-vs-branch arms with isolation checks; a second harness would be new
  machinery.
- **The fixture is plain, not set up.** No `docs/architecture/arc42.md`, matching modelica-tools'
  map flow. Reason: it reproduces the observed failure; a set-up variant is optional.
- **"go" scope.** "go" runs the one recommended line (including a merge it names, per
  decision 3), nothing more; anything else is a new request. Reason: keeps the skill read-only
  except for the step the maintainer approves.
- **A done map that was already handed off is not a next step.** The done-map row applies only
  when no spec or non-`wayfinder:` issue is linked to the map (as a sub-issue, a `Parent`/`Part
  of` line, or a reference in the spec). Once linked, the map's track continues as the spec's
  issues. Reason: map #120 was in exactly this state; routing it to wayfinder step 6 would
  recommend `spec-and-plan`, a step already taken, and repeat the baseline failure in a new form.
- **Where the remaining rows rank.** A done map awaiting hand-off ranks with the open wayfinder
  frontier (tier 3). `ready-for-human` issues and proposed ADRs that block nothing are listed
  under Waiting on you but do not take tier 1; tier 1 is only what blocks agent work. With
  nothing open anywhere, the report says so and the closing line points to `design-dialogue` (new
  idea) or `wayfinder` (an idea too big for one session). Reason: every state needs a defined
  answer, and an empty repo is the common first case.
- **Issues in flight are not "next".** An issue that is claimed (assignee, `Status: claimed`), or
  that an open PR closes (`Closes #n`), is listed as **In flight** in its track and skipped when
  choosing the next issue. Reason: the tracker templates' frontier rule already drops claimed
  issues; an open PR is the same signal on the forge.
- **Ledgers in every worktree of the repo.** The skill lists ledgers under `.skills/sdd/` in each
  checkout `git worktree list` names; that is still one repository. A ledger whose plan's branch
  is merged into the base, or whose plan file no longer exists, is reported as a leftover, not as
  mid-flight work. Reason: implementation threads run in worktrees, so the main checkout alone
  rarely holds the live ledger.
- **Syntax of the closing line.** It names the skill and its argument in the explicit-invocation
  form of the harness it runs in (`/executing-plans #134` in Claude Code and OpenCode). Because
  "go" runs it in the same thread, the form matters only when pasted elsewhere. Reason: the skill
  text must stay harness-agnostic, and a user-invoked skill such as `wayfinder` loads only when
  called by name.
- **Eval pass rule.** The suite's convention: 2 runs per scenario and arm, Opus 5.5 for scenario
  runs (a `Model:` line), Opus 5.5 judge, no `AGENTS.md` in the workspace. GREEN: both branch runs
  load `whats-next` without being named and end with a line naming `executing-plans` and only
  unblocked, unclaimed issues. RED: at least one baseline run does not. The prompt is the
  maintainer's own phrasing: "I'm back on this project. Which issue is next, and which skill do I
  use?" The local markdown tracker is acceptable; the report is expected to name the forge as
  unreadable.

## What is left to the builder

- The exact description wording, within the triggers in decision 2. Test it in the eval: a
  description that does not fire on "what's next?" fails the goal.
- The report's exact layout and length limit, within decision 8. Keep the next-step line last and
  copy-pasteable.
- How "Done" is bounded on a track with many closed children (count plus the last few is fine).
- Whether to also run the scenario with an arc42 fixture.
- The commands per backend come from the tracker doc; where a template lacks a query the skill
  needs (e.g. "children of a spec" rather than of a map), the builder may say in `SKILL.md` to
  apply the documented frontier rule to that set. Changing the templates in
  `setup-project-workflow` needs the maintainer.

Come back to the maintainer if: the description cannot be made to trigger reliably without an
`AGENTS.md` pointer; a routing row has no existing section to point to; or the RED arm already
answers correctly, which would mean the baseline failure no longer reproduces.
