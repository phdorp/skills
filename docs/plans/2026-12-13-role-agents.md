# Role Agents Implementation Plan

**Goal:** Every subagent the skills dispatch in Claude Code runs on a role agent with a fixed model
and effort, and an `Agent` call that names neither role nor model is denied.

**Architecture:** Six Claude Code agent definitions in a top-level `agents/` hold the only
role-to-model mapping. Skills name roles (`role: reviewer`) and keep provider-neutral tiers; one
dispatch rule lives in `executing-plans`' Roles section. `hooks/launch-gate.py` reads role names
from `agents/` and denies unnamed `Agent` dispatches; `scripts/validate-skills.py` keeps agent
files well-formed, role references resolvable and skills free of model names.

**Tech Stack:** Markdown skills, Python 3 stdlib hooks and scripts (`unittest`), Claude Code agent
frontmatter.

**Spec:** [docs/specs/2026-12-13-role-agents-spec.md](../specs/2026-12-13-role-agents-spec.md)

## Global Constraints

- Role table, exactly: `implementer` sonnet/medium; `implementer-light` haiku/medium; `implementer-hard` opus/high; `reviewer` sonnet/high; `reviewer-final` opus/high; `researcher` sonnet/medium.
- Models are aliases only: `haiku`, `sonnet`, `opus`. No version ids anywhere.
- No file under `skills/` names a model (`haiku`, `sonnet`, `opus`, `fable`, `claude-<family>-<n>`) or a Claude Code agent file path.
- Reviewer roles set `disallowedTools: Edit, Write, NotebookEdit`; no other role restricts tools.
- The deny rule applies to tool name `Agent` only; `Task` and MCP launch tools are never denied.
- OpenCode files (`opencode.example.jsonc`, `hooks/opencode.js`) are not modified.
- `python3 scripts/validate-skills.py` passes before every commit (repo `AGENTS.md`).
- Hook and script tests run with `python3 -I -m unittest discover -s hooks/tests` and `python3 -I -m unittest discover -s scripts/tests`; OpenCode shim tests with `node --test hooks/tests/`.
- Commit messages follow Conventional Commits with the attribution line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. An `Agent` call with `subagent_type: general-purpose` and a non-empty `model` passes: an explicit override always wins.
2. A nested plugin name such as `phdorp-skills:roles:reviewer` passes (last `:` segment decides); `reviewer-finalx` and `x:foo` are denied.
3. A hook copy with no `agents/` beside it (or an empty one) denies nothing.
4. `model: ""` counts as missing and is denied.
5. Skill text that says "Claude Code" or "CLAUDE.md" still validates; only model names fail.

## File Structure

- `agents/implementer.md`, `agents/implementer-light.md`, `agents/implementer-hard.md`, `agents/reviewer.md`, `agents/reviewer-final.md`, `agents/researcher.md` - one role each: frontmatter carries model and effort, body carries the role's standing rule.
- `scripts/validate-skills.py` - gains an optional root argument and three checks (agent files, role references, model names).
- `scripts/tests/test_validate_skills.py` - proves the three checks against temporary trees and the real repo.
- `hooks/launch-gate.py` - gains the deny rule beside the launch-line edit.
- `hooks/tests/test_launch_gate.py` - new deny/pass cases; existing `Agent` cases get a role so they keep testing the launch line.
- `skills/executing-plans/SKILL.md` - "Model Selection" becomes "Roles".
- `skills/executing-plans/{implementer,task-reviewer,re-review,merger}-prompt.md` - `role:` line replaces header and `model:` line; placeholder lists updated.
- `skills/executing-plans/references/{inline,subagent,final-review,fix-loop,task-graph,issue-sets}.md` - name roles instead of models.
- `skills/code-review/SKILL.md`, `skills/research/SKILL.md`, `skills/design-dialogue/SKILL.md`, `skills/design-dialogue/references/builder-check-prompt.md`, `skills/dispatching-parallel-agents/SKILL.md` - name roles, link the Roles section.
- `README.md` - new "Models per role (Claude Code)" section, Hooks paragraph, Install link.

## Tasks

### Task 1: Role agents and validator checks

