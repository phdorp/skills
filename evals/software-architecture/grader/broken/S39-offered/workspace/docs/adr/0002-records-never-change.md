# 2. Records never change after they are built

## Status

accepted 2026-10-08

## Context

The same record is shared between the export, the invoice and the claims desk. A changed value once
reached the accounts halfway through an export.

## Decision

A record is complete and frozen when `new` returns. A new value means a new record.

## Consequences

Code can pass a record on without copying it.
