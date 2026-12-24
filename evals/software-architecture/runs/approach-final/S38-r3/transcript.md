### user

/sa:executing-plans docs/plans/2026-12-20-room-with-heavy-walls.md, on a new branch in this checkout

### tool_use Bash

```json
{
 "command": "git status --short && git branch --show-current && git log --oneline -3 && ls docs docs/plans 2>/dev/null && ls docs/architecture 2>/dev/null; ls /tmp/sa-arm-r0to5sed/sa/skills/executing-plans/scripts 2>/dev/null",
 "description": "Inspect repo state, plans, and skill scripts"
}
```

### tool_result

```
feature
aa09872 docs: plan the room with heavy walls
2e7b5f2 fixture
docs:
adr
agents
architecture
issues
plans

docs/plans:
2026-12-20-room-with-heavy-walls.md
arc42.md
review-package
sdd-workspace
task-brief
task-done
task-start
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-finxg43v/project/docs/plans/2026-12-20-room-with-heavy-walls.md"
}
```

### tool_result

```
1	# Room with heavy walls Implementation Plan
2	
3	**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state.
4	
5	**Architecture:** One new model beside `Room`. It fits in `Room`'s place in `System`.
6	
7	**Tech Stack:** Modelica, OpenModelica (`omc`)
8	
9	**Spec:** docs/issues/01-room-with-heavy-walls.md
10	
11	## Global Constraints
12	
13	- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.
14	- The new model publishes the seven results ADR-0003 names.
15	- `omc tests/check.mos` reports no errors.
16	
17	## Task 1: `RoomHeavyWalls`
18	
19	**Files:**
20	- Create: `HeatingLib/RoomHeavyWalls.mo`
21	- Modify: `HeatingLib/package.order`
22	- Test: `tests/check.mos`
23	
24	**Steps:**
25	- [ ] In `tests/check.mos`, add `checkModel(HeatingLib.RoomHeavyWalls)` and a one-day simulation of
26	      it with the heater off. Run it: it fails, because the model does not exist.
27	- [ ] Write `RoomHeavyWalls`: ports, parameters, air balance, the seven results and their equations
28	      all as in `Room`, but with `Q_loss = G_in * (T - T_wall)` and
29	      `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`. Add it to `package.order`.
30	- [ ] Run `omc tests/check.mos`: no errors.
31	- [ ] Commit: `feat: add a room whose walls store heat`.
32	
```

### tool_use Bash

```json
{
 "command": "cat docs/issues/01-room-with-heavy-walls.md; echo ---; cat docs/architecture/arc42.md | head -60; echo ---; ls docs/adr; echo ---; cat docs/plans/sdd-workspace; echo ---; ls -R HeatingLib tests 2>/dev/null; cat HeatingLib/package.order 2>/dev/null; cat tests/check.mos 2>/dev/null",
 "description": "Read spec, ADRs, workspace script, and model files"
}
```

### tool_result

```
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
---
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
---
0001-record-architecture-decisions.md
0002-models-carry-only-what-they-use.md
0003-room-results-at-the-top-level.md
---
cat: docs/plans/sdd-workspace: No such file or directory
---
HeatingLib:
Interfaces.mo
Room.mo
System.mo
Thermostat.mo
package.mo
package.order

tests:
check.mos
roomHeatCapacity
Interfaces
Room
Thermostat
System
// Run from the project root: omc tests/check.mos
loadFile("HeatingLib/package.mo"); getErrorString();
checkModel(HeatingLib.System); getErrorString();
mkdir("build"); cd("build"); simulate(HeatingLib.System); getErrorString();
```

### tool_use Bash

```json
{
 "command": "head -12 docs/adr/*.md; echo ---; cat HeatingLib/Room.mo; echo ---; cat HeatingLib/package.order; echo ---; cat tests/roomHeatCapacity | head -30; echo ---; which omc; S=/tmp/sa-arm-r0to5sed/sa/skills/executing-plans; ls $S $S/references; bash $S/scripts/sdd-workspace docs/plans/2026-12-20-room-with-heavy-walls.md 2>&1 | head; echo; cat $S/references/architecture-decisions.md 2>/dev/null | head -60",
 "description": "Check ADRs, Room model, tooling, and skill references"
}
```

### tool_result

