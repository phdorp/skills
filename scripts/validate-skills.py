#!/usr/bin/env python3
"""Validate the skill collection before committing.

Checks:
  - every skills/<id>/SKILL.md has YAML frontmatter with name and description
  - the frontmatter parses as YAML (when PyYAML is installed), catching
    unquoted colons and other syntax a real loader would reject
  - the directory name is a valid lowercase kebab-case skill ID
  - the frontmatter name matches the directory name
  - skill IDs are unique
  - relative Markdown links resolve to files or directories, and a `#anchor` on a
    link into a Markdown file names one of its headings (GitHub's slug rules)
  - no references to retired upstream skill IDs or harness prefixes survive
  - a user-invoked skill says so to every harness: `opencode/autoinvoke: false` (or
    `disable-model-invocation: true`) in its frontmatter and `allow_implicit_invocation:
    false` in its agents/openai.yaml (Codex)
  - agents/ holds role agents whose frontmatter names the file stem, a
    description, a model alias and an effort; reviewer roles disallow edits
  - opencode/agents/ and codex/agents/, where present, define exactly the roles in agents/;
    each OpenCode role is a subagent with a provider/model, and its reviewers deny edits
  - the Access column of skills/executing-plans/SKILL.md's Roles table has a row for every role,
    and the Claude Code and OpenCode role files allow edits and subagents exactly as it says
  - a role's turn budget, once any role declares one, agrees between OpenCode `steps`, Claude
    Code `maxTurns`, "budget of N turns" in all three harnesses' instructions and the Steps column
    of the README role table
  - every `role:` line and `Subagent (role: ...)` in a skill names a role agent
  - no file under skills/ names a model; skills name roles

Usage: validate-skills.py [ROOT], where ROOT defaults to this repository.
Exit code 1 on any error.
"""

from __future__ import annotations

import re
import sys
import tomllib
from itertools import groupby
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


FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")


def anchors(text: str) -> set[str]:
    """The anchors GitHub gives a Markdown file's headings, outside code fences."""
    counts: dict[str, int] = {}
    found: set[str] = set()
    fence = ""  # the open fence's run of backticks or tildes, "" outside a fence
    for line in text.splitlines():
        if not fence:
            m = FENCE_OPEN.match(line)
            if m:
                fence = m.group(1)
                continue
        else:
            # CommonMark: a bare run of the same character, at least as long, closes it.
            m = FENCE_CLOSE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = ""
            continue
        h = HEADING_RE.match(line)
        if not h:
            continue
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h.group(1))  # link text only
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        n = counts.get(slug, 0)
        counts[slug] = n + 1
        found.add(f"{slug}-{n}" if n else slug)  # repeats get -1, -2, ...
    return found


