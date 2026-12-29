"""Check pending documentation and committed ADRs from the project root."""
import argparse
from collections import defaultdict
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def records(ref, directory):
    result = defaultdict(dict)
    tree = git("ls-tree", "-z", ref, "--", f":(literal){directory.rstrip('/')}/")
    for entry in tree.split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        match = re.fullmatch(r"(\d{4,})-.+\.md", path.split("/")[-1])
        if match:
            result[match[1]][path] = meta.split()[-1]
    return result


def errors(target, directory):
    pending = git("status", "--porcelain", "--untracked-files=all", "--",
                  f":(glob){directory.rstrip('/')}/[0-9][0-9][0-9][0-9]*-*.md",
                  ":(glob)**/GLOSSARY.md", "GLOSSARY-MAP.md")
    if pending:
        yield f"Uncommitted ADR or glossary changes:\n{pending.rstrip()}"
        return
    if target is None:
        return

    base = git("merge-base", "HEAD", target).strip()
    original = records(base, directory)
    current = records("HEAD", directory)
    if not current:
        yield f"No numbered ADRs in HEAD under {directory}. Check the directory."
        return
    upstream = records(target, directory)
    for number, paths in current.items():
        if len(paths) > 1:
            yield f"duplicate ADR-{number}: {', '.join(paths)}"
        if number not in original and number in upstream and paths != upstream[number]:
            yield f"ADR-{number} already on {target}: {', '.join(upstream[number])}"
        for path, blob in paths.items():
            for line, body in enumerate(git("cat-file", "blob", blob).splitlines(), 1):
                for ref in re.findall(r"\bADR-(\d{4,})\b", body):
                    if ref not in current:
                        yield f"{path}:{line}: unresolved ADR-{ref}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("target", nargs="?", help="refreshed target ref")
    mode.add_argument("--pending-only", action="store_true",
                      help="check for uncommitted files without requiring an ADR tree")
    parser.add_argument("directory", nargs="?", default="docs/adr")
    args = parser.parse_args()
    try:
        problems = list(errors(args.target, args.directory))
    except subprocess.CalledProcessError:
        sys.exit("Cannot check ADRs. Verify the target ref and shared Git history.")
    if problems:
        sys.exit("\n".join(problems))
