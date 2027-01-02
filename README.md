# Skills

A shared collection of agent skills for coding work: a design-to-delivery workflow, the
disciplines that keep each step honest, and a few specialised tools. Every skill is plain
Markdown with optional references and scripts, so it can be read, forked, and improved after
a session teaches us something.

The collection merges [mattpocock/skills](https://github.com/mattpocock/skills) and
[obra/superpowers](https://github.com/obra/superpowers), deduplicating overlapping skills into
single skills named for their purpose. See [ATTRIBUTION.md](ATTRIBUTION.md) for provenance.

## Install

Pick one way to load the collection. In OpenCode each way loads the skills and the hooks
plugin: OpenCode 2 loads the directory [`hooks/opencode2/`](hooks/opencode2/), OpenCode 1 the file
[`hooks/opencode.js`](hooks/opencode.js), which holds the adapter both use. The hooks need
`python3`. OpenCode discovers
each `skills/<id>/SKILL.md` as the skill with ID `<id>`.

**Global link (OpenCode, every project).** Link every skill into `~/.config/opencode/skills/` and
the plugin into `~/.config/opencode/plugins/`, as `phdorp-skills/` for OpenCode 2 and
`phdorp-skills.js` for OpenCode 1:

```sh
./scripts/link-global.sh
```

**Config paths (OpenCode).** Name both in your `opencode.jsonc`, as in
[opencode.example.jsonc](opencode.example.jsonc):

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["/absolute/path/to/skills/skills"],
  "plugin": ["/absolute/path/to/skills/hooks/opencode2"]
}
```

OpenCode 2 needs the plugin's directory and warns "configured plugin path must be a directory" for
a file. On OpenCode 1, name the file instead: `"file:///absolute/path/to/skills/hooks/opencode.js"`.

**Project submodule (OpenCode and Claude Code).** Pin the collection inside the
project, link its skills where both harnesses find them, and load the plugin from the project's
`opencode.jsonc`; OpenCode resolves the relative path from that file:

```sh
git submodule add https://github.com/phdorp/skills .claude/skills-src
ln -s skills-src/skills .claude/skills
ln -s skills-src/agents .claude/agents
```

The second link gives Claude Code the [role agents](#models-per-role-claude-code). If the project
already has a `.claude/agents` directory, link the files into it instead:
`(cd .claude/agents && ln -s ../skills-src/agents/*.md .)`.

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": ["./.claude/skills-src/hooks/opencode2"]
}
```

On OpenCode 1, use `"./.claude/skills-src/hooks/opencode.js"`.

Commit the submodule, the `.claude/skills` and `.claude/agents` links and `opencode.jsonc`. A
fresh clone needs `git submodule update --init`; until then OpenCode skips the missing plugin and
the session runs without hooks.

Claude Code reads [`hooks/hooks.json`](hooks/hooks.json) only from a plugin install, so a
submodule project registers the hooks in its own `.claude/settings.json`: copy the `hooks` block
of [`hooks/claude-settings.json`](hooks/claude-settings.json) into it and commit it with the
submodule and the links. Each command runs the submodule's script through `$CLAUDE_PROJECT_DIR`
and skips it while the submodule is missing, so a clone without `git submodule update --init` is
not blocked; the prompt hook tells the user instead. When a bump changes that file, copy it
again. A project test that compares its settings with the file catches a missed copy.

**Claude Code plugin.** Loaded as a Claude Code plugin, the collection registers its skills and
[`hooks/hooks.json`](hooks/hooks.json), and loads the role agents in [`agents/`](agents/) itself.

`opencode debug config` lists the plugins a session loads, under `plugin_origins`. When two ways
overlap, say the global link and a project submodule, OpenCode loads both copies and one of
them answers: the project's own copy, otherwise the copy that loaded first. So a project's
submodule pin decides its hooks. A project that pins the skills but loads no plugin of its own
runs the global link's scripts, from the checkout `link-global.sh` linked. A copy older than
this rule answers beside the newer one, so pull the global checkout and bump the submodule
together.

**Codex.** Codex reads skills from `.agents/skills`, searched from the working directory up to
the repository root, and from `~/.agents/skills` for every project; it follows symlinks. In a
submodule project, link the skills there too and commit the link:

```sh
mkdir -p .agents && ln -s ../.claude/skills-src/skills .agents/skills
```

For every project, link the checkout instead: `ln -s /absolute/path/to/skills/skills
~/.agents/skills`. The [hooks](#hooks-claude-code-opencode-and-codex) and the
[role agents](#models-per-role-codex) install separately.

### Hooks (Claude Code, OpenCode, and Codex)

The first hook, the review gate, holds `gh pr create` and `gh pr ready` until the branch's HEAD
has a recorded review. [`finishing-a-development-branch`](skills/finishing-a-development-branch/SKILL.md)
records it after its review step as `<git common dir>/skills-reviews/<HEAD sha>`, an untracked
file shared by every worktree. A commit after the review needs a new one. To record a review you
did yourself, write that file with your verdict line.

A second hook watches issue hand-outs. An issue implementer should run as its own session,
because it starts review subagents and no role subagent may
([issue-sets.md](skills/executing-plans/references/issue-sets.md)). When a dispatch through a
subagent tool (`Agent`, `Task`, OpenCode `task` and `subagent`, Codex `spawn_agent`) looks like it
hands an issue to an implementer, whatever role or model it names, the hook adds a warning to the
context and leaves the call to run: it judges by the wording, which can be wrong. A delegated task
or a new thread that hands out an issue without naming `executing-plans` gets the skill line from
issue-sets.md added to its prompt, so the implementer plans and reviews; that edit leaves it to
your permission rules whether the call runs. Reviews, read-only agents and roles (reviewers, the
researcher), briefs built from the implementer and merger prompt templates, and prompts that name
no issue get neither.

The same hook denies a Claude Code `Agent` call that names neither a
[role agent](#models-per-role-claude-code) nor a `model`, and the reason lists the roles. A role
counts by its bare name or behind a plugin prefix; any other agent type needs a `model`.
Read-only agents and forks pass, and `Task` calls and thread or task launches are not checked for
a role.

A third hook covers threads you start by hand: when your prompt asks for issue work ("implement
#22", "work the ready issues") without naming `executing-plans`, it adds a line telling the agent
to load that skill first.

In OpenCode the review gate fails the `bash` call (OpenCode 2: `shell`) with its reason. The
dispatch hook appends its warning to the result of a `task` or `subagent` call, so a call that
fails shows none, and edits `<server>_delegate_task`-style MCP calls. The prompt hook adds its line
as a synthetic part of your message (OpenCode 2: to the session's system context, also for an
expanded slash command, which OpenCode 2 does not mark).

For Codex, copy the `hooks` block from [hooks/codex-settings.json](hooks/codex-settings.json)
into the trusted project’s `.codex/hooks.json`, merging any existing hooks. The example uses
the `.claude/skills-src` submodule path above; adjust the commands if installed elsewhere.
Enable hooks in Codex and restart it. The review and prompt hooks use the same scripts. For a
`spawn_agent` call that hands out an issue, Codex gets the same warning when the hook can read the
prompt; a call whose message Codex encrypts, as multi-agent v2 does, gets none. For an issue thread or
delegated-task launch that lacks the skill line, it gets advice to tell the implementer to use
`executing-plans`, because Codex accepts an edited prompt only together with an approval of the
call. Neither blocks the call or approves it. Hook coverage depends on the Codex client and tool
paths; see the [Codex hooks documentation](https://developers.openai.com/codex/hooks).

## Models per role (Codex)

Codex can use the same six roles through the standalone agent definitions in
[`codex/agents/`](codex/agents/). Copy or link the individual TOML files into
`~/.codex/agents/` for all projects, or into a trusted project's `.codex/agents/`
for that project. Keep existing agent files when installing. Restart Codex after
installing and ask it to use the appropriate named role when delegating. These
files are independent of OpenCode and Claude Code configuration.

| Role | Model | Effort |
|---|---|---|
| `implementer`, `researcher` | `gpt-6.2-sol` | medium |
| `implementer-light` | `gpt-6-luna` | high |
| `implementer-hard`, `reviewer-final` | `gpt-6.3-astra` | high |
| `reviewer` | `gpt-6.2-sol` | high |

These are starting choices for routine, narrow, and demanding work, respectively;
model availability depends on your plan and provider. Replace model IDs with ones
available in your Codex model picker if needed. The orchestrator uses the model
selected for its own session. Codex subagents inherit the parent's permissions rather
than a separate read-only sandbox: Codex 0.179 rejects `disabled_tools` in an agent file, and
whether it applies `sandbox_mode` there is unverified. Each role therefore states its limits from
the Access column of [Roles](skills/executing-plans/SKILL.md#roles) in its
`developer_instructions`, and the validator does not check Codex for access. Custom role configuration applies to Codex clients that support named
agents; other orchestration tools may use different configuration.

Each role's `developer_instructions` also state its turn budget, the Steps column under
[OpenCode](#models-per-role-opencode). Codex does not enforce it: the agent files have no key for
it, and Codex rejects unknown keys and drops the role.

## Models per role (OpenCode)

The same six roles are subagents in [`opencode/agents/`](opencode/agents/). In a submodule
project, link the directory as `.opencode/agents`:

```sh
mkdir -p .opencode && ln -s ../.claude/skills-src/opencode/agents .opencode/agents
```

If the project already has a `.opencode/agents` directory, link the files into it instead:
`(cd .opencode/agents && ln -s ../../.claude/skills-src/opencode/agents/*.md .)`. For every
project, link the files into `~/.config/opencode/agents/` the same way.

The models and access rules come from the flight-physics project's role agents; the step limits are
set here; the prompt bodies are the collection's own, so the dispatch prompt carries the procedure.

| Role | Model | Steps | Access |
|---|---|---|---|
| `implementer` | `opencode-go/glm-5.3#high` | 100 | no subagents |
| `implementer-light` | `opencode-go/deepseek-v4.1-flash#high` | 100 | no subagents |
| `implementer-hard` | `opencode-go/kimi-k3.1-pro#high` | 100 | no subagents |
| `reviewer` | `opencode-go/glm-5.3#high` | 40 | no edits, no subagents, git read commands only |
| `reviewer-final` | `opencode-go/kimi-k3.1-pro#high` | 40 | no edits, no subagents, git read commands only |
| `researcher` | `opencode-go/glm-5.3#high` | 30 | no edits, no subagents, read commands only, web |

Steps is each role's turn budget in all three harnesses, and each role's prompt states it. A turn
is one model response, however many tool calls it holds. OpenCode enforces the budget through
`steps` and Claude Code through `maxTurns`; in Codex it is advisory. The validator fails when a
role's `steps`, `maxTurns`, prompt texts and this column disagree. The general-purpose agent that
[Roles](skills/executing-plans/SKILL.md#roles) falls back to has no budget.

Replace the models with `provider/model#variant` IDs your OpenCode lists (`opencode models`) if
you use another provider.

The access rules use the `permissions:` list of OpenCode 2; `opencode debug agents` shows
each role's rules and its `variant`. OpenCode 1.x reads neither: it leaves edit, write and task
enabled and fails on a `#variant` model. The skills ask each role only for what the Access column
of [Roles](skills/executing-plans/SKILL.md#roles) allows.

## Models per role (Claude Code)

The skills dispatch subagents by role. Each role is an agent in [`agents/`](agents/) with a fixed
model and effort, so a subagent does not inherit the session's model. [Install](#install) covers
how they load, and [Roles](skills/executing-plans/SKILL.md#roles) when a skill picks each one.

| Role | Model | Effort |
|---|---|---|
| `implementer` | `sonnet` | medium |
| `implementer-light` | `haiku` | medium |
| `implementer-hard` | `opus` | high |
| `reviewer` | `sonnet` | high |
| `reviewer-final` | `opus` | high |
| `researcher` | `sonnet` | medium |

Each role's `disallowedTools` enforces its row of the Access column in
[Roles](skills/executing-plans/SKILL.md#roles): a role reports, and the session that dispatched it
fixes, writes and commits.

Each role's `maxTurns` is its turn budget, the Steps column under
[OpenCode](#models-per-role-opencode). At the limit Claude Code cuts the agent off without a turn
for a final report, and the dispatcher gets the partial last text, so each prompt tells the role to
report before then.

### Why these models (2026-12-13)

Per token, Opus 5.5 costs about twice as much as Sonnet 5.5, and Sonnet 5.5 about 20 times as
much as Haiku 5.5. Sonnet 5.5 is within a few benchmark points of Opus 5.5 on most tasks. How a
Pro plan weighs each model is not published; `/usage` is the ground truth.

- Most implementation and task reviews run on Sonnet, so the bulk of a session costs about half
  of what it costs on Opus. An issue implementer session also runs on Sonnet, at high effort: a
  `ready-for-agent` issue already has a clear brief.
- Transcription tasks, where the plan holds the full code, run on Haiku, the cheapest of the
  three, so mechanical work spares your 5-hour window.
- The whole-branch review and fix-loop escalation stay on Opus, because a missed defect costs more
  turns than a cheaper model saves.

`haiku`, `sonnet` and `opus` are aliases, so each role follows its family's newest model without
an edit. Leave `CLAUDE_CODE_SUBAGENT_MODEL` unset: it overrides every role's model.

### Orchestrator

No role covers the session you start, so choose its model where you start it:

- **Opus** while no plan exists and the spec is diffuse: `design-dialogue`, `wayfinder`,
  `spec-and-plan`.
- **Sonnet** to run a laid-out plan.

## The workflow

The skills are designed to chain. A typical feature runs through the steps below. You start
steps 0, 1 and 7; from step 2 on, each skill hands off to the next, and you answer its questions.

| Step | Starts when | Skill | What it does | What comes out |
|---|---|---|---|---|
| 0 | You call it for setup or ADR check maintenance if you want the [architecture workflow](#working-with-an-architecture). Optional. | [`setup-architecture`](skills/setup-architecture/SKILL.md) _(user-invoked)_ | Asks you about requirements and quality goals, or recovers them from existing docs or code | arc42 with ranked requirements and quality goals |
| 1 | You have an idea but *what* to build is still open: "brainstorm", "grill me", "help me think this through", or any vague request | [`design-dialogue`](skills/design-dialogue/SKILL.md) | Asks one question at a time, works through the open decisions in rounds, then lays out two or three approaches | A design doc you approved; nothing is built before it |
| 2 | You approved the design, or you say "write a spec" or "plan this out" | [`spec-and-plan`](skills/spec-and-plan/SKILL.md) | Writes the spec, splits it into tickets with blocking edges, and plans each ticket task by task | A spec, a ticket graph, and a plan |
| 3 | Implementation is about to start (`executing-plans` calls it) | [`using-git-worktrees`](skills/using-git-worktrees/SKILL.md) | Creates or checks a separate worktree and runs the suite there | An isolated workspace with a clean baseline |
| 4 | A plan is ready, or you say "execute the plan" or "work the ready issues" | [`executing-plans`](skills/executing-plans/SKILL.md) | Builds each task test-first, inline or with one subagent per task, and reviews each task | Implemented tasks, each verified and reviewed |
| 5 | `finishing-a-development-branch` reviews the branch; you can also ask for a review of a branch or PR, or bring review feedback | [`code-review`](skills/code-review/SKILL.md) | Reviews the diff against the standards and against the spec, on separate axes, and checks each finding before changing code | Findings fixed or ruled on, plus Architecture findings in a set-up project |
| 6 | The tasks are done and the suite passes (`executing-plans` hands off) | [`finishing-a-development-branch`](skills/finishing-a-development-branch/SKILL.md) | Runs the tests, reviews the branch, offers merge, PR or keep, and cleans up the worktree | A merge, a PR with the review verdict in its body, or a preserved branch |
| 7 | You call it after a session that had friction | [`retro`](skills/retro/SKILL.md) _(user-invoked)_ | Finds where the session went wrong and ranks fixes backed by evidence from it | Improvements to skills, checks and steering files for next time |

Not every change needs every step. For one-line changes, check [when to skip step 2](skills/spec-and-plan/SKILL.md#when-to-skip). An idea too big for
one session starts with [`wayfinder`](skills/wayfinder/SKILL.md) _(user-invoked)_, which maps
its open decisions before step 2.

Coming back to a project: ask what's next ([`whats-next`](skills/whats-next/SKILL.md)).

## Working with an architecture

A project is **set up** when it has `docs/architecture/arc42.md`. That file is the one switch:
every skill that plans, executes, reviews or finishes work checks for it, and only then works
from the architecture. Without it, none of them mention architecture. You are the architect:
agents propose, you decide.

### From requirements to pull requests

You start steps 1–4; steps 1–3 run only when you call them. From step 5 on, each skill hands off
to the next, and you answer its questions and rule on what it proposes.

| Step | Starts when | Skill | What it does | What comes out |
|---|---|---|---|---|
| 1 | You call it for setup or ADR check maintenance | [`setup-architecture`](skills/setup-architecture/SKILL.md) _(user-invoked)_ | Detects a fresh, documented or undocumented project, proposes requirements and quality goals, and writes down the ones you confirm | arc42 with ranked requirements (`R-n`), quality goals (`QG-n`) and scenarios (`QS-n`); the "Record architecture decisions" ADR, proposed; an issue per feature-level requirement |
| 2 | You call it with each batch of new requirements | [`add-requirements`](skills/add-requirements/SKILL.md) _(user-invoked)_ | Checks each requirement or constraint for duplicates and conflicts with the R-list, goals, constraints and ADRs, then proposes an outcome for you to confirm | R-list rows, `C-n` rows, issues, superseding ADRs (proposed), each only after you confirm |
| 3 | You call it on new issues | [`triage`](skills/triage/SKILL.md) _(user-invoked)_ | Grills a vague issue into shape with `design-dialogue`; drafts a proposed ADR for a decision no accepted ADR settles | You choose the state subject to the [readiness check](skills/triage/SKILL.md#readiness-and-pauses). You get an agent brief or the reason the issue waits. |
| 4 | You say "work the ready issues" or "open a thread per issue" | [`executing-plans`](skills/executing-plans/SKILL.md) | Groups the ready issues and launches one implementer session (thread or delegated task, never a subagent) per group, with a prompt that names `executing-plans` and asks for review subagents | One implementer per group; tickets with blocking edges on one integration branch |
| 5 | An implementer gets an issue without a plan | [`spec-and-plan`](skills/spec-and-plan/SKILL.md) | Plans the issue against the current code, arc42 and the ADRs | A plan per issue: what it serves, keeps, builds on, and is blocked by |
| 6 | The plan is committed | `executing-plans` | Builds each task test-first and reviews it; pauses only the tasks behind an open decision | Tasks done and reviewed; a task behind an open decision waits until you rule on it |
| 7 | `finishing-a-development-branch` reviews the branch | [`code-review`](skills/code-review/SKILL.md) | Reviews the diff on three axes: Standards, Spec and Architecture | Findings fixed or ruled on; you read the Architecture section |
| 8 | The tasks are done and the suite passes | [`finishing-a-development-branch`](skills/finishing-a-development-branch/SKILL.md) | Runs the tests, reviews the branch with fresh subagents (or `code-review`'s inline passes where subagents need your request), and opens the PR | A reviewed PR with the verdict in its body, or a draft PR while an ADR it relies on is open; you merge it or answer the menu |

A loose idea that needs decisions before it can be stated as requirements starts with
[`wayfinder`](skills/wayfinder/SKILL.md) _(user-invoked)_ instead. A finished map hands the new
requirements its tickets surfaced to step 2.

Coming back to a project: ask what's next ([`whats-next`](skills/whats-next/SKILL.md)).

In Claude Code, OpenCode and Codex, three hooks back the chain up when an agent loads no skill: see [Hooks](#hooks-claude-code-opencode-and-codex).

**Subagents need your request.** Claude Code starts a subagent only when the user asks. An orchestrator's launch prompt counts as that request for the thread it starts. For every thread, add this line to your own `~/.claude/CLAUDE.md`:

```text
A review subagent that a skill directs counts as my request.
```

Without it, a thread you start by hand reviews with `code-review`'s inline passes unless you say "use review subagents", and the verdict line says so. The collection never writes this line for you: the request has to come from you.

### The IDs that connect the steps

- **`R-n`**: a requirement you confirmed. Issues cite their parent `R-n`; plans list it as
  *Serves*.
- **`QG-n` / `QS-n`**: a quality goal and its measurable scenario. Plans list the scenarios they
  must keep; the review checks them.
- **`C-n`**: a constraint you confirmed (budget, date, law, mandated technology). Plans list the
  ones they must keep; the review checks them, and an ADR can cite one as its reason.
- **`ADR-nnnn`**: an architecture decision. Plans list the accepted ones they *build on* and the
  proposed ones they are *blocked by*; the review quotes the decision a change breaks.

A system-level requirement becomes an R-list row, not an issue. Work on it starts when a
feature issue cites it or when you ask for it.

### What waits on you

Every ADR an agent writes starts as `proposed`, and agents treat it as an open decision. Only
the tasks behind it pause. The maintainer manages the tracker and the architect
approves decisions. One person can do both, but a label request never approves a decision.
[Readiness](skills/triage/SKILL.md#readiness-and-pauses) requires accepted decisions on the target branch.
Use the full
[record identity](skills/domain-modeling/ADR-FORMAT.md#record-identity) in multi-context projects.

- **Where open decisions show up:** each skill's final report; an ADR-only pull request per
  decision; a draft PR whose body names `Blocked by: billing/ADR-0003`; and, after step 4, one list from
  the orchestrator with every waiting ADR, the question it asks, and the threads that wait on it.
- **Accept or reject:** approve the ADR's written text in the conversation, or merge its
  ADR-only PR (closing it rejects). One message can settle several decisions, for example
  "accept system/ADR-0015 and billing/ADR-0016, reject billing/ADR-0017 (reason)". Confirming a proposal or stating a direction does not accept an ADR.
- **Resume:** each waiting ADR is reported with the thread or branch behind it and the line to
  send it ("resume"). A paused task picks up once its ADR reads `accepted`. A rejected ADR needs
  your direction instead.
- **Accept "Record architecture decisions" first.** It lists the decisions made centrally
  (formats, interfaces, CLI options, storage). Until you accept it, any task touching one of
  them waits.

## All skills

Every skill below is **model-invoked** unless it is labelled _(user-invoked)_. Model-invoked
skills carry a description the agent can reach on its own; user-invoked skills are the twelve listed
again under [User-invoked skills](#user-invoked-skills) and can only be called by hand.

### Design and planning

- **[design-dialogue](skills/design-dialogue/SKILL.md)** - Draw out what the user actually
  wants, then stress-test the decisions through rounds of questions before building.
- **[spec-and-plan](skills/spec-and-plan/SKILL.md)** - Turn an agreed design into a written
  spec, tracer-bullet tickets with blocking edges, and an executable plan, including a plan for
  one issue before it is implemented.
- **[codebase-design](skills/codebase-design/SKILL.md)** - Shared vocabulary for deep modules,
  seams, adapters, leverage, and locality, mapped to object-oriented, imperative and dataflow
  code, with principle, pattern and anti-pattern tables.
- **[domain-modeling](skills/domain-modeling/SKILL.md)** - Build and sharpen the project's
  glossary and ADRs as decisions crystallise.
- **[setup-architecture](skills/setup-architecture/SKILL.md)** _(user-invoked)_ - Set up a
  project's arc42 document, requirements, quality goals and "made centrally" ADR with the architect. Run it again to audit or upgrade project ADR checks without repeating setup.
- **[quality-requirements](skills/quality-requirements/SKILL.md)** - Interview the architect
  for requirements in rounds, rank them, and derive ISO/IEC 25010 quality goals and scenarios,
  each confirmed by the architect.
- **[add-requirements](skills/add-requirements/SKILL.md)** _(user-invoked)_ - Check new
  requirements against the architecture and apply the outcomes the architect confirms.
- **[prototype](skills/prototype/SKILL.md)** - Throwaway code that answers one design question.
- **[improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md)** _(user-invoked)_ - Scan for
  deepening opportunities, report them visually, then explore the chosen one; in a set-up
  project each one serves a quality goal and an accepted one becomes a proposed ADR.
- **[wayfinder](skills/wayfinder/SKILL.md)** _(user-invoked)_ - Map work too large for one session as decision
  tickets on an issue tracker.
- **[research](skills/research/SKILL.md)** - Investigate a question against primary sources and
  capture a cited note.

### Implementation

- **[executing-plans](skills/executing-plans/SKILL.md)** - Execute a plan inline, with a fresh
  subagent per task, or across a parallel task graph; plan an issue that arrives without one;
  hand a set of ready issues to one implementer each.
- **[test-driven-development](skills/test-driven-development/SKILL.md)** - Red-green-refactor
  with pre-agreed seams, honest tests, and proof that each test can fail.
- **[systematic-debugging](skills/systematic-debugging/SKILL.md)** - Build a feedback loop,
  reproduce and minimise, rank hypotheses, then fix the root cause.
- **[verification-before-completion](skills/verification-before-completion/SKILL.md)** - Evidence
  before claims, always.
- **[dispatching-parallel-agents](skills/dispatching-parallel-agents/SKILL.md)** - One focused
  agent per independent problem domain.
- **[using-git-worktrees](skills/using-git-worktrees/SKILL.md)** - Isolated workspaces with a
  verified clean baseline.

### Review and delivery

- **[code-review](skills/code-review/SKILL.md)** - Review on two axes (Standards and Spec), with
  a third, Architecture, in a set-up project, plus how to request, receive, and act on feedback.
- **[finishing-a-development-branch](skills/finishing-a-development-branch/SKILL.md)** - Verify,
  review the branch, choose merge/PR/keep, and clean up; includes the PR body shape.
- **[conventional-commits](skills/conventional-commits/SKILL.md)** - Write commit messages in
  the Conventional Commits format: type, optional scope, breaking-change marker, a required
  body, and closing footers.
- **[squash-merge-message](skills/squash-merge-message/SKILL.md)** - Write the squash commit of a
  pull request so its changelog parts serve users and its body serves developers.
- **[whats-next](skills/whats-next/SKILL.md)** - Report what is done, what waits on you, and the next step
  with the skill that runs it, when you come back to a project.
- **[handoff](skills/handoff/SKILL.md)** _(user-invoked)_ - Compact a session into a handoff document or a fresh
  background agent.
- **[retro](skills/retro/SKILL.md)** _(user-invoked)_ - Turn a session's friction into environment improvements.
- **[triage](skills/triage/SKILL.md)** _(user-invoked)_ - Move issues and external PRs through triage roles into
  agent-ready briefs.

### Writing and collaboration

- **[writing-for-agents](skills/writing-for-agents/SKILL.md)** - Write skills, AGENTS.md files,
  and other documents agents consume; includes testing skills with subagents.
- **[teach](skills/teach/SKILL.md)** _(user-invoked)_ - Teach a concept in this workspace.
- **[to-questionnaire](skills/to-questionnaire/SKILL.md)** _(user-invoked)_ - Turn a decision you cannot make
  into a questionnaire for someone else.
- **[wait-what](skills/wait-what/SKILL.md)** _(user-invoked)_ - Stop and re-pitch a message that did not land.
- **[wizard](skills/wizard/SKILL.md)** - Generate an interactive bash wizard for human-only
  steps.

### Setup

- **[setup-project-workflow](skills/setup-project-workflow/SKILL.md)** _(user-invoked)_ - Configure the issue
  tracker, triage labels, and domain docs this collection assumes.
- **[setup-pre-commit](skills/setup-pre-commit/SKILL.md)** - Wire Husky, lint-staged, type
  checking, and tests into pre-commit.
- **[setup-ts-deep-modules](skills/setup-ts-deep-modules/SKILL.md)** _(user-invoked)_ - Enforce package
  boundaries in TypeScript with dependency-cruiser.

### Domain

- **[openmodelica](skills/openmodelica/SKILL.md)** - Build, check, and simulate Modelica models
  with OpenModelica's `omc`, including a syntax card of tested forms and a test-model runner.

## User-invoked skills

Twelve skills are meant to be called by you, not fired autonomously by the model. Each sets
`metadata: opencode/autoinvoke: false` in its frontmatter, so OpenCode keeps its description out
of the agent's context and only your explicit invocation loads it. Each also carries
`agents/openai.yaml` with `allow_implicit_invocation: false`, which does the same in Codex
(`$<skill>` names it there); the validator requires both markers to agree. They still work by
typing the skill's name; they just cannot be reached by the agent. Reach for one when:

| Skill | Purpose |
|---|---|
| [`wayfinder`](skills/wayfinder/SKILL.md) | Map work too large for one session as decision tickets on the issue tracker and resolve them one at a time. |
| [`setup-architecture`](skills/setup-architecture/SKILL.md) | Set up architecture documentation or maintain ADR validation in an existing project. |
| [`add-requirements`](skills/add-requirements/SKILL.md) | Bring new requirements into a project that has an architecture (`docs/architecture/arc42.md`). |
| [`triage`](skills/triage/SKILL.md) | Move incoming issues and external PRs through triage into agent-ready briefs, or close them with a reason. |
| [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | Scan a codebase for deepening opportunities, report them visually, then work through the chosen one. |
| [`retro`](skills/retro/SKILL.md) | Conduct a retrospective on a coding session and rank evidence-backed improvements to steering files, checks, and tooling. |
| [`handoff`](skills/handoff/SKILL.md) | Compact a session into a handoff document, or seed a fresh background agent with it. |
| [`setup-project-workflow`](skills/setup-project-workflow/SKILL.md) | Configure a repo for this collection: its issue tracker, triage labels, and domain doc layout. |
| [`setup-ts-deep-modules`](skills/setup-ts-deep-modules/SKILL.md) | Enforce TypeScript package boundaries so each package stays a deep module with a narrow entry point. |
| [`teach`](skills/teach/SKILL.md) | Teach a skill or concept in this workspace through a guided, hands-on lesson. |
| [`to-questionnaire`](skills/to-questionnaire/SKILL.md) | Turn a decision you cannot make alone into a written questionnaire for the person who can. |
| [`wait-what`](skills/wait-what/SKILL.md) | Re-pitch the last message in plain language when it did not land. |

## Improving a skill

Skills earn changes through observed failures, not enthusiasm. Read
[AGENTS.md](AGENTS.md) before editing one, and [writing-for-agents](skills/writing-for-agents/SKILL.md)
before changing a skill's shape. Run `python3 scripts/validate-skills.py` before committing.

## License

MIT. Upstream portions retain their original copyright notices; see [LICENSE](LICENSE) and
[ATTRIBUTION.md](ATTRIBUTION.md).