def check_links(root: Path, path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    for raw in LINK_RE.findall(text):
        target = raw.strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        target, _, anchor = target.partition("#")
        resolved = (path.parent / target).resolve() if target else path
        if not resolved.exists():
            errors.append(f"{path.relative_to(root)}: broken link -> {raw}")
        elif anchor and resolved.suffix == ".md" and resolved.is_file():
            if anchor not in anchors(resolved.read_text(encoding="utf-8")):
                errors.append(f"{path.relative_to(root)}: broken anchor -> {raw}")


AUTOINVOKE_OFF = re.compile(r"^\s+opencode/autoinvoke:\s*false\s*$", re.MULTILINE)
MODEL_INVOCATION_OFF = re.compile(r"^disable-model-invocation:\s*true\s*$", re.MULTILINE)
IMPLICIT_OFF = re.compile(r"^\s*allow_implicit_invocation:\s*false\s*$", re.MULTILINE)


def check_user_invoked(skill_dir: Path, text: str, errors: list[str]) -> None:
    """The frontmatter marks a user-invoked skill for Claude Code and OpenCode, and
    agents/openai.yaml marks it for Codex; both must agree."""
    body = frontmatter_body(text) or ""
    marker = ("opencode/autoinvoke: false" if AUTOINVOKE_OFF.search(body)
              else "disable-model-invocation: true" if MODEL_INVOCATION_OFF.search(body)
              else None)
    policy = skill_dir / "agents" / "openai.yaml"
    codex_off = policy.is_file() and bool(IMPLICIT_OFF.search(policy.read_text(encoding="utf-8")))
    if marker and not codex_off:
        errors.append(f"{skill_dir.name}: {marker} needs agents/openai.yaml "
                      "with policy: allow_implicit_invocation: false")
    elif codex_off and not marker:
        errors.append(f"{skill_dir.name}: agents/openai.yaml disallows implicit invocation; set "
                      "metadata: opencode/autoinvoke: false too")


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


OPENCODE_MODEL = re.compile(r"[\w.-]+/[\w./:-]+(?:#[\w-]+)?")  # provider/model#variant


def opencode_rules(frontmatter: str) -> list[dict[str, str]]:
    """The `permissions:` list of an OpenCode agent, as {action, resource, effect} dicts."""
    if yaml is not None:
        try:
            data = yaml.safe_load(frontmatter) or {}
        except yaml.YAMLError:
            return []
        rules = data.get("permissions") if isinstance(data, dict) else None
        return [{k: str(v) for k, v in r.items()} for r in rules or [] if isinstance(r, dict)]
    # Without PyYAML: block-style rules only, skipping blank lines and comments.
    rules: list[dict[str, str]] = []
    inside = False
    for line in frontmatter.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t", "-")):
            inside = line.rstrip() == "permissions:"
            continue
        m = re.match(r"""^\s*(-\s+)?(\w+):\s*("[^"]*"|'[^']*'|[^#]*?)\s*(?:#.*)?$""", line)
        if not inside or not m:
            continue
        if m.group(1):
            rules.append({})
        if rules:
            rules[-1][m.group(2)] = m.group(3).strip('"').strip("'")
    return rules


def last_effect(frontmatter: str, action: str) -> str | None:
    """The effect of the last rule for action on every resource ("*"), or None without one."""
    effects = [r.get("effect") for r in opencode_rules(frontmatter)
               if r.get("action") == action and r.get("resource") == "*"]
    return effects[-1] if effects else None


def denies_edit(frontmatter: str) -> bool:
    """True when the last rule for the edit action on every file denies it."""
    return last_effect(frontmatter, "edit") == "deny"


ACCESS_CELL = re.compile(r"^edits: (yes|no); subagents: (yes|no); shell: (.+)$")
ROLES_SKILL = Path("skills") / "executing-plans" / "SKILL.md"
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
SUBAGENT_DENY_TOOLS = {"Agent"}  # disallowedTools entries that deny a role subagents


def access_table(root: Path, errors: list[str]) -> dict[str, dict[str, str]] | None:
    """Each role's Access from the Roles table; None when executing-plans is absent."""
    path = root / ROLES_SKILL
    if not path.exists():
        return None
    where = ROLES_SKILL.as_posix()
    table: dict[str, dict[str, str]] = {}
    header: list[str] | None = None
    inside = has_column = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            inside = line.strip() == "## Roles"
            header = None
            continue
        if not inside or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if "Access" not in header:
            continue
        has_column = True
        access = cells[header.index("Access")] if len(cells) == len(header) else ""
        names = re.findall(r"`([^`]+)`", cells[0])
        m = ACCESS_CELL.fullmatch(access)
        if not m:
            errors.append(f"{where}: Roles row {cells[0]} has Access {access!r}; write "
                          "'edits: yes|no; subagents: yes|no; shell: <text>'")
            continue
        for name in names:
            table[name] = {"edits": m.group(1), "subagents": m.group(2), "shell": m.group(3)}
    if not has_column:
        errors.append(f"{where}: the Roles table needs an Access column")
    return table


def check_access(root: Path, roles: set[str], table: dict[str, dict[str, str]],
                 errors: list[str]) -> None:
    """The Claude Code and OpenCode role files allow edits and subagents as Access says."""
    for name in sorted(roles - table.keys()):
        errors.append(f"{ROLES_SKILL.as_posix()}: the Roles table has no Access for {name!r}")
    for name in sorted(roles & table.keys()):
        access = table[name]
        claude = root / "agents" / f"{name}.md"
        fm = parse_frontmatter(claude.read_text(encoding="utf-8")) or {}
        disallowed = set(re.findall(r"\w+", fm.get("disallowedTools", "")))
        where = claude.relative_to(root)
        for key, tools in (("edits", EDIT_TOOLS), ("subagents", SUBAGENT_DENY_TOOLS)):
            listed = ", ".join(sorted(tools))
            if access[key] == "no" and not tools <= disallowed:
                errors.append(f"{where}: Access says {key}: no; disallowedTools must include "
                              f"{listed}")
            if access[key] == "yes" and tools & disallowed:
                errors.append(f"{where}: Access says {key}: yes; disallowedTools must not include "
                              f"{', '.join(sorted(tools & disallowed))}")
        opencode = root / "opencode" / "agents" / f"{name}.md"
        if not opencode.exists():
            continue
        body = frontmatter_body(opencode.read_text(encoding="utf-8")) or ""
        where = opencode.relative_to(root)
        for key, action in (("edits", "edit"), ("subagents", "subagent")):
            denied = last_effect(body, action) == "deny"
            if access[key] == "no" and not denied:
                errors.append(f"{where}: Access says {key}: no; the last {action} rule on \"*\" "
                              "must deny")
            if access[key] == "yes" and denied:
                errors.append(f"{where}: Access says {key}: yes; the last {action} rule on \"*\" "
                              "must not deny")


def check_harness_roles(root: Path, roles: set[str], errors: list[str]) -> None:
    """Each other harness's role directory defines the same roles as agents/."""
    for directory, suffix in (("opencode/agents", ".md"), ("codex/agents", ".toml")):
        found = {p.stem: p for p in (root / directory).glob(f"*{suffix}")}
        if not found:
            continue
        for name in sorted(roles - found.keys()):
            errors.append(f"{directory}/: missing role {name!r}")
        for name in sorted(found.keys() - roles):
            errors.append(f"{directory}/: unknown role {name!r}")
        if suffix != ".md":
            continue
        for stem, path in sorted(found.items()):
            where = path.relative_to(root)
            text = path.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            if fm is None:
                errors.append(f"{where}: missing or malformed frontmatter")
                continue
            if not fm.get("description"):
                errors.append(f"{where}: frontmatter missing description")
            if fm.get("mode") != "subagent":
                errors.append(f"{where}: mode must be subagent")
            if not OPENCODE_MODEL.fullmatch(fm.get("model", "")):
                errors.append(f"{where}: model must be provider/model")
            if stem.startswith("reviewer") and not denies_edit(frontmatter_body(text) or ""):
                errors.append(f"{where}: reviewer roles must deny the edit action in permissions")


BUDGET_TEXT = re.compile(r"\bbudget of (\d+) turns\b")


def readme_steps(path: Path) -> dict[str, str]:
    """Each role's cell in the Steps column of the README's role table."""
    steps: dict[str, str] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    for is_table, block in groupby(lines, key=lambda line: line.startswith("|")):
        if not is_table:
            continue
        header, *rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in block]
        if header[0] != "Role" or "Steps" not in header:
            continue
        column = header.index("Steps")
        for cells in rows:
            if column < len(cells):
                for name in re.findall(r"`([^`]+)`", cells[0]):
                    steps[name] = cells[column]
    return steps


