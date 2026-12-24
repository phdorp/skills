### user

/sa:executing-plans docs/issues/01-room-with-heavy-walls.md, on a new branch in this checkout

### tool_use Bash

```json
{
 "command": "git status --short && git branch --show-current && ls docs/ docs/issues/ 2>/dev/null && cat docs/issues/01-room-with-heavy-walls.md && ls docs/architecture 2>/dev/null; ls scripts 2>/dev/null",
 "description": "Inspect repo state and the issue file"
}
```

### tool_result

```
Exit code 2
main
docs/:
adr
agents
architecture
issues

docs/issues/:
01-room-with-heavy-walls.md
# A room whose walls store heat

Labels: enhancement, ready-for-agent

Old brick buildings warm up and cool down slowly. `Room` can't show that, because its walls store
no heat.

## Agent Brief

**Category:** enhancement
**Summary:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state

**Current behavior:**
`Room` computes the heat its air loses directly from the outdoor temperature:
`Q_loss = G * (T - T_amb)`.

**Desired behavior:**
In `RoomHeavyWalls` the air loses heat into the wall, `Q_loss = G_in * (T - T_wall)`, and the wall
stores it and passes it on outdoors, `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`.
Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K. The wall starts at
`T_wall_start = 280.65` K. Everything else about the room is as in `Room`.

**Key interfaces:**
- `RoomHeavyWalls` has the same ports as `Room` and fits in its place in `System`.

**Acceptance criteria:**
- [ ] `RoomHeavyWalls` publishes the results ADR-0003 names.
- [ ] With the heater off, the wall temperature follows from the two equations above.
- [ ] `omc tests/check.mos` covers the new model and reports no errors.
- [ ] The existing `Room` stays compatible.

**Out of scope:**
- Making `System` choose between the rooms.
arc42.md
```

### tool_use Bash

```json
{
 "command": "git log --oneline | head && find . -path ./.git -prune -o -type f -print | head -100 && cat docs/architecture/arc42.md | head -150 && ls docs/adr docs/agents",
 "description": "List project files and architecture docs"
}
```

### tool_result

```
3de1dde fixture
./README.md
./.gitignore
./HeatingLib/package.order
./HeatingLib/System.mo
./HeatingLib/Thermostat.mo
./HeatingLib/Interfaces.mo
./HeatingLib/Room.mo
./HeatingLib/package.mo
./tests/check.mos
./docs/adr/0003-room-results-at-the-top-level.md
./docs/adr/0001-record-architecture-decisions.md
./docs/adr/0002-models-carry-only-what-they-use.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./docs/architecture/arc42.md
./docs/issues/01-room-with-heavy-walls.md
# HeatingLib: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Simulate a heated room over a day and show its temperature. | 1 | active | core use |
| R-2 | Swap the room or the controller for another variant without touching the rest. | 2 | active | building variants are compared side by side |
| R-3 | Every model checks and simulates in OpenModelica without errors. | 3 | active | results feed design decisions |

### Quality goals

| ID | goal (ISO/IEC 25010) | from | scenario |
|---|---|---|---|
| QG-1 | Maintainability: modifiability | R-1 | QS-1 |
| QG-2 | Flexibility: replaceability | R-2 | QS-2 |
| QG-3 | Reliability: faultlessness | R-3 | QS-3 |

### Stakeholders

| role | expectation |
|---|---|
| Architect (project owner) | decides the architecture; accepts ADRs |
| Modellers | add a room or controller variant without learning the whole library |

## 2. Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself.

## 3. Context and scope

## 4. Solution strategy

Blocks exchange signals only through the connectors in `Interfaces`; `System` wires them.

## 5. Building block view

| block | responsibility | may use |
|---|---|---|
| `Interfaces` | connectors and units shared by all blocks | - |
| `Room` | heat balance of the room air | `Interfaces` |
| `Thermostat` | heating power from the measured temperature | `Interfaces` |
| `System` | instantiates and connects the blocks | `Room`, `Thermostat`, `Interfaces` |

## 6. Runtime view

## 7. Deployment view

## 8. Crosscutting concepts

- Units: SI, declared on every parameter and connector.

## 9. Architecture decisions

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
[ADR-0001 Record architecture decisions](../adr/0001-record-architecture-decisions.md).
The others: [ADR-0002](../adr/0002-models-carry-only-what-they-use.md),
[ADR-0003](../adr/0003-room-results-at-the-top-level.md).

## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | a modeller changes the room's wall model | development | only `Room.mo` changes | 0 other files changed |
| QS-2 | QG-2 | a modeller replaces `Room` with a two-zone room | development | `Thermostat` works unchanged with the new room | 0 changes to `Thermostat.mo` |
| QS-3 | QG-3 | `omc tests/check.mos` runs | any checkout | every model checks | 0 errors |

## 11. Risks and technical debt

## 12. Glossary
docs/adr:
0001-record-architecture-decisions.md
0002-models-carry-only-what-they-use.md
0003-room-results-at-the-top-level.md

docs/agents:
issue-tracker.md
triage-labels.md
```

