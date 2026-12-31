# Version command

## Problem

Users report problems that a newer release already fixes.

## Behaviour

`notes version` prints the installed version. `notes version --check` prints it too, followed by
`newer release: X` when a newer release exists. When that cannot be determined, nothing more is
printed. Both exit 0 (ADR-0004).

## Out of scope

Installing the newer release.