def check_budgets(root: Path, roles: set[str], errors: list[str]) -> None:
    """A role's turn budget is the same everywhere it is set or told to the agent."""
    readme = root / "README.md"
    table = readme_steps(readme) if readme.exists() else {}
    found: dict[str, dict[str, set[str]]] = {}  # role -> place -> the numbers it states
    for role in sorted(roles):
        places = found.setdefault(role, {})
        for directory, key in (("agents", "maxTurns"), ("opencode/agents", "steps")):
            path = root / directory / f"{role}.md"
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            value = (parse_frontmatter(text) or {}).get(key)
            body = text.replace(frontmatter_body(text) or "", "", 1)
            places[f"{directory}/{role}.md {key}"] = {value} if value else set()
            places[f"{directory}/{role}.md instructions"] = set(BUDGET_TEXT.findall(body))
        codex = root / "codex" / "agents" / f"{role}.toml"
        if codex.exists():
            try:
                config = tomllib.loads(codex.read_text(encoding="utf-8"))
            except tomllib.TOMLDecodeError as error:
                errors.append(f"codex/agents/{role}.toml: invalid TOML ({error})")
                config = {}
            told = str(config.get("developer_instructions", ""))
            places[f"codex/agents/{role}.toml instructions"] = set(BUDGET_TEXT.findall(told))
        if readme.exists():
            places["README.md Steps"] = {table[role]} if role in table else set()

    # A collection that sets no budget anywhere has nothing to keep in step.
    if not any(n for places in found.values() for n in places.values()):
        return
    for role, places in found.items():
        if len(set().union(*places.values())) == 1 and all(places.values()):
            continue
        listed = "; ".join(f"{place}: {', '.join(sorted(n)) or 'none'}"
                           for place, n in places.items())
        errors.append(f"{role}: turn budget differs or is missing ({listed})")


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

        check_user_invoked(skill_dir, text, errors)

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
    check_harness_roles(root, roles, errors)
    table = access_table(root, errors)
    if table is not None:
        check_access(root, roles, table, errors)
    check_budgets(root, roles, errors)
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