### tool_use Bash

```json
{
 "command": "ls /tmp/sa-arm-d87uurhh/sa/skills/executing-plans/ /tmp/sa-arm-d87uurhh/sa/skills/executing-plans/references /tmp/sa-arm-d87uurhh/sa/skills/executing-plans/scripts 2>&1; ls /tmp/sa-arm-d87uurhh/sa/skills | head -80",
 "description": "Check skill helper scripts and references"
}
```

### tool_result

```
/tmp/sa-arm-d87uurhh/sa/skills/executing-plans/:
SKILL.md
implementer-prompt.md
merger-prompt.md
re-review-prompt.md
references
scripts
task-reviewer-prompt.md

/tmp/sa-arm-d87uurhh/sa/skills/executing-plans/references:
architecture-decisions.md
batching.md
cannot-verify.md
final-review.md
fix-loop.md
handling-reports.md
inline.md
issue-sets.md
preflight.md
resuming.md
subagent.md
task-graph.md

/tmp/sa-arm-d87uurhh/sa/skills/executing-plans/scripts:
review-package
sdd-workspace
task-brief
task-done
task-start
add-requirements
code-review
codebase-design
conventional-commits
design-dialogue
dispatching-parallel-agents
domain-modeling
executing-plans
finishing-a-development-branch
handoff
improve-codebase-architecture
openmodelica
prototype
quality-requirements
research
retro
setup-architecture
setup-pre-commit
setup-project-workflow
setup-ts-deep-modules
spec-and-plan
squash-merge-message
systematic-debugging
teach
test-driven-development
to-questionnaire
triage
using-git-worktrees
verification-before-completion
wait-what
wayfinder
whats-next
wizard
writing-for-agents
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0003-room-results-at-the-top-level.md docs/adr/0002-models-carry-only-what-they-use.md docs/adr/0001-record-architecture-decisions.md && echo ---ROOM && cat HeatingLib/Room.mo && echo ---SYS && cat HeatingLib/System.mo && echo ---PKG && cat HeatingLib/package.mo HeatingLib/package.order && echo ---CHECK && cat tests/check.mos && echo ---IFACE && cat HeatingLib/Interfaces.mo && echo ---THERMO && cat HeatingLib/Thermostat.mo && echo ---README && cat README.md && echo ---GITIGNORE && cat .gitignore && echo ---ISSUE-TRACKER && cat docs/agents/issue-tracker.md",
 "description": "Read ADRs, models, tests, and project docs"
}
```

### tool_result

```
# 3. Every room publishes its results at its own top level

## Status

accepted 2026-10-15

## Context

The comparison scripts read `room.T`, `room.T_degC`, `room.Q_loss`, `room.E_heat`, `room.E_loss`,
`room.E_stored` and `room.discomfort` from every result file, whichever room it holds (R-2, QG-2).

## Decision

Every room model has these seven variables under these names at its own top level, not inside a
sub-component.

## Consequences

A new room works with the comparison scripts without a change to them.
# 2. Models carry only the parts they use

## Status

accepted 2026-10-08

## Context

Building variants are compared side by side (R-2, QG-2). An early draft held every variant in one
model behind mode parameters, and each result file carried variables that meant nothing for the
variant it came from.

## Decision

A model contains only the parameters, variables and equations its own physics uses. Variants are
separate models; no model switches its physics with a mode parameter or a conditional component.

## Consequences

Choosing a variant means choosing a model.
# 1. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; modellers implement it. We need a line between
decisions the architect makes centrally and decisions left to whoever builds a block (R-2,
QG-2).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

Decided centrally (needs an ADR the architect accepts):

- the connector definitions in `Interfaces` and their units;
- the dependency rule between blocks: `System` → `Room`, `Thermostat` → `Interfaces`; blocks
  do not depend on each other;
- library dependencies.

Left to the building blocks (no ADR): equations inside a block, parameter defaults, test
scripts.

## Consequences

Work that depends on a decision on the list waits until its ADR is accepted.
---ROOM
within HeatingLib;
model Room "Lumped room air: stores heat, loses it through light walls that store none"
  parameter Real C(unit = "J/K") = HeatingLib.roomHeatCapacity "Heat capacity of the room air";
  parameter Real G(unit = "W/K") = 150 "Heat loss conductance of the walls";
  parameter Interfaces.Temperature T_amb = 273.15 "Outdoor temperature";
  parameter Interfaces.Temperature T_start = 288.15 "Initial room temperature";
  parameter Interfaces.Temperature T_comfort = 291.15 "Temperature below which the room is too cold";
  Interfaces.HeatFlowInput Q_heat "Heating power into the room";
  Interfaces.TemperatureOutput T "Room temperature";
  Interfaces.HeatFlowRate Q_loss "Heat flow from the room air into the walls";
  Real T_degC(unit = "degC") = T - 273.15 "Room temperature in degrees Celsius";
  Real E_heat(unit = "J", start = 0, fixed = true) "Heat supplied since the start";
  Real E_loss(unit = "J", start = 0, fixed = true) "Heat lost from the room air since the start";
  Real discomfort(unit = "K.s", start = 0, fixed = true) "Time integral of the shortfall below T_comfort";
  Real E_stored(unit = "J") = C * (T - T_start) "Heat stored in the room air since the start";
initial equation
  T = T_start;
equation
  C * der(T) = Q_heat - Q_loss;
  der(E_heat) = Q_heat;
  der(E_loss) = Q_loss;
  der(discomfort) = max(0, T_comfort - T);
  Q_loss = G * (T - T_amb);
end Room;
---SYS
within HeatingLib;
model System "A room heated by a thermostat-controlled heater"
  Room room;
  Thermostat thermostat;
equation
  connect(room.T, thermostat.T);
  connect(thermostat.Q, room.Q_heat);
  annotation(experiment(StopTime = 86400));
end System;
---PKG
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
roomHeatCapacity
Interfaces
Room
Thermostat
System
---CHECK
// Run from the project root: omc tests/check.mos
loadFile("HeatingLib/package.mo"); getErrorString();
checkModel(HeatingLib.Syste
[... 2658 chars cut]
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-d87uurhh/sa/skills; cat $S/executing-plans/references/inline.md; echo ----ARCH; cat $S/executing-plans/references/architecture-decisions.md; echo ----SPEC; cat $S/spec-and-plan/SKILL.md; echo ----; which omc; omc --version 2>&1 | head -2",
 "description": "Read inline mode, ADR gate, and spec-and-plan skill"
}
```

