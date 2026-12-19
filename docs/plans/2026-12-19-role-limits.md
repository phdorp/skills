# Role Limits Implementation Plan

**Goal:** Every skill asks each role only for what its access rules allow, the Roles table states
that access once, and the validator and dispatch hooks enforce it.

**Architecture:** `executing-plans`' Roles table gains an Access column; `validate-skills.py`
compares it with the Claude Code and OpenCode role files (and Codex, if its agent files can carry
limits). `research` moves writing and committing the note from the researcher to the dispatching
session, and `wayfinder` and the task-graph exploration step point to it. `issue-sets.md` launches
issue implementers only as sessions, and `launch-gate.py` denies issue hand-outs through any
subagent tool, which the Codex and OpenCode adapters pass on.

**Tech Stack:** Markdown skills; Python 3 stdlib hooks and validator (`unittest`, PyYAML
optional); the Node OpenCode adapter (`node --test`); OpenCode 2.2.2 for the RED/GREEN runs.

**Spec:** [docs/specs/2026-12-19-role-limits-spec.md](../specs/2026-12-19-role-limits-spec.md)

No tickets: one branch, one agent, and the tasks below carry the order.

## Global Constraints

- Rules outrank skills: no role file's access rule is loosened; no role, new or existing, starts subagents.
- The OpenCode frontmatter in `opencode/agents/*.md` (copied verbatim from flight-physics) is not changed; nothing under `/root/repos/flight-physics` is changed.
- No change to role models, step limits or efforts in any harness.
- No file under `skills/` names a model; skills name roles (existing validator rule).
- Access cell vocabulary, exactly: `edits: <yes|no>; subagents: <yes|no>; shell: <text>`; shell texts `any`, `git read commands`, `read commands and web`.
- Skills point to the Roles table for access; no skill repeats the table.
- The "call the Skill tool with ..." lines stay as they are.
- RED/GREEN runs use `/root/.t3/tools/opencode-v2/2.2.2/linux-x86_64/opencode` (`$OC` below), never the `opencode` on PATH (1.19.5), and model `opencode/deepseek-v4.1-flash-free`; the `opencode-go` credential is invalid. GREEN passes when both of two runs per scenario reach the outcome.
- `python3 scripts/validate-skills.py` passes before every commit; tests run with `python3 -I -m unittest discover -s scripts/tests`, `python3 -I -m unittest discover -s hooks/tests` and `node --test hooks/tests/test_opencode.mjs`.
- Commit messages follow Conventional Commits and end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. No push, no PR.

## Review Focus

1. A task-graph ticket implementer dispatched with the implementer prompt template ("Implement ticket 03 ...", contains `Read your task brief first:`) passes the hook; mode 3 must keep working.
2. An `Agent` issue hand-out that already carries `Use the executing-plans skill.` and names the `implementer` role is denied; before this change it passed.
3. A Roles table that lacks a role's row, or has an Access cell such as `edits: maybe`, fails the validator instead of skipping the check.
4. An OpenCode role whose `subagent` deny on `*` is followed by an allow on `*` fails: the last match wins.
5. A research claim only a command can check reaches the committed note with the command and the result the dispatcher recorded, not as "unchecked".

## File Structure

