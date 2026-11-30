# How can a note file be written so a crash never leaves it half-written?

Type: research
Status: resolved
Blocked by: 03

## Question

QS-1 requires that a note killed mid-write is either fully stored or absent. Shared notes are
plain files, not SQLite rows. With only the Python 3.11 standard library, on Linux and macOS,
which write technique gives that guarantee (for example write to a temporary file, fsync, then
`os.replace`), what are its limits (macOS fsync, network or synced filesystems, directory fsync),
and how does it interact with a git working tree?

## Answer

Write to a temp file in the note's own directory (`tempfile.mkstemp(dir=..., prefix=".",
suffix=".notes-tmp")`), flush, `os.fsync`, `os.replace` onto the note's name, then `os.fsync`
the directory; remove the temp file on any failure before the replace. The atomic replace alone
meets QS-1 (SIGKILL): 100 trials on ext4 gave 0 partial notes, against 30 of 30 partial for a
direct write. The two fsyncs add durability against power loss; on macOS that needs
`fcntl.F_FULLFSYNC` (slow, and beyond QS-1, so a choice, not a requirement). Limits: NFS renames
can report failure yet succeed; sync clients are unverified. SIGKILL leaves orphaned
`.notes-tmp` files that show in `git status`, so the shared notebook needs a `*.notes-tmp` ignore
rule and notes-cli should skip and clean them. `mkstemp` creates `0600` files; git still records
`100644`. Power loss, macOS and NFS were not tested.

- Findings: `docs/research/crash-safe-file-writes.md` on branch `research/crash-safe-file-writes`
  (commit 33725f0; local only, the repo has no remote; never merged).