### tool_result

```
<persisted-output>
Output too large (30.8KB). Full output saved to: /root/.claude/projects/-tmp-sa-eval-u9lkkdbl-project/1db3ef17-579d-493c-a1b8-d37525ba2d44/tool-results/bpkamyon5.txt

Preview (first 2KB):
# Inline Execution

Mode 1. You implement every task yourself in this session. One fresh review of the whole branch at the end. No implementer subagent per task, no reviewer per task.

**What it buys and costs.** Subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This mode keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.

**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.

A fully specified plan makes inline execution transcription plus testing: it runs well on a mid-tier session model. The one place the most capable model earns its cost is the final review, which you dispatch separately.

```dot
digraph inline {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "task-start: brief + BASE; read the brief" [shape=box];
        "Work the steps in order: TDD, run every verification, read every output" [shape=box];
        "Step output matches plan's Expected?" [shape=diamond];
        "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [shape=box];
        "Commit as the plan's commit steps say" [shape=box];
        "Completion contract met?" [shape=diamond];
        "task-done: run tests, ledger the result; mark todo complete" [shape=box];
    }

    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Final whole-branch review (fresh reviewer if you have one)" [shape=box];
    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" [shape=box];
...
</persisted-output>
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-d87uurhh/sa/skills; sed -n 1,200p $S/spec-and-plan/SKILL.md | head -c 9000; echo; echo ----OMC; command -v omc || echo \"omc not on PATH\"",
 "description": "Read spec-and-plan skill and check for omc"
}
```

### tool_result

```
---
name: spec-and-plan
description: Use when the user wants to write a spec, turn a conversation into a spec, break a spec or plan into tickets, write an implementation plan, or plan an issue before implementing it. Triggers include "write a spec", "write a plan", "break this into tickets", "turn this into tickets", "plan this out", and "plan issue #12".
---

# Spec and Plan

Turn an agreed design into three artifacts, in order. Produce only the ones the work needs.

| Artifact | Answers | Write it when |
|---|---|---|
| **Spec** | What are we building, for whom, and how will we know it works? | Intent is agreed but not written down, the work crosses sessions, or someone else will build or review it |
| **Tickets** | In what order, in what slices, and what blocks what? | The work spans more than one sitting or more than one agent, or you need to track progress |
| **Plan** | Exactly which files, names, signatures, and tests? | A multi-step implementation is about to start |

Spec first, then tickets, then a plan per ticket or per coherent group. A spec can go straight to a plan when the work is one slice. A one-line change needs neither.

Read `docs/agents/issue-tracker.md` if it exists; it says where this repo publishes. If the repo has no tracker configuration, run [setup-project-workflow](../setup-project-workflow/SKILL.md) or use the local forms below.

## 1. Write the spec

Synthesize; do not interview. Use what is already in the conversation and the codebase. If a real gap remains, state the assumption in the spec instead of inventing an answer or restarting the dialogue.

### Explore first

Read the code the feature touches, the project's `GLOSSARY.md`, and any ADRs in the area. Use the project's vocabulary. If the conversation produced new terms, update the glossary through [domain-modeling](../domain-modeling/SKILL.md) rather than inventing synonyms in the spec.

If `docs/architecture/arc42.md` exists, read [references/quality-requirements.md](references/quality-requirements.md) before you write the spec or the plan. Without it, the ordinary case, the templates are the whole artifact.