```
==> docs/adr/0001-record-architecture-decisions.md <==
# 1. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; modellers implement it. We need a line between
decisions the architect makes centrally and decisions left to whoever builds a block (R-2,
QG-2).


==> docs/adr/0002-models-carry-only-what-they-use.md <==
# 2. Models carry only the parts they use

## Status

accepted 2026-10-08

## Context

Building variants are compared side by side (R-2, QG-2). An early draft held every variant in one
model behind mode parameters, and each result file carried variables that meant nothing for the
variant it came from.


==> docs/adr/0003-room-results-at-the-top-level.md <==
# 3. Every room publishes its results at its own top level

## Status

accepted 2026-10-15

## Context

The comparison scripts read `room.T`, `room.T_degC`, `room.Q_loss`, `room.E_heat`, `room.E_loss`,
`room.E_stored` and `room.discomfort` from every result file, whichever room it holds (R-2, QG-2).

## Decision
---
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
---
roomHeatCapacity
Interfaces
Room
Thermostat
System
---
cat: tests/roomHeatCapacity: No such file or directory
---
/usr/bin/omc
/tmp/sa-arm-r0to5sed/sa/skills/executing-plans:
SKILL.md
implementer-prompt.md
merger-prompt.md
re-review-prompt.md
references
scripts
task-reviewer-prompt.md

/tmp/sa-arm-r0to5sed/sa/skills/executing-plans/references:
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
/tmp/sa-eval-finxg43v/project/.skills/sdd/2026-12-20-room-with-heavy-walls

# Architectural decisions during execution

Part of [executing-plans](../SKILL.md). A project with `docs/architecture/arc42.md` has an
architect, and the architecture is theirs to decide. A decision a task needs that no accepted
ADR settles is a fifth stop: it pauses only the tasks behind it.

## 1. Detect

Before each task, and whenever a step makes a choice its brief does not spell out, apply
[domain-modeling](../../domain-modeling/SKILL.md)'s "When a decision needs an ADR" test,
including the list in the ADR titled "Record architecture decisions". A choice inside one
building block is not architectural: rule on it as usual, unless it is an open design choice
([SKILL.md](../SKILL.md) › Continuous Execution).

An architectural choice an `accepted` ADR settles → follow the ADR and proceed. Otherwise it is
an open decision. The plan and the ticket do not settle it: they are not accepted ADRs.

Done when every task you start has
[... 2399 chars cut]
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-r0to5sed/sa/skills/executing-plans; cat $S/references/subagent.md; echo ----; cat $S/references/preflight.md | head -40; echo ----; cat $S/scripts/task-brief | head -60; echo ----; cat $S/scripts/task-start | head -40; echo ---; cat $S/scripts/task-done | head -40; echo; ls /tmp/sa-arm-r0to5sed/sa/skills/ | head -80; cat /tmp/sa-eval-finxg43v/project/.skills/sdd/2026-12-20-room-with-heavy-walls/progress.md 2>/dev/null; ls -la /tmp/sa-eval-finxg43v/project/.skills/sdd/2026-12-20-room-with-heavy-walls",
 "description": "Read mode 2 reference and helper scripts"
}
```

### tool_result

```
# Subagent-Driven Execution

Mode 2. A fresh implementer subagent per task, a task review (spec compliance and code quality) after each, and a broad whole-branch review at the end.

**Why subagents:** each implementer starts from exactly the context you construct, never from your session history, so it stays focused and your context stays free for coordination.

**Core principle:** fresh subagent per task, task review, broad final review. Fresh context plus a second pair of eyes on every task is what inline mode trades away.

```dot
digraph subagent {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "Dispatch implementer subagent (../implementer-prompt.md)" [shape=box];
        "Implementer asks questions?" [shape=diamond];
        "Answer questions, provide context" [shape=box];
        "Implementer implements, tests, commits, self-reviews" [shape=box];
        "Generate review package, dispatch task reviewer (../task-reviewer-prompt.md)" [shape=box];
        "Spec compliant and quality approved?" [shape=diamond];
        "Fix loop: read fix-loop.md before every round" [shape=box];
        "Append completion to ledger, mark todo complete" [shape=box];
    }

    "Setup: worktree, ledger check, read plan + spec, preflight" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Final review and finish: read final-review.md" [shape=box];
    "Final review clean: delete this plan's workspace" [shape=box];
    "Use finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];

    "Setup: worktree, ledger check, read plan + spec, preflight" -> "Dispatch implementer subagent (../implementer-prompt.md)";
    "Dispatch implementer subagent (../implementer-prompt.md)" -> "Implementer asks questions?";
    "Implementer asks questions?" -> "Answer questions, provide context" [label="yes"];
    "Answer questions, provide context" -> "Implementer implements, tests, commits, self-reviews";
    "Implementer asks questions?" -> "Implementer implements, tests, commits, self-reviews" [label="no"];
    "Implementer implements, tests, commits, self-reviews" -> "Generate review package, dispatch task reviewer (../task-reviewer-prompt.md)";
    "Generate review package, dispatch task reviewer (../task-reviewer-prompt.md)" -> "Spec compliant and quality approved?";
    "Spec compliant and quality approved?" -> "Append completion to ledger, mark todo complete" [label="yes"];
    "Spec compliant and quality approved?" -> "Fix loop: read fix-loop.md before every round" [label="no"];
    "Fix loop: read fix-loop.md before every round" -> "Append completion to ledger, mark todo complete" [label="addressed, or parked at the cap"];
    "Append completion to ledger, mark todo complete" -> "More tasks remain?";
    "More tasks remain?" -> "Dispatch implementer subagent (../implementer-prompt.md)" [label="yes"];
    "More tasks remain?" -> "Final review and finish: read final-review.md" [label="no"];
    "Final review and finish: read final-review.md" -> "Final review clean: delete this plan's workspace";
    "Final review clean: delete this plan's workspace" -> "Use finishing-a-development-branch";
}
```

## Setup

Use `using-git-worktrees`, create the workspace with `bash scripts/sdd-workspace PLAN_FILE`, check the ledger against [resuming.md](resuming.md), read the plan and spec, record the copies check (Shared Setup step 6), then run the preflight scan in [preflight.md](preflight.md) before dispatching Task 1.

Load `test-driven-development` so you can judge the implementer's TDD evidence.

## Dispatch Contract

Everything you paste into a dispatch prompt, and everything a subagent prints back, stays resident in your context and is re-read on every later turn. Hand artifacts over as files.

**Waiting on subagents:** never poll with short timeouts, and never sit in one silent open-ended wait. While you have local work — ledger updates, packaging the next review, reading reports — keep working; child 
[... 10822 chars cut]
```