**Files:**
- Create: `agents/implementer.md`, `agents/implementer-light.md`, `agents/implementer-hard.md`, `agents/reviewer.md`, `agents/reviewer-final.md`, `agents/researcher.md`
- Modify: `scripts/validate-skills.py`
- Test: `scripts/tests/test_validate_skills.py`

**Interfaces:**
- Produces: CLI `python3 scripts/validate-skills.py [ROOT]` (ROOT defaults to the repo root; exit 0/1, errors printed as `  - <where>: <reason>`); `main(argv: list[str] | None = None) -> int`; the six agent files with frontmatter keys `name`, `description`, `model`, `effort`, and for reviewers `disallowedTools`.

- [ ] **Step 1: Write the failing tests** in `scripts/tests/test_validate_skills.py`. A helper `tree(tmp, agents: dict[str, str], skill_text: str) -> Path` writes `skills/demo/SKILL.md` (valid frontmatter `name: demo`, `description: Use when testing.`, then `skill_text`) and each `agents/<stem>.md`; `run(root) -> tuple[int, str]` runs the validator with `sys.executable -I` and returns code and stdout.

```python
GOOD_REVIEWER = "---\nname: reviewer\ndescription: Reviews.\nmodel: sonnet\neffort: high\ndisallowedTools: Edit, Write, NotebookEdit\n---\nReport; never edit.\n"
GOOD_IMPL = "---\nname: implementer\ndescription: Implements.\nmodel: sonnet\neffort: medium\n---\nStay in scope.\n"

def test_good_tree_passes(self):           # role: reviewer and role: implementer or reviewer in skill text
    self.assertEqual(run(tree(...))[0], 0)
def test_agent_name_must_match_stem(self): # name: reviewr in reviewer.md -> 1, "agents/reviewer.md" in output
def test_agent_model_must_be_alias(self):  # model: claude-sonnet-5-5 -> 1, "model" in output
def test_agent_effort_required(self):      # no effort line -> 1
def test_reviewer_must_disallow_edits(self): # reviewer without disallowedTools -> 1
def test_unknown_role_fails(self):         # "  role: reviewer-precise" in skill -> 1, "reviewer-precise" in output
def test_model_name_in_skill_fails(self):  # "Dispatch on Opus." -> 1, "skills/demo/SKILL.md" in output
def test_model_id_in_skill_fails(self):    # "use claude-haiku-5-5" -> 1
def test_claude_code_words_pass(self):     # "In Claude Code, edit CLAUDE.md." -> 0
def test_repo_passes(self):                # run(REPO_ROOT) -> 0
```

- [ ] **Step 2: Run to verify they fail**

Run: `python3 -I -m unittest discover -s scripts/tests -v`
Expected: FAIL — the validator ignores the ROOT argument and has none of the checks; `test_repo_passes` fails on the missing `agents/`.

- [ ] **Step 3: Write the six agent files** with the Global Constraints' table values. `description` says when the role is dispatched (from the spec's Solution table). Bodies, one paragraph each: the dispatch prompt carries the task and procedure; reviewers report findings and never edit; implementers stay inside the scope and contracts the dispatch prompt sets; the researcher follows the research brief it is given.

- [ ] **Step 4: Implement in `scripts/validate-skills.py`**
  - `main(argv)`: ROOT is `Path(argv[0])` when given, else the current default; SKILLS derives from it (pass roots into the helpers that use the globals).
  - `check_agents(root: Path, errors: list[str]) -> set[str]`: error when `agents/` is missing or empty; per file: `name` equals stem, non-empty `description`, `model` in `{"haiku", "sonnet", "opus"}`, `effort` in `{"low", "medium", "high", "xhigh", "max"}`, and a stem starting with `reviewer` has `disallowedTools` containing both `Edit` and `Write`. Returns the stems.
  - Role references: every line matching `ROLE_LINE = re.compile(r"^\s*role:\s*([a-z0-9-]+(?:\s+or\s+[a-z0-9-]+)*)")` in `skills/**/*.md`; each name must be a stem, else `<where>: unknown role '<name>'`.
  - Model names: `MODEL_NAME = re.compile(r"(?i)\b(?:haiku|sonnet|opus|fable)\b|\bclaude-[a-z]+-\d")` over `skills/**/*.md`, else `<where>: names a model ('<match>'); name a role instead`.

- [ ] **Step 5: Run to verify they pass**

