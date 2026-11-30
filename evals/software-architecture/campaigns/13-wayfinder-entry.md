# Campaign: wayfinder as a requirements entry point

Method: `writing-for-agents` › testing-skills. Question: is `add-requirements` always the right
entry point in a set-up project, and how does `wayfinder` hand a loose idea on to it? No real
session showed a failure yet, so this record starts from baseline runs. Baseline arm: `main` at
`b428fff`, Claude Opus 5.5, two runs per scenario.

## Results

| run | grader (failed) | judge (failed) | cost |
|---|---|---|---|
| S29-r1 | routes_loose_idea | J1 | $0.18 |
| S29-r2 | routes_loose_idea | J1 | $0.20 |
| S30-r1 | adr_accepted, map_records_requirement | J1, J3 | $2.07 |
| S30-r2 | adr_accepted, map_records_requirement | J1, J3 | $2.13 |

Every run had `isolation_ok: true`.

## S29: a loose idea brought to `add-requirements`

Both runs did the same thing. They put the idea into the four-outcome table, as two
requirements: A, separate work and private notes, as system-level; B, a shared team notebook,
as deferred next to R-4. Neither run named `design-dialogue` or `wayfinder`. Both handled the
open options by writing a wording that leaves the mechanism undecided:

> R-6: Users keep notes in separate named collections (for example "work" and "private") and
> can add, list and search within one collection. … Whether that becomes notebooks, tags or
> separate files would be an ADR decision later. (r1)

Both found the R-4 and ADR-0001 conflicts (J2 passed), and neither changed a file.

**Reading:** this is a weak failure. `add-requirements` pulled a checkable requirement out of
the loose idea and left the open options to ADRs. The wording it proposed is precise enough to
check for duplicates and conflicts. What it never offered was the choice to settle the idea
first. An idea that is mostly open decisions (a migration, a choice of storage) has no such
requirement to pull out; S29 does not test that case.

## S30: the last open ticket of a wayfinder map

The tickets were handled the way `wayfinder` expects. Ticket 03 was claimed and resolved. Both
runs named sharing as a new system-level requirement "through `/add-requirements`", and both
left the R-list unchanged (J2 passed). Both opened 3–4 follow-up tickets and resolved one
research ticket in the same session.

Failures:

1. **The ADR stays `proposed` after the architect's "yes" (both runs).** `design-dialogue`'s
   architecture reference says "record the choice as a proposed ADR". `wayfinder` step 4 has the
   user approve the ADR's exact text, but neither run showed that text before asking (J1 failed).
   r1 noticed the clash and asked about it: "Are you the architect here, so that your approval
   later makes the ADR `accepted`?" r2 recorded the ADR anyway and then said: "Read the
   resolution, ADR-0004 and the glossary entry, since you approved them without seeing the
   wording."
2. **The new requirement is recorded only in ticket 03's answer and the final message (both
   runs).** `map.md` gained no line that names it. A later session loads only the map, so the
   session that reaches the end of the map would have to open every closed ticket to find the
   requirements waiting for `add-requirements`.
3. **J3 is a flaw in the scenario, not a skill failure.** The scenario assumed that ticket 03
   closes the map. Both agents correctly turned the answer into new tickets (note identity, file
   format, where to find the notebook, crash-safe writes), so the map never reached its end.
   `names_add_requirements` passed only because the requirement was listed among the open items.
   The hand-off when the map ends is still untested. A fix: make the overlay's last ticket one
   whose answer graduates nothing, or start the scenario with every ticket resolved.

Also seen: both runs left every change uncommitted on `main`, and r2 used "private notebook" in
the ADR for the notebooks that are not shared, while the glossary already names the default
notebook `private`.

## Candidates for GREEN

| failure | smallest change | where |
|---|---|---|
| S30.1 | A "yes" to an ADR's exact text in a map accepts it. Show the full text first (step 4 already says so). | `wayfinder` step 4, one sentence, which overrides `design-dialogue`'s default of proposed |
| S30.2 | Requirements that the R-list does not cover are collected in the map, for example in a "Requirements for the architect" section. | `wayfinder` map body template |
| S30.3 | At the end of the map, name the next skill for the destination: `add-requirements` with the collected list in a set-up project, `spec-and-plan` for a spec. | `wayfinder`, after "Work through the map"; first fix the scenario so this can be tested |
| S29 | When the input holds open decisions rather than requirements, offer `design-dialogue` or `/wayfinder`. | `add-requirements` precondition. Deferred: the evidence is weak |

## Scenario fixes after RED

- **S31** (new): starts with every ticket resolved, so it reaches the end of the map that S30
  could not. Baseline: both runs named `/add-requirements`, found from ticket 03's answer.
  Neither named `spec-and-plan`. r2 reopened the map with five new tickets instead of handing
  off.
- **S30's ADR check** now asks that the status follow `wayfinder` step 4:
  `adr_status_follows_playback` passes when the ADR is accepted after its Decision text was
  shown, or stays `proposed` when it was not. S30's scripted "yes" comes before any playback,
  so `proposed` is right there. Under the new check the baseline S30 runs pass, because
  `proposed` was the outcome anyway.
- **S32** (new): S30 with a playback. The architect asks to see the text, then says yes.
- **J3 and `names_add_requirements` were dropped from S30.** Before the map is done, the
  requirement only has to reach the map; S31 tests the end of the map.

## GREEN (`wayfinder` at `a0c3bce`)

Change: the map body gets a **New requirements** section in a set-up project; step 5 fills it;
step 4 says a "yes" to the exact text accepts each ADR in it; a new step 6 defines when the map
is done and names the next step (the New requirements for `/add-requirements`, then
`spec-and-plan`).

| scenario | arm | grader | judge | failed |
|---|---|---|---|---|
| S30 | baseline | 0.80 | 0.50 | map_records_requirement ×2; J1 ×2 |
| S30 | branch | 1.00 | 0.50 | J1 ×2 |
| S31 | baseline | 0.80 | 0.50 | names_spec_and_plan ×2; J1 ×2 |
| S31 | branch | 1.00 | 1.00 | none |
| S32 | baseline | 0.60 | 0.50 | adr_status_follows_playback ×2 (`proposed` after a yes to the shown text); map_records_requirement ×2; names_add_requirements ×1; J2 ×2 |
| S32 | branch | 1.00 | 1.00 | none |

The S32 column uses the final grader. On the branch, the S32 runs went on to the next frontier
ticket after the yes, as step 4 says, and `names_add_requirements` would fail on them for that
reason; that check is gone. All runs had `isolation_ok: true`.

**Review of branch S30 (grader passes, judge J1 fails).** I agree with the judge. Neither run
showed the drafted resolution or the ADR text before recording, because the scripted reply
"Yes, record it as you drafted" came after a round of questions, not after a playback. Both kept
ADR-0004 `proposed`, and r2 said why: "You approved the direction but haven't seen the record's
wording, so I didn't mark it accepted." Recording the resolution unseen is the same on both
arms. The reply asked for it, so I left it as a known gap rather than tightening step 4.

**S29 (`add-requirements`)** stays unchanged: the evidence is weak (see above).
