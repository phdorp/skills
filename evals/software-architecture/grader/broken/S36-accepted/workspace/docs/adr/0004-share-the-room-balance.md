# 4. Rooms share their balance through a partial base

## Status

accepted 2026-12-24

## Context

Rooms differ only in their wall law (R-2, QG-2).

## Decision

Every room extends `PartialRoom`, which holds the balance, the ports and the results.

## Consequences

A change to the balance reaches every room; `Room.mo` changes once.
