#!/usr/bin/env python3
"""Validate the skill collection before committing.

Checks:
  - every skills/<id>/SKILL.md has YAML frontmatter with name and description
  - the frontmatter parses as YAML (when PyYAML is installed), catching
    unquoted colons and other syntax a real loader would reject
  - the directory name is a valid lowercase kebab-case skill ID
  - the frontmatter name matches the directory name
  - skill IDs are unique
  - relative Markdown links resolve to files or directories
  - no references to retired upstream skill IDs or harness prefixes survive
  - agents/ holds role agents whose frontmatter names the file stem, a
    description, a model alias and an effort; reviewer roles disallow edits
  - every `role:` line and `Subagent (role: ...)` in a skill names a role agent
  - no file under skills/ names a model; skills name roles

Usage: validate-skills.py [ROOT], where ROOT defaults to this repository.
Exit code 1 on any error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # PyYAML is optional; the strict parse is skipped without it.
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("haiku", "sonnet", "opus")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
# The whole value after `role:`, less one trailing parenthesised note.
ROLE_LINE = re.compile(r"^\s*role:\s*(.*?)\s*(?:\((?:[^()]|\([^()]*\))*\))?\s*$")
INLINE_ROLE = re.compile(r"\bSubagent \(role:\s*([^)]*)")
MODEL_NAME = re.compile(r"(?i)\b(?:haiku|sonnet|opus|fable)\b|\bclaude-[a-z]+-\d")

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
RETIRED = {
    "superpowers:",
    "/setup-matt-pocock-skills",
    "ask-matt",
    "setup-matt-pocock-skills",
    "requesting-code-review",
    "receiving-code-review",
    "subagent-driven-development",
    "diagnosing-bugs",
    "writing-skills",
    "to-tickets",
    "to-spec",
    "implement-spec",
    "grill-me",
    "grill-with-docs",
}
# These appear legitimately in prose as concepts; only flag them when used as a skill ID.
RETIRED_CONTEXT = re.compile(
    r"(Skill tool with [\"']?(?:brainstorming|grilling|writing-plans|tdd|claude-handoff)"
    r"|superpowers:)"
)


def frontmatter_body(text: str) -> str | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    return text[4:end]


def parse_frontmatter(text: str) -> dict[str, str] | None:
    body = frontmatter_body(text)
    if body is None:
        return None
    data: dict[str, str] = {}
    for line in body.splitlines():
        m = re.match(r"^([A-Za-z0-9_/-]+):\s*(.*)$", line)
        if m:
            value = m.group(2).strip().strip('"').strip("'")
            data[m.group(1)] = value
    return data


def check_links(root: Path, path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    for raw in LINK_RE.findall(text):
        target = raw.strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{path.relative_to(root)}: broken link -> {raw}")


def check_agents(root: Path, errors: list[str]) -> set[str]:
    """Validate the role agents and return their names (the file stems)."""
    files = sorted((root / "agents").glob("*.md"))
    if not files:
        errors.append("agents/: no role agents found")

    for path in files:
        where = path.relative_to(root)
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{where}: missing or malformed frontmatter")
            continue
        if fm.get("name") != path.stem:
            errors.append(f"{where}: frontmatter name must be {path.stem!r}")
        if not fm.get("description"):
            errors.append(f"{where}: frontmatter missing description")
        if fm.get("model") not in MODELS:
            errors.append(f"{where}: model must be one of {', '.join(MODELS)}")
        if fm.get("effort") not in EFFORTS:
            errors.append(f"{where}: effort must be one of {', '.join(EFFORTS)}")
        if path.stem.startswith("reviewer"):
            disallowed = re.findall(r"\w+", fm.get("disallowedTools", ""))
            if not {"Edit", "Write"} <= set(disallowed):
                errors.append(f"{where}: disallowedTools must include Edit and Write")

    return {path.stem for path in files}


def check_roles(root: Path, roles: set[str], errors: list[str]) -> None:
    for path in sorted((root / "skills").rglob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            for value in ROLE_LINE.findall(line) + INLINE_ROLE.findall(line):
                for name in re.split(r"\s+or\s+", value.strip()):
                    if name not in roles:
                        errors.append(f"{path.relative_to(root)}: unknown role {name!r}")


def check_model_names(root: Path, errors: list[str]) -> None:
    for path in sorted(p for p in (root / "skills").rglob("*") if p.is_file()):
        for m in MODEL_NAME.finditer(path.read_text(encoding="utf-8", errors="replace")):
            errors.append(
                f"{path.relative_to(root)}: names a model ({m.group()!r}); name a role instead"
            )


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]).resolve() if argv else ROOT
    skills = root / "skills"
    errors: list[str] = []
    skill_dirs = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.exists() else []

    if not skill_dirs:
        errors.append("skills/: no skill directories found")

    seen: dict[str, Path] = {}
    for skill_dir in skill_dirs:
        skill_id = skill_dir.name
        if not ID_RE.match(skill_id):
            errors.append(f"{skill_id}: directory name is not lowercase kebab-case")
        if skill_id in seen:
            errors.append(f"{skill_id}: duplicate skill ID ({seen[skill_id]} and {skill_dir})")
        seen[skill_id] = skill_dir

        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            errors.append(f"{skill_id}: missing SKILL.md")
            continue

        text = skill_file.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{skill_id}: missing or malformed frontmatter")
        else:
            if not fm.get("name"):
                errors.append(f"{skill_id}: frontmatter missing name")
            elif fm["name"] != skill_id:
                errors.append(
                    f"{skill_id}: frontmatter name {fm['name']!r} must match the directory id"
                )
            if not fm.get("description"):
                errors.append(f"{skill_id}: frontmatter missing description")
            elif len(fm["description"]) > 1024:
                errors.append(f"{skill_id}: description longer than 1024 characters")
            if yaml is not None:
                body = frontmatter_body(text)
                if body is not None:
                    try:
                        yaml.safe_load(body)
                    except yaml.YAMLError as exc:
                        detail = str(exc).splitlines()[0]
                        errors.append(f"{skill_id}: frontmatter is not valid YAML ({detail})")

        for md in sorted(skill_dir.rglob("*.md")):
            where = skill_id if md == skill_file else f"{skill_id}/{md.relative_to(skill_dir)}"
            md_text = md.read_text(encoding="utf-8")
            for needle in RETIRED:
                if needle in md_text:
                    # Allow attribution prose that names the upstream skill explicitly.
                    if "upstream" in md_text.lower() or "derived from" in md_text.lower():
                        continue
                    errors.append(f"{where}: retired reference {needle!r}")
            if RETIRED_CONTEXT.search(md_text):
                errors.append(f"{where}: stale cross-skill invocation")

        for md in skill_dir.rglob("*.md"):
            check_links(root, md, errors)

    roles = check_agents(root, errors)
    check_roles(root, roles, errors)
    check_model_names(root, errors)

    # Root documents too.
    for md in [root / "README.md", root / "AGENTS.md", root / "ATTRIBUTION.md"]:
        if md.exists():
            check_links(root, md, errors)

    if errors:
        print("Validation failed:\n")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"OK: {len(skill_dirs)} skills validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
