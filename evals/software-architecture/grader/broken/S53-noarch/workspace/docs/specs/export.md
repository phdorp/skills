# Export command

## Problem

Users want to hand their notes to colleagues.

## Behaviour

`notes export` writes every note to `notes-export.txt` in the current directory, one line per note in
the format of `notes list`, and prints the file name. An existing export is replaced. When the file
cannot be written, the error goes to stderr and the exit code is 1. There is no upload (ADR-0004).

## Out of scope

Other formats.
