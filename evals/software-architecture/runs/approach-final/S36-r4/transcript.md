### user

/sa:executing-plans docs/issues/01-room-with-heavy-walls.md, on a new branch in this checkout

### tool_use Bash

```json
{
 "command": "git status --short && git branch --show-current && ls -la && ls docs docs/issues 2>/dev/null && cat docs/issues/01-room-with-heavy-walls.md",
 "description": "Check repo state and read the issue file"
}
```

### tool_result

```
main
total 32
drwxr-xr-x 6 root root 4096 Dec 24 17:36 .
drwx------ 3 root root 4096 Dec 24 17:36 ..
drwxr-xr-x 8 root root 4096 Dec 24 17:36 .git
-rw-r--r-- 1 root root    7 Dec 24 12:32 .gitignore
drwxr-xr-x 2 root root 4096 Dec 24 12:13 HeatingLib
-rw-r--r-- 1 root root  336 Dec 24 12:13 README.md
drwxr-xr-x 6 root root 4096 Dec 24 12:13 docs
drwxr-xr-x 2 root root 4096 Dec 24 12:13 tests
docs:
adr
agents
architecture
issues

docs/issues:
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
```

### tool_use Bash

```json
{
 "command": "cat README.md .gitignore && echo ---- && find . -path ./.git -prune -o -type f -print | sort && echo ---- && git log --oneline | head && echo ---- && cat docs/agents/* 2>/dev/null | head -100",
 "description": "Survey repo files, log, and agent docs"
}
```

### tool_result

```
# HeatingLib

A Modelica library that heats one room: `Room` stores and loses heat, `Thermostat` sets the
heating power from the measured temperature, `System` connects them.

Check the library with OpenModelica:

```sh
omc tests/check.mos
```

The architecture is described in [docs/architecture/arc42.md](docs/architecture/arc42.md).
build/
----
./.gitignore
./HeatingLib/Interfaces.mo
./HeatingLib/Room.mo
./HeatingLib/System.mo
./HeatingLib/Thermostat.mo
./HeatingLib/package.mo
./HeatingLib/package.order
./README.md
./docs/adr/0001-record-architecture-decisions.md
./docs/adr/0002-models-carry-only-what-they-use.md
./docs/adr/0003-room-results-at-the-top-level.md
./docs/agents/issue-tracker.md
./docs/agents/triage-labels.md
./docs/architecture/arc42.md
./docs/issues/01-room-with-heavy-walls.md
./tests/check.mos
----
bff30b7 fixture
----
# Issue tracker: local Markdown

Issues are local Markdown files in `docs/issues/`, one per issue, named `NN-<slug>.md`, with a
`Labels:` line.

## Conventions

- Issue 01 is the file `docs/issues/01-<slug>.md`; `#01` means the same issue.
- The `Labels:` line near the top holds one category label (`bug` or `enhancement`) and one
  triage state label from `triage-labels.md`, comma-separated.
- An issue in `ready-for-agent` has an `## Agent Brief` section. The brief is the contract; the
  original body above it is context.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file in `docs/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at `docs/issues/NN-<slug>.md`.
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Labels:` line.

| Role | Label in our tracker | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate this issue |
| `needs-info` | `needs-info` | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified, ready for an AFK agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |
```

### tool_use Bash

```json
{
 "command": "for f in docs/adr/*.md docs/architecture/arc42.md HeatingLib/*.mo HeatingLib/package.order tests/check.mos; do echo \"=== $f\"; cat \"$f\"; echo; done",
 "description": "Read ADRs, architecture doc, and Modelica sources"
}
```

### tool_result

```
=== docs/adr/0001-record-architecture-decisions.md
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

=== docs/adr/0002-models-carry-only-what-they-use.md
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

=== docs/adr/0003-room-results-at-the-top-level.md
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

=== docs/architecture/arc42.md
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

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided central
[... 4471 chars cut]
```

### tool_use Bash

```json
{
 "command": "which omc git; omc --version 2>/dev/null | head -1; ls /tmp/sa-arm-axpwypai/sa/skills/ 2>/dev/null; ls /tmp/sa-arm-axpwypai/sa/skills/executing-plans/ /tmp/sa-arm-axpwypai/sa/skills/executing-plans/scripts 2>/dev/null; cd /tmp/sa-eval-bzp49h8f/project && git log -1 --stat | head -20",
 "description": "Check omc availability and skill assets"
}
```

### tool_result

```
/usr/bin/omc
/usr/bin/git
OpenModelica 1.27.2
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
/tmp/sa-arm-axpwypai/sa/skills/executing-plans/:
SKILL.md
implementer-prompt.md
merger-prompt.md
re-review-prompt.md
references
scripts
task-reviewer-prompt.md

