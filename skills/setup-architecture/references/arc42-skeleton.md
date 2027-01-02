# arc42 skeleton

Write `docs/architecture/arc42.md` with these twelve sections, in this order, each as a level-2
heading `## <n>. <name>`. The section names and one-line purposes are our own wording of the
arc42 template; for its full explanations and examples see [arc42.org](https://arc42.org) and
[docs.arc42.org](https://docs.arc42.org) (link, do not copy). Leave a section empty until there
is something to write: the document grows with the project.

```markdown
# <project>: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals
## 2. Constraints
## 3. Context and scope
## 4. Solution strategy
## 5. Building block view
## 6. Runtime view
## 7. Deployment view
## 8. Crosscutting concepts
## 9. Architecture decisions
## 10. Quality requirements
## 11. Risks and technical debt
## 12. Glossary
```

| section | holds |
|---|---|
| 1. Introduction and goals | `### Requirements overview` (the R-list), `### Quality goals`, `### Stakeholders`; tables as in `quality-requirements` › Where they live |
| 2. Constraints | what the architect cannot change: platforms, budget, dates, laws, licences, mandated technology; the `C-n` table as in `quality-requirements` › Where they live |
| 3. Context and scope | the system boundary, everything outside it the system talks to, what is out of scope, and figures (users, records, load) no scenario measures |
| 4. Solution strategy | the few fundamental ideas the solution rests on, each traced to a goal |
| 5. Building block view | the table `\| block \| responsibility \| may use \|`: the parts of the system, what each is responsible for, and which other blocks it may use |
| 6. Runtime view | how the parts work together in the scenarios that matter |
| 7. Deployment view | where it runs and how it gets there |
| 8. Crosscutting concepts | rules every part follows: naming, units, error handling, logging |
| 9. Architecture decisions | one sentence saying where the ADRs are, linked relative to this file (`../adr/` for `docs/adr/`), and a link to the "Record architecture decisions" ADR |
| 10. Quality requirements | the quality scenario table (`quality-requirements` › references/quality-scenario.md) |
| 11. Risks and technical debt | known risks and debt, each with what it threatens |
| 12. Glossary | a link to `GLOSSARY.md`; without one, the line "`GLOSSARY.md` is created with the first resolved term." |

## Existing documents

In a project that already documents its architecture, each section whose content lives in
another document (a README section, a wiki page, a design doc) gets one line linking it, such
as "See README › How it works", linked as `../../README.md#how-it-works`. That document stays where
and as it is; the arc42 file holds the link, never a copy of its content. A section whose
content lives nowhere yet starts empty, as in a fresh project.

## At setup

At setup, sections 1, 2, 5 and 10 get their empty tables and sections 9 and 12 their links in the
first turn. Rows follow once the architect confirms; section 5's rows follow once building
blocks are decided.