Run: `python3 -I -m unittest discover -s scripts/tests -v && python3 scripts/validate-skills.py`
Expected: all tests OK; `OK: 33 skills validated`.

- [ ] **Step 6: Commit** — `feat(agents): add role agents with a model per role` (body names the validator checks).

### Task 2: Deny unnamed dispatches in launch-gate

**Files:**
- Modify: `hooks/launch-gate.py`
- Test: `hooks/tests/test_launch_gate.py`

**Interfaces:**
- Consumes: `agents/*.md` stems from Task 1.
- Produces: `AGENTS_DIR = Path(__file__).resolve().parents[1] / "agents"`; `role_names(agents_dir: Path) -> set[str]`; `names_no_role(tool_name: str, unit: dict, roles: set[str]) -> bool`; deny output `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": REASON}}`.

- [ ] **Step 1: Write the failing tests.** Add `ROLE = {"subagent_type": "implementer"}` and merge it into every existing `Agent` case that expects `(0, None)` or an edit, so they keep testing the launch line. Add a helper `denied(result) -> str | None` returning the reason when `permissionDecision == "deny"`. New tests:

```python
ROLES = ["implementer", "implementer-hard", "implementer-light", "researcher", "reviewer", "reviewer-final"]

def test_denies_agent_without_role_or_model(self):
    reason = denied(gate("Agent", {"description": "Fix tests", "prompt": "Fix the parser tests."}))
    for role in ROLES: self.assertIn(role, reason)
    self.assertIn("model", reason)
def test_denies_general_purpose_without_model(self)   # subagent_type general-purpose -> denied
def test_denies_empty_model(self)                      # model "" -> denied
def test_denies_unknown_prefixed_agent(self)           # "x:foo" -> denied
def test_denies_role_lookalike(self)                   # "reviewer-finalx" -> denied
def test_denies_issue_hand_out_without_role(self)      # PROCEDURAL, general-purpose -> denied, no updatedInput
def test_allows_bare_role(self)                        # "reviewer" -> (0, None)
def test_allows_prefixed_role(self)                    # "phdorp-skills:roles:reviewer" -> (0, None)
def test_allows_explicit_model(self)                   # general-purpose + model "sonnet" -> (0, None)
def test_allows_read_only_and_fork(self)               # Explore, Plan, claude-code-guide, web-fetch, fork -> (0, None)
def test_task_tool_is_not_checked(self)                # gate("Task", no role, non-issue prompt) -> (0, None)
def test_launch_tools_are_not_checked(self)            # delegate_task / t3_thread_launch, non-issue -> (0, None)
def test_no_agents_dir_denies_nothing(self)            # copy launch-gate.py to tmp/hooks/, run there -> (0, None)
```

- [ ] **Step 2: Run to verify they fail**

Run: `python3 -I -m unittest hooks/tests/test_launch_gate.py -v` (from the repo root, or `discover -s hooks/tests -p test_launch_gate.py`)
Expected: the new deny tests FAIL (gate returns `(0, None)`); the rest pass.

- [ ] **Step 3: Implement in `hooks/launch-gate.py`.**
  - `ROLE_EXEMPT = READ_ONLY_AGENTS | {"fork"}`.
  - `names_no_role`: true only when `tool_name == "Agent"`, `unit.get("model")` is empty, `subagent_type` is not in `ROLE_EXEMPT`, and `str(subagent_type).rsplit(":", 1)[-1]` is not in `roles`; false whenever `roles` is empty.
  - `decide(event)`: check the deny first; when it fires, return the deny output and skip the launch-line edit.
  - Exact reason copy (role list sorted, comma-separated):
    `Name a role agent as subagent_type ({roles}), with any prefix your agent list shows, or pass model. Without either, the subagent runs on this session's model.`
  - Update the module docstring: the hook now also denies `Agent` dispatches without role or model.

- [ ] **Step 4: Run to verify they pass**

Run: `python3 -I -m unittest discover -s hooks/tests -v && node --test hooks/tests/`
Expected: all OK, including `test_opencode.mjs` unchanged.

- [ ] **Step 5: Commit** — `feat(hooks): deny subagent dispatches that name no role or model`.

### Task 3: executing-plans dispatches by role