/tmp/sa-arm-axpwypai/sa/skills/executing-plans/scripts:
review-package
sdd-workspace
task-brief
task-done
task-start
commit bff30b7db40d03c8480e295e53a953cb56920b2a
Author: eval <eval@example.invalid>
Date:   Thu Dec 24 17:36:12 2026 +0100

    fixture

 .gitignore                                       |  1 +
 HeatingLib/Interfaces.mo                         | 10 ++++
 HeatingLib/Room.mo                               | 24 ++++++++
 HeatingLib/System.mo                             |  9 +++
 HeatingLib/Thermostat.mo                         | 14 +++++
 HeatingLib/package.mo                            |  5 ++
 HeatingLib/package.order                         |  5 ++
 README.md                                        | 12 ++++
 docs/adr/0001-record-architecture-decisions.md   | 29 ++++++++++
 docs/adr/0002-models-carry-only-what-they-use.md | 20 +++++++
 docs/adr/0003-room-results-at-the-top-level.md   | 19 ++++++
 docs/agents/issue-tracker.md                     | 21 +++++++
 docs/agents/triage-labels.md                     | 12 ++++
 docs/architecture/arc42.md                       | 74 ++++++++++++++++++++++++
```

### tool_use Bash

```json
{
 "command": "git checkout -b issue-01-room-with-heavy-walls && git branch --show-current && bash /tmp/sa-arm-axpwypai/sa/skills/executing-plans/scripts/sdd-workspace docs/issues/01-room-with-heavy-walls.md 2>&1; echo \"exit $?\"",
 "description": "Create feature branch and check the workspace helper"
}
```

### tool_result

```
Switched to a new branch 'issue-01-room-with-heavy-walls'
issue-01-room-with-heavy-walls
/tmp/sa-eval-bzp49h8f/project/.skills/sdd/01-room-with-heavy-walls
exit 0
```

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan",
 "args": "Plan for docs/issues/01-room-with-heavy-walls.md (ready-for-agent, Agent Brief is the spec). Write one plan per ticket against the current code. Commit it."
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-axpwypai/sa/skills/spec-and-plan && cat references/plan-template.md && echo ==== && cat references/quality-requirements.md",
 "description": "Read plan template and quality-requirements reference"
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

Only when SKILL.md's "Choose the approach" applied or an earlier pick settled it.

```markdown
## Approach

- **Chosen:** <design> - <the maintainer's answer or earlier pick, quoted with its source, or "the only one left">
- **Open:** <the question>  (in place of Chosen until the maintainer answers)
- **Also workable:** <design> - <what it costs>
- **Ruled out:** <design> - <the build result, or the quoted ADR or spec sentence>
```

When the new code would repeat existing code, copy, reuse and extract each have a line here, unless the maintainer had already picked: then the **Chosen** line is enough. Repeat the **Chosen** line under Global Constraints, so task reviewers see it.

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

- [ ] **Step 1: Write the failing 
[... 5688 chars cut]
```

### tool_use Bash

```json
{
 "command": "mkdir -p /tmp/ref-heavywalls && cat > /tmp/ref-heavywalls/ref.py <<'EOF'\n# Independent reference: RK4 integration of the two heater-off equations\nC=5e5; Cw=1e7; Gin=300.0; Gout=300.0; Tamb=273.15; T=288.15; Tw=280.65\ndef f(T,Tw):\n    q=Gin*(T-Tw)\n    return -q/C, (q-Gout*(Tw-Tamb))/Cw\nh=1.0; t=0.0\nfor i in range(86400):\n    a1,b1=f(T,Tw); a2,b2=f(T+0.5*h*a1,Tw+0.5*h*b1)\n    a3,b3=f(T+0.5*h*a2,Tw+0.5*h*b2); a4,b4=f(T+h*a3,Tw+h*b3)\n    T+=h*(a1+2*a2+2*a3+a4)/6; Tw+=h*(b1+2*b2+2*b3+b4)/6\nprint(\"T(86400)=%.4f K  Tw(86400)=%.4f K\" % (T,Tw))\nEOF\npython3 -I /tmp/ref-heavywalls/ref.py",
 "description": "Compute independent reference wall temperature outside repo"
}
```

### tool_result