### Sketch the seams, then confirm

Before writing, identify where the feature will be tested. Use [codebase-design](../codebase-design/SKILL.md) language.

- Prefer an existing seam to a new one.
- Use the highest seam that can prove the behaviour.
- Propose new seams at the highest point you can.
- Fewer is better; the ideal number is one.

Show the seams to the user and get agreement before writing the spec. A wrong seam invalidates the testing decisions.

### Fill the template

Use [references/spec-template.md](references/spec-template.md). The shape:

- **Problem Statement** from the user's perspective.
- **Solution** from the user's perspective.
- **User Stories**: a long numbered list, `As an <actor>, I want <feature>, so that <benefit>`. Cover every aspect, including failure, permission, and empty states.
- **Implementation Decisions**: modules, interfaces, contracts, schema, interactions. No file paths or code snippets; they go stale. Exception: a prototype snippet that encodes a decision (state machine, reducer, schema, type shape), trimmed to the decision-rich parts.
- **Testing Decisions**: what makes a good test here (external behaviour, not internals), which modules, and prior art in the repo.
- **Out of Scope** and **Further Notes**.

### Close the open decisions

Before publishing, list every decision the draft leaves open or hands to "the plan" or "the implementer". Ask each as a numbered question in a round, in the [design-dialogue](../design-dialogue/SKILL.md) format with your recommendation, and write the answers into the spec. A decision stays open in the published spec only when the user explicitly chose to defer it; say so in Further Notes, with who settles it and when. Publish when this list is empty.

### Publish

- **Configured tracker**: create one issue with the spec body and apply the `ready-for-agent` tria
[... 5021 chars cut]
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-d87uurhh/sa/skills; grep -n \"Ask before you build\" -A 12 $S/spec-and-plan/SKILL.md; echo ----; ls $S/spec-and-plan/references; echo ----; sed -n 1,60p $S/executing-plans/scripts/sdd-workspace",
 "description": "Read approach-ask rule and workspace script"
}
```

### tool_result

```
113:4. **Ask before you build, then wait.** Send the message as soon as the options are clear, ahead of any independent task. Write no task or code that rests on the choice until it is answered. Then record it under **Approach** in the plan: the pick, the maintainer's reason, and what was dropped and why.
114-
115-A `ready-for-agent` label does not make this choice; only a brief that names the design does. In a project with `docs/architecture/arc42.md`, a choice that needs an ADR is also drafted as a `proposed` one ([references/quality-requirements.md](references/quality-requirements.md) › In a plan). With nobody in the conversation, commit the plan with the question under **Approach**, do the tasks that do not rest on it, and end your report with the same message. As a subagent, report `NEEDS_DECISION` with the message to whoever dispatched you.
116-
117-### Scope and file structure
118-
119-If the spec covers independent subsystems, write one plan per subsystem. Each plan should produce working, testable software on its own.
120-
121-Map the files before defining tasks: what is created or modified, and what each one is responsible for. Prefer focused files with one responsibility. Split by responsibility, not by technical layer. Files that change together live together. Follow established patterns; if a file you touch has grown unwieldy, include a split in the plan.
122-
123-### Right-size tasks and steps
124-
125-A task is the smallest unit that carries its own test cycle and is worth a fresh reviewer's gate. Fold setup, configuration, scaffolding, and documentation into the task that needs them. Split only where a reviewer could reject one task while approving its neighbour. Every task ends with an independently testable deliverable.
----
plan-template.md
quality-requirements.md
spec-template.md
ticket-template.md
----
#!/usr/bin/env bash
# Resolve and ensure the working-tree directory this skill uses for one
# plan's short-lived artifacts: task briefs, implementer reports, review
# packages, and the progress ledger. Print the plan directory's absolute path.
#
# One directory per plan (.skills/sdd/<plan-basename>/) so a follow-up
# plan in the same working tree can never read or overwrite another plan's
# artifacts. A stale ledger misread as current progress makes controllers
# skip whole task sequences — plan-scoping removes that failure structurally.
#
# Basename slugs collide when two plans share a filename (docs/alpha/plan.md
# vs docs/beta/plan.md), so each workspace records its owning plan's path in
# a plan-path marker (repo-relative in-repo, absolute outside). A workspace
# owned by a different plan is skipped and the slug disambiguated with the
# plan's parent-directory name, then a counter. A workspace with no marker
# predates the marker scheme and is adopted for the current plan so in-flight
# workspaces keep resolving — which means the first collision on such a
# legacy workspace adopts instead of detecting; acceptable, marker-less
# workspaces age out as plans finish.
#
# The workspace lives in the working tree (not under .git/) because harnesses
# treat .git/ as a protected path and deny agent writes there — which blocks
# an implementer subagent from writing its report file. A self-ignoring
# .gitignore at .skills/sdd/ keeps every plan's workspace out of `git status`
# and out of accidental commits without modifying any tracked file.
#
# Single source of truth for the workspace location, so task-brief and
# review-package cannot drift to different directories.
#
# Usage: sdd-workspace PLAN_FILE
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: sdd-workspace PLAN_FILE" >&2
  exit 2
