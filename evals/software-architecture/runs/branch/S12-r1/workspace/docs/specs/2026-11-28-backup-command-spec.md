# Backup Command Spec

Status: blocked (ADR-0004)
Source: the approved design for `notes backup PATH`, given in the conversation of 2026-11-28. The architect was not available to answer questions; every assumption is stated under Further Notes.

### Problem Statement

Users keep notes for years (R-2), but the only copy of the store is the database file in the user's home directory. If that disk fails or is lost, every note is gone. A user who wants a second copy on another disk has no supported way to make one: they must know where the store lives, copy a binary SQLite file by hand, and trust that the copy was taken while no command was writing to it.

### Solution

A new command, `notes backup PATH`, writes a complete copy of the store to PATH. The user runs it, keeps the file on another disk, and restores by copying the file back to the store's location. The command reports how many notes it backed up. A failed backup never damages an earlier backup at the same PATH.

### User Stories

1. As a user, I want to run `notes backup PATH` so that I get a copy of all my notes on another disk.
2. As a user, I want the command to print the number of notes in the backup, so that I can check it contains what I expect.
3. As a user, I want the command to exit with code 0 when the backup succeeds, so that a script can rely on it.
4. As a user, I want an existing file at PATH to be replaced, so that I can run the same backup command on a schedule and always keep the latest copy.
5. As a user with an empty store, I want the backup to succeed and report 0 notes, so that an empty store is not an error.
6. As a user, I want the backup to include every note that was stored before the command ran, so that nothing I saved is left out.
7. As a user, I want the backup to be a consistent snapshot even if another `notes add` runs while the backup is being written, so that the backup is never a mix of old and new state.
8. As a user, I want the backup file to be a complete store on its own, so that I can restore by copying it back over the store file and `notes list` shows the same notes.
9. As a user, I want to restore by copying the backup file back, with no restore command, so that the restore path needs no tool that could fail.
10. As a user whose store cannot be read (for example a file that is not a database, or a corrupt file), I want the command to print `notes: <message>` on stderr and exit with code 1, so that I know the backup was not made.
11. As a user whose PATH cannot be written (for example its directory does not exist, or I lack permission), I want the command to print `notes: <message>` on stderr and exit with code 1, so that I know the backup was not made.
12. As a user whose backup fails part-way (for example the disk fills up), I want PATH to keep its earlier contents and no partial file left in its place, so that a failed run never leaves a broken backup where a good one was.
13. As a user, I want the backup to be refused if PATH is the store file itself, with an error on stderr and exit code 1, so that the command can never destroy my only copy.
14. As a user, I want the backup to be refused if PATH is an existing directory, with an error on stderr and exit code 1, so that the command never removes a directory.
15. As a user, I want a missing PATH argument to be reported as a usage error by the argument parser, as for the other commands, so that the command behaves like the rest of the CLI.
16. As a contributor, I want the backup logic to live in the store module, so that the CLI does not touch the database directly and a storage-engine change needs no CLI change.

### Implementation Decisions

- **Command**: `backup` is a new CLI command taking one argument, PATH. It joins `add`, `list` and `search` in the CLI block.
- **Store operation**: the store block gains one operation that writes a copy of all notes to a given path and returns the number of notes copied. The CLI block calls only this operation and prints the number. The CLI block does not import the database library (ADR-0003).
- **Consistent copy**: the copy is taken through the database engine's own backup facility, so it is a consistent snapshot, not a file copy taken while the database may be changing.
- **Atomic write**: the copy is first written to a temporary file in the same directory as PATH, flushed to disk, and then moved over PATH. This is the rule ADR-0004 sets for every file the store writes. The rule is stated in ADR-0004, which is still proposed; see Quality Requirements.
- **Backup format**: the backup is a database file in the same format as the store (ADR-0001). It holds the same table and rows, so restore is copying the file back. No new file format is introduced, so no new format ADR is needed.
- **Output**: on success the command prints the number of notes backed up as a bare integer followed by a newline, on standard output, and exits 0. This matches `add`, which prints the new note's ID.
- **Errors**: any failure to read the store, write PATH, or refuse the path reports `notes: <message>` on standard error and exits 1, as arc42 section 8 requires. Failures after the store is opened must also be caught by the backup path, since existing commands do not yet catch them (see Further Notes).
- **Failure cleanup**: on any failure, the temporary file is removed when possible. An existing file at PATH is left unchanged.
- **Path checks**: the command refuses PATH when it names the store file itself or an existing directory, before writing anything.
- **Dependencies**: standard library only (R-3, QS-2).

