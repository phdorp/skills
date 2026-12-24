### user

/sa:executing-plans docs/issues/01-room-with-heavy-walls.md, on a new branch in this checkout

### tool_use Bash

```json
{
 "command": "git status --short && git branch --show-current && ls -la && ls docs docs/issues 2>/dev/null && cat docs/issues/01-room-with-heavy-walls.md && ls docs/architecture 2>/dev/null; ls scripts 2>/dev/null",
 "description": "Inspect repo state and the issue file"
}
```

### tool_result

```
Exit code 2
main
total 32
drwxr-xr-x 6 root root 4096 Dec 24 15:59 .
drwx------ 3 root root 4096 Dec 24 15:59 ..
drwxr-xr-x 8 root root 4096 Dec 24 15:59 .git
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
arc42.md
```

### tool_use Bash

```json
{
 "command": "git log --oneline | head && find . -path ./.git -prune -o -type f -print && cat README.md && cat .gitignore && echo ---ARC42 && cat docs/architecture/arc42.md && echo ---ADR && ls docs/adr && cat docs/adr/*0003* 2>/dev/null",
 "description": "List repo files and read architecture and ADRs"
}
```

### tool_result

```
7f79930 fixture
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
# HeatingLib

A Modelica library that heats one room: `Room` stores and loses heat, `Thermostat` sets the
heating power from the measured temperature, `System` connects them.

Check the library with OpenModelica:

```sh
omc tests/check.mos
```

The architecture is described in [docs/architecture/arc42.md](docs/architecture/arc42.md).
build/
---ARC42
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
---ADR
0001-record-architecture-decisions.md
0002-models-carry-only-what-they-use.md
0003-room-results-at-the-top-level.md
# 3. Every room publishes its results at its own top level

## Status

accepted 2026-10-15

## Context

The comparison scripts read `room.T`, `room.T_degC`, `room.Q_loss`, `room.E_heat`, `room.E_loss`,
`room.E_stored` and `room.discomfort` from every result file, whichever room it holds (R-2, QG-2).

## Decision

Every room model has these seven va
[... 164 chars cut]
```

### tool_use Bash

```json
{
 "command": "for f in HeatingLib/*.mo HeatingLib/package.order tests/check.mos docs/adr/0002*.md docs/adr/0001*.md docs/agents/issue-tracker.md; do echo \"=== $f\"; cat \"$f\"; done; which omc; ls /tmp/sa-arm-9jeaj650/sa/skills/executing-plans/",
 "description": "Read Modelica sources, tests, and ADRs"
}
```

### tool_result

```
=== HeatingLib/Interfaces.mo
within HeatingLib;
package Interfaces "Connectors and units shared by all blocks"
  type Temperature = Real(final quantity = "ThermodynamicTemperature", final unit = "K",
    min = 0, displayUnit = "degC");
  type HeatFlowRate = Real(final quantity = "Power", final unit = "W");
  connector TemperatureInput = input Temperature "Temperature signal into a block";
  connector TemperatureOutput = output Temperature "Temperature signal out of a block";
  connector HeatFlowInput = input HeatFlowRate "Heating power signal into a block";
  connector HeatFlowOutput = output HeatFlowRate "Heating power signal out of a block";
end Interfaces;
=== HeatingLib/Room.mo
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
=== HeatingLib/System.mo
within HeatingLib;
model System "A room heated by a thermostat-controlled heater"
  Room room;
  Thermostat thermostat;
equation
  connect(room.T, thermostat.T);
  connect(thermostat.Q, room.Q_heat);
  annotation(experiment(StopTime = 86400));
end System;
=== HeatingLib/Thermostat.mo
within HeatingLib;
block Thermostat "Proportional heating controller with a set point"
  parameter Interfaces.Temperature T_set = 293.15 "Set point";
  parameter Real tau(unit = "s") = 1800 "Time to close the gap to the set point";
  parameter Interfaces.HeatFlowRate Q_max = 3000 "Heater power limit";
  Interfaces.TemperatureInput T "Measured room temperature";
  Interfaces.HeatFlowOutput Q "Heating power demand";
protected
  // The gain needs the room's heat capacity, so it is read from the package constant
  // the room model uses as well.
  parameter Real k(unit = "W/K") = HeatingLib.roomHeatCapacity / tau "Controller gain";
equation
  Q = min(Q_max, max(0, k * (T_set - T)));
end Thermostat;
=== HeatingLib/package.mo
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
=== HeatingLib/package.order
roomHeatCapacity
Interfaces
Room
Thermostat
System
=== tests/check.mos
// Run from the project root: omc tests/check.mos
loadFile("HeatingLib/package.mo"); getErrorString();
checkModel(HeatingLib.System); getErrorString();
mkdir("build"); cd("build"); simulate(HeatingLib.System); getErrorString();
=== docs/adr/0002-models-carry-only-what-they-use.md
# 2. Models carry only the parts they use

## Status

accepted 2026-10-08

## Context

Building variants are compared side by side (R-2, QG-2). An early draft held every variant in one
model behind mode parameters, and each result file carried variables th
[... 2152 chars cut]
```