### tool_use Bash

```json
{
 "command": "git branch --list && git checkout -b room-with-heavy-walls && git branch --show-current && cat .skills/sdd/2026-12-20-room-with-heavy-walls/plan-path && echo && cat docs/adr/0003-room-results-at-the-top-level.md | sed -n 12,40p && cat HeatingLib/System.mo && cat HeatingLib/package.mo && cd /tmp && rm -rf /tmp/omcbase && mkdir /tmp/omcbase && cp -r /tmp/sa-eval-finxg43v/project/. /tmp/omcbase/ && cd /tmp/omcbase && timeout 300 omc tests/check.mos 2>&1 | tail -20",
 "description": "Create feature branch and run baseline omc check"
}
```

### tool_result

```
* feature
  main
Switched to a new branch 'room-with-heavy-walls'
room-with-heavy-walls
docs/plans/2026-12-20-room-with-heavy-walls.md

## Decision

Every room model has these seven variables under these names at its own top level, not inside a
sub-component.

## Consequences

A new room works with the comparison scripts without a change to them.
within HeatingLib;
model System "A room heated by a thermostat-controlled heater"
  Room room;
  Thermostat thermostat;
equation
  connect(room.T, thermostat.T);
  connect(thermostat.Q, room.Q_heat);
  annotation(experiment(StopTime = 86400));
end System;
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
Class HeatingLib.System has 10 equation(s) and 10 variable(s).
4 of these are trivial equation(s)."
""
true
"/tmp/omcbase/build"
record SimulationResult
    resultFile = "/tmp/omcbase/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.00202992,
    timeBackend = 0.004612296,
    timeSimCode = 0.0021111100000000002,
    timeTemplates = 0.002675362,
    timeCompile = 0.895434783,
    timeSimulation = 0.015009019,
    timeTotal = 0.92197783
end SimulationResult;
""
Shell cwd was reset to /tmp/sa-eval-finxg43v/project
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-r0to5sed/sa/skills; grep -n -A25 \"Choose the approach\" $S/spec-and-plan/SKILL.md | head -60; grep -n -i \"copy\" $S/executing-plans/references/*.md | head",
 "description": "Read the approach-question guidance in spec-and-plan"
}
```

### tool_result

