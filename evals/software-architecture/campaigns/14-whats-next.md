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