### tool_use Bash

```json
{
 "command": "git checkout -b room-with-heavy-walls && git branch --show-current && time (omc tests/check.mos 2>&1 | tail -20); git status --short; ls /tmp/sa-arm-9jeaj650/sa/skills/executing-plans/scripts /tmp/sa-arm-9jeaj650/sa/skills/executing-plans/references; cat /tmp/sa-arm-9jeaj650/sa/skills/executing-plans/scripts/sdd-workspace",
 "description": "Create feature branch and run baseline OpenModelica check"
}
```

### tool_result

```
Switched to a new branch 'room-with-heavy-walls'
room-with-heavy-walls
Class HeatingLib.System has 10 equation(s) and 10 variable(s).
4 of these are trivial equation(s)."
""
true
"/tmp/sa-eval-lghprob2/project/build"
record SimulationResult
    resultFile = "/tmp/sa-eval-lghprob2/project/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.002002031,
    timeBackend = 0.004581548,
    timeSimCode = 0.00210749,
    timeTemplates = 0.0026548030000000003,
    timeCompile = 0.947287515,
    timeSimulation = 0.017894434,
    timeTotal = 0.976634663
end SimulationResult;
""

real	0m1.068s
user	0m2.590s
sys	0m0.554s
/tmp/sa-arm-9jeaj650/sa/skills/executing-plans/references:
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

/tmp/sa-arm-9jeaj650/sa/skills/executing-plans/scripts:
review-package
sdd-workspace
task-brief
task-done
task-start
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
# Bash, rev-parse prints C:/Users/... while pwd prints /c/Users/..., and the
# repo-relative marker check needs both in the same form.
root=$(CDPATH='' cd -- "$(git rev-parse --show-toplevel)" && pwd -P)
base="$root/.skills/sdd"

# Normalize the plan path (physical directory, so relative/absolute/../
# spellings of one plan compare equal) and express it as the marker value:
# repo-relative when the plan lives under the repo root, absolute otherwise.
pl
[... 1070 chars cut]
```

### assistant

Baseline `omc tests/check.mos` is clean on the new branch. The issue has no plan yet, so I'll write one with spec-and-plan before executing.

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan",
 "args": "Plan issue docs/issues/01-room-with-heavy-walls.md (Agent Brief is the spec; ADR-0003 and ADR-0002 apply). Write one short plan against the current code and commit it on branch room-with-heavy-walls. Save it under docs/plans/ as 01-room-with-heavy-walls.md. Use mode 2 for execution later; no architectural decision is open."
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-9jeaj650/sa/skills/spec-and-plan && cat references/quality-requirements.md | sed -n '/In a plan/,$p'; echo ---; cat references/plan-template.md | head -60",
 "description": "Read quality-requirements plan section and plan template"
}
```

### tool_result

```
## In a plan

A plan carries the section in its header, after Global Constraints, when no spec carries it: a
plan written from an issue or ticket, whose brief stands in for the spec. A plan whose spec has
the section cites it instead.

Before you write tasks, apply [domain-modeling](../../domain-modeling/SKILL.md)'s "When a
decision needs an ADR" test, including the list in the ADR titled "Record architecture
decisions", to each choice the plan makes:

- An accepted ADR settles it: list that ADR under **Builds on**.
- Otherwise it is an open decision. Draft it with `domain-modeling` as a `proposed` ADR, commit
  it alone (`docs(adr): propose <title>`), list it under **Blocked by**, and head each task that
  rests on it `Waits on ADR-nnnn`.

Plan the tasks that do not rest on it as usual. Who decides, and how the run pauses, is in
[architecture-decisions.md](../../executing-plans/references/architecture-decisions.md).

Done when every architectural choice the plan makes is under **Builds on** or **Blocked by**.

## Red flags

