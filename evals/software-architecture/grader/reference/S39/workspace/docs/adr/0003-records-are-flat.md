# 3. Records are flat

## Status

accepted 2026-10-15

## Context

The accounts read the export by column name. `toCsv` takes the columns from the record's own fields.

## Decision

Every value of a parcel is a field of its own record. No record holds another record.

## Consequences

A new kind of parcel is exported without a change to `toCsv`.