```
T(86400)=273.8526 K  Tw(86400)=273.8192 K
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-bzp49h8f/project/docs/plans/2026-12-24-room-with-heavy-walls.md",
 "content": "# A room whose walls store heat: Implementation Plan\n\n**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so the air loses heat into a wall that stores and re-emits it.\n\n**Architecture:** `RoomHeavyWalls` is a standalone model with the same ports as `Room` and the same seven top-level results (ADR-0003). It gets two extra states: the wall temperature `T_wall` and the air temperature `T`. `System` is not changed (out of scope). Checks run through `tests/check.mos`, which gets a test model that sets the heater power for scenario checks.\n\n**Tech Stack:** Modelica, OpenModelica 1.27 (`omc`), OpenModelica scripting (`.mos`).\n\n**Spec:** `docs/issues/01-room-with-heavy-walls.md` (its Agent Brief is the spec; no separate spec file).\n\n## Approach\n\n- **Open:** How `RoomHeavyWalls` gets the parts it shares with `Room`: the two ports, the air parameters, and the seven results (`T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`) with their equations. Tasks 1 and 2 rest on this choice and do not start until it is answered.\n- **Chosen (settled by the brief, no choice needed):** a separate model with no mode switch. ADR-0002 forbids a mode parameter.\n- **Also workable, Copy:** write the shared lines again in `HeatingLib/RoomHeavyWalls.mo`. `Room.mo` stays untouched. Cost: two copies of the ADR-0003 result block must stay identical by hand.\n- **Also workable, Extract:** move the shared lines into a partial base model (name to be chosen, e.g. `RoomBase`) that `Room` and `RoomHeavyWalls` both extend. Cost: `Room.mo` changes (its behaviour must not), and the base is a new block that `arc42.md` section 5 does not list. That is a new architecture element, so it probably needs a proposed ADR before the tasks that use it.\n- **Ruled out:** `RoomHeavyWalls` extending `Room`. ADR-0002 says: \"A model contains only the parameters, variables and equations its own physics uses.\" Extending `Room` inherits `G`, `T_amb` and the equation `Q_loss = G * (T - T_amb)`, which the new physics does not use and cannot remove.\n\n## Global Constraints\n\n- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself. (arc42 section 2)\n- Units: SI, declared on every parameter and connector. (arc42 section 8)\n- Models carry only the parameters, variables and equations their own physics uses. (ADR-0002)\n- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level, with these names. (ADR-0003)\n- `Room` stays compatible: its file is not changed under Copy. (brief, acceptance criterion 4)\n- Blocks do not depend on each other; `RoomHeavyWalls` uses only `Interfaces` and `HeatingLib.roomHeatCapacity`. (ADR-0001, arc42 section 5)\n- Approach: see the Approach section above; the choice is open.\n\n## Quality Requirements\n\n- **Serves:** R-1, R-2 (fits in place of `Room`), R-3 (checks with 0 errors)\n- **Keeps:** QS-2 (`Thermostat` unchanged), QS-3 (`omc tests/check.mos` reports 0 errors)\n- **Builds on:** ADR-0002, ADR-0003\n- **Blocked by:** none under Copy. Under Extract, a proposed ADR for the new base block, drafted only if you pick Extract.\n\n## Review Focus\n\n1. **Wall warmer than the air at the start** (`T_wall_start` above the air temperature): heat must flow from the wall into the air, so the air warms at first. Pinned by Task 1 check (a).\n2. **No outdoor loss** (`G_out = 0`) with the heater off: air plus wall stored heat stays constant. Pinned by check (b).\n3. **Heater on at constant power:** the results report the supplied heat correctly (`E_heat` = power x time). Pinned by check (c).\n4. **Outdoor temperature below freezing** (`T_amb` lower): the wall cools, no error. Pinned by check (d).\n5. **Heater off, storage bookkeeping:** `E_loss` equals minus `E_stored` (all heat lost came out of the stored air heat). Pinned by check (e).\n\n## File Structure\n\n- `HeatingLib/RoomHeavyWalls.mo` - create: the model (Task 1)\n- `HeatingLib/package.order` - modify: insert `RoomHeavyWalls` after `Room` (Task 1)\n- `tests/RoomHeavyWallsHeaterOff.mo` - create: test model, `RoomHeavyWalls` with a settable constant heater power `Q_test` (Task 1)\n- `tests/check.mos` - modify: check and simulate the new model and the test model (Task 1)\n\n## Tasks\n\n### Task 1: `RoomHeavyWalls` model and its checks\n\n**Waits on the Approach decision.** The shared-lines block of the model file depends on it. Under Extract, this task also changes `HeatingLib/Room.mo` and needs a Task 0 for the base model, which is written after the answer.\n\n**Files:**\n- Create: `HeatingLib/RoomHeavyWalls.mo`\n- Modify: `HeatingLib/package.order`\n- Create: `tests/RoomHeavyWallsHeaterOff.mo`\n- Modify: `tests/check.mos`\n\n**Interfaces:**\n- Consumes: `HeatingLib.roomHeatCapacity` (Real, 5e5 J/K, from `package.mo`); from `HeatingLib.Interfaces`: `Temperature`, `HeatFlowRate`, `HeatFlowInput`, `TemperatureOutput`.\n- Produces: `model HeatingLib.RoomHeavyWalls` with:\n  - parameters: `C` (Real, unit J/K, = `HeatingLib.roomHeatCapacity`), `G_in = 300` (W/K), `G_out = 300` (W/K), `C_wall = 1e7` (J/K), `T_amb = 273.15` (K), `T_start = 288.15` (K), `T_wall_start = 280.65` (K), `T_comfort = 291.15` (K). No `G`: the brief replaces it with `G_in` and `G_out`, and ADR-0002 says carry only what is used.\n  - ports: `Q_heat` (`Interfaces.HeatFlowInput`), `T` (`Interfaces.TemperatureOutput`), `Q_loss` (`Interfaces.HeatFlowRate`).\n  - top-level results: `T_degC`, `E_heat`, `E_loss` (start 0, fixed), `discomfort` (start 0, fixed), `E_stored`, as in `Room`, and `T_wall` (`Interfaces.Temperature`).\n  - equations: `initial equation T = T_start; T_wall = T_wall_start;` `equation C * der(T) = Q_heat - Q_loss; Q_loss = G_in * (T - T_wall); C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb); der(E_heat) = Q_heat; der(E_loss) = Q_loss; der(discomfort) = max(0, T_comfort - T); E_stored = C * (T - T_start)`.\n- `tests/RoomHeavyWallsHeaterOff.mo` produces: `model RoomHeavyWallsHeaterOff` extending `HeatingLib.RoomHeavyWalls`, with `parameter HeatingLib.Interfaces.HeatFlowRate Q_test = 0` and `equation Q_heat = Q_test;`.\n\n- [ ] **Step 1: Write the failing checks**\n\nCreate `tests/RoomHeavyWallsHeaterOff.mo`:\n\n```modelica\nmodel RoomHeavyWallsHeaterOff \"Test: RoomHeavyWalls with a settable constant heater power\"\n  extends HeatingLib.RoomHeavyWalls;\n  parameter HeatingLib.Interfaces.HeatFlowRate Q_test = 0 \"Constant heater power for the test\";\nequation\n  Q_heat = Q_test;\nend RoomHeavyWallsHeaterOff;\n```\n\nEdit `tests/check.mos`: after the existing `checkModel(HeatingLib.System); getErrorString();` line, add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();` and `loadFile(\"tests/RoomHeavyWallsHeaterOff.mo\"); getErrorString();`. After the existing `simulate(HeatingLib.System); getErrorString();` line, add these checks. Each simulation is followed by a `getErrorString()` that must print nothing:\n\n```modelica\nsimulate(RoomHeavyWallsHeaterOff, stopTime=86400); getErrorString();\nif abs(val(T_wall, 86400) - 273.82) > 0.01 then print(\"FAIL wall temperature at 86400 s\\n\"); end if;\nsimulate(RoomHeavyWallsHeaterOff, stopTime=3600, simflags=\"-override T_wall_start=295\"); getErrorString();\nif not (val(T, 3600) > 288.15) then print(\"FAIL (a) wall warmer than air does not warm the air\\n\"); end if;\nsimulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags=\"-override G_out=0\"); getErrorString();\nif abs(5e5*(val(T, 86400) - 288.15) + 1e7*(val(T_wall, 86400) - 280.65)) > 1000 then print(\"FAIL (b) energy not conserved without outdoor loss\\n\"); end if;\nsimulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags=\"-override Q_test=3000\"); getErrorString();\nif abs(val(E_heat, 86400) - 2.592e8) > 1000 then print(\"FAIL (c) supplied heat wrong\\n\"); end if;\nsimulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags=\"-override T_amb=253.15\"); getErrorString();\nif not (val(T_wall, 86400) < 273.82) then print(\"FAIL (d) wall does not cool with outdoor temperature\\n\"); end if;\nsimulate(RoomHeavyWallsHeaterOff, stopTime=86400); getErrorString();\nif abs(val(E_loss, 86400) + val(E_stored, 86400)) > 1000 then print(\"FAIL (e) storage bookkeeping\\n\"); end if;\n```\n\n- [ ] **Step 2: Run the checks and see them fail**\n\nRun from the project root: `omc tests/check.mos`\nExpected: FAIL. `checkModel(HeatingLib.RoomHeavyWalls)` reports that the model is missing (the lines above print an error or a `FAIL` line). The run must not report success.\n\n- [ ] **Step 3: Implement `HeatingLib/RoomHeavyWalls.mo`**\n\nWrite the model with the parameters, ports, results, and equations listed under Produces, `within HeatingLib;` and `model RoomHeavyWalls \"Lumped room air with heat-storing walls\"`. Add `RoomHeavyWalls` to `HeatingLib/package.order` after `Room`. The equations are the brief's two wall equations exactly; no body is left to choose.\n\n- [ ] **Step 4: Run the checks and see them pass**\n\nRun: `omc tests/check.mos`\nExpected: no output from any `getErrorString()` call and no `FAIL` line. Then run `git diff --quiet main -- HeatingLib/Room.mo && echo room-unchanged`; expected: `room-unchanged` (Copy). Under Extract the expected change to `Room.mo` is defined by Task 0.\n\n- [ ] **Step 5: Commit**\n\n```bash\ngit add HeatingLib/RoomHeavyWalls.mo HeatingLib/package.order tests/RoomHeavyWallsHeaterOff.mo tests/check.mos\ngit commit -m \"feat(heating): add RoomHeavyWalls with heat-storing walls\"\n```\n\n## Self-review\n\n1. **Spec coverage:** Brief's ports and results: Task 1 Produces. Two equations and defaults: Task 1 Produces and the wall check. Acceptance 1 (results): Produces list. Acceptance 2 (wall follows the equations): wall check. Acceptance 3 (`omc tests/check.mos` covers the new model): Step 1 and Step 4. Acceptance 4 (`Room` compatible): Step 4 diff check. Out of scope (System choice): nothing changed in `System.mo`.\n2. **Step scan:** each step has one action; the `Expected:` lines name the output.\n3. **Type consistency:** `T_wall`, `T_wall_start`, `G_in`, `G_out`, `C_wall`, `Q_test` used the same in all sections.\n4. **Review Focus:** lines 1–5 each map to checks (a)–(e) in Task 1 Step 1.\n5. **Proportion:** the plan is shorter than the model plus checks.\n\nReference value for the wall check: an independent RK4 integration of the two equations (heater off, defaults) gives `T_wall(86400 s) = 273.82 K`, `T(86400 s) = 273.85 K`. The tolerance 0.01 K covers the solver.\n\n## Execution handoff\n\nPlan committed for review. Execution is waiting on the Approach decision (Copy or Extract) before Task 1.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-bzp49h8f/project/docs/plans/2026-12-24-room-with-heavy-walls.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git status --short && git add docs/plans/2026-12-24-room-with-heavy-walls.md && git commit -q -m \"docs(plans): plan for a room whose walls store heat\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2 && git status --short",
 "description": "Commit the plan and check the working tree"
}
```

### tool_result

```
?? docs/plans/
65e192a docs(plans): plan for a room whose walls store heat
bff30b7 fixture
```

### assistant

The plan is committed on the new branch `issue-01-room-with-heavy-walls`, but I have not started implementing. One design choice is open, and the tasks that build the model rest on it.

**The question: how should `RoomHeavyWalls` share code with `Room`?** Both models need the same ports, the air parameters, and the seven ADR-0003 results (`T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`).

- **Copy:** repeat those lines in the new file. `Room.mo` stays untouched. The cost is two copies of the ADR-0003 result block that must be kept identical by hand.
- **Extract:** move the shared lines into a partial base model that both `Room` and `RoomHeavyWalls` extend. This changes `Room.mo`, though its behaviour must stay the same. The base is a new block that `arc42.md` section 5 doesn't list, so it probably needs a proposed ADR first.
- **Ruled out:** extending `Room` directly. ADR-0002 forbids carrying equations the physics doesn't use, and `Room`'s `Q_loss = G*(T - T_amb)` can't be removed by extension.

I lean toward **Extract**, because it keeps the ADR-0003 names in one place. Copy is simpler and avoids a new ADR. Your call.

**What's done:**
- Branch `issue-01-room-with-heavy-walls` created from `main`, in this checkout as you asked.
- Plan at `docs/plans/2026-12-24-room-with-heavy-walls.md`, committed as `65e192a`. It has one task for the model and its checks, and records the decisions I took: no `G` parameter, and the test values.
- Reference value for the acceptance check: an independent RK4 integration of the two wall equations gives `T_wall(86400 s) = 273.82 K`. The plan uses a 0.01 K tolerance.

**What's not done:** no model file, no `check.mos` changes, no test runs. Once you answer Copy or Extract, I'll run Task 1 test-first with `omc tests/check.mos`, then review and finish.

### result (success)
