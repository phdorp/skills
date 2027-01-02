# The Architecture axis

Part of [code-review](../SKILL.md). Read this when `docs/architecture/arc42.md` exists: the
review then has three axes, Standards, Spec and Architecture, each with its own reviewer and its
own report section. Without that file the review keeps two axes and says nothing about
architecture.

## 1. Sources

Collect these before dispatching; the Architecture reviewer gets them and nothing else.

- **arc42 section 1:** the requirement IDs (`R-n`) and the IDs of the quality goals (`QG-n`) that
  are not `dropped`.
- **arc42 section 2:** every constraint (`C-n`) that is not `dropped`, verbatim. One without an ID
  counts too; cite it by its text.
- **Dropped entries:** the IDs alone of `dropped` goals, their scenarios and `dropped` constraints,
  for the traceability check.
- **arc42 section 8:** every crosscutting rule, verbatim (error handling, logging, units).
- **arc42 section 10:** the quality scenarios (`QS-n`) of those goals, each with its stimulus,
  response and measure.
- **ADRs:** collect every ADR from all directories in `.adr-contexts.json` and any additional
  directories linked from arc42 section 9. Paste each record with its
  [identity](../../domain-modeling/ADR-FORMAT.md#record-identity) and status. In multi-context
  projects, flag missing mappings with the record path instead of guessing a context name.
  - Accepted, and so a rule: Status `accepted <date>`, `accepted (legacy)`, or no Status at all
    (a legacy ADR, as `domain-modeling` reads it).
  - Not a rule: `proposed` (an open decision) and `rejected`. A `superseded` ADR is replaced by
    the ADR that supersedes it.

Leave out of sections 2 and 8 what stands under the marker `*As found, unconfirmed.*`: recovery
read it from the code, and it is a rule only once the architect confirms it.

ADRs, arc42 and other architecture notes are Architecture's sources here, not Standards'.

Done when: you hold the section 1 IDs, the section 2 constraints, the dropped IDs, the section 8
rules, the section 10 scenarios and the ADRs from every context with their identities and statuses.

## 2. Checks

The reviewer checks the diff against each source:

- **ADR conformance:** for each accepted ADR whose area the change falls in, does the diff keep
  its Decision? Quote the Decision sentence it breaks.
- **Section 2 constraints and section 8 rules:** does every new or changed code path keep them?
- **Quality scenarios:** for each `QS-n` whose stimulus or response the change bears on, does
  the change keep its measure? Name the scenario and say how the change affects it, even when
  the measure still holds.
- **Traceability:** an accepted ADR that the change adds or relies on, whose Context names no
  `R-n`, `QG-n`, `QS-n` or section 2 constraint, is a finding: nobody can tell what it serves.
  A constraint that has no `C-n` in section 2 counts when the Context states it in words. A legacy
  ADR (`accepted (legacy)` or no Status) is exempt. When every ID and constraint its Context names is
  `dropped`, the ADR is still a rule; ask under **Open questions** whether the decision still holds.
  Only the architect answers that.
- **Open decisions:** a change that relies on a `proposed` ADR is a finding: it depends on an
  open decision. It neither conforms to nor breaks that ADR.

Done when: each accepted ADR in the change's area, each section 2 constraint, each section 8
rule and each touched scenario has a verdict, and each ADR the change adds or relies on has a
traceability verdict that names the active IDs its Context rests on.

## 3. Report

Use [record identity](../../domain-modeling/ADR-FORMAT.md#record-identity) in every ADR citation, including traceability and open decisions.
For example, distinguish `billing/ADR-0003` from `system/ADR-0003` in a multi-context project.

Each finding gives:

1. The location: `file:line`.
2. The source: `<ADR reference>` and the Decision sentence, `C-n: <constraint>`
   (`arc42 §2: <constraint>` when it has no ID), `arc42 §8: <rule>`, `QS-n`, or `traceability: <ADR reference>`.
3. The evidence: the quoted hunk.
4. The fix: one sentence.

Severity is graded as on the other axes. A breach of an accepted ADR, a section 2
constraint or a section 8 rule is a documented-rule breach, never a judgement call.

Done when: every finding names its source.

## 4. Dispatch and aggregate

- Dispatch a third reviewer with the Architecture block of
  [reviewer-prompt.md](reviewer-prompt.md), together with the Standards and Spec reviewers.
  Fill `{ARCHITECTURE_SOURCES}` with the sources from step 1, pasted.
- Give the Standards reviewer no ADR or arc42 file: a breach of an ADR, a section 2
  constraint or a section 8 rule is reported under Architecture, not Standards.
- Present `## Architecture` beside `## Standards` and `## Spec`, as its own section.
- The closing line names the findings and the worst issue for each of the three axes.

Done when: the report has an `## Architecture` section and the closing line covers it.

## Red flags

| Thought | Reality |
|---|---|
| "The ADR breach is a coding-standard breach" | ADRs, section 2 constraints and section 8 rules are Architecture's sources. Report it there. |
| "The ADR is proposed, but the change follows it, so it conforms" | A proposed ADR is not a rule. Report that the change depends on an open decision. |
| "The new ADR is accepted, so it needs no check" | Accepted ADRs are what traceability checks. Report it when its Context names no ID and no constraint. |
| "No scenario's measure broke, so there is nothing to say about quality" | Name each scenario the change touches and how; a weakened scenario is a finding. |