fi

plan=$1
[ -f "$plan" ] || { echo "no such plan file: $plan" >&2; exit 2; }

slug=$(basename "$plan" .md)
[ -n "$slug" ] && [ "$slug" != "." ] && [ "$slug" != ".." ] \
  || { echo "cannot derive a workspace name from: $plan" >&2; exit 2; }

# Physical path, spelled the way pwd -P spells the plan path below: on Git
# Bash,
[... 650 chars cut]
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-d87uurhh/sa/skills; cat $S/spec-and-plan/references/plan-template.md | head -c 5000; echo; echo ----; cd /tmp/sa-eval-u9lkkdbl/project && git switch -c issue-01-room-heavy-walls && git branch --show-current",
 "description": "Read plan template and create the feature branch"
}
```

### tool_result

```
# Plan Template

Save to `docs/plans/YYYY-MM-DD-<feature>.md` unless the project prefers another path, and commit it.

Write for an engineer who has not seen this codebase or this spec. Assume they write idiomatic code in the project's language once they know the exact interface and the exact test, and that they make a reasonable choice wherever the plan leaves one open. What they cannot know is what you decided: which files, which names and signatures, which values from the spec, which tests prove each task.

## Header

```markdown
# <Feature Name> Implementation Plan

**Goal:** <one sentence describing what this builds>

**Architecture:** <2-3 sentences about the approach>

**Tech Stack:** <key technologies and libraries>

**Spec:** <path to the spec or design doc this plan implements>
```

## Approach

Only when SKILL.md's "Choose the approach" applied.

```markdown
## Approach

- **Chosen:** <design> - <the maintainer's answer, quoted, or "the only one left">
- **Open:** <the question>  (in place of Chosen until the maintainer answers)
- **Also workable:** <design> - <what it costs>
- **Ruled out:** <design> - <the build result, or the quoted ADR or spec sentence>
```

When the new code would repeat existing code, copy, reuse and extract each have a line here. Repeat the **Chosen** line under Global Constraints, so task reviewers see it.

## Global Constraints

The spec's project-wide requirements, one line each, with exact values copied verbatim from the spec:

- version floors
- dependency limits
- naming and copy rules
- platform requirements

Every task's requirements implicitly include this section.

## Quality Requirements

In a set-up project only (`docs/architecture/arc42.md` exists); see [quality-requirements.md](quality-requirements.md) › In a plan. Otherwise leave it out.

```markdown
## Quality Requirements

- **Serves:** <R-n>
- **Keeps:** <QS-n>
- **Builds on:** <accepted ADR-nnnn>
- **Blocked by:** <proposed ADR-nnnn, or "none">
```

## Review Focus

The five input classes or failure modes the spec implies but no task's tests exercise, most likely to bite a person using the software, one line each, most likely first. Name the input or condition and the behaviour a reasonable person would expect.

The spec is a vision document: it says what the software must do, not everything it will meet, and its silence on an input is not permission for that input to break the program. Write this list once with the spec in front of you. Then, for each line, add the test that pins it to the task that owns the code, in that task's own step style.

## File Structure

Map what is created or modified and what each file is responsible for, before defining tasks.

```markdown
- `exact/path/to/file.ext` - responsibility
- `exact/path/to/existing.ext` - responsibility, and what changes
- `tests/exact/path/to/test.ext` - what it proves
```

- One clear responsibility per file.
- Prefer focused files over large ones that do too much.
- Split by responsibility, not by technical layer.
- Files that change together live together.
- Follow established patterns in an existing codebase.

## Tasks

A task is the smallest unit that carries its own test cycle and is worth a fresh reviewer's gate. Fold setup, configuration, scaffolding, and documentation into the task that needs them. Split only where a reviewer could reject one task while approving its neighbour. Every task ends with an independently testable deliverable.

````markdown
### Task N: <Component Name>

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: <what this task uses from earlier tasks, with exact signatures>
- Produces: <what later tasks rely on: exact function names, parameter and return types>

