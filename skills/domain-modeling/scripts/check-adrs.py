"""Check pending documentation and committed ADRs from the project root."""
import argparse
from collections import defaultdict
from functools import lru_cache
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def records(ref, directories):
    result = defaultdict(dict)
    for directory in directories:
        tree = git("ls-tree", "-z", ref, "--", f":(literal){directory}/")
        for entry in tree.split("\0"):
            if not entry:
                continue
            meta, path = entry.split("\t", 1)
            match = re.fullmatch(r"(\d{4,})-.+\.md", path.split("/")[-1])
            if match:
                result[directory, match[1]][path] = meta.split()[-1]
    return result


@lru_cache(maxsize=None)
def references(blob):
    return [(line, ref)
            for line, body in enumerate(git("cat-file", "blob", blob).splitlines(), 1)
            for ref in re.findall(r"\bADR-(\d{4,})\b", body)]


def unresolved(snapshot):
    numbers = {number for _, number in snapshot}
    missing = defaultdict(list)
    for paths in snapshot.values():
        for path, blob in paths.items():
            for line, ref in references(blob):
                if ref not in numbers:
                    missing[path, ref].append(line)
    return missing


def errors(target, directories):
    patterns = [f":(glob){directory}/[0-9][0-9][0-9][0-9]*-*.md" for directory in directories]
    pending = git("status", "--porcelain", "--untracked-files=all", "--",
                  *patterns, ":(glob)**/GLOSSARY.md", "GLOSSARY-MAP.md")
    if pending:
        yield f"Uncommitted ADR or glossary changes:\n{pending.rstrip()}"
        return
    # A glossary-only project may have no HEAD yet. After the pending check,
    # the index and HEAD agree for the selected records.
    for directory, pattern in zip(directories, patterns):
        if not git("ls-files", "--", pattern):
            print(f"warning: no numbered ADRs in {directory}. Verify the path.", file=sys.stderr)
    if target is None:
        return

    base = git("merge-base", "HEAD", target).strip()
    original = records(base, directories)
    current = records("HEAD", directories)
    if not current:
        yield "No numbered ADRs in HEAD. Check the selected directories."
        return
    upstream = records(target, directories)
    baselines = (original, upstream)
    for key, paths in current.items():
        _, number = key
        if len(paths) > 1:
            message = f"duplicate ADR-{number}: {', '.join(paths)}"
            if any(paths.keys() <= snapshot.get(key, {}).keys() for snapshot in baselines):
                print(f"warning: {message}", file=sys.stderr)
            else:
                yield message
        if key not in original and key in upstream and paths != upstream[key]:
            yield f"ADR-{number} already on {target}: {', '.join(upstream[key])}"

    # Compare counts per source and destination so moving a line doesn't create a finding.
    inherited = [unresolved(snapshot) for snapshot in baselines]
    for (path, ref), lines in unresolved(current).items():
        previous = max(len(missing.get((path, ref), [])) for missing in inherited)
        for index, line in enumerate(lines):
            message = f"unresolved ADR-{ref} at {path}:{line}"
            if index < previous:
                print(f"warning: {message}", file=sys.stderr)
            else:
                yield message


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("target", nargs="?", help="refreshed target ref")
    mode.add_argument("--pending-only", action="store_true",
                      help="check for uncommitted files without requiring an ADR tree")
    parser.add_argument("--directory", action="append", help="repeat for each ADR directory (default docs/adr)")
    args = parser.parse_args()
    try:
        directories = [path.rstrip("/") for path in args.directory or ["docs/adr"]]
        problems = list(errors(args.target, directories))
    except subprocess.CalledProcessError:
        sys.exit("Cannot check ADRs. Verify the target ref and shared Git history.")
    if problems:
        sys.exit("\n".join(problems))
