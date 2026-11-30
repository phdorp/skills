# Campaign: wayfinder as a requirements entry point (RED)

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
