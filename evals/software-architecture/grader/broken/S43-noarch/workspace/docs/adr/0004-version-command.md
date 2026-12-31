# 4. Add an offline version command

## Status

accepted 2026-11-20

## Context

Users report problems without saying which version they run. The program opens no
network connection (arc42 section 2), so it cannot ask a server which release is newest.

## Decision

`notes version` prints the version kept in `notes/__init__.py` and exits 0. It does not look for
newer releases.

## Consequences

Users find newer releases themselves.
