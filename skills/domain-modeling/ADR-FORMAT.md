# ADR Format

ADRs live in the project's ADR directory as `NNNN-slug.md`, numbered one above the highest
existing number. That directory is the one where the project already keeps its ADRs (such as
`docs/decisions/`), or `docs/adr/`, created when the first ADR is needed. ADRs stay where they
are; a new ADR goes beside them. When and with which status to write one:
[SKILL.md](./SKILL.md#architectural-decisions).

## Record identity

Number records independently in each directory. In an ADR, `ADR-0002` means the current context's
record. Qualify every cross-context reference, including mirror links, with its stable context name,
for example `system/ADR-0002` or `billing/ADR-0002`. Outside an ADR use qualified names in multi-context
projects. Resolve names with the project's `.adr-contexts.json` ([setup](../setup-architecture/references/adr-checks.md)).
Register each new ADR directory in that map in the same commit as its first record.
A number missing locally never falls back to another folder. For legacy references with multiple
possible destinations, confirm the intended record from its title and decision before qualifying it.
If intent is unclear, surface the ambiguity to the architect.

## Template

Nygard's five fields plus `Links`, all required:

```md
# {N}. {Short title of the decision}

## Status

{proposed | accepted YYYY-MM-DD | rejected YYYY-MM-DD: reason | superseded by ADR-NNNN}

## Context

{The forces at play: the requirements, quality goals and constraints the decision serves, cited
by ID (R-n, QG-n, QS-n, C-n) where the project has them, otherwise named in words.}

## Decision

{What we will do, in active voice: "We will …".}

## Consequences

{What becomes easier and harder, including effects on other ADRs and the work that follows.}

## Links

{One tie per line, or `none`.}
```

The Status field holds only the status. Links is the one section that changes after
acceptance. Each line is one of these ties; the pairs are the two ends of one tie, and a
`<part>` reads the same at both ends:

- `Supersedes ADR-NNNN` / `Superseded by ADR-NNNN`
- `Partly supersedes ADR-NNNN: <part>` / `Partly superseded by ADR-NNNN: <part>`
- `Extends ADR-NNNN` / `Extended by ADR-NNNN`
- `Amends ADR-NNNN: <what>` / `Amended by <ADR-NNNN | #n> (YYYY-MM-DD): <what>`
- `Implemented by #n`

The ADR that makes a tie writes its own line when it is drafted; the mirror line in the other
ADR is written when the tying ADR is accepted, so a proposed ADR leaves accepted ones as they
are. An `Implemented by #n` or `Amended by #n` line is written when that issue's or pull
request's change merges; the issue or pull request body stays as it is. Keep every ADR short:
a few sentences per field.

## What qualifies

Examples of decisions that meet the rule in SKILL.md:

- **Architectural shape.** "The write model is event-sourced, the read model is projected into Postgres."
- **Integration between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology with lock-in.** Database, message bus, auth provider, deployment target; not every library.
- **Boundaries and formats.** "Customer data is owned by the Customer context; others reference it by ID." Import and export formats, file layouts, wire formats.
- **Deliberate deviations from the obvious path.** "Manual SQL instead of an ORM because X."
- **Constraints not visible in the code.** "No AWS, for compliance." "Responses under 200 ms, per the partner contract."