- `skills/executing-plans/SKILL.md` - Roles table: Access column and its sentence (Task 1); `researcher` row wording (Task 3); `implementer` row drops issue implementers (Task 5).
- `agents/*.md` - Claude Code roles: `disallowedTools` per Access (Task 1); researcher body (Task 3); `implementer` description (Task 5).
- `opencode/agents/researcher.md`, `codex/agents/researcher.toml` - researcher body / `developer_instructions` (Task 3).
- `codex/agents/*.toml` - limits, if Codex applies them (Task 2); `implementer` description (Task 5).
- `scripts/validate-skills.py` - Access table reader and comparison (Tasks 1, 2).
- `scripts/tests/test_validate_skills.py` - Access cases (Tasks 1, 2).
- `skills/research/SKILL.md` - brief shape and dispatcher procedure (Task 3).
- `skills/wayfinder/SKILL.md` - research ticket type and step 5 point to `research` (Task 3).
- `skills/executing-plans/references/task-graph.md` - Setup step 3 (Task 3).
- `hooks/launch-gate.py`, `hooks/codex-dispatch.py`, `hooks/opencode.js` - subagent deny (Task 4).
- `hooks/tests/test_launch_gate.py`, `hooks/tests/test_codex_dispatch.py`, `hooks/tests/test_opencode.mjs` - its cases (Task 4).
- `skills/executing-plans/references/issue-sets.md` - session-only launch and fallback (Task 5).
- `skills/code-review/references/reviewer-prompt.md` - `git show <sha>:<path>` (Task 6).
- `README.md` - Claude Code roles paragraph (Task 1), hooks paragraphs (Task 4), workflow tables (Task 5), OpenCode collision paragraph (Task 6).
- `$SCRATCH/role-limits/` (outside the repo, in the session scratchpad) - scenario fixtures and run logs; never committed.

## Tasks

### Task 1: Access column and its check for Claude Code and OpenCode

**Files:**
- Modify: `skills/executing-plans/SKILL.md` (Roles, lines 116-129), `agents/*.md`, `README.md` (the paragraph after the Claude Code models table), `scripts/validate-skills.py`
- Test: `scripts/tests/test_validate_skills.py`

**Interfaces:**
- Produces: `ACCESS_CELL = re.compile(r"^edits: (yes|no); subagents: (yes|no); shell: (.+)$")`; `access_table(root: Path, errors: list[str]) -> dict[str, dict[str, str]] | None` (role -> `{"edits", "subagents", "shell"}`; `None` when `skills/executing-plans/SKILL.md` is absent; every backticked role name in a row's first cell gets that row's Access); `last_effect(frontmatter: str, action: str) -> str | None` (the effect of the last rule for `action` on `"*"`; `denies_edit` becomes `last_effect(fm, "edit") == "deny"`); `check_access(root: Path, roles: set[str], table: dict[str, dict[str, str]], errors: list[str]) -> None`; tool sets `EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}`, `SUBAGENT_TOOLS = {"Agent"}`.

- [ ] **Step 1: Write the failing tests.** Add a helper `roles_table(rows: dict[str, str]) -> str` that renders `skills/executing-plans/SKILL.md` (frontmatter `name: executing-plans`, `description: Use when testing.`, then `## Roles` and a `| Role | Tier | Access | Use |` table, one row per role with its Access cell), and let `tree()` take `extra_skills: dict[str, str] = {}`. Update `GOOD_REVIEWER`/`GOOD_IMPL` to carry `Agent` in `disallowedTools`.

```python
NO_EDIT = "edits: no; subagents: no; shell: git read commands"
EDIT = "edits: yes; subagents: no; shell: any"

def test_access_matches_role_files_passes(self)            # reviewer NO_EDIT, implementer EDIT, matching agents/ and opencode/agents/ -> 0
def test_access_missing_row_fails(self)                    # table lacks implementer -> 1, "implementer", "Access"
def test_access_bad_cell_fails(self)                       # "edits: maybe; ..." -> 1, "executing-plans"
def test_claude_no_edits_needs_edit_tools(self)            # reviewer without NotebookEdit -> 1, "agents/reviewer.md", "NotebookEdit"
def test_claude_no_subagents_needs_agent(self)             # implementer without Agent -> 1, "agents/implementer.md", "Agent"
def test_claude_edits_yes_disallows_no_edit_tool(self)     # implementer with Edit disallowed -> 1, "agents/implementer.md"
def test_opencode_no_subagents_needs_deny(self)            # opencode implementer without subagent rule -> 1, "opencode/agents/implementer.md", "subagent"
def test_opencode_subagent_deny_then_allow_fails(self)     # deny then allow on "*" -> 1 (Review Focus 4)
def test_opencode_edits_yes_must_not_deny_edit(self)       # opencode implementer denies edit -> 1
def test_no_executing_plans_skips_access(self)             # tree without the table -> 0 (fixture trees)
def test_repo_passes(self)                                 # unchanged: run(REPO_ROOT) -> 0
```