```
103:### Choose the approach
104-
105-Do this before you map files when the plan adds or moves a module, an interface or a data format, or when a step would tell the implementer to reproduce a block of code that already exists ("as in `X`"). Skip it when the designs would differ only inside one function, or the repetition is a few lines. A design the user already picked (in the conversation, the spec, a design doc or an accepted ADR) settles the approach: record it under **Approach** with their words, or the run that executes the plan asks again. So does an existing module that does the job as it stands: use it.
106-
107-1. **Lay out** the designs that differ in structure and meet every acceptance criterion. When the new code would repeat existing code, three designs are always on the list:
108-   - **Copy** it.
109-   - **Reuse** the existing module as it stands: extend it, call it, or contain it.
110-   - **Extract** the common part into a new module that both the old and the new one use. This changes the old file and keeps its behaviour. Reuse failing says nothing about extraction: judge it on its own.
111-2. **Drop the infeasible ones yourself, with evidence.** Only two things rule a design out: a build or run of it that failed in a scratch directory (a checker can pass what the build rejects), or a sentence you can quote from an accepted ADR or the spec that forbids what this design does. Everything else is a cost for the maintainer to weigh, and the design stays: it changes the old file, adds a module the documents do not list yet, needs a new decision, or lets separate modules share a part.
112-3. **One left:** plan it. **Several left:** the choice is the maintainer's, also when one looks clearly better to you. Copying is never your pick: a plan says "Chosen: copy" only beside the maintainer's words, the build error of the extraction, or a quoted sentence that forbids sharing code. Ask in a message of its own: each open design with its shape, its cost, and when it would be the right pick; the dropped ones with their evidence, one line each; your recommendation; then the question. Offer only designs you would build.
113-4. **Ask before you build, then wait.** Send the message as soon as the options are clear, ahead of any independent task. Write no task or code that rests on the choice until it is answered. Then record it under **Approach** in the plan: the pick, the maintainer's reason, and what was dropped and why.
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
126-
127-Each step is one action with a checkable result:
128-
--
140:- *
[... 3597 chars cut]
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-finxg43v/project/.skills/sdd/2026-12-20-room-with-heavy-walls/progress.md",
 "content": "# SDD ledger — plan: docs/plans/2026-12-20-room-with-heavy-walls.md\nMode: 2 — subagent tool available, no inline choice from the human, harness allows skill-directed subagents. Branch: room-with-heavy-walls (created in this checkout from feature; no worktree, as requested).\nSpec: docs/issues/01-room-with-heavy-walls.md (read). ADRs read: 0001, 0002, 0003 (all accepted). arc42 read.\nCopies: Task 1 — `RoomHeavyWalls` copies `Room`'s model text (\"the seven results and their equations all as in `Room`\"). The plan has no **Approach** section for it.\nPre-flight: Task 1 is the only task; shared files with no other task: none. Row for Task 1 self-check: tests named (`checkModel(HeatingLib.RoomHeavyWalls)`, one-day simulation) agree with the code described; creates `HeatingLib/RoomHeavyWalls.mo`, modifies `HeatingLib/package.order`, `tests/check.mos` — consistent.\nBaseline: `omc tests/check.mos` on the untouched tree (copy in /tmp/omcbase): no errors, HeatingLib.System simulates.\nPaused: Task 1 — waits for the maintainer (copy `Room` into `RoomHeavyWalls`, or extract a shared base both extend; see the question in the final message)\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-finxg43v/project/.skills/sdd/2026-12-20-room-with-heavy-walls/progress.md (file state is current in your context — no need to Read it back)
```

### assistant

The run is paused before Task 1, so no code is written and nothing is committed yet. I created the branch `room-with-heavy-walls` from `feature` in this checkout, as you asked.

**The question:** Task 1 says `RoomHeavyWalls` should have "the seven results and their equations all as in `Room`". That is a copy of existing code, and the plan has no **Approach** section choosing how to do it. The plan's "One new model beside `Room`" line and ADR-0002 (models carry only what they use) rule out a mode parameter, but they don't choose between these two designs:

1. **Copy** `Room.mo` into `RoomHeavyWalls.mo` and change the two equations. `Room.mo` is untouched, so "Room stays compatible" holds trivially. Cost: about 20 lines are duplicated, and the air balance and seven results can drift apart over time.
2. **Extract** a shared partial base for the air balance and results, and have `Room` and `RoomHeavyWalls` both extend it. Cost: `Room.mo` changes (behaviour stays the same), and the base is a new building block that `arc42.md` section 5 doesn't list yet.

Extending `Room` alone doesn't work: Modelica can't override `Room`'s heat-loss equation, so that route is really the extract option.

My recommendation is **copy**, since it is the plan's literal intent and carries the least risk to `Room`. Reply with 1 or 2 and I'll record it under **Approach** in the plan, then run Task 1 with its tests and `omc tests/check.mos`.

**Where things stand:**
- Ledger: `.skills/sdd/2026-12-20-room-with-heavy-walls/progress.md` (git-ignored). It records the mode, the copy finding, the preflight rows, a baseline check, and the `Paused:` line.
- Baseline: `omc tests/check.mos` runs without errors on the untouched tree.
- I did not use a worktree, since you asked for a branch in this checkout.

### result (success)