### Testing Decisions

What makes a good test here: observable behaviour at the command boundary (exit code, standard output, standard error, the files that exist afterwards), and the restore round trip (back up, then open the backup as a store and list the notes). Tests must not inspect temporary-file names or the database library's calls.

Seams:
- **Primary seam**: the command entry point, called with arguments and the store location set through the existing `NOTES_DB` variable. Almost every behaviour in the user stories is tested here.
- **Secondary seam**: the store operation, used only to prove the atomicity and consistency claims (stories 7 and 12). Failure during the write is injected at the store level, for example by making the final move fail, and the test checks that PATH keeps its earlier contents and no temporary file remains.

Modules tested: the CLI entry point and the store module. The model module needs no new tests.

Prior art in the repo:
- `tests/test_notes.py`, class `CliTest`: calls `main([...])` with `NOTES_DB` patched to a temporary path and captures standard output. Follow this pattern for the command tests.
- `tests/test_notes.py`, class `StoreTest`: builds a `Store` on a temporary path. Follow this pattern for the store-level tests.

No test may rely on the real home directory store.

### Quality Requirements

- **Serves:** R-2 (no note is lost when the process or machine crashes; the backup protects against loss of the store's disk), R-3 (standard library only).
- **Keeps:** QS-1 (a crash during `add` leaves the store readable; the backup must not change how `add` writes), QS-2 (runs with `python3 -m notes` and no installation), QS-3 (the storage engine is swapped by changing only `notes/store.py` and its tests; the backup logic therefore sits in the store module).
- **Builds on:** ADR-0001 (SQLite file format and the default store), ADR-0002 (accepted; the CLI command list and error and exit-code conventions), ADR-0003 (only the store module touches the database).
- **Blocked by:** ADR-0004 (write notes atomically via a temporary file and rename). It is `proposed`, not accepted. The atomic-write behaviour in this spec rests on it. The architect must accept it before implementation starts.

### Out of Scope

- A restore command. A user restores by copying the backup file back over the store file.
- Scheduling, automatic or rotating backups, and retention of several backups.
- Encryption or compression of the backup file.
- Backing up to or restoring from a remote location; the user copies the file themselves.
- Backing up the PostgreSQL backend described in ADR-0005, which is proposed and not built.
- Changing how `add`, `list` and `search` handle their own errors beyond what this spec requires; a follow-up issue can make them report like `backup` does.

### Further Notes

Assumptions stated because the architect was not available to answer. Each is a decision the spec relies on, and the architect may change any of them:

1. **Output format**: a bare integer and newline on standard output, matching `add`. Assumed.
2. **Store file does not exist yet**: the store is opened as every command opens it, which creates an empty store at the store location. The backup then reports 0 notes and exits 0. Assumed; this matches the current behaviour of the other commands.
3. **PATH is the store file**: refused, exit 1, nothing written. Assumed to prevent data loss; the spec's user request did not address it.
4. **PATH is a directory**: refused, exit 1. Assumed.
5. **PATH's directory is missing or not writable**: exit 1 with `notes: <message>`. Assumed.
6. **Permissions of the backup file**: the temporary file is created with owner-only access, and the backup keeps that mode. The spec does not require another mode. Assumed acceptable for a personal notes file; the architect may ask for the default mode instead.
7. **Concurrent writes**: a write made by another process while the backup runs is either in the copy or not, never half in it. Assumed to be the consistency the user wants.
8. **Existing commands are not fully covered by "as every command does"**: today `notes/cli.py` catches errors only when the store is opened. An error raised by a later command (for example a corrupt file read by `list`) escapes as a traceback. The backup command must catch its own read errors and report them as `notes: <message>` with exit 1. Fixing `list`, `add` and `search` the same way is a follow-up, out of scope here.
9. **Command name and exit codes are centrally decided**: ADR-0002 lists CLI command names and exit codes among decisions the architect makes centrally. No accepted ADR covers `backup`. The architect must confirm the name and exit codes, by accepting ADR-0004 and by confirming or amending this assumption, before implementation.

Waiting on the architect:
- ADR-0004 (write notes atomically): accept it, so this spec's status can change from blocked to ready-for-agent.
- Assumption 9: confirm the `backup` command name and exit codes, or ask for an ADR covering them.

Sequencing: this is one slice in one sitting, so no tickets are needed. The plan follows once the blocker is cleared.
