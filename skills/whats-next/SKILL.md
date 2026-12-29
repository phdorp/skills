---
name: whats-next
description: Use when the user comes back to a project after a break, or asks "what's next", "where are we", "what's left" or "which issue is next" about the overall state of the work, rather than the next task of a plan already being executed.
---

# What's Next

A status report from the durable state of the work: the tracker, the forge, the ADRs and the
plan ledgers. It ends in one line the user can send. This skill is read-only: it reads,
reports and recommends. The only action it takes is the closing line, on the user's "go".

## 1. Read the sources

Read each source, and write down each one you could not read and why (no tracker doc, no forge
remote, CLI missing or signed out). Done when every source is either read or written down as
unread.

- **Tracker.** `docs/agents/issue-tracker.md` says where issues live, how their state, claims
  and blocking edges are recorded, and how to find the frontier. Take blocking from the query or
  field the doc names, and fall back to `Blocked by:` lines only where it says so. List the open
  issues, their triage state, their claims, the maps (`wayfinder:map` issues or `map.md` files),
  and the specs with their child issues. Apply the doc's frontier rule to a spec's children as
  well as a map's, reading "map order" as the spec's issue order. With no tracker doc, read what
  the repo shows (`docs/issues/`, `.scratch/`) and say the recommendation rests on that reading.
- **Forge.** Use the CLI the tracker doc names. Read the open and draft PRs, the issues each one
  closes, whether each is ready to merge, and any body that names `Blocked by: <ADR reference>`. Resolve the full
  [record identity](../domain-modeling/ADR-FORMAT.md#record-identity) when matching decisions.
- **ADRs.** Find the ADRs whose Status is `proposed`, in the format
  [domain-modeling's ADR format](../domain-modeling/ADR-FORMAT.md) defines. An ADR with no Status
  counts as accepted. For each proposed ADR, note the question it asks and the issues, PRs and
  plans that build on it.
- **Ledgers.** Read `.skills/sdd/*/progress.md` in every checkout `git worktree list` names. A
  ledger is **live** when its plan file exists and its branch is not merged into its base. Its
  open tasks are the ones [resuming](../executing-plans/references/resuming.md) leaves
  unfinished. A live ledger with no open task is listed under In flight; its next step is the
  hand-off in the routing table.
  Any other ledger is a **leftover**: report it as one.

## 2. Sort into tracks

A **track** is a map or a spec, with its issues. A map is **handed off** once a spec or a
non-`wayfinder:` issue links to it (as a sub-issue, a `Parent:` or `Part of` line, or a
reference in the spec); from then on its track continues as that spec's issues. Items in no
track form one trailing group.

An issue is **in flight** when it is claimed (an assignee, or `Status: claimed`) or an open PR
closes it. List it under In flight; the next issue is never one in flight.

## 3. Route

Each state has one next step. The linked section defines that step; follow it there.

| State found | Next step | Defined in |
|---|---|---|
| A `proposed` ADR | The user accepts or rejects it | [domain-modeling](../domain-modeling/SKILL.md), Status belongs to the architect |
| A PR ready to merge, or a draft PR blocked by an ADR | Merge it, or settle the ADR first | [finishing-a-development-branch](../finishing-a-development-branch/SKILL.md) |
| A live ledger with open tasks | `executing-plans` on that plan | [executing-plans resuming](../executing-plans/references/resuming.md) |
| A live ledger with no open task | `finishing-a-development-branch` on that plan's branch | [executing-plans](../executing-plans/SKILL.md), hand-off after the final review |
| A map with an open frontier ticket | `/wayfinder <map>` | [wayfinder](../wayfinder/SKILL.md), Work through the map |
| A done map that is not handed off | The step wayfinder names for a done map | [wayfinder](../wayfinder/SKILL.md), Work through the map, step 6 |
| Unblocked `ready-for-agent` issues not in flight | `executing-plans` on the first | [executing-plans issue sets](../executing-plans/references/issue-sets.md) |
| A `ready-for-human` issue | The user does it | [triage](../triage/SKILL.md) |
| Untriaged issues | `/triage` | [triage](../triage/SKILL.md) |
| Nothing open | `design-dialogue` for a new idea, `/wayfinder` for one too big for a session | [design-dialogue](../design-dialogue/SKILL.md), [wayfinder](../wayfinder/SKILL.md) |

When several states apply, recommend the first of:

1. what only the user can unblock, which heads Waiting on you: a proposed ADR that blocks work, a
   PR waiting to merge;
2. a live ledger, whether it has open tasks or only the hand-off left;
3. an open wayfinder frontier, or a done map waiting for its hand-off;
4. the next unblocked `ready-for-agent` issue that is not in flight, in frontier order;
5. the triage queue.

`ready-for-human` issues and proposed ADRs that block nothing go under Waiting on you, but they
do not take the first tier.

## 4. Report

The report starts with the Sources line, and the answer comes last, in the closing line, after
Waiting on you. The report has these parts, in order:

1. **Sources**: one line naming what you read and each source you could not read.
2. **One section per track**, headed by its map or spec, each with four parts:
   - **Done**: the count of closed or resolved issues, and the last three.
   - **In flight**: claimed issues, open PRs, live ledgers.
   - **Waiting on you**: proposed ADRs (each with its question and the work behind it), PRs to
     merge, `ready-for-human` issues. An ADR that blocks work comes first. When it blocks another
     track, it still heads the first track's Waiting on you, with that track named.
   - **Next**: this track's next step from the routing table.
3. **The trailing group**: the same four parts for items in no track, including leftover
   ledgers.
4. **The ready set**: when two or more issues are unblocked, one sentence naming them and saying
   that `executing-plans` can take them together.
5. **The closing line**, the last line of the message, on its own.

## 5. The closing line

The closing line is the one line the user sends to continue. Write it in the explicit-invocation
form of the harness you run in, the way the user would type it (`/executing-plans #134` where
skills are typed with a slash). A user-invoked skill such as `wayfinder` or `triage` loads only
in that form. Build it from the next step the routing table gives the first-priority state,
such as `/wayfinder <map>` for an open frontier, `executing-plans` on the plan of a live ledger
or `finishing-a-development-branch` on a finished one. The line holds one next step, with the
steps after it left in the report, except the merge-first form below. Nothing follows the line,
not even an invitation to say "go".
Some states need more than the table says:

- **An issue**: the first one in frontier order, named as the tracker doc names issues (a
  number, or a file path for a local tracker).
- **A ready PR that the next issue waits on**: the merge first, then the issue:
  `Merge #145, then /executing-plans #134 in a new thread`. The merge follows
  `finishing-a-development-branch` and `squash-merge-message`.
- **A proposed ADR**: only the user accepts or rejects it, and the line never does. The ADR
  heads Waiting on you, and the line is the best agent step that does not depend on any open
  ADR. When every remaining step depends on one, the line is that ADR's question, and "go" runs
  nothing until the user decides.
- **Nothing open**: the report says so. The line asks for the idea, and names both routes:
  `design-dialogue` for a new idea, `/wayfinder` for one too big for a session. "go" runs
  nothing until the user names the idea.

## "go"

When the user answers "go", run the closing line exactly as written. Any other answer is a new
request.