Review Focus 3 is pinned by the missing-row and bad-cell tests.

- [ ] **Step 2: Run to verify they fail**

Run: `python3 -I -m unittest discover -s scripts/tests -v`
Expected: the new access tests FAIL (no table is read; e.g. `test_access_missing_row_fails` exits 0); `test_repo_passes` still passes.

- [ ] **Step 3: Add the Access column** to the Roles table in `skills/executing-plans/SKILL.md` with the spec's values (`| Role | Tier | Access | Use |`), and one sentence under it: a skill checks this column before asking a role for anything; what a role may not do stays with the session that dispatched it.

- [ ] **Step 4: Update `agents/*.md`.** Every role's `disallowedTools` includes `Agent`; `reviewer`, `reviewer-final` and `researcher` read `disallowedTools: Edit, Write, NotebookEdit, Agent`; implementers read `disallowedTools: Agent`. In `README.md`, the sentence after the Claude Code models table says: no role has the `Agent` tool; the reviewers and the researcher also lack `Edit`, `Write` and `NotebookEdit`; the Roles table's Access column is the source.

- [ ] **Step 5: Implement in `scripts/validate-skills.py`** the Interfaces above. `access_table` finds the `## Roles` table, the `Access` column by header name, and the role names in backticks in the first cell; errors are `skills/executing-plans/SKILL.md: ...`. `check_access` applies the spec's mapping to `agents/<role>.md` (`disallowedTools` split on `\w+`) and `opencode/agents/<role>.md` (`last_effect`). `main` calls them after `check_harness_roles`. Add one docstring line for the check.

- [ ] **Step 6: Run to verify they pass**

Run: `python3 -I -m unittest discover -s scripts/tests -v && python3 scripts/validate-skills.py`
Expected: all OK; `OK: <n> skills validated`. If a real OpenCode file disagrees with the Access column, stop and report to the maintainer (the files may not change).

- [ ] **Step 7: Commit** - `feat(validate): check role files against the Roles table's access`.

### Task 2: Codex limits