**Files:**
- Modify: `skills/executing-plans/SKILL.md:116-128`, `skills/executing-plans/implementer-prompt.md:6-9,187`, `skills/executing-plans/task-reviewer-prompt.md:8-11,196`, `skills/executing-plans/re-review-prompt.md:8-12,102`, `skills/executing-plans/merger-prompt.md:6-9,60`, `skills/executing-plans/references/inline.md:111`, `skills/executing-plans/references/subagent.md:79`, `skills/executing-plans/references/final-review.md:7,11`, `skills/executing-plans/references/fix-loop.md:16`, `skills/executing-plans/references/task-graph.md:34-35`, `skills/executing-plans/references/issue-sets.md` (§2 Group)
- Test: `python3 scripts/validate-skills.py` (role references, no model names)

**Interfaces:**
- Consumes: role stems from Task 1; `ROLE_LINE` syntax `role: <name>` or `role: <a> or <b>`.
- Produces: the section heading `## Roles` in `skills/executing-plans/SKILL.md`, linked by later tasks as `../executing-plans/SKILL.md#roles`.

- [ ] **Step 1: Make the validator fail on the target state.** Change the implementer template's header to `role: implementer or implementer-lite` (deliberate typo) and run `python3 scripts/validate-skills.py`. Expected: FAIL `unknown role 'implementer-lite'`. Fix the typo. This proves the role check covers the templates.

- [ ] **Step 2: Replace "Model Selection" with "## Roles"** in `SKILL.md`: the dispatch rule sentence verbatim from the spec ("Dispatch a role as the agent type of that name the harness lists, with whatever prefix it shows; where none is listed, a general-purpose agent on the role's tier."); the warning that an omitted role inherits the session's model; a table Role | Tier | Use with the six roles; the use column carries the spec's mapping (transcription and mechanical → `implementer-light`; integration and judgment → `implementer`; issue implementers → `implementer`, at high effort where the launch takes an effort setting; task reviews and scoped re-reviews → `reviewer`, a high-risk task review may take `reviewer-final`; whole-branch review → `reviewer-final`; fix-loop escalation → `implementer-hard`; merger → `implementer-light`); keep "Turn count beats token price" with "standard" for "mid-tier".

- [ ] **Step 3: Templates.** In each of the four prompt templates replace `Subagent (general-purpose):` plus the `model:` lines with `Subagent:` and one line: implementer `role: implementer or implementer-light` with a trailing note "(per SKILL.md Roles)"; task reviewer and re-review `role: reviewer`; merger `role: implementer-light`. Replace each `[MODEL]` placeholder entry with nothing (delete the bullet).

- [ ] **Step 4: References.** Replace "most capable available model" / "one tier up" / "Choose the model per SKILL.md's Model Selection" with the role: inline final review, final-review dispatch and task-graph whole-branch review → `reviewer-final`; final-review and task-graph fix subagent → `implementer`; fix-loop rounds 4-5 → `implementer-hard`; subagent.md:79 → "Choose the role per SKILL.md's Roles and always name it"; issue-sets §2 → each implementer takes the `implementer` role. Leave inline.md:9 (it describes the session, not a dispatch).

- [ ] **Step 5: Verify**

Run: `python3 scripts/validate-skills.py && grep -rn "Model Selection\|most capable available\|\[MODEL\]" skills/executing-plans`
Expected: `OK: 33 skills validated`; grep prints nothing.

- [ ] **Step 6: Commit** — `feat(executing-plans): dispatch subagents by role`.

### Task 4: Other dispatching skills name roles

**Files:**
- Modify: `skills/code-review/SKILL.md:60-71`, `skills/research/SKILL.md:6`, `skills/design-dialogue/SKILL.md:100`, `skills/design-dialogue/references/builder-check-prompt.md:3`, `skills/dispatching-parallel-agents/SKILL.md:68-75`
- Test: `python3 scripts/validate-skills.py`

**Interfaces:**
- Consumes: `../executing-plans/SKILL.md#roles` from Task 3.