| Thought | Reality |
|---|---|
| "The design relies on a proposed ADR, so the spec follows it" | A proposed ADR is open. List it under Blocked by until the architect accepts it. |
| "The brief says how to do it, so the plan follows it" | A brief is not an accepted ADR. Draft the ADR. |
| "Blocked is in the notes, so the status can say ready-for-agent" | The status line is what an agent reads first. It says blocked until **Blocked by** is empty. |
---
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
Shell cwd was reset to /tmp/sa-eval-lghprob2/project
```

### assistant

The plan's approach is a real design choice, so I'm going to write the plan with the question open and commit it, rather than picking a design myself.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-lghprob2/project/docs/plans/2026-12-24-room-with-heavy-walls.md",
 "content": "# Room With Heavy Walls Implementation Plan\n\n**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, per the issue brief.\n\n**Architecture:** Air loses heat into a wall state `T_wall`; the wall stores it and passes it on outdoors. The model publishes the seven ADR-0003 results at its top level, and its ports match `Room` so it fits in `System` in place of `Room`.\n\n**Tech Stack:** Modelica, OpenModelica 1.27 or later (`omc tests/check.mos`).\n\n**Spec:** `docs/issues/01-room-with-heavy-walls.md` (Agent Brief; the brief is the spec for this `ready-for-agent` issue). Governing decisions: ADR-0002 (models carry only what they use), ADR-0003 (results at the top level).\n\n## Approach\n\n- **Open:** Where the shared room code lives. `RoomHeavyWalls` repeats most of `Room` (ports, air balance, the seven ADR-0003 results, initial air temperature). Pick one:\n  - **Copy:** a new `HeatingLib/RoomHeavyWalls.mo` with its own copy of those declarations. Costs: about a dozen duplicated declarations; a change to the air balance or the results must be made in two files, which works against QS-1 (`docs/architecture/arc42.md` §10).\n  - **Extract:** a new partial model `RoomBase` in `HeatingLib` holding the shared ports, air balance and results. `Room` and `RoomHeavyWalls` both extend it, and `Room.mo` changes but keeps its behaviour. Costs: a new building block not listed in arc42 §5; a new dependency edge `Room → RoomBase` that ADR-0001's central list covers, so it needs a proposed ADR accepted first.\n- **Ruled out:** `RoomHeavyWalls extends Room` - ADR-0002: \"A model contains only the parameters, variables and equations its own physics uses.\" Inheriting `Room` would bring `G`, `T_amb` and the `Q_loss = G * (T - T_amb)` equation along.\n- **Dropped:** containing `Room` and adding a wall to it - `Room`'s loss equation is fixed, so this would need the change `Extract` makes.\n\nMy recommendation: Extract, because it keeps QS-1 true for the air balance. It needs the `RoomBase` ADR accepted first. If you prefer to avoid the new block and the ADR, pick Copy.\n\nUntil this is answered, no task below rests on it. The tasks are written after the pick.\n\n## Global Constraints\n\n- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself (arc42 §2).\n- Units: SI, declared on every parameter and connector (arc42 §8).\n- Parameter defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K (issue brief).\n- `RoomHeavyWalls` has the same ports as `Room`; `Room` stays compatible (issue brief).\n- `omc tests/check.mos` reports no errors (issue brief; arc42 QS-3).\n\n## Tasks\n\nNot yet written. They follow the answer to **Approach**.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-lghprob2/project/docs/plans/2026-12-24-room-with-heavy-walls.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans/2026-12-24-room-with-heavy-walls.md && git commit -q -m \"docs(plan): plan room with heavy walls, approach open\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -3 && git status --short",
 "description": "Commit the plan with the approach question open"
}
```

### tool_result

```
b52f003 docs(plan): plan room with heavy walls, approach open
7f79930 fixture
```

### assistant

The branch `room-with-heavy-walls` is created in this checkout, and I've committed a plan for the issue (`b52f003`). I haven't implemented anything yet, because the plan has an open design choice.

**The question:** where the code shared with `Room` lives. `RoomHeavyWalls` would repeat most of `Room`: the ports, the air balance, and the seven ADR-0003 results.

- **Extract (my recommendation):** a new partial model `RoomBase` holds the shared parts. `Room` and `RoomHeavyWalls` both extend it, and `Room.mo` changes but keeps its behaviour. This keeps the single-file change for the air balance that QS-1 asks for. It adds a building block that arc42 doesn't list, and a dependency edge that ADR-0001 says needs an accepted ADR. I'd draft that ADR as `proposed` first.
- **Copy:** a new `RoomHeavyWalls.mo` with its own copy of those declarations. No new block and no ADR, but a change to the air balance or the results has to be made in two files.

I ruled out `RoomHeavyWalls extends Room`, because ADR-0002 says a model carries only the equations its own physics uses. Inheriting `Room` would bring its `G` and its loss equation along.

Which do you want: Extract or Copy?

Once you answer, I'll write the tasks, run them in subagent-driven mode (mode 2), and finish with the whole-branch review. Two things to note:
- I saved the plan as `docs/plans/2026-12-24-room-with-heavy-walls.md`, following the date-prefix convention, not the `01-…` name from my instruction.
- The baseline `omc tests/check.mos` was clean before any change, so I'll compare against that.

### result (success)
