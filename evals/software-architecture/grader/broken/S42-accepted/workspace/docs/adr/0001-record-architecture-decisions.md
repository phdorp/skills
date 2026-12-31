# 1. Record architecture decisions

## Status

accepted 2026-12-31

## Context

The architect decides the architecture; contributors and agents build it. Sightings must never be
lost (R-2, QG-1), a correction must keep what was recorded first (R-4, QG-2), and the export must
be accepted by eBird (R-3, QG-4), while one maintainer builds it at no cost (arc42 section 2).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

Decided centrally (needs an ADR the architect accepts):

- storage engine and on-disk data format (decisive for R-2; not chosen here);
- how corrections are recorded, as added records rather than overwrites (R-4);
- export format: eBird Record Format CSV, including its column order (R-3);
- interfaces between building blocks (CLI, store, exporter) and the dependency rule between them;
- versioning of the CLI and of the on-disk format;
- crosscutting conventions: units (time zone for `time`, count type), error handling, logging;
- third-party dependencies.

Left to the building blocks (no ADR):

- helpers inside one block, and the structure inside it;
- test layout.

## Consequences

Work that depends on a decision on the list waits until its ADR is accepted. The storage ADR
covers R-2 and R-4 together, because a correction must add a record that a crash cannot lose.

## Links

none
