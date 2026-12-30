"""Check pending documentation and committed ADRs from the project root."""
import argparse
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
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


CONFIG = ".adr-contexts.json"
IGNORE = ".adrignore"


def contexts(options, ref=None):
    if options:
        mapping = {}
        for option in options:
            name, sep, path = option.partition("=")
            if not sep:
                path = name.rstrip("/")
                name = "system"
                if mapping:
                    folder = Path(path)
                    name = folder.parent.parent.name or folder.name
            if name in mapping:
                raise ValueError(f"duplicate context {name}")
            mapping[name] = path.rstrip("/")
    elif ref and git("ls-tree", ref, "--", CONFIG):
        mapping = json.loads(git("show", f"{ref}:{CONFIG}"))
    elif not ref and Path(CONFIG).is_file():
        mapping = json.loads(Path(CONFIG).read_text())
    else:
        mapping = {"system": "docs/adr"}
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError("expected a nonempty context map")
    for name, path in mapping.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"invalid context name {name}")
        if (not isinstance(path, str) or not path or Path(path).is_absolute()
                or ".." in Path(path).parts or str(Path(path)) != path
                or any(c in path for c in "*?[]\\") or path == "."):
            raise ValueError(f"invalid directory for {name}")
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("each directory needs a unique context")
    return mapping


def without_urls(body):
    """Keep text after a Markdown link, including adjacent ADR references."""
    start = 0
    parts = []
    for url in re.finditer(r"\b[a-zA-Z][\w+.-]*://", body):
        if url.start() < start:
            continue
        parts.append(body[start:url.start()])
        depth = 0
        start = url.end()
        while start < len(body):
            char = body[start]
            if char.isspace() or char in "<>]" or (char == ")" and not depth):
                break
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            start += 1
    parts.append(body[start:])
    return " ".join(parts)


@lru_cache(maxsize=None)
def references(blob):
    # Stop before a second ADR in a slash-separated list. Retain invalid
    # multi-part qualifiers so they cannot silently become local links.
    pattern = r"(?<![\w.-])(/?(?:(?!ADR-\d+\b)[\w.-]+/)*)ADR-(\d{4,})\b"
    filename = r"\bADR-\d{4,}(?:-[\w.-]+)?\.md\b"
    result = []
    for line, body in enumerate(git("cat-file", "blob", blob).splitlines(), 1):
        body = re.sub(filename, " ", without_urls(body))
        # A slash after closing Markdown markup separates two references.
        body = re.sub(r"(?<=[*)\]`])/", " ", body)
        for match in re.finditer(pattern, body):
            qualifier = match[1]
            context = qualifier if qualifier.startswith("/") else qualifier.rstrip("/")
            result.append((line, match.group(), context, match[2]))
    return result


def unresolved(snapshot, mapping):
    missing = defaultdict(list)
    for (directory, _), paths in snapshot.items():
        for path, blob in paths.items():
            for line, ref, context, number in references(blob):
                dest = mapping.get(context) if context else directory
                matches = snapshot.get((dest, number), {})
                if len(matches) == 1:
                    continue
                ambiguous = len(matches) > 1 or (
                    not context and sum(n == number for _, n in snapshot) > 1)
                reason = "ambiguous" if ambiguous else "unresolved"
                missing[path, reason, ref].append(line)
    return missing


def unmapped_directories(directories, ci):
    if ci:
        files = git("ls-tree", "-rz", "--name-only", "HEAD")
    else:
        files = git("ls-files", "-z", "--cached", "--others", "--exclude-standard",
                    "--", ":(glob)**/docs/adr/*.md")
    found = {path.rsplit("/", 1)[0] for path in files.split("\0")
             if re.search(r"(?:^|/)docs/adr/\d{4,}-.+\.md$", path)}
    if ci:
        exclusions = git("show", f"HEAD:{IGNORE}") if git("ls-tree", "HEAD", "--", IGNORE) else ""
    else:
        exclusions = Path(IGNORE).read_text() if Path(IGNORE).is_file() else ""
    roots = {Path(line.strip()) for line in exclusions.splitlines()
             if line.strip() and not line.lstrip().startswith("#")}
    if any(root.is_absolute() or ".." in root.parts or root == Path(".") for root in roots):
        raise ValueError(f"{IGNORE} expects repository-relative subdirectories")
    return sorted(folder for folder in found.difference(directories)
                  if not roots.intersection((Path(folder), *Path(folder).parents)))


def pending_edits(directories):
    patterns = [f":(glob){directory}/[0-9][0-9][0-9][0-9]*-*.md" for directory in directories]
    pending = git("status", "--porcelain", "--untracked-files=all", "--",
                  *patterns, CONFIG, IGNORE, ":(glob)**/GLOSSARY.md", "GLOSSARY-MAP.md")
    if pending:
        yield f"Uncommitted ADR or glossary changes:\n{pending.rstrip()}"
        return
    # A glossary-only project may have no HEAD yet. After the pending check,
    # the index and HEAD agree for the selected records.
    for directory, pattern in zip(directories, patterns):
        if not git("ls-files", "--", pattern):
            print(f"warning: no numbered ADRs in {directory}. Verify the path.", file=sys.stderr)


def errors(target, options, ci):
    mapping = contexts(options, "HEAD" if ci else None)
    directories = mapping.values()
    if not options:
        for directory in unmapped_directories(directories, ci):
            yield (f"unmapped ADR directory: {directory}. Register it in {CONFIG} "
                   f"or exclude non-project examples in {IGNORE}.")
    if not ci:
        pending = list(pending_edits(directories))
        if pending or target is None:
            yield from pending
            return
    current = records("HEAD", directories)
    if ci:
        for directory in directories:
            if not any(d == directory for d, _ in current):
                print(f"warning: no numbered ADRs in {directory}. Verify the path.", file=sys.stderr)
    if not current:
        yield "No numbered ADRs in HEAD. Check the selected directories."
        return
    original = {}
    upstream = {}
    if target:
        base = git("merge-base", "HEAD", target).strip()
        original = records(base, directories)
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
    inherited = []
    if target:
        for ref, snapshot in zip((base, target), baselines):
            try:
                previous_map = contexts(options, ref) if git("ls-tree", ref, "--", CONFIG) else mapping
            except ValueError as exc:
                print(f"warning: invalid baseline {CONFIG} at {ref}: {exc}. Using current map.",
                      file=sys.stderr)
                previous_map = mapping
            inherited.append(unresolved(snapshot, previous_map))
    for (path, reason, ref), lines in unresolved(current, mapping).items():
        previous = max((len(missing.get((path, reason, ref), [])) for missing in inherited), default=0)
        for index, line in enumerate(lines):
            message = f"{reason} {ref} at {path}:{line}"
            if index < previous:
                print(f"warning: {message}", file=sys.stderr)
            else:
                yield message


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="refreshed target ref")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pending-only", action="store_true", help="check for uncommitted files only")
    mode.add_argument("--ci", action="store_true", help="check committed files only, strict without a target")
    parser.add_argument("--directory", action="append", help="repeat [context=]path to override the project map")
    args = parser.parse_args()
    if args.pending_only and args.target or not (args.target or args.pending_only or args.ci):
        parser.error("provide a target, --pending-only or --ci")
    try:
        problems = list(errors(args.target, args.directory, args.ci))
    except ValueError as exc:
        sys.exit(f"Invalid ADR configuration: {exc}")
    except subprocess.CalledProcessError:
        sys.exit("Cannot check ADRs. Verify the target ref and shared Git history.")
    if problems:
        sys.exit("\n".join(problems))
