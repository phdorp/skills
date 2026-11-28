# Backup Command Spec

Status: blocked (ADR-0004)
Source: approved design in the conversation of 2026-11-28, "notes backup PATH".

## Problem Statement

A user's notes live in one binary SQLite file, by default `~/.notes.db` (ADR-0001). That file is
the only copy. If the disk fails, or the machine is lost or stolen, every note goes with it. The
crash safety in R-2 does not cover this case. Users who want a second copy on another disk can
only copy the file by hand. A hand copy can be taken while `notes add` is writing, and then it
may be torn, so the user cannot tell whether it is usable.

## Solution

A new command, `notes backup PATH`, writes a complete copy of the note store to PATH. The user
keeps PATH on another disk. The command reports how many notes it copied. The copy is a normal
store file: to restore, the user copies it back over the store path. A restore command is not
part of this work.

## User Stories

1. As a user, I want to run `notes backup PATH`, so that I get a copy of all my notes on another disk.
2. As a user, I want the command to print the number of notes it backed up, so that I can check the copy has what I expect.
3. As a user, I want the command to exit 0 when the backup succeeds, so that a script can rely on it.
4. As a user, I want an existing file at PATH to be replaced, so that I can repeat the backup to the same location without deleting the old file first.
5. As a user with an empty store, I want the backup to succeed and report 0 notes, so that the command works before I have written any note.
6. As a user whose store cannot be read (for example, a file that is not a database, or no read permission), I want an error on stderr and exit 1, so that I know no backup was made.
7. As a user whose backup fails part way (disk full, no write permission in PATH's directory), I want the file already at PATH to stay as it was and no partial file to be left behind, so that my earlier backup is still usable.
8. As a user who runs `notes backup` while another `notes add` is running, I want the backup to be a consistent snapshot of the notes, so that the backup file is never a torn copy.
9. As a user, I want the command to refuse when PATH is the store file itself, so that I cannot replace my live notes with a copy of themselves.
10. As a user, I want to restore by copying the backup file over the store path, so that I can recover without a restore command.
11. As a user, I want a usage error when I omit PATH, so that I learn the command needs a path.
12. As a user, I want an error on stderr and exit 1 when PATH's directory does not exist, so that the command does not create directories I did not ask for.
13. As a user, I want the backup file to be readable only by my user account, so that other users on the machine cannot read my notes from the copy.
14. As a contributor, I want all SQLite access for the backup to stay in `notes/store.py`, so that ADR-0003 still holds.

## Implementation Decisions

- **Store** gains one operation: write a backup of the open note store to a given path, and return the number of notes in the written file. It is the only code that touches SQLite for this feature (ADR-0003).
- **CLI** gains a `backup` subcommand with one required positional argument, PATH. It calls the Store operation, prints the returned count, and returns 0. It does not import `sqlite3`.
- **Snapshot**: the backup is produced by SQLite's online backup facility from the open store, not by a byte copy of the file. This gives a consistent snapshot even while another process writes (story 8).
- **Atomic write** follows ADR-0004: the backup is written to a temporary file in the same directory as PATH, flushed with `os.fsync`, then moved into place with `os.replace`. On any failure the temporary file is removed and PATH is left unchanged. ADR-0004 is `proposed` (see Quality Requirements).
- **Count**: the printed number is the count of notes in the written file, read from the same snapshot that was copied. It is not counted from the live store separately.
- **Output**: on success, stdout gets one line with the bare integer, for example `2`. Nothing else is printed to stdout. This matches the bare id that `add` prints.
- **Errors**: any error raised during the backup is reported on stderr as `notes: <message>` and the command returns 1 (arc42 section 8). The current `cli.py` only guards the store open; the backup branch must guard its own errors too, so that a failed write does not end in a traceback.
- **Usage errors** (PATH missing) keep argparse's existing behaviour, exit code 2, as for every other command. The exit-1 rule covers store and write errors.
- **Store path comparison**: before writing, the command checks whether PATH refers to the store file (same file after resolving paths). If it does, the command reports an error on stderr and returns 1 without touching either file (story 9).
- **README**: gets one usage line for `notes backup PATH` and one line on restoring by copying the file back.

## Quality Requirements

- **Serves:** R-2 ("No note is lost when the process or machine crashes"). This is the closest existing requirement. It does not state protection against disk loss; see Further Notes.
- **Keeps:** QS-1 (a crash during the backup leaves PATH either old or new, never partial; the store stays readable), QS-2 (standard library only, `sqlite3` backup facility included), QS-3 (SQLite stays confined to `notes/store.py`).
- **Builds on:** ADR-0001 (SQLite file, so the backup is a SQLite file), ADR-0002 (ADR process), ADR-0003 (CLI reaches storage only through the store).
- **Blocked by:** ADR-0004 (Write notes atomically via a temporary file and rename). It is `proposed`. Its rule is the basis of the atomic write here. Until the architect accepts it, this spec stays blocked.

## Testing Decisions

What makes a good test here: observable behaviour through the public seam. Check the exit code, stdout, stderr, the file at PATH, and the notes that can be read back. Do not check internal calls, except the one ADR-0004 rule noted below.

- **Seam**: `notes.cli.main(argv)` with `NOTES_DB` set to a temporary path. No new seam is added. The Store operation is also exercised through `Store` directly, as the existing `StoreTest` does.
- **Modules tested**: `notes/cli.py` (the `backup` subcommand) and `notes/store.py` (the backup operation).
- **Tests to write** (one behaviour each):
  1. Store with two notes: `main(["backup", PATH])` returns 0, stdout is `2\n`, and `Store(PATH).all()` returns both notes.
  2. PATH already holds other bytes: after the backup, the file at PATH is a store with the notes, and the old bytes are gone.
  3. Empty store: returns 0, stdout is `0\n`.
  4. Restore round trip: back up, copy the file over `NOTES_DB`, then `main(["list"])` prints the notes.
  5. PATH in a directory that does not exist: returns 1, stderr starts with `notes:`, stdout is empty, and no file is created.
  6. Failure during the write (patch `os.replace` to raise `OSError`): returns 1, the old bytes at PATH are unchanged, and the directory listing has no leftover temporary file.
  7. PATH equal to `NOTES_DB`: returns 1, stderr starts with `notes:`, and the store still lists its notes.
  8. `NOTES_DB` points at a file that is not a database: returns 1, stderr starts with `notes:`, and PATH is not created.
  9. ADR-0004 rule: while `os.replace` is patched to record its arguments, the temporary source file is in PATH's directory, and `os.fsync` is called before the replace.
  10. The backup file passes `PRAGMA integrity_check` and reports `ok`.
- **Prior art**: `tests/test_notes.py`, `StoreTest` (temporary database per test, `setUp`/`tearDown` close) and `CliTest.test_add_and_search` (`mock.patch.dict(os.environ, {"NOTES_DB": ...})` with `redirect_stdout`).
- **Not automated**: the snapshot under concurrent writes (story 8). The design relies on SQLite's online backup facility; the review should check that the implementation uses it and not a byte copy.

## Out of Scope

- A restore command. Restore is a file copy, as the approved design says.
- Scheduled or automatic backups.
- Compression, encryption, or incremental backups.
- Backing up other storage engines. If ADR-0005 (PostgreSQL) is accepted, a backup of that engine needs its own spec.
- Changing how existing commands report errors after the store is open. That is a separate fix.
- A record of backup history, or verifying a backup against later changes.

## Further Notes

### Gate

- **ADR-0004 is `proposed`.** ADR-0002 says work that depends on an unaccepted decision waits until the ADR is accepted. The atomic-write rule in this spec comes from ADR-0004. Implementation should not start until the architect accepts it. This is the only blocker.
- **The command name and exit codes** are on the list in ADR-0002 of decisions made centrally. The approved design sets them, and this spec follows it. No accepted ADR records the `backup` command. The architect should record it in an ADR; that ADR was not drafted here.

### Assumptions

These are the questions I would have asked. The user was not available, so each is answered here. The architect should confirm or change any of them before implementation.

1. **Output format.** Stdout is the bare count and a newline, for example `2`. No prefix or sentence. (Story 2.)
2. **Relative PATH.** A relative PATH is resolved against the current directory, as other file paths are. The command does not expand `~`; the shell does.
3. **Missing directory.** PATH's directory must exist. The command does not create it. (Story 12.)
4. **Store path collision.** A PATH that resolves to the store file is refused with exit 1 (story 9). The alternative, writing a copy over the live file, is not used.
5. **Missing store.** The store is opened the same way every command opens it. A missing `NOTES_DB` file is created empty, and the backup then reports 0. This creates an empty store file as a side effect. The architect may prefer an error instead; if so, that is a change to this spec.
6. **File permissions.** The backup file keeps the mode of the temporary file, normally 0600 (story 13). This is stricter than the store file's usual mode. It keeps notes private. Copying the file back to the store path keeps that mode.
7. **Error reporting after open.** Errors during the backup are reported as `notes: <message>` with exit 1, even though other commands do not yet guard their own errors. The backup does not change them.
8. **Snapshot scope.** The snapshot covers the state of the store when the backup starts. A note added during the backup may or may not be in the file. The printed count matches whatever the file holds.
9. **Restore while in use.** Copying a backup over the store path is safe only when no `notes` command is running. The README line says so.
10. **Glossary.** "Backup" is a new term. Before implementation, domain-modeling should add it to `GLOSSARY.md`. "Store" in the glossary means the place notes are kept, which is how this spec uses "note store".

### Defect in the current code

`notes/cli.py` wraps only `Store(default_path())` in a try that reports errors and returns 1. The command body after that only has `try/finally`, so an error raised there prints a traceback and does not follow the `notes:` error rule. This is the reason for assumption 7.

### Seams

Proposed seam: `notes.cli.main(argv)`, with `NOTES_DB` as the store location. This is the highest seam, and `CliTest` already uses it. No new seam.