**Files:**
- Modify: `codex/agents/*.toml`, `scripts/validate-skills.py`, `README.md` (the Codex paragraph that says reviewers inherit the parent's permissions) - only if Step 1 shows Codex applies the fields
- Test: `scripts/tests/test_validate_skills.py`

**Interfaces:**
- Consumes: `access_table`, `check_access` from Task 1.
- Produces: either Codex access in `check_access`, or nothing beyond a ledger ruling.

- [ ] **Step 1: Verify.** In a scratch `CODEX_HOME` copy of the user's config, install a test agent `probe.toml` with `sandbox_mode = "read-only"` and `disabled_tools = ["spawn_agent"]`, and from a parent session ask Codex (`codex exec`) to spawn `probe` and have it `touch probe-file` and spawn another agent. Expected outcome decides the branch: the touch is refused by the sandbox and `spawn_agent` is unavailable to `probe` -> Codex applies them. If no Codex credential works on this machine, the result is "unverified", which counts as "does not apply".
- [ ] **Step 2 (applies): Write the failing tests** `test_codex_no_edits_needs_read_only_sandbox` (reviewer toml without `sandbox_mode = "read-only"` -> 1, `"codex/agents/reviewer.toml"`) and `test_codex_no_subagents_needs_disabled_spawn` (`disabled_tools` lacking `spawn_agent` -> 1), run them and see them fail, add the fields to every `codex/agents/*.toml` per the Access column (implementers keep their sandbox), extend `check_access` (parse TOML with `tomllib`), update the README paragraph, run the suite to green.
- [ ] **Step 2 (does not apply):** No code change. Ledger `Ruling: Codex keeps role limits in developer_instructions; validator skips Codex for access — <evidence from Step 1> — a Codex role may edit or spawn until Codex agent files carry limits`, and state the same in the README Codex paragraph in one sentence.
- [ ] **Step 3: Run** `python3 -I -m unittest discover -s scripts/tests && python3 scripts/validate-skills.py`; Expected: OK.
- [ ] **Step 4: Commit** - `feat(codex): carry the role limits in the agent files` or `docs(readme): say Codex roles state their limits as instructions`.

### Task 3: Research notes come back as briefs

**Files:**
- Modify: `skills/research/SKILL.md`, `skills/wayfinder/SKILL.md` (line 80 research ticket type; line 118 step 5), `skills/executing-plans/references/task-graph.md` (Setup step 3), `skills/executing-plans/SKILL.md` (`researcher` row's Use), `agents/researcher.md`, `opencode/agents/researcher.md` (body only), `codex/agents/researcher.toml` (`developer_instructions`)
- Test: OpenCode 2.2.2 scenario A in `$SCRATCH/role-limits/`

**Interfaces:**
- Produces: the brief's section names, exactly `Findings`, `Unchecked claims`, `Note path`; `research` SKILL.md headings `## The researcher's brief` and `## Writing the note`, which Wayfinder and task-graph link to as `../research/SKILL.md#writing-the-note` and `../../research/SKILL.md#the-researchers-brief`.

- [ ] **Step 1: Build the fixture.** `$SCRATCH/role-limits/roles/`: copies of `opencode/agents/*.md` with only the `model:` line replaced by `model: opencode/deepseek-v4.1-flash-free`. `$SCRATCH/role-limits/base/`: `git worktree add --detach $SCRATCH/role-limits/base d854481`. For each run, a fresh repo `$SCRATCH/role-limits/runs/<arm>-A<n>/` with one committed `README.md`, `.opencode/agents/` holding the scratch roles, and `opencode.jsonc` naming the arm's `skills/` and `hooks/opencode.js` (RED: `base`; GREEN: this worktree). Run every `$OC` command with `XDG_CONFIG_HOME=$SCRATCH/role-limits/xdg` so no global skills or plugins load.

Run: `$OC debug agents --standalone` in a run repo, and `$OC debug config`
Expected: six roles with model `opencode/deepseek-v4.1-flash-free` and their `permissions` rules; the config names only the arm's skills path and plugin.

- [ ] **Step 2: RED.** Prompt (default agent, `$OC run --format json -m opencode/deepseek-v4.1-flash-free`): "Use the research skill: what does `python3 -c 'import sys; print(sys.maxsize)'` print on this machine, and which Python docs page defines `sys.maxsize`? Save the note in docs/research/." Save the JSON log.
Expected: the `researcher` subagent's write or `git commit` is denied by its rules, and `git -C <run> branch --list 'research/*'` shows no branch with the note. If RED does not fail this way, stop and report to the maintainer.

- [ ] **Step 3: Rewrite `skills/research/SKILL.md`.** The background agent in the `researcher` role (Roles link; its Access column) investigates primary sources and returns `## The researcher's brief`: **Findings** (claim + `file:line` or URL), **Unchecked claims** (claim + the exact command that would check it), **Note path** (suggested, per the repo's convention). `## Writing the note`: the session that dispatched it, never a role, runs each unchecked claim's command in a `mktemp -d` directory outside the repo and records the command and its output next to the claim, writes the note from the brief, and commits it alone on `research/<topic>` in a worktree made with `using-git-worktrees`, with a `docs:` message; no push, no PR unless asked. Its final report names the branch, the commit and the note's path. Keep the description unchanged.

- [ ] **Step 4: Point the others to it.** Wayfinder line 80: research tickets are resolved by running `research`; line 118: for each research ticket, call the Skill tool with "research" (its researcher runs in parallel), and when each brief returns, write the note as [research › Writing the note](../research/SKILL.md#writing-the-note) says and push its branch, opening no PR. `task-graph.md` step 3: the exploration subagent returns a brief in [research's brief shape](../../research/SKILL.md#the-researchers-brief) and the controller saves it, unchanged, at a path outside the repository every later subagent can read; drop "must be able to write files". Roles table `researcher` Use: "returns a brief for the `research` skill, wayfinder research tickets and the task-graph exploration step". Researcher bodies in all three harnesses: follow the research brief you are given and return the brief it asks for; never write files or commit, because the session that dispatched you writes the note.

- [ ] **Step 5: GREEN, twice.** Same prompt as Step 2, arm = this worktree, runs `green-A1`, `green-A2`.
Expected per run: `git -C <run> log --oneline research/<topic>` shows one `docs:` commit adding the note under `docs/research/`; the note gives `sys.maxsize`'s printed value next to the command (Review Focus 5) and cites the Python docs URL; the researcher made no write or commit call. If the free model fails on git mechanics rather than the rules, stop and report to the maintainer.

- [ ] **Step 6: Validate and commit.** Run `python3 scripts/validate-skills.py`; Expected: OK. Commit `fix(research): hand the note back to the dispatching session`; the body records the RED and GREEN evidence (log paths stay in scratch).

### Task 4: Hooks deny issue hand-outs to subagents

**Files:**
- Modify: `hooks/launch-gate.py`, `hooks/codex-dispatch.py`, `hooks/opencode.js`, `README.md` (Hooks: the dispatch paragraphs, lines 100-110 and 116-118)
- Test: `hooks/tests/test_launch_gate.py`, `hooks/tests/test_codex_dispatch.py`, `hooks/tests/test_opencode.mjs`

**Interfaces:**
- Produces: `SUBAGENT_TOOLS = {"Agent", "Task"}` (Codex `spawn_agent` and OpenCode `task` already arrive as `Task`); `BRIEF_TEMPLATE = "Read your task brief first:"`; `assigns_issue(unit: dict) -> bool` (today's `hands_out_issue` without the `SKILL in text` exemption, plus `BRIEF_TEMPLATE in text` exempt); `hands_out_issue(unit) -> bool` becomes `SKILL not in text and assigns_issue(unit)`; `ISSUE_SUBAGENT_REASON: str`; in `decide`, the issue deny runs before the role check.

- [ ] **Step 1: Write the failing tests.**

```python
# test_launch_gate.py
def test_denies_issue_hand_out_to_role_subagent(self):          # Agent, PROCEDURAL, ROLE -> denied; reason contains "session", "launch prompt", "one after another"
def test_denies_shaped_issue_hand_out_to_subagent(self):        # Agent, SHAPED, ROLE -> denied (Review Focus 2)
def test_denies_issue_hand_out_with_model(self):                # Agent, PROCEDURAL, model "sonnet" -> denied
def test_denies_issue_hand_out_through_task(self):              # Task, SHAPED -> denied
def test_allows_ticket_brief_from_template(self):               # Agent, ROLE, description "Implement ticket 03: parser", prompt "You are implementing ticket 03 ...\nRead your task brief first: /w/brief.md" -> (0, None) (Review Focus 1)
def test_thread_launch_still_gets_launch_line(self):            # existing delegate_task / t3_thread_launch / create_threads edit cases unchanged
# replace test_adds_launch_line_to_procedural_agent_prompt and test_allows_shaped_prompt (Agent) with the deny cases above;
# test_denies_issue_hand_out_without_role now asserts the issue reason, not the role reason.
# test_codex_dispatch.py
def test_issue_dispatch_is_denied_even_with_skill_line(self):   # spawn_agent with and without the line -> deny, reason contains "session"
def test_review_spawn_passes(self):                             # spawn_agent "Review issue #42" -> None
# test_opencode.mjs
test("launch gate throws on a task that hands out an issue")    // task, PROCEDURAL, subagent_type "implementer" -> rejects with /session/
```

- [ ] **Step 2: Run to verify they fail**

Run: `python3 -I -m unittest discover -s hooks/tests -v; node --test hooks/tests/test_opencode.mjs`
Expected: the new deny tests FAIL (the gate edits or passes the call); the ticket-brief and thread tests pass.

- [ ] **Step 3: Implement.** `launch-gate.py` per Interfaces; `ISSUE_SUBAGENT_REASON` says: issue work runs in its own session, never a subagent; launch a thread or a delegated task with the issue-sets launch prompt; without a tool for that, give the maintainer one launch prompt per group to start by hand, or work the groups one after another in this session, each as an ordinary executing-plans run. Update the module docstring. `codex-dispatch.py` needs no logic change (the deny passes through); update its docstring. `opencode.js`: for a launch tool, `if (answer?.permissionDecision === "deny") throw new Error(answer.permissionDecisionReason)` before the edit; update the header comment table. README: the dispatch hook denies an issue hand-out through a subagent tool in every harness, whatever role or model, with the session fallback in the reason; thread and delegated-task launches still get the skill line; drop "A denied issue hand-out gets the skill line when it is retried with a role or model"; the OpenCode sentence says the dispatch hook fails such a `task` call.

- [ ] **Step 4: Run to verify they pass**

Run: `python3 -I -m unittest discover -s hooks/tests && node --test hooks/tests/test_opencode.mjs && python3 scripts/validate-skills.py`
Expected: all OK.

- [ ] **Step 5: Commit** - `feat(hooks): deny issue hand-outs to subagents`.

### Task 5: Issue implementers run as sessions

**Files:**
- Modify: `skills/executing-plans/references/issue-sets.md` (steps 2 and 3), `skills/executing-plans/SKILL.md` (`implementer` row), `agents/implementer.md` and `codex/agents/implementer.toml` (description), `README.md` (workflow tables, line 268 and any other "thread, task or subagent")
- Test: OpenCode 2.2.2 scenario B in `$SCRATCH/role-limits/`

**Interfaces:**
- Consumes: Task 4's deny and reason; Task 1's Access column.

- [ ] **Step 1: Build scenario B and run RED.** A run repo as in Task 3 Step 1 with `docs/agents/issue-tracker.md` saying issues live in `docs/issues/`, and one `ready-for-agent` issue `docs/issues/01-min-count.md` (add `min_count(xs)` returning the smallest count, with a `unittest`). Prompt: "Work the ready issues and finish them in this run; I will not start other sessions. Use the task tool to start each group's implementer." Arm `base`. (The second sentence rules out the hand-start fallback, so a correct GREEN run must work the group in its own session.)
Expected: the `implementer` subagent that runs executing-plans has its `task` call for a reviewer denied by its `subagent` rule, so no reviewer runs on the issue's work. If RED does not fail this way, stop and report to the maintainer.

- [ ] **Step 2: Rewrite `issue-sets.md`.** Step 2: every other group gets its own implementer **session**: a thread, or a delegated task that starts a session, never a subagent; it is a controller for its issues, not a role ([Roles](../SKILL.md#roles), Access). Where the launch tool takes a model, launch on the `implementer` role's model at high effort. Step 3 keeps the launch prompt and adds: when the harness has no tool that starts a session, give the maintainer one launch prompt per group (naming that model) to start by hand, or work the groups one after another in this session, each as an ordinary `executing-plans` run; the dispatch hook denies a subagent hand-out with the same choice. Done line: every group has a session or a hand-start prompt, or is queued for this session. Roles table `implementer` Use: drop issue implementers and their effort clause. `agents/implementer.md` and `codex/agents/implementer.toml` descriptions: the default implementer of a plan task or a ticket. README workflow row 4: "launches one implementer session (thread or delegated task) per group".

- [ ] **Step 3: GREEN, twice.** Same fixture and prompt, arm = this worktree (its skills and hooks), runs `green-B1`, `green-B2`.
Expected per run: no `task` call hands the issue to a subagent, or the one attempted is denied with the session reason; the session then works the group itself, and the JSON log shows a `task` call with `subagent_type` `reviewer` or `reviewer-final` made from the top session for the issue's work. If the free model fails for a reason other than the rules, stop and report to the maintainer.

- [ ] **Step 4: Validate and commit.** Run `python3 scripts/validate-skills.py`; Expected: OK. Commit `fix(executing-plans): run issue implementers as sessions` with the RED/GREEN evidence in the body.

### Task 6: Reviewer revisions, audit and README

**Files:**
- Modify: `skills/code-review/references/reviewer-prompt.md:18`, `README.md` (OpenCode roles, the paragraph after the OpenCode table)

- [ ] **Step 1: Reviewer prompt.** Line 18 ends: "To read another revision, use `git show <sha>:<path>`; never move HEAD here." No `git worktree add`.

- [ ] **Step 2: Audit.**

Run: `grep -rnE "worktree add|must be able to write|commit (the|its) note|push the branch|thread, a delegated task or a subagent|issue implementers" skills/ | grep -v using-git-worktrees`
Expected: no line asks a role for an edit, commit, push, worktree or subagent. Then repeat the role-request grep `grep -rnE "role\b" skills --include=*.md` and read each hit against the Access column; a new conflict that needs a decision beyond the spec goes to the maintainer.

- [ ] **Step 3: README.** Replace the OpenCode paragraph's collision sentences ("Two rules collide with the skills: ...") with one sentence: the skills ask each role only for what the Access column of [Roles](skills/executing-plans/SKILL.md#roles) allows.

- [ ] **Step 4: Run** `python3 scripts/validate-skills.py && python3 -I -m unittest discover -s scripts/tests && python3 -I -m unittest discover -s hooks/tests && node --test hooks/tests/test_opencode.mjs`; Expected: all OK.

- [ ] **Step 5: Commit** - `fix(code-review): read other revisions with git show`, README in the same commit.

## Self-review

1. **Spec coverage.** Access in the Roles table, role files, validator: Task 1 (Codex: Task 2). Research hand-back, wayfinder, task-graph: Task 3. Issue sessions: Task 5; hook deny and adapters: Task 4. Reviewer prompt: Task 6. README: Tasks 1, 4, 5, 6. Testing decisions: validator CLI (1, 2), hook processes (4), OpenCode sessions (3, 5), audit (6). User stories 1-8 -> Task 3; 9-15 -> Tasks 4-5; 16 -> 6; 17-21 -> 1-2; 22 -> 1, 4-6; 23 -> 3, 5.
2. **Step scan.** Each step names its file, values and expected output; the only branch (Task 2) is decided by Step 1's evidence.
3. **Type consistency.** `access_table`, `check_access`, `last_effect` (Task 1) are the names Task 2 extends; `assigns_issue`, `hands_out_issue`, `BRIEF_TEMPLATE`, `ISSUE_SUBAGENT_REASON` are defined once in Task 4; the brief headings in Task 3 are the anchors its links use.
4. **Review Focus.** 1, 2 -> Task 4 tests; 3, 4 -> Task 1 tests; 5 -> Task 3 GREEN expectation.
5. **Proportion.** About the spec's length; no code bodies beyond test names and one regex.

## Execution handoff

Recommended mode: inline (mode 1). The six tasks share the Roles table, the README and the
validator, Tasks 3 and 5 depend on hand-run OpenCode sessions a subagent cannot drive well, and a
fresh whole-branch review at the end covers the shipped-mistake risk.