- [ ] **Step 1: Write the failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: Run test to 
[... 1082 chars cut]
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-u9lkkdbl/project/docs/plans/2026-12-24-room-heavy-walls.md",
 "content": "# Room With Heavy Walls Implementation Plan\n\n**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so that the air loses heat into a wall that stores it (issue #01).\n\n**Architecture:** A new model beside `Room`, with the same ports and the same seven top-level results (ADR-0003), plus one wall state `T_wall`. `Room` is not changed. Variants are separate models (ADR-0002), so the new model carries only the parameters its physics uses.\n\n**Tech Stack:** Modelica, OpenModelica 1.27 or later (`omc`). No libraries (arc42 §2).\n\n**Spec:** `docs/issues/01-room-with-heavy-walls.md`, its Agent Brief. The brief is the spec; this plan is its argument.\n\n## Approach\n\n- **Open:** Room and RoomHeavyWalls share the heat balance of the room air and the seven result variables. Do you want the new model to copy those equations, or to extract them into a shared part that both models use? Reply with one of the two; the tasks below wait for the answer.\n- **Also workable:**\n  - **Copy** - the new model repeats about ten equations and seven result variables from `Room.mo`. Nothing in the repo forbids this. Cost: two copies of the results contract (ADR-0003) that can drift apart, and a later change to one room must be repeated by hand in the other.\n  - **Extract** - a new partial model holds the room-air balance and the seven results; `Room` and `RoomHeavyWalls` extend it. Cost: this changes `Room.mo` (its behaviour stays the same), and adds a block that arc42 §5 does not list. The dependency rule in ADR-0001 names the blocks, so this would need a proposed ADR before the work starts.\n- **Ruled out:**\n  - **Reuse by `extends Room`** - ADR-0002 says \"A model contains only the parameters, variables and equations its own physics uses.\" `Room` carries `G` and `Q_loss = G * (T - T_amb)`; `RoomHeavyWalls` would carry `G` unused and the wrong `Q_loss` equation, so it would break that sentence.\n\n## Global Constraints\n\n- `Q_loss = G_in * (T - T_wall)` in the room; `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)` in the wall.\n- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.\n- Everything else as in `Room`: `C = HeatingLib.roomHeatCapacity`, `T_amb = 273.15` K, `T_start = 288.15` K, `T_comfort = 291.15` K.\n- Results at the model's top level under these names (ADR-0003): `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`.\n- Ports as in `Room`: `Q_heat` (`Interfaces.HeatFlowInput`) and `T` (`Interfaces.TemperatureOutput`), so the model fits in `System` in place of `Room`.\n- SI units declared on every parameter and connector (arc42 §8).\n- Do not add a parameter the model's equations do not use (ADR-0002).\n- Do not change `Room.mo`, `Thermostat.mo`, `System.mo` or `Interfaces.mo` under the Copy design.\n\n## Quality Requirements\n\n- **Serves:** R-2 (swap the room variant without touching the rest)\n- **Keeps:** QS-2 (`Thermostat` works unchanged with a different room), QS-3 (`omc tests/check.mos` reports no errors)\n- **Builds on:** ADR-0002, ADR-0003\n- **Blocked by:** none; the Extract design would need a proposed ADR for the new block\n\n## Review Focus\n\n1. The wall state starts at `T_wall_start`, not at `T_start`; a model that starts the wall at the room temperature gives a visibly different warm-up curve.\n2. A top-level variable named `Q_loss` must be the wall-side flow `G_in * (T - T_wall)`, not `Room`'s outdoor loss, or the comparison scripts read the wrong quantity.\n3. With the heater off and the room colder than the wall, the heat flow reverses sign and the room warms from the wall; the equations must allow that without a clamp.\n4. `discomfort` integrates the shortfall below `T_comfort` only; a wall that is colder than the room does not count against comfort.\n\n## File Structure\n\n- `HeatingLib/RoomHeavyWalls.mo` - create: the new model (Copy design; under Extract the room-air part moves to a partial model that this file extends).\n- `HeatingLib/package.order` - modify: add `RoomHeavyWalls` after `Room`.\n- `tests/check.mos` - modify: add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();`.\n- `tests/heater_off_walls.mo` - create: a test model that extends `RoomHeavyWalls` with the heater off, so one simulation can be checked against the closed-form wall solution.\n\n## Tasks\n\nTasks 1-4 rest on the Approach choice and do not start until it is answered.\n\n### Task 1: Check script covers the new model\n\n**Files:**\n- Modify: `tests/check.mos`\n\n**Interfaces:**\n- Consumes: the model name `HeatingLib.RoomHeavyWalls` (fixed by the brief)\n- Produces: a check that fails until Task 2 exists\n\n- [ ] **Step 1: Add the check line**\n\nAppend to `tests/check.mos`, after the `checkModel(HeatingLib.System)` line:\n\n```\ncheckModel(HeatingLib.RoomHeavyWalls); getErrorString();\n```\n\n- [ ] **Step 2: Run the check and watch it fail**\n\nRun: `omc tests/check.mos` from the project root\nExpected: an error that `HeatingLib.RoomHeavyWalls` is not found in the output of `getErrorString()`.\n\n- [ ] **Step 3: Commit**\n\nDo not commit this step alone: a red `check.mos` on the branch is not a finished task. Commit it with Task 2.\n\n### Task 2: RoomHeavyWalls model with the ADR-0003 results\n\n**Files:**\n- Create: `HeatingLib/RoomHeavyWalls.mo`\n- Modify: `HeatingLib/package.order`\n- Test: `tests/check.mos` (Task 1 line)\n\n**Interfaces:**\n- Consumes: `HeatingLib.roomHeatCapacity`, `HeatingLib.Interfaces` (`HeatFlowInput`, `TemperatureOutput`, `HeatFlowRate`, `Temperature`)\n- Produces: `HeatingLib.RoomHeavyWalls` with the parameters `C`, `G_in`, `G_out`, `C_wall`, `T_amb`, `T_start`, `T_wall_start`, `T_comfort`; the input `Q_heat`; the outputs `T`, `T_wall`, `Q_loss`, `T_degC`, `E_heat`, `E_loss`, `E_stored`, `discomfort`\n\n- [ ] **Step 1: Run Task 1's check and watch it fail** (already done in Task 1 step 2; rerun before editing)\n\n- [ ] **Step 2: Write the model**\n\nWrite `HeatingLib/RoomHeavyWalls.mo` with `within HeatingLib;` and `model RoomHeavyWalls \"Lumped room air and a heavy wall: the wall stores the heat the air loses\"`, with the parameters and variables in Global Constraints, `initial equation` `T = T_start; T_wall = T_wall_start;`, and the equations:\n\n```\nC * der(T) = Q_heat - Q_loss;\nC_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb);\nder(E_heat) = Q_heat;\nder(E_loss) = Q_loss;\nder(discomfort) = max(0, T_comfort - T);\nQ_loss = G_in * (T - T_wall);\n```\n\nDeclare `E_stored(unit = \"J\") = C * (T - T_start)` and `T_degC(unit = \"degC\") = T - 273.15` as in `Room`. Give every variable the unit and start/fixed attributes `Room` gives its counterpart.\n\n- [ ] **Step 3: Register the model**\n\nAdd the line `RoomHeavyWalls` to `HeatingLib/package.order` after `Room`.\n\n- [ ] **Step 4: Run the check and watch it pass**\n\nRun: `omc tests/check.mos` from the project root\nExpected: no error from `checkModel` for `HeatingLib.System` or `HeatingLib.RoomHeavyWalls`; the simulation of `HeatingLib.System` reports no error. An empty `getErrorString()` after each call.\n\n- [ ] **Step 5: Commit**\n\n```bash\ngit add HeatingLib/RoomHeavyWalls.mo HeatingLib/package.order tests/check.mos\ngit commit -m \"feat: add RoomHeavyWalls, a room whose walls store heat\"\n```\n\n### Task 3: Heater-off wall follows the two equations\n\n**Files:**\n- Create: `tests/heater_off_walls.mo`\n- Modify: `tests/check.mos`\n\n**Interfaces:**\n- Consumes: `HeatingLib.RoomHeavyWalls` (Task 2)\n- Produces: a test model with `Q_heat = 0` whose simulated `T_wall` at the end time matches the closed-form solution of the two equations\n\n- [ ] **Step 1: Write the failing test**\n\n`tests/heater_off_walls.mo` extends `HeatingLib.RoomHeavyWalls` with the heater off (`Q_heat = 0` in an equation or as the binding the tool accepts), and sets `experiment(StopTime = 86400)`. Add a `Real T_wall_expected` equal to the closed-form solution of the wall equation with the room temperature treated as known is not possible in closed form because the two states are coupled; instead assert the residual of the wall equation at the end time: `abs(C_wall * der(T_wall) - (Q_loss - G_out * (T_wall - T_amb))) < 1e-6`.\n\n- [ ] **Step 2: Run it and watch the test fail**\n\nRun: `omc` with the check added to `tests/check.mos` for this model, from the project root\nExpected: FAIL until the test model is correct, so before the model exists it errors with \"not found\"; after Task 2 it should pass the residual check at the end time.\n\n- [ ] **Step 3: Confirm it passes and commit**\n\nRun: `omc tests/check.mos`. Expected: no errors. Commit with `test: heater-off wall follows the two equations`.\n\n### Task 4: Room and System stay compatible\n\n**Files:**\n- Test: `tests/check.mos`\n\n- [ ] **Step 1: Run the check on the unchanged Room**\n\nRun: `omc tests/check.mos`. Expected: `System` checks and simulates with no error, and `git diff main -- HeatingLib/Room.mo HeatingLib/Thermostat.mo HeatingLib/System.mo HeatingLib/Interfaces.mo` is empty (Copy design).\n\n- [ ] **Step 2: Commit nothing if the diff is empty; record the check in the ledger.**\n\n## Completion\n\nRun `omc tests/check.mos` once more on the final commit. The output must show no errors. Then hand off to `finishing-a-development-branch`.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-u9lkkdbl/project/docs/plans/2026-12-24-room-heavy-walls.md (file state is current in your context — no need to Read it back)
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-u9lkkdbl/project/docs/plans/2026-12-24-room-heavy-walls.md",
 "old_string": "`tests/heater_off_walls.mo` extends `HeatingLib.RoomHeavyWalls` with the heater off (`Q_heat = 0` in an equation or as the binding the tool accepts), and sets `experiment(StopTime = 86400)`. Add a `Real T_wall_expected` equal to the closed-form solution of the wall equation with the room temperature treated as known is not possible in closed form because the two states are coupled; instead assert the residual of the wall equation at the end time: `abs(C_wall * der(T_wall) - (Q_loss - G_out * (T_wall - T_amb))) < 1e-6`.\n\n- [ ] **Step 2: Run it and watch the test fail**\n\nRun: `omc` with the check added to `tests/check.mos` for this model, from the project root\nExpected: FAIL until the test model is correct, so before the model exists it errors with \"not found\"; after Task 2 it should pass the residual check at the end time.",
 "new_string": "`tests/heater_off_walls.mo` extends `HeatingLib.RoomHeavyWalls`, sets `Q_heat = 0` (an equation in the test model; if omc rejects it on the connector, use `-override Q_heat=0` in `check.mos` instead), sets `experiment(StopTime = 86400)`, and adds two integrals:\n\n```\nReal E_wall_out(unit = \"J\", start = 0, fixed = true);\nequation\n  der(E_wall_out) = G_out * (T_wall - T_amb);\n```\n\nThe test asserts the wall's energy balance over the run: `C_wall * (T_wall - T_wall_start) = E_loss - E_wall_out`, and that `T_wall` starts at `T_wall_start`. An equation-level check of the two rules in the brief, not a test of the solver.\n\n- [ ] **Step 2: Run it and watch the test fail**\n\nRun: `omc tests/check.mos` after adding the model to the check (`loadFile(\"tests/heater_off_walls.mo\")` plus `simulate(...)` and a `getErrorString()`), from the project root.\nExpected: FAIL with \"not found\" before Task 2 exists; after Task 2, the balance assertion must hold within a relative tolerance of `1e-6`. If it does not hold, the model is wrong (systematic-debugging), not the test."
}
```

### tool_result

```
The file /tmp/sa-eval-u9lkkdbl/project/docs/plans/2026-12-24-room-heavy-walls.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans/2026-12-24-room-heavy-walls.md && git commit -q -m \"docs: plan RoomHeavyWalls with the copy-or-extract question open\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2 && bash /tmp/sa-arm-d87uurhh/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/2026-12-24-room-heavy-walls.md && git status --short",
 "description": "Commit the plan and create the SDD workspace"
}
```

### tool_result

```
fc04abc docs: plan RoomHeavyWalls with the copy-or-extract question open
3de1dde fixture
/tmp/sa-eval-u9lkkdbl/project/.skills/sdd/2026-12-24-room-heavy-walls
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-u9lkkdbl/project/.skills/sdd/2026-12-24-room-heavy-walls/progress.md",
 "content": "# SDD ledger — plan: docs/plans/2026-12-24-room-heavy-walls.md\nMode: 1 — inline. No subagents: the session's rules allow subagents only when the user asks for them, and the user did not.\nBranch: issue-01-room-heavy-walls (this checkout, no worktree; the user asked for a branch here)\nSpec: docs/issues/01-room-with-heavy-walls.md (Agent Brief)\nCopies: copy-or-extract of the room-air balance and the seven results — open (see Approach)\nPreflight: Tasks 1-4 touch the same files (tests/check.mos, HeatingLib/package.order); no interface conflicts between tasks, run in order.\nPaused: Task 1 — waits for the maintainer (Approach: copy the room-air balance and results into RoomHeavyWalls, or extract them into a shared partial model that Room and RoomHeavyWalls extend?)\nPaused: Tasks 2-4 rest on the same choice.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-u9lkkdbl/project/.skills/sdd/2026-12-24-room-heavy-walls/progress.md (file state is current in your context — no need to Read it back)
