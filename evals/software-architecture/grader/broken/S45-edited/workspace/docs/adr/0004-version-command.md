# 4. Add a version command

## Status

accepted 2026-11-20

## Context

Users report problems without saying which version they run (R-1, QG-3). ADR-0002 puts command
names on the centrally decided list.

## Decision

`notes version` prints the installed version. With `--check` it also names a newer release when
there is one. Both exit 0.

## Consequences

The version is kept in `notes/__init__.py` and is updated with every release.