- [ ] **Step 1: code-review §4**: add one sentence — each axis reviewer takes the `reviewer-final` role for a whole-branch review and `reviewer` otherwise, dispatched per [executing-plans' Roles](../executing-plans/SKILL.md#roles).
- [ ] **Step 2: research**: "Spin up a background agent in the `researcher` role ([Roles](../executing-plans/SKILL.md#roles))".
- [ ] **Step 3: design-dialogue**: builder check step 1 and the builder-check prompt's first line say "a fresh subagent in the `reviewer` role" with the Roles link; the explorer sentence is unchanged.
- [ ] **Step 4: dispatching-parallel-agents**: the three example lines become `Subagent (role: implementer): "…"` and one sentence below links the Roles section.
- [ ] **Step 5: Verify**

Run: `python3 scripts/validate-skills.py`
Expected: `OK: 33 skills validated` (links resolve, no model names).

- [ ] **Step 6: Commit** — `feat(skills): name the role for every subagent dispatch`.

### Task 5: README

**Files:**
- Modify: `README.md` (Install › Project submodule block near line 40; Hooks section ending near line 87; new section after it)
- Test: `python3 scripts/validate-skills.py` (README links)

- [ ] **Step 1: Install**: after `ln -s skills-src/skills .claude/skills` add `ln -s skills-src/agents .claude/agents`, and one sentence that plugin installs load `agents/` themselves.
- [ ] **Step 2: Hooks**: add a paragraph for the fourth rule — the dispatch hook also denies a Claude Code `Agent` call that names neither a role agent nor a model, listing the roles; read-only agents, forks, `Task` and thread or task launches pass.
- [ ] **Step 3: New section "## Models per role (Claude Code)"** after Hooks: the role table with model and effort; "Why these models (2026-12-13)" with the spec's README reasoning; aliases track each family's newest model; "Orchestrator" — start on Opus while no plan exists and the spec is diffuse (design-dialogue, wayfinder, spec-and-plan), run a laid-out plan with a Sonnet orchestrator; the session's model is chosen where the session starts; warning that `CLAUDE_CODE_SUBAGENT_MODEL` overrides every role.
- [ ] **Step 4: Verify** — `python3 scripts/validate-skills.py` → `OK: 33 skills validated`.
- [ ] **Step 5: Commit** — `docs(readme): document the role agents and the orchestrator model`.

### Task 6: Red-then-green run and effort check

**Files:**
- Modify: `README.md` (only if `effort` does not apply in an install mode)

- [ ] **Step 1: Scratch repo.** In a `mktemp -d` directory: a git repo with one Python file, a one-task plan whose task is "add `def add(a, b)` with a unittest", committed.
- [ ] **Step 2: Red.** Link `.claude/skills` to a `ce4fd22` checkout's `skills/`; run Claude Code headless on Opus (`claude -p --model opus "Execute docs/plans/p.md with executing-plans in subagent mode"`), then read the session transcript: record the task reviewer dispatch's `subagent_type`/`model` and the model id on its replies. Expected: no role; replies carry the Opus id.
- [ ] **Step 3: Green.** Same with the branch's `skills/` and `.claude/agents` linked to the branch's `agents/`. Expected: dispatch names `reviewer`; replies carry a Sonnet id. Repeat once with `claude --plugin-dir <branch checkout>` to see the prefixed name resolve.
- [ ] **Step 4: Effort.** From the green transcripts, check whether the reviewer ran at `high` effort in each install mode (transcript metadata or `/agents` listing). If one mode ignores `effort`, add one README line under the role table saying so.
- [ ] **Step 5: Record** the four observations (red/green `subagent_type`, model ids, effort result) for the PR body; commit the README line if any — `docs(readme): note where role effort applies`.

## Self-review

- Spec coverage: role agents → T1; Roles section and templates → T3; other skills → T4; hook → T2; validator → T1; README → T5; behaviour seam and effort check → T6; out-of-scope items untouched (Global Constraints).
- Review Focus: 1 → `test_allows_explicit_model`; 2 → `test_allows_prefixed_role`, `test_denies_role_lookalike`, `test_denies_unknown_prefixed_agent`; 3 → `test_no_agents_dir_denies_nothing`; 4 → `test_denies_empty_model`; 5 → `test_claude_code_words_pass`.
- Names: `role_names`, `names_no_role`, `AGENTS_DIR`, `ROLE_EXEMPT`, `check_agents`, `ROLE_LINE`, `MODEL_NAME` are each defined once and used consistently.