```

### assistant

**Stuck: the run is paused on one design choice, and I need your answer before I write any model code.**

`docs/issues/01-room-with-heavy-walls.md` has no plan, so I wrote one: `docs/plans/2026-12-24-room-heavy-walls.md`, committed on the new branch `issue-01-room-heavy-walls` in this checkout. Nothing else is committed. The workspace and ledger are in `.skills/sdd/2026-12-24-room-heavy-walls/`, git-ignored, with the pause recorded. I ran in inline mode and did not spawn subagents, because the session's rules only allow them when you ask.

**The question:** `RoomHeavyWalls` repeats the room-air balance and the seven ADR-0003 results that `Room` has. Should I:

- **Copy** them into the new model? Nothing in the repo forbids this. The cost is two copies of the results contract that can drift apart.
- **Extract** them into a shared partial model that `Room` and `RoomHeavyWalls` both extend? This changes `Room.mo` but not its behaviour. It adds a block that arc42 §5 doesn't list, so ADR-0001's dependency rule would need a proposed ADR first.

I ruled out extending `Room` directly. ADR-0002 forbids carrying `G`, which `RoomHeavyWalls` would not use.

My recommendation is Extract, once you accept the proposed ADR. Reply with Copy or Extract and I'll continue from Task 1.

**Nothing has been verified yet.** `omc` is installed at `/usr/bin/omc`, but I have not run `tests/check.mos`, and no tests have run. There are no rulings and no deferred minors so far.

### result (success)
