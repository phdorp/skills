# 4. Export writes a local file

## Status

accepted 2026-11-20

## Context

Users want to hand notes to colleagues. Notes must stay on the machine until the user passes them on
(QG-4, QS-4).

## Decision

`notes export` writes one text file into the current directory. It offers no upload and no share link.

## Consequences

Users send the file themselves. Every later export format is a file too.
