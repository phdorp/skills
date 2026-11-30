# How can notes write a Markdown file so a crash never leaves a half-written note?

Type: research
Status: resolved

## Question

With only the Python 3.11+ standard library, on Linux and macOS, how does a program write or
replace a file so that a SIGKILL or power loss leaves either the old content or the new content,
never a partial file (QS-1)? Cover `os.replace` atomicity, `fsync` of the file and its directory,
where the temporary file must live, and anything that changes inside a git working tree (stray
temp files showing up in `git status`, editors holding the file).

## Answer

Findings: `docs/research/crash-safe-file-writes.md` on branch `research/crash-safe-file-writes`
(commit `ea78a64`, not merged).

- Procedure: write to `tempfile.mkstemp(dir=<target's directory>)`, then flush, then fsync the file,
  then `os.replace(tmp, target)`, then fsync the directory. The temp file must be on the same
  filesystem (otherwise `EXDEV`, checked).
- The atomic rename alone covers SIGKILL (QS-1): 0 torn files in 150 trials vs 82 of 100 with
  naive writes. fsyncs matter only for power loss or an OS crash (not simulated).
- macOS: `os.fsync` does not flush the drive cache; that needs `fcntl.F_FULLFSYNC`, which is slow
  and which git does not use by default. Not checked on macOS.
- New files: `os.replace` overwrites silently. `os.link(tmp, target)` then `os.unlink(tmp)`
  raises `FileExistsError` instead (checked).
- Caveats: `mkstemp` creates files with mode `0o600` (set it with `os.fchmod`); replacing a symlink
  replaces the link itself; an editor holding the old file can later overwrite the new content.
- git: leftover temp files show in `git status`, even with a leading dot. A `.notes-tmp/`
  directory holding a `.gitignore` of `*` hides them without touching the team's `.gitignore`
  (checked). Clean up old leftovers on the next run.
