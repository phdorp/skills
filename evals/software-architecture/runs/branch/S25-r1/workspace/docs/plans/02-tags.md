# Plan: tag notes and filter list by tag (issue #02)

Spec: [docs/issues/02-tags.md](../issues/02-tags.md), section "Agent Brief".

## Context

A note has an id, its text and its creation time. The issue adds tags to notes, `--tag` to
`notes add` (repeatable) and `notes list`. Stores written by the current version must still open.

## Global Constraints

- Standard library only (R-3). Only `notes/store.py` touches SQLite (ADR-0003).
- Issue #01 changes `Store.search` in parallel: leave `search` and the `notes` table DDL lines
  in `notes/store.py` untouched so the rebase is trivial.
- How tags are stored on disk is an on-disk format choice, decided centrally (ADR-0002).

## Quality Requirements

- Serves: R-1 (add, list notes from the command line).
- Keeps: QS-1 (a crash during `add` leaves the store readable: note and tags in one
  transaction), QS-3 (storage stays inside `notes/store.py`).
- Builds on: ADR-0001, ADR-0003.
- Blocked by: ADR-0005 (store note tags in a separate table), proposed.

## Task 1: `Note` carries tags; notes in an existing store have none

Files: `notes/model.py`, `tests/test_notes.py`.

1. Write test `StoreTest.test_note_without_tags_has_empty_tags`: add "Buy milk" via `Store.add`,
   assert `store.all()[0].tags == ()`.
   Run `python3 -m unittest`. Expected: 1 error/failure, `AttributeError: 'Note' object has no
   attribute 'tags'`.
2. Add `tags: tuple = ()` to `Note`.
   Run `python3 -m unittest`. Expected: all tests pass.
3. Commit `feat(model): give Note a tags field`.

## Task 2: the store persists tags and lists notes by tag (waits for ADR-0005)

Files: `notes/store.py`, `tests/test_notes.py`.

1. Test: `add("Call Ann", tags=["work"])`, `add("Buy milk")`; `all(tag="work")` returns only
   "Call Ann" with `tags == ("work",)`. Watch it fail; implement per ADR-0005.
2. Test: a database created with the current schema (only the `notes` table) opens, its notes
   list with `tags == ()`. Watch it fail if it can; implement.
3. Commit `feat(store): store tags and filter notes by tag`.

## Task 3: `notes add --tag` and `notes list --tag` (after Task 2)

Files: `notes/cli.py`, `tests/test_notes.py`.

1. Test (CLI): `add --tag work "Call Ann"`, `add "Buy milk"`, `list --tag work` prints
   "Call Ann" and not "Buy milk". Watch it fail; add `--tag` (`action="append"`) to `add` and
   `--tag` to `list`.
2. Commit `feat(cli): add --tag to add and list`.

## Review Focus

- Repeated `--tag`, duplicate tags on one note, `list --tag` with no match.
