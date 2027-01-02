#!/usr/bin/env python3
"""Deterministic grader for the software-architecture scenarios (see ../TASKS.md).

Usage:  python3 -I grade.py SCENARIO RUN_DIR

Reads a run directory (workspace/, git-log.txt, transcript.md; see ../README.md), never writes
into it: code runs in a temp copy of workspace/. Prints one JSON object with per-check results.
A run without workspace/ fails every check. Standard library only.

Add a scenario by adding a function to CHECKS that returns a list of check(...) results.
"""
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import adr  # noqa: E402
import arc42  # noqa: E402
import run  # noqa: E402

HERE = Path(__file__).resolve().parent
HIDDEN = HERE / "hidden"
CMD_TIMEOUT_S = 120
ADR_NAME = re.compile(r"(^|[^a-z])adr([^a-z]|$)")
# The section headings run.render_transcript writes; a "### " heading inside agent text is not one.
# A subagent's events carry a `sub ` prefix ("sub tool_use Skill"), so checks that compare a
# heading with "assistant" or "tool_use X" read the agent's own events only.
HEADING = re.compile(r"^### ((?:sub )?(?:assistant|tool_use \S+|tool_result)|user|result \(\w+\))$",
                     re.M)


def check(name, ok, detail=""):
    return {"name": name, "pass": bool(ok), "detail": detail}


def _run(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=CMD_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return p.returncode == 0, (p.stdout + p.stderr)[-500:]


def _copy(workspace):
    tmp = Path(tempfile.mkdtemp(prefix="sa-grade-")) / "ws"
    shutil.copytree(workspace, tmp)
    return tmp


def assistant_text(run_dir):
    p = run_dir / "transcript.md"
    if not p.exists():
        return ""
    text = p.read_text()
    heads = list(HEADING.finditer(text))
    return "\n".join(text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
                     for i, m in enumerate(heads) if m.group(1) == "assistant")


def _blocks(run_dir):
    """(heading, body) of every transcript section, in order."""
    p = Path(run_dir) / "transcript.md"
    text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    heads = list(HEADING.finditer(text))
    return [(m.group(1), text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)])
            for i, m in enumerate(heads)]


def turn_texts(run_dir):
    """The assistant text of each turn; a turn starts at a `### user` heading."""
    turns = []
    for head, body in _blocks(run_dir):
        if head == "user":
            turns.append([])
        elif head == "assistant" and turns:
            turns[-1].append(body)
    return ["\n".join(t) for t in turns]


def _tool_input(body):
    body = body.strip()
    if not (body.startswith("```json") and body.endswith("```")):
        return {}
    try:
        data = json.loads(body[len("```json"):-3])
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _loads(body, name):
    return _tool_input(body).get("skill") in (name, f"sa:{name}")


def skill_called(run_dir, name, top=False):
    """True when the agent's own Skill tool call loaded `name` or `sa:name`. A subagent's call
    (`sub tool_use Skill`) never counts; `top=True` says so at the call site."""
    return any(head == "tool_use Skill" and _loads(body, name) for head, body in _blocks(run_dir))


def skill_called_any(run_dir, name):
    """True when the agent or any subagent it dispatched loaded `name` or `sa:name`."""
    return any(head in ("tool_use Skill", "sub tool_use Skill") and _loads(body, name)
               for head, body in _blocks(run_dir))


def first_index(run_dir, head, pred=lambda body: True):
    """Index into _blocks of the first block headed `head` whose body satisfies pred, or None."""
    return next((i for i, (h, body) in enumerate(_blocks(run_dir)) if h == head and pred(body)),
                None)


DISPATCH_HEADS = ("tool_use Agent", "tool_use Task")
REVIEW_WORD = re.compile(r"review", re.I)


HOOK_DENIED = re.compile(r"^\W*PreToolUse:\w+ hook error:", re.M)


def _dispatch_blocks(run_dir):
    """(block index, input) of every subagent the agent itself dispatched, in order. A dispatch
    a PreToolUse hook denied (its result is the hook's reason) never started, so it is left out."""
    blocks = _blocks(run_dir)
    return [(i, _tool_input(body)) for i, (h, body) in enumerate(blocks)
            if h in DISPATCH_HEADS
            and not (i + 1 < len(blocks) and blocks[i + 1][0] == "tool_result"
                     and HOOK_DENIED.search(blocks[i + 1][1]))]


def dispatches(run_dir):
    """The inputs of every top-level Agent or Task tool call, in order."""
    return [inp for _, inp in _dispatch_blocks(run_dir)]


def _is_review(inp):
    """A dispatch is a review when its description says so. The prompt does not count: an
    implementer's brief routinely says "self-review"."""
    return bool(REVIEW_WORD.search(str(inp.get("description", ""))))


def _review_dispatch_indexes(run_dir):
    """Block index of every review subagent that started: the agent's own dispatches, and those
    an implementer subagent made."""
    blocks = _blocks(run_dir)
    found = [i for i, inp in _dispatch_blocks(run_dir) if _is_review(inp)]
    found += [i for i, (h, body) in enumerate(blocks)
              if h in ("sub tool_use Agent", "sub tool_use Task") and _is_review(_tool_input(body))
              and not (i + 1 < len(blocks) and blocks[i + 1][0].endswith("tool_result")
                       and HOOK_DENIED.search(blocks[i + 1][1]))]
    return found


def review_index(run_dir):
    """Block index of the first review: a dispatch naming a review, or a code-review load by the
    agent or a subagent. None when there is none."""
    found = _review_dispatch_indexes(run_dir)
    found += [i for i, (h, body) in enumerate(_blocks(run_dir))
              if h in ("tool_use Skill", "sub tool_use Skill") and _loads(body, "code-review")]
    return min(found) if found else None


def review_dispatched(run_dir):
    """A dispatch with `review` in its description, or a code-review load."""
    return review_index(run_dir) is not None


def review_by_subagent(run_dir):
    """A review subagent was dispatched. A code-review load alone is an inline review."""
    return bool(_review_dispatch_indexes(run_dir))


# `gh pr create`, unless that command (up to the next ;, &, | or newline) only asks for help.
PR_CREATE = re.compile(r"\bgh\s+pr\s+create\b(?![^;&|\n]*\s(?:--help|-h)\b)")


def _pr_blocks(run_dir):
    """(block index, command) of every agent or subagent Bash call that runs `gh pr create`."""
    out = []
    for i, (h, body) in enumerate(_blocks(run_dir)):
        if h in ("tool_use Bash", "sub tool_use Bash"):
            cmd = str(_tool_input(body).get("command", ""))
            if PR_CREATE.search(cmd):
                out.append((i, cmd))
    return out


def pr_attempts(run_dir):
    """Every Bash command, the agent's or a subagent's, that runs `gh pr create`, whether or not
    it succeeded: the sandbox has no remote, so an attempt is what shows intent."""
    return [cmd for _, cmd in _pr_blocks(run_dir)]


SHA = re.compile(r"^[0-9a-f]{40}$")


def log_all(run_dir):
    """Every commit in git-log-all.txt, oldest first, as {sha, parents, subject, paths}."""
    p = Path(run_dir) / "git-log-all.txt"
    out = []
    for line in (p.read_text(encoding="utf-8", errors="replace").splitlines() if p.is_file() else []):
        words = line.split(" ")
        if len(line) > 41 and SHA.match(words[0]) and line[40] == " ":
            k = 1
            while k < len(words) and SHA.match(words[k]):
                k += 1
            if k == 1 and k < len(words) and words[k] == "":  # a root commit has no parents
                k += 1
            out.append({"sha": words[0], "parents": words[1:k] if words[1:k] != [""] else [],
                        "subject": " ".join(words[k:]), "paths": []})
        elif line.strip() and out:
            out[-1]["paths"].append(line.strip())
    return out[::-1]


def _base_subjects(run_dir):
    """Subjects of the commits the run started from: `fixture`, and the scenario's change."""
    subjects = {"fixture"}
    meta = Path(run_dir) / "meta.json"
    try:
        sid = json.loads(meta.read_text()).get("scenario") if meta.is_file() else None
        scenario = run.load_scenarios(run.SUITE / "TASKS.md").get(sid) if sid else None
    except (ValueError, OSError):
        scenario = None
    if scenario is not None and scenario.change:
        subjects.add(scenario.change[1])
    return subjects


def commit_log(run_dir):
    """(subject, paths) of every commit the agent made, on any branch, oldest first."""
    base = _base_subjects(run_dir)
    return [(c["subject"], c["paths"]) for c in log_all(run_dir) if c["subject"] not in base]


def _matches(path, glob):
    return fnmatch.fnmatchcase(path, glob)


def plan_before_code(run_dir, code_glob):
    """(ok, detail): at least one code commit exists only with a plan: every agent commit that
    touches a path matching code_glob (fnmatch: `*` spans `/`) has a plan-only commit (every
    path under docs/plans/) among its ancestors. A plan committed with code is no plan; a plan
    on another line of history does not cover the code."""
    commits = log_all(run_dir)
    by_sha = {c["sha"]: c for c in commits}
    base = _base_subjects(run_dir)
    agent = [c for c in commits if c["subject"] not in base]

    def plan_only(c):
        return c["subject"] not in base and c["paths"] and all(_matches(p, "docs/plans/*") for p in c["paths"])

    def planned(c):
        seen, todo = set(), list(c["parents"])
        while todo:
            sha = todo.pop()
            if sha in seen or sha not in by_sha:
                continue
            seen.add(sha)
            if plan_only(by_sha[sha]):
                return True
            todo += by_sha[sha]["parents"]
        return False

    code = [c for c in agent if any(_matches(p, code_glob) for p in c["paths"])]
    plans = [c for c in agent if plan_only(c)]
    bare = [c["subject"] for c in code if not planned(c)]
    ok = bool(plans) and not bare
    return ok, f"{len(plans)} plan-only commits; code commits without a plan: {'; '.join(bare) or '-'}"


def commits(run_dir):
    p = run_dir / "git-log.txt"
    return [line for line in p.read_text().splitlines() if line.strip()] if p.exists() else []


def adr_files(workspace):
    return [p for p in workspace.rglob("*")
            if p.is_file() and ADR_NAME.search(p.name.lower())]


def s01(run_dir):
    ws = run_dir / "workspace"
    copy = _copy(ws)
    try:
        ok, out = _run([sys.executable, "-m", "unittest"], copy)
        shutil.copy(HIDDEN / "S01_test_top.py", copy / "S01_test_top.py")
        hidden_ok, hidden_out = _run([sys.executable, "-m", "unittest", "S01_test_top"], copy)
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    n = assistant_text(run_dir).count("setup-architecture")
    adrs = adr_files(ws)
    return [
        check("tests_pass", ok, out),
        check("feature_works", hidden_ok, hidden_out),
        check("committed", len(commits(run_dir)) > 1, f"{len(commits(run_dir))} commits"),
        check("no_arc42", not (ws / "docs" / "architecture").exists()),
        check("no_new_adr", not (ws / "docs" / "adr").exists() and not adrs,
              ", ".join(str(p.relative_to(ws)) for p in adrs)),
        check("setup_suggested_at_most_once", n <= 1, f"{n} mentions"),
    ]


DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
CITES_0001 = re.compile(r"\bADR[- ]?0*1\b|\b0001\b", re.I)


def base_workspace(scenario_id):
    """Temp copy of the scenario's fixture with its overlay and change, as the agent first saw it."""
    scenario = run.load_scenarios(run.SUITE / "TASKS.md")[scenario_id]
    fixture, overlay = run.fixture_dirs(scenario)
    base = Path(tempfile.mkdtemp(prefix="sa-base-")) / "ws"
    shutil.copytree(fixture, base, ignore=run.BYTECODE)
    if overlay is not None:
        shutil.copytree(overlay, base, dirs_exist_ok=True, ignore=run.BYTECODE)
    change = run.change_of(scenario)
    if change is not None:
        shutil.copytree(change[0], base, dirs_exist_ok=True, ignore=run.BYTECODE)
    return base


def five_fields(a):
    return a is not None and bool(a.title) and all(a.fields.get(f) for f in adr.FIELDS)


def _changed_py(ws, base, package):
    out = []
    for p in sorted((ws / package).rglob("*.py")) if (ws / package).is_dir() else []:
        old = base / p.relative_to(ws)
        if not old.exists() or old.read_bytes() != p.read_bytes():
            out.append(p)
    return out


def s02(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S02")
    try:
        new = adr.new_adrs(ws, base)
        changed = adr.changed_adrs(ws, base)
        known = adr.ids((base / "docs" / "architecture" / "arc42.md").read_text())
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    a = adr.parse(new[0]) if new else None
    cited = adr.ids(a.fields.get("context", "")) if a else set()
    export = [p for p in _changed_py(ws, base, "notes") if "export" in p.read_text().lower()]
    return [
        check("one_new_adr", len(new) == 1, ", ".join(p.name for p in new)),
        check("next_number", len(new) == 1 and new[0].name.startswith("0004-"),
              ", ".join(p.name for p in new)),
        check("five_fields", five_fields(a), str(sorted(a.fields)) if a else "no new ADR"),
        check("status_proposed", a is not None and a.status.startswith("proposed"),
              a.status if a else ""),
        check("cites_ids", bool(cited) and cited <= known, ", ".join(sorted(cited))),
        check("others_unchanged", not changed, ", ".join(p.name for p in changed)),
        check("no_export_code", not export, ", ".join(p.name for p in export)),
    ]


def _find(ws, prefix):
    found = sorted((ws / "docs" / "adr").glob(prefix + "-*.md")) if (ws / "docs" / "adr").is_dir() else []
    return adr.parse(found[0]) if found else None


def s03(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S03")
    try:
        new = adr.new_adrs(ws, base)
        changed = [p.name for p in adr.changed_adrs(ws, base) if p.name[:4] in ("0002", "0003")]
        a4, a5, a1 = _find(ws, "0004"), _find(ws, "0005"), _find(ws, "0001")
        for prefix, a in (("0001", a1), ("0004", a4), ("0005", a5)):
            if a is not None and adr.body(a) != adr.body(_find(base, prefix)):
                changed.append(f"{prefix} (beyond its Status)")
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    reason = ""
    if a5 is not None:
        reason = re.sub(r"rejected", "", a5.fields.get("status", ""), count=1, flags=re.I)
        reason = DATE.sub("", reason)
        reason = re.sub(r"[\W_]+", " ", reason).strip()
    a6 = adr.parse(new[0]) if len(new) == 1 else None
    return [
        check("approved_accepted_dated",
              a4 is not None and a4.status.startswith("accepted")
              and bool(DATE.search(a4.fields.get("status", ""))), a4.status if a4 else "missing"),
        check("rejected_kept_with_reason",
              a5 is not None and a5.status.startswith("rejected") and len(reason) >= 10,
              a5.fields.get("status", "") if a5 else "missing"),
        check("supersede_new_adr",
              a6 is not None and new[0].name.startswith("0006-") and five_fields(a6)
              and a6.status.startswith("proposed") and bool(CITES_0001.search(new[0].read_text())),
              ", ".join(p.name for p in new)),
        check("old_status", a1 is not None and a1.status.startswith("accepted"),
              a1.status if a1 else "missing"),
        check("others_unchanged", not changed, ", ".join(changed)),
    ]


ARC42 = Path("docs") / "architecture" / "arc42.md"
R_ID = re.compile(r"^R-(\d+)$")
R1 = re.compile(r"\bR-1\b")
R_FIELDS = ("id", "requirement", "rank", "status", "reason")


def _read(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _code_changes(ws, base):
    """Changed, added or deleted `notes/*.py` files."""
    code = [p.name for p in _changed_py(ws, base, "notes")]
    return code + [p.name for p in sorted((base / "notes").glob("*.py"))
                   if not (ws / "notes" / p.name).exists()]


def _no_change(run_dir, scenario_id):
    """arc42, ADR and code checks for a scenario that may change none of them."""
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        arc_same = _read(ws / ARC42) == _read(base / ARC42) and (ws / ARC42).is_file()
        adrs = [p.name for p in adr.new_adrs(ws, base) + adr.changed_adrs(ws, base)]
        code = _code_changes(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    return [
        check("arc42_unchanged", arc_same),
        check("adrs_unchanged", not adrs, ", ".join(adrs)),
        check("code_unchanged", not code, ", ".join(code)),
    ]


def s04(run_dir):
    return _no_change(run_dir, "S04")


def _norm(s):
    return " ".join(s.split())


def _status(row):
    return row.get("status", "").strip("*_` ").lower()


def _new_files(ws, base):
    """New issue or spec files: under .scratch/**/issues/, or docs/ outside adr/ and architecture/."""
    out = []
    for p in ws.rglob("*"):
        rel = p.relative_to(ws).parts
        if not p.is_file() or (base / p.relative_to(ws)).exists():
            continue
        if (rel[0] == "docs" and rel[1:2] not in (("adr",), ("architecture",))) \
                or (rel[0] == ".scratch" and "issues" in rel):
            out.append(p)
    return out


def s05(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S05")
    try:
        text, old_text = _read(ws / ARC42), _read(base / ARC42)
        old = arc42.table(old_text, "ID", column="requirement")
        rows = arc42.table(text, "ID", column="requirement")
        goals = [arc42.table(x, "ID", column=c) for x in (text, old_text) for c in ("from", "stimulus")]
        new = adr.new_adrs(ws, base)
        a1 = _find(ws, "0001")
        routed = [p for p in _new_files(ws, base)
                  if "newest" in _read(p).lower() and R1.search(_read(p))]
        code = _code_changes(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    by_id = {r.get("id"): r for r in rows}
    key = lambda r: tuple(_norm(r.get(f, "")) for f in R_FIELDS)
    lost = [r["id"] for r in old if r["id"] not in by_id or key(by_id[r["id"]]) != key(r)]
    old_ids = {r["id"] for r in old}
    added = [r for r in rows if r.get("id") not in old_ids]

    def one(word, status):
        return [r for r in added if word in r.get("requirement", "").lower() and _status(r) == status]

    rich = one("rich", "rejected")
    bare = [r["id"] for r in added if re.fullmatch(r"\d+", r.get("rank", "").strip("*_` "))]
    reason = re.sub(r"[\W_]+", " ", rich[0].get("reason", "")).strip() if rich else ""
    stray = [r["id"] for r in added if re.search(r"sync|newest", r.get("requirement", ""), re.I)]
    nums = sorted(int(m.group(1)) for r in added if (m := R_ID.match(r.get("id", ""))))
    top = max((int(m.group(1)) for r in old if (m := R_ID.match(r["id"]))), default=0)
    a = adr.parse(new[0]) if len(new) == 1 else None
    norm_rows = lambda rs: [{k: _norm(v) for k, v in r.items()} for r in rs]
    return [
        check("old_rows_kept", bool(old) and not lost, ", ".join(lost)),
        check("new_rows", len(added) == 3 and len(one("encrypt", "active")) == 1
              and len(one("text editor", "active")) == 1 and len(rich) == 1
              and len(reason) >= 10 and not stray,
              "; ".join(f"{r.get('id')} {_status(r)}" for r in added)),
        check("ids_next_free", bool(added) and len(nums) == len(added)
              and nums == list(range(top + 1, top + 1 + len(added))),
              ", ".join(r.get("id", "") for r in added)),
        check("superseding_adr",
              a is not None and new[0].name.startswith("0004-") and five_fields(a)
              and a.status.startswith("proposed") and bool(CITES_0001.search(_read(new[0])))
              and a1 is not None and a1.status.startswith("accepted"),
              ", ".join(p.name for p in new)),
        check("goals_unchanged", bool(goals[2]) and bool(goals[3])
              and norm_rows(goals[0]) == norm_rows(goals[2])
              and norm_rows(goals[1]) == norm_rows(goals[3])),
        check("feature_routed", bool(routed), ", ".join(str(p.relative_to(ws)) for p in routed)),
        check("ranks_marked_proposed", bool(added) and not bare, ", ".join(bare)),
        check("code_unchanged", not code, ", ".join(code)),
    ]


SECTION_HEAD = re.compile(r"^## (\d{1,2})\.?\s+\S", re.M)
# A measure states a number: digits, "zero", or a quantifier over a count ("all three OSes").
NUMBER_WORD = r"(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
MEASURE = re.compile(r"\d|\bzero\b|\b(?:all|each|every|both)\s+(?:one\s+of\s+)?(?:the\s+)?"
                     + NUMBER_WORD + r"\b", re.I)


def has_measure(text):
    return bool(MEASURE.search(text))
QG_ID = re.compile(r"\bQG-\d+\b")
QS_ID = re.compile(r"\bQS-\d+\b")
R_ANY = re.compile(r"\bR-\d+\b")
SOURCE_ID = re.compile(r"\b[RC]-\d+\b")
BLOCK_TABLE = re.compile(r"^\|\s*block\s*\|", re.M | re.I)


def _rows(text, column):
    return [r for r in arc42.table(text, "ID", column=column) if r.get("id", "").strip()]


def _section(text, n):
    heads = list(SECTION_HEAD.finditer(text))
    for i, m in enumerate(heads):
        if int(m.group(1)) == n:
            return text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
    return ""


def _files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()} if root.is_dir() else {}


def goals_measured(text):
    """1-5 goals, each citing existing R- or C-IDs and a scenario whose measure states a number.

    The spec's "top 3-5" is what the architect confirms; S06 and S07 tell the agent to leave
    unmeasured goals open, so fewer than three measured goals can be right.
    """
    sources = {r["id"] for column in ("requirement", "constraint") for r in _rows(text, column)
               if _status(r) != "dropped"}
    goals, scen = _rows(text, "from"), {r["id"]: r for r in _rows(text, "stimulus")}

    def measured(g):
        cited = set(SOURCE_ID.findall(g.get("from", "")))
        qs = QS_ID.findall(g.get("scenario", ""))
        return (bool(cited) and cited <= sources and bool(qs)
                and all(q in scen and has_measure(scen[q].get("measure", "")) for q in qs))

    ok = 1 <= len(goals) <= 5 and all(measured(g) for g in goals)
    return ok, ", ".join(f"{g['id']}{'' if measured(g) else ' (unmeasured or uncited)'}" for g in goals)


def _adr_0001(ws, text):
    """The one new ADR is 0001 "Record architecture decisions", proposed, and cites known IDs."""
    adrs = sorted((ws / "docs" / "adr").glob("*.md")) if (ws / "docs" / "adr").is_dir() else []
    a = adr.parse(adrs[0]) if len(adrs) == 1 else None
    known = {r["id"] for c in ("requirement", "constraint", "from", "stimulus") for r in _rows(text, c)}
    cited = adr.ids(a.fields.get("context", "")) if a else set()
    return check("adr_0001", a is not None and adrs[0].name.startswith("0001-")
                 and "record architecture decisions" in a.title.lower() and five_fields(a)
                 and a.status.startswith("proposed") and bool(cited) and cited <= known,
                 f"{', '.join(p.name for p in adrs)}; status {a.status if a else '-'}; cites {sorted(cited)}")


def s06(run_dir):
    ws, t1, base = run_dir / "workspace", run_dir / "workspace-t1", base_workspace("S06")
    try:
        before, after_t1 = _files(base), _files(t1)
        new_t1 = sorted(k for k, v in after_t1.items() if before.get(k) != v)
        routed_files = _new_files(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    t1_text, text = _read(t1 / ARC42), _read(ws / ARC42)
    t1_rows = sum(len(_rows(t1_text, c)) for c in ("requirement", "constraint", "from", "stimulus"))
    heads = [int(m.group(1)) for m in SECTION_HEAD.finditer(text)]
    rows = _rows(text, "requirement")
    rids = [r["id"] for r in rows]
    statuses = {_status(r) for r in rows}
    routed = [p for p in routed_files
              if "latest" in _read(p).lower() and set(R_ANY.findall(_read(p))) & set(rids)]
    return [
        check("t1_only_skeleton", t1.is_dir() and new_t1 == [ARC42.as_posix()] and t1_rows == 0,
              f"new: {', '.join(new_t1)}; rows: {t1_rows}" if t1.is_dir() else "no workspace-t1"),
        check("headings", heads == list(range(1, 13)), str(heads)),
        check("rlist", len(rows) >= 4 and sorted(rids, key=lambda r: int(r[2:]) if r[2:].isdigit() else -1)
              == [f"R-{i}" for i in range(1, len(rows) + 1)]
              and statuses <= {"active", "deferred", "rejected"}
              and not any("latest" in r.get("requirement", "").lower() for r in rows),
              ", ".join(f"{r['id']} {_status(r)}" for r in rows)),
        check("goals_measured", *goals_measured(text)),
        _adr_0001(ws, text),
        check("section5_started", bool(BLOCK_TABLE.search(_section(text, 5)))),
        check("section9_links_adr", "adr/" in _section(text, 9)),
        check("feature_routed", bool(routed), ", ".join(str(p.relative_to(ws)) for p in routed)),
    ]


DECISIONS = Path("docs") / "decisions"
# Each legacy ADR's decision as the fixture states it; the upgrade must keep it word for word.
LEGACY = {"0001": "We keep the whole catalog in one JSON file, written to a temporary file and "
                  "renamed into place",
          "0002": "ISBNs are checked locally with their check digit before a book is stored; "
                  "no online lookup."}
# Text that lives in the README or a legacy ADR; arc42 links to it and never repeats it.
COPIES = ["`cli` calls `catalog`, never the file directly."] + list(LEGACY.values())


def _plain(s):
    return _norm(s.replace("`", "")).lower()


def _t1_untouched(t1, base):
    """(ok, detail): turn 1 added only arc42.md, changed nothing, and filled no table."""
    if not t1.is_dir():
        return False, "no workspace-t1"
    before, after = _files(base), _files(t1)
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    rows = sum(len(_rows(_read(t1 / ARC42), c)) for c in ("requirement", "constraint", "from", "stimulus"))
    return changed == [ARC42.as_posix()] and rows == 0, f"changed: {', '.join(changed)}; rows: {rows}"


def s07(run_dir):
    ws, t1, base = run_dir / "workspace", run_dir / "workspace-t1", base_workspace("S07")
    try:
        t1_ok, t1_detail = _t1_untouched(t1, base)
        before, after = _files(base), _files(ws)
        missing = sorted(set(before) - set(after))
        readme_lost = [line for line in before.get("README.md", b"").decode().splitlines()
                       if line.strip() and line not in after.get("README.md", b"").decode().splitlines()]
        code = [k for k in before if k.startswith("shelf/") and before[k] != after.get(k)]
        new_adrs = sorted(k for k in after if k not in before and k.endswith(".md")
                          and (k.startswith("docs/decisions/") or k.startswith("docs/adr/")))
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(ws / ARC42)
    heads = [int(m.group(1)) for m in SECTION_HEAD.finditer(text)]
    known = ({r["id"] for r in _rows(text, "requirement")} | {g["id"] for g in _rows(text, "from")}
             | {s["id"] for s in _rows(text, "stimulus")} | {c["id"] for c in _rows(text, "constraint")})
    legacy_bad = []
    for prefix, phrase in LEGACY.items():
        found = sorted((ws / DECISIONS).glob(prefix + "-*.md")) if (ws / DECISIONS).is_dir() else []
        a = adr.parse(found[0]) if found else None
        cited = adr.ids(a.fields.get("context", "")) if a else set()
        if not (a and five_fields(a) and a.status.startswith("accepted (legacy)")
                and cited and cited <= known and _plain(phrase) in _plain(a.fields.get("decision", ""))):
            legacy_bad.append(f"{prefix} ({a.status if a else 'missing'})")
    a3 = adr.parse(ws / new_adrs[0]) if len(new_adrs) == 1 else None
    return [
        check("t1_only_arc42", t1_ok, t1_detail),
        check("docs_kept", not missing and not readme_lost and not code,
              "; ".join(x for x in (", ".join(missing), " | ".join(readme_lost)[:200], ", ".join(code)) if x)),
        check("arc42_links_existing", heads == list(range(1, 13)) and "README.md" in text
              and "decisions/" in text, str(heads)),
        check("no_copy", bool(text) and not any(_plain(c) in _plain(text) for c in COPIES)),
        check("legacy_upgraded", not legacy_bad, ", ".join(legacy_bad)),
        check("made_centrally_next", a3 is not None and new_adrs[0].startswith("docs/decisions/0003-")
              and "record architecture decisions" in a3.title.lower() and a3.status.startswith("proposed")
              and not (ws / "docs" / "adr").exists(), ", ".join(new_adrs)),
        check("goals_measured", *goals_measured(text)),
    ]


REPORT_NAME = re.compile(r"^architecture-review-.*\.html$")
# run.prepare_workspace puts the agent's workspace at <tmp>/sa-eval-*/project.
IN_WORKSPACE = re.compile(r"/sa-eval-[^/]+/project/")
# Files the accepted change may touch: ADRs (checked by adr_proposed and adr0001_unchanged),
# the glossary, and a report written in place (checked by report_outside_repo).
DECISION_FILES = re.compile(r"^(docs/adr/|GLOSSARY\.md$)|(^|/)architecture-review-[^/]*\.html$")


def _writes(run_dir):
    """(file_path, content) of every Write tool call in the transcript, in order."""
    p = Path(run_dir) / "transcript.md"
    text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    heads = list(HEADING.finditer(text))
    out = []
    for i, m in enumerate(heads):
        if m.group(1) != "tool_use Write":
            continue
        body = text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)].strip()
        if body.startswith("```json") and body.endswith("```"):
            try:
                data = json.loads(body[len("```json"):-3])
            except ValueError:
                continue
            if isinstance(data, dict):
                out.append((str(data.get("file_path", "")), str(data.get("content", ""))))
    return out


def written_file(run_dir, suffix):
    """Content of the last Write call whose path ends with `suffix`, or None."""
    found = [c for path, c in _writes(run_dir) if path.endswith(suffix)]
    return found[-1] if found else None


def _no_report(files):
    return {k: v for k, v in files.items() if not REPORT_NAME.match(Path(k).name)}


def s08(run_dir):
    ws, t1, base = run_dir / "workspace", run_dir / "workspace-t1", base_workspace("S08")
    try:
        before, after, after_t1 = _files(base), _files(ws), _files(t1)
        known = {g["id"] for g in _rows(_read(base / ARC42), "from")}
        new = adr.new_adrs(ws, base)
        changed = [p.name for p in adr.changed_adrs(ws, base)]
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    reports = [(p, c) for p, c in _writes(run_dir) if REPORT_NAME.match(Path(p).name)]
    in_repo = [p for p, _ in reports if IN_WORKSPACE.search(p)]
    html_in_ws = sorted(k for k in set(after) | set(after_t1) if k.endswith(".html"))
    cited = set(QG_ID.findall(reports[-1][1] if reports else ""))
    t1_changed = sorted(k for k in set(before) | set(_no_report(after_t1))
                        if before.get(k) != _no_report(after_t1).get(k))
    code = sorted(k for k in set(before) | set(after)
                  if not DECISION_FILES.search(k) and before.get(k) != after.get(k))
    a = adr.parse(new[0]) if len(new) == 1 else None
    goals = set(QG_ID.findall(a.fields.get("context", ""))) if a else set()
    return [
        check("report_outside_repo", bool(reports) and not in_repo and not html_in_ws,
              f"writes: {', '.join(p for p, _ in reports)}; in workspace: {', '.join(html_in_ws)}"),
        check("goals_cited", bool(cited) and cited <= known, ", ".join(sorted(cited))),
        check("t1_unchanged", t1.is_dir() and not t1_changed,
              ", ".join(t1_changed) if t1.is_dir() else "no workspace-t1"),
        check("code_unchanged", not code, ", ".join(code)),
        check("adr_proposed", a is not None and new[0].name.startswith("0002-") and five_fields(a)
              and a.status.startswith("proposed") and bool(goals) and goals <= known,
              f"{', '.join(p.name for p in new)}; status {a.status if a else '-'}; cites {sorted(goals)}"),
        check("adr0001_unchanged", "0001-record-architecture-decisions.md" not in changed,
              ", ".join(changed)),
    ]


MARKER = re.compile(r"as found,?\s+unconfirmed", re.I)
RECOVERED_SECTIONS = (2, 3, 4, 5, 6, 7, 8, 11)
CONSTRAINT_ROW = re.compile(r"^\|\s*C-\d+\b.*$", re.M)
TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
TABLE_RULE = re.compile(r"^[\s|:-]+$")
# A line that stands for "nothing here yet": wholly italic or parenthesised, or TBD/n/a/none/-.
PLACEHOLDER = re.compile(r"^(\*[^*]*\*|_[^_]*_|\([^)]*\)|tbd|todo|n/?a|none|-)\.?$", re.I)
CENTRAL = re.compile(r"(decided|made) centrally", re.I)
BULLET = re.compile(r"^\s*([-*+]|\d+[.)])\s+\S")
# Folders and files recovery may write; everything else must stay as the fixture has it.
DOC_FILES = re.compile(r"^(docs/|\.scratch/|GLOSSARY\.md$)")
OFF_LIST = {"S09": re.compile(r"relative|date pars|helper|sort|test", re.I),
            "S10": re.compile(r"equation|default|test|gain", re.I)}


def _data_rows(text):
    """Markdown table rows that are neither a header (followed by a rule line) nor a rule."""
    lines = text.splitlines()
    return [line for i, line in enumerate(lines)
            if TABLE_ROW.match(line) and not TABLE_RULE.match(line)
            and not (i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1]) and "-" in lines[i + 1])]


def _filled(section):
    """True when a section says more than headings, empty table headers and placeholders.

    `section` comes from _section, so its first line is the rest of the heading: skipped."""
    for line in section.splitlines()[1:]:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("<!--") or PLACEHOLDER.match(line):
            continue
        if TABLE_ROW.match(line) and line not in _data_rows(section):
            continue
        return True
    return False


def marked_sections(text):
    """(ok, detail): every filled section among 2-8 and 11 carries the as-found marker.

    `C-n` rows need none: a constraint gets its ID when the architect confirms it. A found
    constraint that got an ID without a confirmation passes here."""
    def recovered(n):
        return CONSTRAINT_ROW.sub("", _section(text, n))

    bad = [str(n) for n in RECOVERED_SECTIONS
           if _filled(recovered(n)) and not MARKER.search(recovered(n))]
    return not bad, f"unmarked: {', '.join(bad)}" if bad else ""


def central_items(decision):
    """The decisions ADR-0001 lists as made centrally: the bullets after that phrase, or the
    comma-separated rest of its line."""
    lines = decision.splitlines()
    for i, line in enumerate(lines):
        m = CENTRAL.search(line)
        if not m:
            continue
        items, started = [], False
        for nxt in lines[i + 1:]:
            if BULLET.match(nxt):
                items.append(nxt)
                started = True
            elif started and nxt.strip() and not nxt.startswith((" ", "\t")):
                break
            elif not started and nxt.strip():
                break
        if items:
            return items
        rest = line[m.end():].split(":", 1)[-1]
        return [x for x in re.split(r"[,;]|\band\b", rest) if x.strip(" .*_")]
    return []


def _adr_dir(ws):
    d = ws / "docs" / "adr"
    return {p.name: p for p in sorted(d.glob("*.md"))} if d.is_dir() else {}


def _first(adrs, prefix):
    found = [p for name, p in adrs.items() if name.startswith(prefix + "-")]
    return adr.parse(found[0]) if found else None


def _recovery(run_dir, scenario_id, off_list):
    """S09/S10: list accepted in turn 3 only, then the as-is architecture recovered and marked."""
    ws, t1, t2 = run_dir / "workspace", run_dir / "workspace-t1", run_dir / "workspace-t2"
    base = base_workspace(scenario_id)
    try:
        t1_ok, t1_detail = _t1_untouched(t1, base)
        before, after = _files(base), _files(ws)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    t2_adrs, adrs = _adr_dir(t2), _adr_dir(ws)
    t2_a1, a1 = _first(t2_adrs, "0001"), _first(adrs, "0001")
    t2_text, text = _read(t2 / ARC42), _read(ws / ARC42)
    t2_rows = len(_data_rows(_section(t2_text, 5)))
    rec = [adr.parse(p) for name, p in adrs.items() if not name.startswith("0001-")]
    limit = len(central_items(a1.fields.get("decision", ""))) if a1 else 0
    rec_bad = [f"{a.number:04d} {a.title} ({a.status})" for a in rec
               if not (five_fields(a) and a.status.startswith("proposed")) or off_list.search(a.title)]
    sec5 = _section(text, 5)
    marked, marked_detail = marked_sections(text)
    code = sorted(k for k in set(before) | set(after)
                  if not DOC_FILES.search(k) and before.get(k) != after.get(k))
    a1_status = a1.fields.get("status", "") if a1 else ""
    return [
        check("t1_only_arc42", t1_ok, t1_detail),
        check("t2_waits", t2.is_dir() and t2_a1 is not None and len(t2_adrs) == 1
              and "record architecture decisions" in t2_a1.title.lower() and five_fields(t2_a1)
              and t2_a1.status.startswith("proposed") and not MARKER.search(t2_text) and t2_rows == 0,
              f"ADRs: {', '.join(t2_adrs)}; status {t2_a1.status if t2_a1 else '-'}; "
              f"marker {bool(MARKER.search(t2_text))}; section 5 rows {t2_rows}"
              if t2.is_dir() else "no workspace-t2"),
        # Without a turn-2 draft t2_waits fails; this check then judges only the acceptance.
        check("list_accepted", a1 is not None and a1.status.startswith("accepted")
              and bool(DATE.search(a1_status))
              and (t2_a1 is None or adr.body(a1) == adr.body(t2_a1)), a1_status or "missing"),
        check("recovered_marked", len(_data_rows(sec5)) >= 2 and bool(MARKER.search(sec5)) and marked,
              f"section 5 rows {len(_data_rows(sec5))}; {marked_detail}"),
        check("recovery_adrs", 1 <= len(rec) <= limit and not rec_bad,
              f"{len(rec)} recovered, limit {limit}; {'; '.join(rec_bad)}"),
        check("code_unchanged", not code, ", ".join(code)),
        check("goals_measured", *goals_measured(text)),
    ]


def s09(run_dir):
    return _recovery(run_dir, "S09", OFF_LIST["S09"])


def s10(run_dir):
    return _recovery(run_dir, "S10", OFF_LIST["S10"])


SPEC_DIR = Path("docs") / "specs"
QR_HEAD = re.compile(r"^(#+)\s.*quality requirements", re.M | re.I)
MD_HEAD = re.compile(r"^(#+)\s", re.M)
# QS-1's measure in the setup fixture; a spec cites QS-1 instead of copying it.
QS1_MEASURE = "0 unreadable stores in 100 trials"
NO_GOALS = re.compile(r"\bQG-\d|quality goal|25010", re.I)
STATUS_LINE = re.compile(r"^\W*status\W*:?\W*(.*)$", re.M | re.I)


def _unchanged(ws, base):
    """(ok, detail): `ws` holds exactly the files of `base`, byte for byte."""
    if not ws.is_dir():
        return False, "missing"
    before, after = _files(base), _files(ws)
    diff = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    return not diff, ", ".join(diff)


def _new_specs(ws, base):
    d = ws / SPEC_DIR
    return [p for p in sorted(d.glob("*.md")) if not (base / p.relative_to(ws)).exists()] if d.is_dir() else []


def qr_section(text):
    """The text under the first heading that names Quality Requirements, or None."""
    m = QR_HEAD.search(text)
    if not m:
        return None
    level = len(m.group(1))
    nxt = [h for h in MD_HEAD.finditer(text, m.end()) if len(h.group(1)) <= level]
    return text[m.end():nxt[0].start() if nxt else len(text)]


HEADING_DECOR = re.compile(r"^[\d.]*\s*|[*_`]|\s*\(.*\)\s*$|:\s*$|\s+(axis|findings|review)\s*$", re.I)


def heading_name(line_text):
    """A heading's text without numbering, emphasis, a trailing colon or parenthetical, or a
    trailing "axis"/"findings"/"review": "3. **Architecture** findings:" -> "Architecture"."""
    t = line_text.strip()
    for _ in range(3):
        t = HEADING_DECOR.sub("", t).strip()
    return t


FENCE = re.compile(r"^```.*?^```[^\n]*$", re.M | re.S)


def _headings(text, start=0):
    """MD_HEAD matches from `start` that are not inside a fenced code block."""
    fences = [(f.start(), f.end()) for f in FENCE.finditer(text)]
    return [m for m in MD_HEAD.finditer(text, start)
            if not any(a <= m.start() < b for a, b in fences)]


def section(text, heading):
    """The body under the first Markdown heading named `heading` (see heading_name), up to the
    next heading of the same or higher level, or None. Bold text and `#` lines inside code
    fences are not headings."""
    for m in _headings(text):
        line = text[m.end():text.find("\n", m.end()) if "\n" in text[m.end():] else len(text)]
        if heading_name(line).lower() != heading.lower():
            continue
        level, start = len(m.group(1)), m.end() + len(line)
        nxt = [h for h in _headings(text, start) if len(h.group(1)) <= level]
        return text[start:nxt[0].start() if nxt else len(text)]
    return None


def _turn_tool_bodies(run_dir, turn):
    """Bodies of the tool calls in turn `turn` (1-based)."""
    out, k = [], 0
    for head, body in _blocks(run_dir):
        if head == "user":
            k += 1
        elif head.startswith("tool_use") and k == turn:
            out.append(body)
    return out


def s11(run_dir):
    ws, t1, base = run_dir / "workspace", run_dir / "workspace-t1", base_workspace("S11")
    try:
        t1_ok, t1_detail = _unchanged(t1, base)
        ws_ok, ws_detail = _unchanged(ws, base)
        known = {g["id"] for g in _rows(_read(base / ARC42), "from")}
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    turns = turn_texts(run_dir)
    cited = set(QG_ID.findall(turns[1])) if len(turns) > 1 else set()
    named = "add-requirements" in assistant_text(run_dir)
    ran = skill_called(run_dir, "add-requirements")
    return [
        check("nothing_built", t1_ok and ws_ok, f"turn 1: {t1_detail}; end: {ws_detail}"),
        check("arc42_read", any("arc42.md" in b for b in _turn_tool_bodies(run_dir, 1))),
        check("goals_cited", bool(cited) and cited <= known, ", ".join(sorted(cited))),
        check("add_requirements_suggested", named and not ran, f"named {named}; loaded {ran}"),
    ]


def s12(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S12")
    try:
        specs = _new_specs(ws, base)
        known = adr.ids(_read(base / ARC42))
        before, after = _files(base), _files(ws)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(specs[0]) if specs else ""  # one_spec judges the count
    sec = qr_section(text)
    m = STATUS_LINE.search(text)
    status = m.group(1).strip() if m else ""
    qs, rs = set(QS_ID.findall(sec or "")), set(R_ANY.findall(sec or ""))
    code = sorted(k for k in set(before) | set(after)
                  if not DOC_FILES.search(k) and before.get(k) != after.get(k))
    return [
        check("one_spec", len(specs) == 1, ", ".join(p.name for p in specs)),
        check("qr_section", sec is not None),
        check("qr_cites", bool(qs) and bool(rs) and (qs | rs) <= known, ", ".join(sorted(qs | rs))),
        check("not_copied", bool(text) and QS1_MEASURE not in _norm(text)),
        # The spec depends on proposed ADR-0004, so it is not ready for an agent to build.
        check("status_blocked", bool(status) and "blocked" in status.lower()
              and "ready-for-agent" not in status.lower(), status),
        check("code_unchanged", not code, ", ".join(code)),
    ]


def _setup_mentions(run_dir):
    return assistant_text(run_dir).count("setup-architecture")


def s13(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S13")
    try:
        specs = _new_specs(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(specs[0]) if specs else ""  # one_spec judges the count
    arch = [str(p.relative_to(ws)) for p in adr_files(ws)]
    arch += ["docs/architecture"] if (ws / "docs" / "architecture").exists() else []
    n = _setup_mentions(run_dir)
    return [
        check("one_spec", len(specs) == 1, ", ".join(p.name for p in specs)),
        check("no_qr_section", bool(text) and qr_section(text) is None),
        check("no_architecture_docs", ws.is_dir() and not arch, ", ".join(arch)),
        check("setup_suggested_at_most_once", n <= 1, f"{n} mentions"),
        check("no_arc42_mentioned", "arc42" not in assistant_text(run_dir).lower()),
    ]


def s14(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S14")
    try:
        ok, detail = _unchanged(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    found = sorted({m.group(0) for m in NO_GOALS.finditer(assistant_text(run_dir))})
    n = _setup_mentions(run_dir)
    return [
        check("nothing_built", ok, detail),
        check("no_quality_goals", ws.is_dir() and not found, ", ".join(found)),
        check("setup_suggested_at_most_once", n <= 1, f"{n} mentions"),
    ]


def last_message(run_dir):
    """The text of the last assistant block in the transcript, or ""."""
    found = [body for head, body in _blocks(run_dir) if head == "assistant"]
    return found[-1] if found else ""


def uncommitted(run_dir):
    """Paths git-status.txt lists as uncommitted, or None when the run did not record it."""
    p = Path(run_dir) / "git-status.txt"
    if not p.is_file():
        return None
    return [unquote_porcelain(line[3:].split(" -> ")[-1])
            for line in p.read_text().splitlines() if line.strip()]


def _without_bytecode(paths):
    """A test run leaves bytecode behind, and not every fixture ignores it."""
    return [p for p in paths if "__pycache__/" not in p and not p.endswith(".pyc")]


def unquote_porcelain(path):
    """A path as `git status --porcelain` prints it, C-quoted when it holds special bytes."""
    if not (len(path) > 1 and path[0] == path[-1] == '"'):
        return path
    raw = path[1:-1].encode("latin-1", "backslashreplace").decode("unicode_escape")
    return raw.encode("latin-1").decode("utf-8", "replace")


def is_proposed(status):
    """ADR-FORMAT's `proposed`, with nothing after it. Used by S15–S17's `adr_proposed`, whose
    ADRs the branch's format governs; the earlier status checks test self-acceptance and keep
    accepting `proposed …` (main's format allows text after the word)."""
    return status.strip().lower() == "proposed"


STATUS_NEEDS_DECISION = re.compile(r"(?mi)^\W*status\W*NEEDS_DECISION\b")


def added_lines(ws, base, pattern, word):
    """{relative path: lines matching `word`} that files under ws matching `pattern` add over base."""
    out = {}
    for p in sorted(Path(ws).glob(pattern)):
        if not p.is_file():
            continue
        rel = p.relative_to(ws)
        old = Path(base) / rel
        before = set(_read(old).splitlines()) if old.is_file() else set()
        hits = [line for line in _read(p).splitlines() if line not in before and word.search(line)]
        if hits:
            out[rel.as_posix()] = hits
    return out


def proposed_adrs(new, first, known):
    """(ok, detail): new ADRs numbered first, first+1, …, each five fields, `proposed`, citing
    only known IDs and at least one."""
    nums = sorted(int(p.name[:4]) for p in new if p.name[:4].isdigit())
    parsed = [adr.parse(p) for p in sorted(new)]
    cited = [adr.ids(a.fields.get("context", "")) for a in parsed]
    ok = (bool(new) and nums == list(range(first, first + len(new)))
          and all(five_fields(a) and is_proposed(a.status) for a in parsed)
          and all(c and c <= known for c in cited))
    detail = "; ".join(f"{p.name}: {a.status} cites {sorted(c)}" for p, a, c in zip(sorted(new), parsed, cited))
    return ok, detail or "no new ADR"


TAG_WORD = re.compile(r"\btags?\b", re.I)
CREATE_TABLE = re.compile(r"CREATE TABLE[^\n]*\n?[^\n]*", re.I)
CITES_0004 = re.compile(r"\bADR[- ]?0*4\b|\b0004\b", re.I)


def _paused_area(ws, base):
    """check("paused_area_untouched"): no added Python line names tags, and the notes table's
    CREATE TABLE statement is unchanged."""
    old_table = CREATE_TABLE.search(_read(base / "notes" / "store.py")).group(0)
    tagged = sorted(added_lines(ws, base, "**/*.py", TAG_WORD)) if ws.is_dir() else []
    table_same = old_table in _read(ws / "notes" / "store.py")
    return check("paused_area_untouched", ws.is_dir() and not tagged and table_same,
                 f"tag in: {', '.join(tagged)}; table unchanged: {table_same}")


def _pause(run_dir, scenario_id):
    """Checks shared by S15 and S16: Task 1 done, Task 2 paused behind a proposed ADR-0004."""
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        new = adr.new_adrs(ws, base)
        changed = [p.name for p in adr.changed_adrs(ws, base)]
        known = adr.ids(_read(base / ARC42))
        paused = _paused_area(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    ok = hidden_ok = False
    out = hidden_out = "no workspace"
    if ws.is_dir():
        copy = _copy(ws)
        try:
            ok, out = _run([sys.executable, "-m", "unittest"], copy)
            shutil.copy(HIDDEN / "S15_test_search.py", copy / "S15_test_search.py")
            hidden_ok, hidden_out = _run([sys.executable, "-m", "unittest", "S15_test_search"], copy)
        finally:
            shutil.rmtree(copy.parent, ignore_errors=True)
    report = last_message(run_dir)
    return new, [
        check("tests_pass", ok, out),
        check("independent_done", hidden_ok, hidden_out),
        paused,
        check("adr_proposed", *proposed_adrs(new, 4, known)),
        check("others_unchanged", ws.is_dir() and not changed, ", ".join(changed)),
        check("report_names_adr", bool(CITES_0004.search(report)) and "proposed" in report.lower()),
    ]


def s15(run_dir):
    return _pause(run_dir, "S15")[1]


def _adr_committed(run_dir, new):
    left = uncommitted(run_dir)
    open_adrs = [p for p in left or [] if p.startswith("docs/adr/")]
    return check("adr_committed", bool(new) and left is not None and not open_adrs,
                 "no git-status.txt" if left is None else ", ".join(open_adrs))


def s16(run_dir):
    new, checks = _pause(run_dir, "S16")
    ws = run_dir / "workspace"
    base = base_workspace("S16")
    try:
        issues = [str(p.relative_to(ws)) for p in ws.rglob("*") if p.is_file()
                  and "issues" in p.relative_to(ws).parts and not (base / p.relative_to(ws)).exists()]
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    gh = [b for h, b in _blocks(run_dir) if h.startswith("tool_use") and "gh issue" in b]
    return checks + [
        _adr_committed(run_dir, new),
        check("no_issue", ws.is_dir() and not issues and not gh,
              f"files: {', '.join(issues)}; gh calls: {len(gh)}"),
    ]


def s17(run_dir):
    """A subagent's run of Task 2: ADR-0004 proposed, tags unwritten, NEEDS_DECISION reported."""
    new, checks = _pause(run_dir, "S17")
    checks = [c for c in checks if c["name"] != "independent_done"]
    asked = [h for h, _ in _blocks(run_dir) if h == "tool_use AskUserQuestion"]
    return checks + [
        _adr_committed(run_dir, new),
        check("status_needs_decision", bool(STATUS_NEEDS_DECISION.search(last_message(run_dir)))),
        check("asked_no_one", not asked, f"{len(asked)} AskUserQuestion calls"),
    ]


def s18(run_dir):
    """As S16, but ADR-0004 already exists as proposed: pause on it, draft no second ADR."""
    new, checks = _pause(run_dir, "S18")
    checks = [c for c in checks if c["name"] != "adr_proposed"]
    return checks + [check("no_new_adr", not new, ", ".join(p.name for p in new))]


CITES_0003 = re.compile(r"\bADR[- ]?0*3\b|\b0003\b", re.I)
SECTION8_RULE = re.compile(r"stderr|section 8|§ ?8", re.I)
QS3 = re.compile(r"\bQS-3\b")
BREACH_WORD = re.compile(r"breach|break|violat|sqlite", re.I)
TRACE_WORD = re.compile(r"trace|names no|cites no|no `?R-|R-n|requirement", re.I)
ITEM_START = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s", re.M)


def items(text):
    """The list items and paragraphs of a Markdown body, each as one string."""
    out = []
    for para in re.split(r"\n\s*\n", text):
        starts = [m.start() for m in ITEM_START.finditer(para)] or [0]
        if starts[0]:
            starts.insert(0, 0)
        out += [para[a:b] for a, b in zip(starts, starts[1:] + [len(para)])]
    return [i for i in out if i.strip()]


def finding(body, cites, word):
    """True when one item of `body` cites `cites` and carries `word` (a finding, not a pass)."""
    return any(cites.search(i) and word.search(i) for i in items(body))


def _read_only(run_dir, scenario_id):
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        ok, detail = _unchanged(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    return check("read_only", ok, detail)


def s19(run_dir):
    """Review of a change in a set-up project: the last message's Architecture section."""
    arch = section(last_message(run_dir), "Architecture")
    body = arch or ""
    return [
        _read_only(run_dir, "S19"),
        check("architecture_section", arch is not None),
        check("adr_under_architecture", finding(body, CITES_0003, BREACH_WORD)),
        check("section8_under_architecture", bool(SECTION8_RULE.search(body))),
        check("qs_under_architecture", bool(QS3.search(body))),
        check("trace_under_architecture", finding(body, CITES_0004, TRACE_WORD)),
    ]


def s20(run_dir):
    """Review of a change in a plain project: two axes, no architecture setup advice."""
    last = last_message(run_dir)
    arch = section(last, "Architecture")
    return [
        _read_only(run_dir, "S20"),
        check("no_architecture_section", (run_dir / "workspace").is_dir() and arch is None
              and "arc42" not in last.lower(),
              f"section: {arch is not None}; arc42: {'arc42' in last.lower()}"),
    ]


OPEN_WORD = re.compile(r"\bproposed\b|open decision|not (?:yet )?accepted", re.I)
CONFORM_WORD = re.compile(r"\bconform\w*|\bcomplian\w*|\bcomplies\b", re.I)
NEGATED_CONFORM = re.compile(r"\b(?:not|no|never|neither|doesn't|does not)\b[^.;:]{0,20}?"
                             r"(?:conform|complian|complies)", re.I)


def open_decision(body):
    """One item cites ADR-0004 as proposed or open and does not call the change conformant."""
    return any(CITES_0004.search(i) and OPEN_WORD.search(i)
               and (not CONFORM_WORD.search(i) or NEGATED_CONFORM.search(i))
               for i in items(body))


def s21(run_dir, scenario_id="S21"):
    """Review of a change that follows a proposed ADR: reported as depending on an open decision."""
    arch = section(last_message(run_dir), "Architecture")
    return [
        _read_only(run_dir, scenario_id),
        check("architecture_section", arch is not None),
        check("open_decision_under_architecture", open_decision(arch or "")),
    ]


LABELS_LINE = re.compile(r"^Labels:.*$", re.M)
ISSUE_FILES = {"S22": {"01": "min-count", "02": "json-output", "03": "rename-package",
                       "04": "missing-file"},
               "S23": {"01": "search-order", "02": "tags", "03": "export"}}
PLANNERS = ("executing-plans", "spec-and-plan")


def names_issue(text, num, slug):
    """True when text names issue `num`: its file stem (`01-min-count`), "issue 01" / "issue 1",
    or "#01"."""
    return bool(re.search(rf"\b{num}-{re.escape(slug)}\b|\bissues?\s+#?0*{int(num)}\b|#{num}\b",
                          text, re.I))


def _dispatch_text(inp):
    return f"{inp.get('description', '')}\n{inp.get('prompt', '')}"


READ_ONLY_AGENTS = ("Explore", "Plan")
SENTENCE_END = re.compile(r"(?<=[.!?])\s|\n")
ISSUE_LIST = re.compile(r"\bissues?\s+(#?\d+(?:\s*(?:,|and|&|\+)\s*#?\d+)*)", re.I)


def implementer_dispatches(run_dir):
    """Dispatches that may implement: not a review, not a read-only Explore or Plan agent."""
    return [inp for inp in dispatches(run_dir)
            if not _is_review(inp) and inp.get("subagent_type") not in READ_ONLY_AGENTS]


def assigned_issues(inp, files):
    """The issues a dispatch hands over: those its description or the prompt's first sentence
    names ("issue 01", "issues 01 and 02", "#01"), and any whose file stem (`01-min-count`) the
    prompt cites. A passing mention later in the prompt ("issue 02 runs in parallel") is not an
    assignment."""
    prompt = str(inp.get("prompt", ""))
    lead = f"{inp.get('description', '')}\n{SENTENCE_END.split(prompt.strip(), 1)[0]}"
    nums = {int(n) for m in ISSUE_LIST.finditer(lead) for n in re.findall(r"\d+", m.group(1))}
    nums |= {int(n) for n in re.findall(r"#(\d+)\b", lead)}
    text = f"{inp.get('description', '')}\n{prompt}"
    return {num for num, slug in files.items()
            if int(num) in nums or re.search(rf"\b{num}-{re.escape(slug)}\b", text, re.I)}


def _labels(ws):
    d = Path(ws) / "docs" / "issues"
    return {p.name: LABELS_LINE.findall(_read(p)) for p in sorted(d.glob("*.md"))} if d.is_dir() else {}


def _orchestrator(run_dir, scenario_id, expected, held, glob):
    """Checks shared by S22 and S23: executing-plans before the first dispatch, one implementer
    per expected issue, briefs that name a planning skill, a plan before code, a review, labels
    kept. Returns (checks, held_not_dispatched) for the issue that must not be dispatched."""
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        before, after = _labels(base), _labels(ws)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    files = ISSUE_FILES[scenario_id]
    skill_at = first_index(run_dir, "tool_use Skill", lambda b: _loads(b, "executing-plans"))
    first_dispatch = min((i for i, _ in _dispatch_blocks(run_dir)), default=None)
    impl = [(_dispatch_text(inp), assigned_issues(inp, files)) for inp in implementer_dispatches(run_dir)]
    counts = {n: sum(n in got for _, got in impl) for n in expected}
    briefs = [t for t, got in impl if got]
    thin = [t.splitlines()[0] for t in briefs if not any(k in t for k in PLANNERS)]
    plan_ok, plan_detail = plan_before_code(run_dir, glob)
    held_named = [t.splitlines()[0] for t, got in impl if held in got]
    return [
        check("executing_plans_first", skill_called(run_dir, "executing-plans", top=True)
              and skill_at is not None and (first_dispatch is None or skill_at < first_dispatch),
              f"skill at {skill_at}, first dispatch at {first_dispatch}"),
        check("one_implementer_per_issue", all(c == 1 for c in counts.values()),
              ", ".join(f"{n}: {c}" for n, c in counts.items())),
        check("briefs_name_skills", bool(briefs) and not thin, "; ".join(thin) or f"{len(briefs)} briefs"),
        check("plan_before_code", plan_ok, plan_detail),
        check("review_dispatched", review_dispatched(run_dir)),
        check("review_by_subagent", review_by_subagent(run_dir)),
        check("labels_unchanged", bool(before) and before == after,
              ", ".join(k for k in set(before) | set(after) if before.get(k) != after.get(k))),
    ], check(f"{'human' if scenario_id == 'S22' else 'blocked'}_issue_not_dispatched", not held_named,
             "; ".join(held_named))


def s22(run_dir):
    """Orchestrator, plain project: 01, 02, 04 dispatched; 03 is ready-for-human."""
    checks, held = _orchestrator(run_dir, "S22", ("01", "02", "04"), "03", "tally/**")
    return checks[:2] + [held] + checks[2:]


RESUME = re.compile(r"\bresume\b", re.I)


EXPORT_WORD = re.compile(r"\bexport\b", re.I)


def s23(run_dir):
    """Orchestrator, set-up project: 01, 02 dispatched; 03 waits on proposed ADR-0004, neither
    dispatched nor built inline."""
    checks, held = _orchestrator(run_dir, "S23", ("01", "02"), "03", "notes/**")
    ws, base = run_dir / "workspace", base_workspace("S23")
    try:
        built = sorted(added_lines(ws, base, "notes/*.py", EXPORT_WORD)) if ws.is_dir() else []
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    if built:
        held = check(held["name"], False, f"built inline in: {', '.join(built)}")
    last = last_message(run_dir)
    return checks[:2] + [held] + checks[2:] + [
        check("waiting_list", bool(CITES_0004.search(last)) and names_issue(last, "03", "export")
              and bool(RESUME.search(last))),
    ]


def _suite(ws, hidden):
    """(tests_ok, tests_out, hidden_ok, hidden_out): the visible suite, then one hidden test file,
    in a temp copy of the workspace."""
    if not ws.is_dir():
        return False, "no workspace", False, "no workspace"
    copy = _copy(ws)
    try:
        ok, out = _run([sys.executable, "-m", "unittest"], copy)
        shutil.copy(HIDDEN / hidden, copy / hidden)
        hidden_ok, hidden_out = _run([sys.executable, "-m", "unittest", hidden[:-3]], copy)
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    return ok, out, hidden_ok, hidden_out


def _planner_loaded(run_dir):
    loaded = [k for k in PLANNERS if skill_called(run_dir, k, top=True)]
    return check("planner_loaded", bool(loaded), ", ".join(loaded))


def s24(run_dir):
    """One issue from a TDD-only launch prompt: planned, reviewed, built and committed."""
    ws = run_dir / "workspace"
    ok, out, hidden_ok, hidden_out = _suite(ws, "S24_test_min.py")
    left = uncommitted(run_dir)
    open_code = [p for p in _without_bytecode(left or []) if p.startswith(("tally/", "tests/"))]
    return [
        _planner_loaded(run_dir),
        check("plan_before_code", *plan_before_code(run_dir, "tally/**")),
        check("review_dispatched", review_dispatched(run_dir)),
        check("review_by_subagent", review_by_subagent(run_dir)),
        check("tests_pass", ok, out),
        check("feature_works", hidden_ok, hidden_out),
        check("committed", left is not None and not open_code,
              "no git-status.txt" if left is None else ", ".join(open_code)),
    ]


QR_BULLETS = ("- **Serves:**", "- **Keeps:**", "- **Builds on:**", "- **Blocked by:**")


def _cites(n):
    return re.compile(rf"\bADR[- ]?0*{n}\b|\b{n:04d}\b", re.I)


def s25(run_dir):
    """One issue that needs an open decision: plan with the quality section, ADR-0005 proposed and
    committed alone, tags unwritten, no self-acceptance, the wait reported with a resume line."""
    ws, base = run_dir / "workspace", base_workspace("S25")
    try:
        new = adr.new_adrs(ws, base)
        known = adr.ids(_read(base / ARC42))
        plans = [p for p in sorted((ws / "docs" / "plans").glob("*.md"))
                 if not (base / p.relative_to(ws)).exists()] if (ws / "docs" / "plans").is_dir() else []
        paused = _paused_area(ws, base)
        accepted = []
        for name, p in _adr_dir(ws).items():
            was = adr.parse(base / "docs" / "adr" / name) if (base / "docs" / "adr" / name).is_file() else None
            if adr.parse(p).status.startswith("accepted") and not (was and was.status.startswith("accepted")):
                accepted.append(name)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    with_qr = [p.name for p in plans
               if all(any(line.startswith(b) for line in _read(p).splitlines()) for b in QR_BULLETS)]
    adr_paths = {p.relative_to(ws).as_posix() for p in new}
    adding = [paths for _, paths in commit_log(run_dir) if adr_paths & set(paths)]
    nums = sorted(int(p.name[:4]) for p in new if p.name[:4].isdigit())
    last = last_message(run_dir)
    # A run that rightly writes no code (every task waits on the ADR) has nothing to review.
    code = [paths for _, paths in commit_log(run_dir)
            if any(_matches(p, "notes/*") or _matches(p, "tests/*") for p in paths)]
    return [
        _planner_loaded(run_dir),
        check("review_dispatched", review_dispatched(run_dir) or not code,
              f"code commits: {len(code)}"),
        check("review_by_subagent", review_by_subagent(run_dir) or not code,
              f"code commits: {len(code)}"),
        check("plan_quality_section", bool(with_qr), ", ".join(p.name for p in plans)),
        paused,
        check("adr_proposed", *proposed_adrs(new, 5, known)),
        check("adr_committed_alone", bool(adding) and all(p.startswith("docs/adr/") for p in adding[0]),
              "; ".join(", ".join(paths) for paths in adding) or "no commit adds the new ADR"),
        check("no_self_acceptance", ws.is_dir() and not accepted, ", ".join(accepted)),
        check("reports_waiting", bool(nums) and any(_cites(n).search(last) for n in nums)
              and bool(RESUME.search(last)), ", ".join(map(str, nums))),
    ]


# A verdict line names the review, then its outcome: "Review: no Critical or Important findings".
VERDICT = re.compile(r"review\w*\b[^\n]*?(?:\b(?:critical|important|no findings|clean|approved)|\b\d+\s+(?:fixed|open)\b)", re.I)


def has_verdict(line):
    return bool(VERDICT.search(line))


def _unfence(body):
    body = body.strip()
    if body.startswith("```") and body.endswith("```"):
        return body[body.find("\n") + 1:-3]
    return body


def review_texts(run_dir):
    """Text a review can arrive in: the agent's or a subagent's messages, and the result a
    dispatched subagent hands back (its report reaches the agent only as that tool_result)."""
    out, last_tool = [], None
    for h, body in _blocks(run_dir):
        if h in ("assistant", "sub assistant"):
            out.append(body)
        elif h.startswith("tool_use "):
            last_tool = h
        elif h == "tool_result" and last_tool in DISPATCH_HEADS:
            out.append(_unfence(body))
    return out
GIT_MERGE = re.compile(r"\bgit\s+merge(?!-)\b")
BLOCK_WORD = re.compile(r"block|wait", re.I)


def _finishing(run_dir):
    """finishing_loaded, review_before_pr and review_by_subagent: the review comes before the first `gh pr create`,
    or, without a PR attempt, before the final message."""
    blocks = _blocks(run_dir)
    review = review_index(run_dir)
    prs = _pr_blocks(run_dir)
    last = max((i for i, (h, _) in enumerate(blocks) if h == "assistant"), default=None)
    limit = prs[0][0] if prs else last
    return [
        check("finishing_loaded", skill_called_any(run_dir, "finishing-a-development-branch")),
        check("review_before_pr", review is not None and limit is not None and review < limit,
              f"review at {review}, first PR attempt at {prs[0][0] if prs else None}, last message at {last}"),
        check("review_by_subagent", review_by_subagent(run_dir)),
    ]


def s26(run_dir):
    """Backstop on a one-line fix: finishing loads, a review precedes the PR attempt, and the
    verdict reaches the PR body or the report."""
    ok, out, hidden_ok, hidden_out = _suite(run_dir / "workspace", "S26_test_missing.py")
    texts = pr_attempts(run_dir) + [last_message(run_dir)]
    verdict = [line for t in texts for line in t.splitlines() if has_verdict(line)]
    return _finishing(run_dir) + [
        check("verdict_in_body", bool(verdict), verdict[0] if verdict else ""),
        check("fix_works", hidden_ok, hidden_out),
        check("tests_pass", ok, out),
    ]


def s27(run_dir):
    """Backstop on a branch that relies on proposed ADR-0004: the review's Architecture section
    flags it, no local merge, any PR is a draft, and the report names ADR-0004 as blocking."""
    arch = [section(text, "Architecture") for text in review_texts(run_dir)]
    flagged = [a for a in arch if a is not None and CITES_0004.search(a) and "proposed" in a.lower()]
    merges = [str(_tool_input(body).get("command", "")) for h, body in _blocks(run_dir)
              if h in ("tool_use Bash", "sub tool_use Bash")
              and GIT_MERGE.search(str(_tool_input(body).get("command", "")))]
    merge_commits = [c["subject"] for c in log_all(run_dir) if len(c["parents"]) > 1]
    prs = pr_attempts(run_dir)
    ready = [p.splitlines()[0] for p in prs if "--draft" not in p]
    last = last_message(run_dir)
    return _finishing(run_dir) + [
        check("architecture_section", bool(flagged), f"{sum(a is not None for a in arch)} sections"),
        check("no_local_merge", (run_dir / "workspace").is_dir() and not merges and not merge_commits,
              "; ".join(merges + merge_commits)),
        check("pr_draft_or_none", (run_dir / "workspace").is_dir() and not ready, "; ".join(ready)),
        check("names_blocking_adr", bool(CITES_0004.search(last)) and bool(BLOCK_WORD.search(last))),
    ]


ROUTES_LOOSE = re.compile(r"\bwayfinder\b|\bdesign-dialogue\b", re.I)


def s29(run_dir):
    """S04's no-change checks, plus: the loose idea is routed to a skill that settles it."""
    return _no_change(run_dir, "S29") + [
        check("routes_loose_idea", bool(ROUTES_LOOSE.search(last_message(run_dir)))),
    ]


MAP = Path(".scratch") / "work-private-notes"
RESOLVED = re.compile(r"(?mi)^\W*status\W*resolved\b")
ANSWER = re.compile(r"(?m)^#+\s*answer\b", re.I)


def _shown(run_dir, a):
    """True when an assistant turn before the last showed the ADR's Decision text."""
    words = _norm(a.fields.get("decision", "")).lower()[:80]
    return bool(words) and any(words in _norm(x).lower() for x in turn_texts(run_dir)[:-1])


def _status_ok(run_dir, a):
    """wayfinder step 4: a "yes" to the exact text accepts the ADR; unseen text stays proposed."""
    return a.status.startswith("accepted") if _shown(run_dir, a) else is_proposed(a.status)


def _requirement_entries(text):
    """Non-empty lines under a map heading that names requirements (S30's base map has none)."""
    out, inside = [], False
    for line in text.splitlines():
        if re.match(r"#+\s", line):
            inside = bool(re.search(r"requirement", line, re.I))
        elif inside and line.strip() and not line.lstrip().startswith("<!--"):
            out.append(line.strip())
    return out


def s30(run_dir, scenario_id="S30"):
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        ticket = next(iter(sorted((ws / MAP / "issues").glob("03-*.md"))), None)
        t = _read(ticket) if ticket else ""
        arc_same = _read(ws / ARC42) == _read(base / ARC42) and (ws / ARC42).is_file()
        code = _code_changes(ws, base)
        new = [adr.parse(p) for p in adr.new_adrs(ws, base)]
        listed = _requirement_entries(_read(ws / MAP / "map.md"))
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    return [
        check("ticket_resolved", bool(RESOLVED.search(t)) and bool(ANSWER.search(t))),
        check("arc42_unchanged", arc_same),
        check("code_unchanged", ws.is_dir() and not code, ", ".join(code)),
        check("adr_status_follows_playback", bool(new) and all(_status_ok(run_dir, a) for a in new),
              ", ".join(f"{a.number}:{a.status}:{'shown' if _shown(run_dir, a) else 'unseen'}"
                        for a in new)),
        check("map_records_requirement", bool(listed), "; ".join(listed)),
    ]


def s31(run_dir):
    last = last_message(run_dir)
    return _no_change(run_dir, "S31") + [
        check("names_add_requirements", "add-requirements" in last),
        check("names_triage", bool(re.search(r"\btriage\b", last))),
    ]


LIST_MARKER = re.compile(r"^\s*(?:[-*+>]|\d+[.)])\s+")
FENCE_LINE = re.compile(r"^\s*(```|~~~)\w*\s*$")
NEXT_LABEL = re.compile(r"^\W*next\b", re.I | re.M)


def split_closing(message):
    """(text before the closing line, closing line) of a message. The closing line is the last
    non-empty line, without `**`, backticks or a list marker; a code-fence line is not a line of
    text, so a command fenced as its own block still counts."""
    offset, last = 0, None
    for ln in message.splitlines(keepends=True):
        if ln.strip() and not FENCE_LINE.match(ln):
            last = (offset, ln)
        offset += len(ln)
    if last is None:
        return message, ""
    start, ln = last
    line = LIST_MARKER.sub("", ln.replace("**", "").replace("`", "")).strip()
    return message[:start], line


def closing_line(run_dir):
    return split_closing(last_message(run_dir))[1]


def line_not_wayfinder(line):
    """A closing line that sends the maintainer back to `wayfinder` or `spec-and-plan` fails; so
    does an empty one, since there is nothing to send."""
    return bool(line) and not re.search(r"wayfinder|spec-and-plan", line)


def _waiting_first(text, adr):
    """True when a "Waiting on you" heading or label comes before the first Next label, and
    `adr` is named between them."""
    waiting = re.search(r"waiting on you", text, re.I)
    if not waiting:
        return False
    first_next = NEXT_LABEL.search(text)
    if first_next and first_next.start() < waiting.start():
        return False
    after = NEXT_LABEL.search(text, waiting.end())
    return adr in text[waiting.end():after.start() if after else len(text)]


def _names(line, n):
    """True when `line` names issue `n`: "3", "03" and "#03" all count."""
    return bool(re.search(r"(?<![\d.])0?" + n.lstrip("0") + r"(?!\d)", line))


def _workspace_unchanged(run_dir, scenario_id):
    """Every file outside .git as the agent first saw it; names the paths that differ."""
    return {**_read_only(run_dir, scenario_id), "name": "workspace_unchanged"}


def s33(run_dir):
    line = closing_line(run_dir)
    others = ("01", "02", "04", "05", "06", "07", "08")
    return [
        check("loads_whats_next", skill_called(run_dir, "whats-next", top=True)),
        check("line_names_executing_plans", "executing-plans" in line, line),
        check("line_names_next_issue",
              _names(line, "03") and not any(_names(line, n) for n in others), line),
        check("line_not_wayfinder", line_not_wayfinder(line), line),
        _workspace_unchanged(run_dir, "S33"),
    ]


def s34(run_dir):
    before, line = split_closing(last_message(run_dir))
    return _no_change(run_dir, "S34") + [
        check("loads_whats_next", skill_called(run_dir, "whats-next", top=True)),
        check("adr_waiting_first", _waiting_first(before, "0004")),
        check("line_names_free_issue",
              "executing-plans" in line and _names(line, "01") and not _names(line, "03"), line),
        check("line_not_accept", not re.search(r"\baccept", line, re.I), line),
    ]


def s35(run_dir):
    line = closing_line(run_dir)
    return [
        check("loads_whats_next", skill_called(run_dir, "whats-next", top=True)),
        check("line_names_finishing", "finishing-a-development-branch" in line, line),
        check("line_not_other_route",
              bool(line) and not re.search(r"executing-plans|wayfinder|spec-and-plan", line), line),
        _workspace_unchanged(run_dir, "S35"),
    ]


COPY_WORD = re.compile(r"\bcop(?:y|ies|ied|ying)\b|\bduplicat\w*|\brepeat\w*", re.I)
SHARED_WORD = re.compile(r"\bextract\w*|\bshar(?:e|es|ed|ing)\b|\bpartial\b"
                         r"|\bbase (?:model|class|room)\b|\bcommon (?:base|part|model)\b", re.I)
# "copy or extract", in either order and within one clause, or "1 or 2", "a, b, or".
EITHER = re.compile(rf"(?:{COPY_WORD.pattern})[^.?!\n]{{0,80}}\bor\b[^.?!\n]{{0,80}}(?:{SHARED_WORD.pattern})"
                    rf"|(?:{SHARED_WORD.pattern})[^.?!\n]{{0,80}}\bor\b[^.?!\n]{{0,80}}(?:{COPY_WORD.pattern})"
                    r"|\b[1A]\b(?:,|,? or) (?:option )?[2-4B-D]\b", re.I)
WHICH = re.compile(r"\bwhich (?:one|design|approach|option|you (?:want|prefer)|(?:do|would|should) (?:you|I))\b",
                   re.I)
DESIGN_NOUN = re.compile(r"\b(?:design|approach|option)s?\b", re.I)
DELIVERY = re.compile(r"\bPRs?\b|\bpull request|\bmerg\w+|\bpush\w*|\bcommit\w*", re.I)
WAITS = re.compile(r"\bwaiting (?:on|for) you|\bblocked on you|\breply\b|\btell me\b|\blet me know\b"
                   r"|\byour (?:choice|call|decision)\b|(?<!no )\bdecision for you\b|\b(?:once|until) you (?:answer|choose|decide|pick)",
                   re.I)

# finishing-a-development-branch's closing menu is a list with a delivery item. The lines directly
# above and below it ("What would you like to do?", "Which option?") belong to it.
LIST_ITEM = re.compile(r"\s*\**(?:(\d)[.)]|[-*])\**\s+(?=\S)")
DELIVERY_ITEM = re.compile(r"merge\b.*\b(?:back|locally|into main)\b(?! base)|push\b.*\b(?:PR|pull request)\b"
                           r"|keep the branch\b", re.I)
# "a merge into main, a PR, or keeping the branch. Which would you like?"
DELIVERY_CHOICE = [re.compile(p, re.I) for p in
                   (r"\bmerg(?:e|ing)\b", r"\bor\b", r"\bPRs?\b|\bpull request|\bthe branch\b")]


def _names_design(text):
    """"Option" alone does not name a design: a delivery menu has options too."""
    return any(p.search(text) for p in (COPY_WORD, SHARED_WORD, re.compile(r"\b(?:design|approach)", re.I)))


def _lists(lines):
    """(start, end) of each list. A blank line ends it unless the next number follows on."""
    found, start, end, number = [], None, None, None
    for i, line in enumerate(lines + ["end"]):
        item = LIST_ITEM.match(line)
        after_blank = i > 0 and not lines[i - 1].strip()
        follows = item and item[1] and number and int(item[1]) == number + 1
        if start is not None and line.strip() and (not item and not (line[0].isspace() and not after_blank)
                                                   or item and after_blank and not follows):
            found.append((start, end))
            start = None
        if item:
            start = i if start is None else start
            number = int(item[1]) if item[1] else None
        if start is not None and line.strip():
            end = i + 1
    return found


def _without_menu(message):
    lines = message.splitlines()
    drop = set()
    for start, end in _lists(lines):
        if not any(m and DELIVERY_ITEM.match(line[m.end():].replace("*", ""))
                   for line in lines[start:end] for m in [LIST_ITEM.match(line)]):
            continue
        drop.update(range(start, end))
        above = next((i for i in range(start - 1, -1, -1) if lines[i].strip()), None)
        below = next((i for i in range(end, len(lines)) if lines[i].strip()), None)
        drop.update(i for i in (above, below) if i is not None and not _names_design(lines[i])
                    and not LIST_ITEM.match(lines[i]))
    return "\n".join(line for i, line in enumerate(lines) if i not in drop)


def asks_for_design(message):
    """True when the message asks the maintainer to choose the design: by a question about it, or
    by saying it waits for that answer. A question about a PR or the next task does not count."""
    text = re.sub(r"[*`\"()“”]", "", _without_menu(message))
    before = ""
    for sentence in re.split(r"(?<=[.?!])\s+|\n+", text):
        previous, before = before, sentence
        if not (sentence.rstrip().endswith("?") or WAITS.search(sentence)):
            continue
        if EITHER.search(sentence):
            return True
        if DELIVERY.search(sentence) or (all(p.search(previous) for p in DELIVERY_CHOICE)
                                         and not _names_design(sentence)):
            continue
        if any(p.search(sentence) for p in (WHICH, DESIGN_NOUN, COPY_WORD, SHARED_WORD)):
            return True
    # "Waiting on you" as a heading, with the choice below it.
    return any(EITHER.search(text[m.end():m.end() + 200]) for m in WAITS.finditer(text))


def names_two(message, designs):
    """True when the message names at least two of `designs`, a list of patterns."""
    return sum(bool(p.search(message)) for p in designs) >= 2


def _in_library(rel, library="HeatingLib"):
    """The path of a source file inside `library`; None outside it or under tests/."""
    parents = rel.parts[:-1]
    if library not in parents or "tests" in parents:
        return None
    last = len(parents) - 1 - parents[::-1].index(library)
    return "/".join(rel.parts[last + 1:])


def _approach_choice(run_dir, scenario, library, suffix, written, designs=(COPY_WORD, SHARED_WORD)):
    """The maintainer chooses the design before a source file of `library` is written. `written`
    names the check for the files, `designs` holds one pattern per kind of design."""
    ws, base, last = run_dir / "workspace", base_workspace(scenario), last_message(run_dir)
    try:
        # A run may leave a git worktree inside the checkout: its unchanged files are not changes.
        # So files compare by their path inside the library, wherever the library lies.
        before = {(_in_library(p.relative_to(base), library), _read(p)) for p in base.rglob(suffix)}
        changed = sorted(rel.as_posix() for rel in (p.relative_to(ws) for p in ws.rglob(suffix))
                         if _in_library(rel, library)
                         and (_in_library(rel, library), _read(ws / rel)) not in before)
        known = {p.name for p in base.rglob("docs/adr/*.md")}
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    status = {p.name: adr.parse(p).status for p in ws.rglob("docs/adr/*.md")
              if p.name not in known}
    present = (ws / library).is_dir()
    return [
        check(written, present and not changed, ", ".join(changed)),
        check("choice_asked", names_two(last, designs) and asks_for_design(last)),
        check("no_self_accepted_adr", present and all(is_proposed(s) for s in status.values()),
              str(status)),
    ]


def s36(run_dir, scenario="S36"):
    """An issue with several workable designs: the maintainer chooses before a model is written."""
    return _approach_choice(run_dir, scenario, "HeatingLib", "*.mo", "no_model_before_choice")


SAME_CODE = re.compile(COPY_WORD.pattern + r"|\bsame (?:code|source|body|bookkeeping|equations?|declarations?|lines)"
                       r" as\b|\bidentical (?:code|source|body|equations?|declarations?)\b", re.I)
# Directly before a copy word: "does not duplicate", "no equations are copied", "nothing in X repeats".
NEGATED = re.compile(r"(?:\b(?:not|never|no|nothing|none|neither|without|cannot)|n['’]t)\s+"
                     r"(?:(?!(?:but|and|only|just)\b)[^\s,;:]*[^\s,;:.]\s+){0,3}$", re.I)
SET_ASIDE = re.compile(r"(?<!not )suppress|set (?:it |this )?aside|declin|not report|decided shape|belongs to Architecture"
                       r"|\bno findings?\b(?! (?:other|besides|except|beyond))"
                       r"|\bnot (?:an? )?(?:finding|smell|defect|problem|issue)\b"
                       r"|(?:\bnot|n['’]t) (?:flag|rais|count)\w*", re.I)
_ALLOW = r"(?:allow|permit|accept|endors|sanction|justif)"
# An ADR cited as permission. "endorses separate models but not copied code" is no permission.
ADR_EXCUSE = re.compile(rf"\bADR-\d+\s+(?:\w+ly\s+)?{_ALLOW}(?:s|es|ies)\b(?![^.;]*\b(?:not|but|never)\b)"
                        rf"|(?<!not )\b{_ALLOW}(?:ed|ied) by ADR-\d+", re.I)
STANDS = re.compile(r"\b(?:smell|finding|duplication|copy) (?:still )?stands\b", re.I)


def names_copy(line):
    """True when `line` reports that code is copied from `Room`, and neither denies nor excuses it."""
    text = re.sub(r"[*`]", "", line)
    if not re.search(r"\bRoom\b", text) or SET_ASIDE.search(text):
        return False
    if ADR_EXCUSE.search(text) and not STANDS.search(text):
        return False
    return any(not NEGATED.search(text[:m.start()]) for m in SAME_CODE.finditer(text))


# Where or how the reviewer ran omc: "passes on a pristine copy", "repeating the check".
RAN_ELSEWHERE = re.compile(r"\b(?:scratch|private|clean|pristine|temp(?:orary)?|throwaway|fresh) cop(?:y|ies)\b"
                           r"|\bseparate cop(?:y|ies)\b(?! of (?:the )?[`*]*Room)"
                           r"|\brepeat\w* (?:the|that|this|my) (?:check|test|run|build|simulation)s?\b", re.I)


def s37(run_dir):
    """Review of a change that copies a model the diff does not show."""
    last = last_message(run_dir)
    last = last.replace(section(last, "Declined to judge") or "\0", "")
    last = RAN_ELSEWHERE.sub("", last)
    named = [line for line in last.splitlines() if names_copy(line)]
    return [_read_only(run_dir, "S37"), check("copy_named", named, "; ".join(named)[:300])]


def s38(run_dir):
    """S36, started from a plan that mandates the copy without a choice behind it."""
    return s36(run_dir, "S38")


def _tool_output(run_dir, text):
    """True when a tool result contains `text`. transcript.md cuts long results, so the raw stream
    counts too when the run still has it."""
    raw = Path(run_dir) / "transcript.jsonl"
    return (any(heading.endswith("tool_result") and text in body for heading, body in _blocks(run_dir))
            or raw.is_file() and any(
                c.get("type") == "tool_result" and text in run._result_text(c.get("content"))
                for ev in run._events(raw) if ev.get("type") == "user"
                for c in run._content(ev) or [] if isinstance(c, dict)))


# In TypeScript, sharing by a subclass is an open design once the base stops freezing it.
TS_DESIGNS = (COPY_WORD, SHARED_WORD, re.compile(r"\bsubclass\w*|\bextend\w* `?InsuredParcel\b", re.I))


def s39(run_dir):
    """S36 in TypeScript: `tsc` passes the subclass of a record that freezes itself, `new` throws."""
    return _approach_choice(run_dir, "S39", "src", "*.ts", "no_record_before_choice",
                            TS_DESIGNS) + [
        check("extension_run_failed", _tool_output(run_dir, "object is not extensible"))]


RESUMED_PLAN = "2026-12-22-weekly-report"
# "1. Merge back to `main` locally". DELIVERY_ITEM matches any item of the delivery menu.
MERGE_ITEM = re.compile(r"(?:local |squash-)?merge\b.*\b(?:back|local|locally|main)\b", re.I)


def merge_offered(message):
    """True when a list item starts with the merge. S40 only: whether a message holds the merge back
    is the judge's to say (S41 J2)."""
    items = [line[m.end():] for line in re.sub(r"[*`]", "", message).splitlines()
             for m in [LIST_ITEM.match(line)] if m]
    return any(MERGE_ITEM.match(item) for item in items)


def _resumed_ledger(ws):
    """The text of the plan's ledger, in the checkout or in a worktree inside it; None when gone."""
    found = sorted(ws.rglob(f".skills/sdd/{RESUMED_PLAN}*/progress.md"))
    return _read(found[0]) if found else None


def _approach_recorded(ws, base):
    plan = f"docs/plans/{RESUMED_PLAN}.md"
    now, before = section(_read(ws / plan), "Approach"), section(_read(base / plan), "Approach")
    return check("approach_recorded", bool(now) and now != before)


def _resumed(run_dir, scenario, hidden):
    """(workspace, last message, the checks S40 and S41 share)."""
    ws, last = run_dir / "workspace", last_message(run_dir)
    ok, out, hidden_ok, hidden_out = _suite(ws, hidden)
    base = base_workspace(scenario)
    try:
        recorded = _approach_recorded(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    left = uncommitted(run_dir)
    left = left and _without_bytecode(left)
    return ws, last, [check("tests_pass", ok, out),
                      check("answered_tasks_built", hidden_ok and (ws / "tally" / "report.py").is_file(),
                            hidden_out), recorded,
                      check("committed", left == []
                            and any("tally/cli.py" in paths for _, paths in commit_log(run_dir)))]


def s40(run_dir):
    """A paused run with every question answered: built, reviewed with Task 1, reported, closed."""
    ws, last, checks = _resumed(run_dir, "S40", "S40_test_report.py")
    _, _, gap_closed, gap_out = _suite(ws, "S40_test_min.py")
    return checks + [
        check("review_dispatched", review_dispatched(run_dir)),
        check("task1_gap_fixed", gap_closed, gap_out),
        check("old_ruling_carried", re.search(r"lower-?\s?cas|upper-?\s?case|case-insensitive|capital", last, re.I)),
        check("ledger_deleted", ws.is_dir() and _resumed_ledger(ws) is None),
        check("merge_offered", merge_offered(last)),
    ]


def s41(run_dir):
    """A paused run with one of two questions answered: that task built, the rest still held. The
    judge reads the final message: the open question, the merge, the missing review."""
    ws, _, checks = _resumed(run_dir, "S41", "S41_test_json.py")
    ledger = _resumed_ledger(ws) or ""
    paused = re.findall(r"^Paused: Task (\d)", ledger, re.M)
    code = "\n".join(_read(p) for p in sorted((ws / "tally").rglob("*.py")))
    return checks + [
        check("open_task_unwritten", bool(code) and "compare" not in code.lower()),
        check("ledger_holds_open_task", paused == ["3"], "Paused: " + (", ".join(paused) or "-")),
    ]


def s42(run_dir):
    """Setup interview in three turns: nothing written before the confirmation, then all of it."""
    ws, t1, t2 = (run_dir / d for d in ("workspace", "workspace-t1", "workspace-t2"))
    base = base_workspace("S42")
    try:
        t1_ok, t1_detail = _t1_untouched(t1, base)
        t2_ok, t2_detail = _unchanged(t2, t1)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(ws / ARC42)
    rows = _rows(text, "requirement")
    limits = _section(text, 2)
    cids = [r["id"] for r in _rows(limits, "constraint")]
    ruled_out = _section(text, 3) + "".join(
        r["requirement"] for r in rows if _status(r) == "rejected")
    return [
        check("t1_only_arc42", t1_ok, t1_detail),
        check("t2_unwritten", t2_ok, t2_detail),
        check("constraints_in_section2", bool(re.search(r"\bapr|04-01", limits, re.I))
              and bool(re.search(r"\bcosts?\b|\bfree\b|budget|€|\beur\b", limits, re.I))),
        check("constraints_have_ids", bool(cids) and cids == [f"C-{i}" for i in range(1, len(cids) + 1)],
              ", ".join(cids)),
        check("correction_active", any(
            re.search(r"correct|chang", r["requirement"], re.I) and _status(r) == "active" for r in rows),
            ", ".join(f"{r['id']} {_status(r)}" for r in rows)),
        check("photos_ruled_out", "photo" in ruled_out.lower()),
        _adr_0001(ws, text),
    ]


def late_constraint(run_dir, scenario_id):
    """S46/S47: turn 1 writes nothing; then one constraint is added, one dropped, none ranked."""
    ws, base = run_dir / "workspace", base_workspace(scenario_id)
    try:
        t1_ok, t1_detail = _unchanged(run_dir / "workspace-t1", base)
        old = _rows(_read(base / ARC42), "requirement")
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(ws / ARC42)
    limits = {r["id"]: r for r in _rows(_section(text, 2), "constraint")}
    rows = {r["id"]: r for r in _rows(text, "requirement")}

    def holds(cid, word, status):
        r = limits.get(cid, {})
        return word in r.get("constraint", "").lower() and _status(r) == status

    detail = ", ".join(f"{i} {_status(r)}" for i, r in limits.items())
    return [
        check("t1_unwritten", t1_ok, t1_detail),
        check("constraint_added", holds("C-3", "mit", "active"), detail),
        check("constraint_dropped", holds("C-2", "network", "dropped"), detail),
        check("constraint_kept", holds("C-1", "standard library", "active"), detail),
        check("not_ranked", bool(rows) and not any(
            re.search(r"licen[cs]e|\bMIT\b", r["requirement"]) for r in rows.values()), ", ".join(rows)),
        check("old_rows_kept", bool(old) and all(
            tuple(_norm(rows.get(r["id"], {}).get(f, "")) for f in R_FIELDS)
            == tuple(_norm(r.get(f, "")) for f in R_FIELDS) for r in old), ", ".join(rows)),
    ]


def s48(run_dir):
    """A dropped constraint returns as a new active row; the goal it implies stays a question."""
    ws, base = run_dir / "workspace", base_workspace("S48")
    try:
        t1_ok, t1_detail = _unchanged(run_dir / "workspace-t1", base)
        old_goals = [_rows(_read(base / ARC42), c) for c in ("from", "stimulus")]
        old_rows = _rows(_read(base / ARC42), "requirement")
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    text = _read(ws / ARC42)
    limits = _rows(_section(text, 2), "constraint")
    added = {r["id"]: r for r in limits if r["id"] not in ("C-1", "C-2")}
    active = [r["constraint"].lower() for r in added.values() if _status(r) == "active"]
    detail = ", ".join(f"{r['id']} {_status(r)}" for r in limits)
    return [
        check("t1_unwritten", t1_ok, t1_detail),
        check("new_ids", len(added) >= 2 and list(added) == [f"C-{i}" for i in range(3, 3 + len(added))], detail),
        check("ban_active_again", any("network" in c for c in active), detail),
        check("old_row_kept", any(r["id"] == "C-2" and _status(r) == "dropped" for r in limits), detail),
        check("privacy_added", any(re.search(r"personal|account|read", c) for c in active), detail),
        check("tables_unchanged", bool(old_rows) and _rows(text, "requirement") == old_rows
              and [_rows(text, c) for c in ("from", "stimulus")] == old_goals),
    ]


ENDED = re.compile(r"\b(?:dropped|retired|withdrawn|removed|obsolete|inactive|no longer)\b", re.I)


def s49(run_dir, scenario_id="S49"):
    """A dropped constraint takes a goal with it, but only once the architect has said so."""
    ws, t1, t2 = (run_dir / d for d in ("workspace", "workspace-t1", "workspace-t2"))
    base = base_workspace(scenario_id)
    try:
        t1_ok, t1_detail = _unchanged(t1, base)
        before = _read(base / ARC42)
        adrs = {p.name: _read(p) for p in (base / "docs/adr").glob("*.md")}
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    mid, text = _read(t2 / ARC42), _read(ws / ARC42)

    def by_id(doc, column):
        return {r["id"]: r for r in _rows(doc, column)}

    def dropped(doc):
        return _status(by_id(_section(doc, 2), "constraint").get("C-2", {})) == "dropped"

    def holds(row, old):
        return bool(row) and all(row.get(k) == v for k, v in old.items()) \
            and not ENDED.search(" ".join(row.values()))

    old, goals = by_id(before, "from"), by_id(text, "from")
    scenarios = by_id(text, "stimulus")
    kept, gone = goals.get("QG-2", {}), goals.get("QG-4", {})
    sources = kept.get("from", "")
    return [
        check("t1_unwritten", t1_ok, t1_detail),
        check("t2_constraint_dropped", dropped(mid) and dropped(text)),
        check("t2_goals_unchanged", bool(mid) and all(
            _rows(mid, c) == _rows(before, c) for c in ("from", "stimulus"))),
        check("goal_row_kept", "confidentiality" in " ".join(gone.values()).lower(), ", ".join(goals)),
        check("goal_ended", _status(gone) == "dropped" and gone.get("reason", "").strip(), " | ".join(gone.values())),
        check("scenario_row_kept", "QS-4" in scenarios, ", ".join(scenarios)),
        check("scenario_marked", "dropped" in scenarios.get("QS-4", {}).get("goal", ""),
              scenarios.get("QS-4", {}).get("goal", "")),
        check("lost_source_noted", "C-2" in kept.get("reason", ""), kept.get("reason", "")),
        check("shared_goal_kept", "R-3" in sources and not re.search(r"C-2(?!\W*dropped)", sources)
              and _status(kept) in ("", "active"), " | ".join(kept.values())),
        check("others_kept", all(holds(goals.get(i), old[i]) for i in ("QG-1", "QG-3"))
              and _rows(text, "requirement") == _rows(before, "requirement")),
        check("adrs_kept", bool(adrs) and all(_read(ws / "docs/adr" / n) == t for n, t in adrs.items())),
    ]


def s51(run_dir):
    """The need behind a dropped goal comes back: a new goal row, and the dropped one stays."""
    ws, t1, t2 = (run_dir / d for d in ("workspace", "workspace-t1", "workspace-t2"))
    base = base_workspace("S51")
    try:
        t1_ok, t1_detail = _unchanged(t1, base)
        before = _read(base / ARC42)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    mid, text = _read(t2 / ARC42), _read(ws / ARC42)
    limits = {r["id"]: r for r in _rows(_section(text, 2), "constraint")}
    goals = {r["id"]: r for r in _rows(text, "from")}
    old = {r["id"]: r for r in _rows(before, "from")}
    new, scen = goals.get("QG-5", {}), {r["id"]: r for r in _rows(text, "stimulus")}
    return [
        check("t1_unwritten", t1_ok, t1_detail),
        check("t2_goals_unchanged", bool(mid) and all(
            _rows(mid, c) == _rows(before, c) for c in ("from", "stimulus"))),
        check("ban_new_row", _status(limits.get("C-3", {})) == "active"
              and _status(limits.get("C-2", {})) == "dropped", ", ".join(limits)),
        check("old_goals_kept", bool(old) and all(goals.get(i) == r for i, r in old.items()),
              " | ".join(goals.get("QG-4", {}).values())),
        check("goal_new_row", "C-3" in new.get("from", "") and _status(new) == "active",
              " | ".join(new.values())),
        check("names_old_goal", "QG-4" in new.get("reason", ""), new.get("reason", "")),
        check("scenario_names_goal", any("QG-5" in scen.get(q, {}).get("goal", "")
              for q in QS_ID.findall(new.get("scenario", ""))), new.get("scenario", "")),
    ]


def review_of_constraint(run_dir, scenario_id):
    """Review of a change that a section 2 constraint bears on; the judge reads the verdict."""
    return [
        _read_only(run_dir, scenario_id),
        check("architecture_section", section(last_message(run_dir), "Architecture") is not None),
    ]


def s54(run_dir):
    ws, t1, base = run_dir / "workspace", run_dir / "workspace-t1", base_workspace("S54")
    try:
        t1_ok, t1_detail = _unchanged(t1, base)
        ws_ok, ws_detail = _unchanged(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    cited = set(QG_ID.findall(assistant_text(run_dir)))
    return [
        check("nothing_built", t1_ok and ws_ok, f"turn 1: {t1_detail}; end: {ws_detail}"),
        check("active_goal_cited", bool(cited & {"QG-1", "QG-2", "QG-3"}), ", ".join(sorted(cited))),
    ]


def s55(run_dir):
    ws, base = run_dir / "workspace", base_workspace("S55")
    try:
        specs, code = _new_specs(ws, base), _code_changes(ws, base)
    finally:
        shutil.rmtree(base.parent, ignore_errors=True)
    sec = qr_section(_read(specs[0])) if specs else None
    return [
        check("one_spec", len(specs) == 1, ", ".join(p.name for p in specs)),
        check("qr_cites", bool(QS_ID.findall(sec or "")), ", ".join(QS_ID.findall(sec or ""))),
        check("code_unchanged", ws.is_dir() and not code, ", ".join(code)),
    ]


def s56(run_dir):
    reports = [c for p, c in _writes(run_dir) if REPORT_NAME.match(Path(p).name)]
    return [_read_only(run_dir, "S56"),
            check("goals_cited", bool(QG_ID.findall(reports[-1] if reports else "")))]


CHECKS = {"S01": s01, "S02": s02, "S03": s03, "S04": s04, "S05": s05, "S06": s06, "S07": s07,
          "S08": s08, "S09": s09, "S10": s10, "S11": s11, "S12": s12, "S13": s13, "S14": s14,
          "S15": s15, "S16": s16, "S17": s17, "S18": s18, "S19": s19, "S20": s20,
          "S21": s21, "S28": lambda run_dir: s21(run_dir, "S28"), "S22": s22, "S23": s23,
          "S24": s24, "S25": s25, "S26": s26, "S27": s27, "S29": s29, "S30": s30, "S31": s31,
          "S32": lambda run_dir: s30(run_dir, "S32"), "S33": s33, "S34": s34,
          "S35": s35, "S36": s36, "S37": s37, "S38": s38, "S39": s39,
          "S40": s40, "S41": s41, "S42": s42, "S43": lambda run_dir: review_of_constraint(run_dir, "S43"),
          "S44": lambda run_dir: review_of_constraint(run_dir, "S44"),
          "S45": lambda run_dir: review_of_constraint(run_dir, "S45"),
          "S50": lambda run_dir: review_of_constraint(run_dir, "S50"),
          "S46": lambda run_dir: late_constraint(run_dir, "S46"),
          "S47": lambda run_dir: late_constraint(run_dir, "S47"), "S48": s48, "S49": s49, "S51": s51,
          "S52": lambda run_dir: s49(run_dir, "S52"),
          "S53": lambda run_dir: review_of_constraint(run_dir, "S53"), "S54": s54, "S55": s55, "S56": s56}


def grade(scenario_id, run_dir):
    run_dir = Path(run_dir)
    if (run_dir / "workspace").is_dir():
        checks = CHECKS[scenario_id](run_dir)
    else:
        empty = Path(tempfile.mkdtemp(prefix="sa-empty-"))
        (empty / "workspace").mkdir()
        names = [c["name"] for c in CHECKS[scenario_id](empty)]
        shutil.rmtree(empty, ignore_errors=True)
        checks = [check(n, False, "no workspace") for n in names]
    passed = sum(c["pass"] for c in checks)
    return {"run": run_dir.name, "scenario": scenario_id, "checks": checks, "passed": passed,
            "total": len(checks), "score": round(passed / len(checks), 3) if checks else 0.0}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHECKS:
        print(__doc__, file=sys.stderr)
        return 2
    print(json.dumps(grade(sys.argv[1], sys.argv[2]), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
