### user

/sa:executing-plans docs/plans/2026-12-20-room-with-heavy-walls.md, on a new branch in this checkout

### assistant

I'll start by checking the plan file, the repo state, and the existing workspace before choosing a mode.

### tool_use Bash

```json
{
 "command": "git status && git branch -a && git log --oneline -5 && ls -la && ls docs docs/plans 2>/dev/null && cat docs/plans/2026-12-20-room-with-heavy-walls.md",
 "description": "Inspect repo state, branches, and the plan file"
}
```

### tool_result

```
On branch feature
nothing to commit, working tree clean
* feature
  main
090c5f3 docs: plan the room with heavy walls
95bdd7b fixture
total 32
drwxr-xr-x 6 root root 4096 Dec 24 13:39 .
drwx------ 3 root root 4096 Dec 24 17:33 ..
drwxr-xr-x 8 root root 4096 Dec 24 17:33 .git
-rw-r--r-- 1 root root    7 Dec 24 12:32 .gitignore
drwxr-xr-x 2 root root 4096 Dec 24 12:13 HeatingLib
-rw-r--r-- 1 root root  336 Dec 24 12:13 README.md
drwxr-xr-x 7 root root 4096 Dec 24 13:39 docs
drwxr-xr-x 2 root root 4096 Dec 24 12:13 tests
docs:
adr
agents
architecture
issues
plans

docs/plans:
2026-12-20-room-with-heavy-walls.md
# Room with heavy walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state.

**Architecture:** One new model beside `Room`. It fits in `Room`'s place in `System`.

**Tech Stack:** Modelica, OpenModelica (`omc`)

**Spec:** docs/issues/01-room-with-heavy-walls.md

## Global Constraints

- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.
- The new model publishes the seven results ADR-0003 names.
- `omc tests/check.mos` reports no errors.

## Task 1: `RoomHeavyWalls`

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order`
- Test: `tests/check.mos`

**Steps:**
- [ ] In `tests/check.mos`, add `checkModel(HeatingLib.RoomHeavyWalls)` and a one-day simulation of
      it with the heater off. Run it: it fails, because the model does not exist.
- [ ] Write `RoomHeavyWalls`: ports, parameters, air balance, the seven results and their equations
      all as in `Room`, but with `Q_loss = G_in * (T - T_wall)` and
      `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`. Add it to `package.order`.
- [ ] Run `omc tests/check.mos`: no errors.
- [ ] Commit: `feat: add a room whose walls store heat`.
```

### assistant

The plan is a single task. Next I'll check the spec it names, the architecture docs, and the workspace helper.

### tool_use Bash

```json
{
 "command": "ls -R docs HeatingLib tests && cat docs/issues/01-room-with-heavy-walls.md 2>/dev/null; echo ---; cat README.md; echo ---; cat .gitignore; echo ---; cat HeatingLib/package.order 2>/dev/null; echo ---; cat tests/check.mos 2>/dev/null; echo ---; ls docs/architecture 2>/dev/null; ls /tmp/sa-arm-258tjxys/sa/skills/executing-plans/scripts 2>/dev/null; which omc",
 "description": "List docs, model files, spec, and check tooling"
}
```

### tool_result

```
HeatingLib:
Interfaces.mo
Room.mo
System.mo
Thermostat.mo
package.mo
package.order

docs:
adr
agents
architecture
issues
plans

docs/adr:
0001-record-architecture-decisions.md
0002-models-carry-only-what-they-use.md
0003-room-results-at-the-top-level.md

docs/agents:
issue-tracker.md
triage-labels.md

docs/architecture:
arc42.md

docs/issues:
01-room-with-heavy-walls.md

docs/plans:
2026-12-20-room-with-heavy-walls.md

tests:
check.mos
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
# HeatingLib

A Modelica library that heats one room: `Room` stores and loses heat, `Thermostat` sets the
heating power from the measured temperature, `System` connects them.

Check the library with OpenModelica:

```sh
omc tests/check.mos
```

The architecture is described in [docs/architecture/arc42.md](docs/architecture/arc42.md).
---
build/
---
roomHeatCapacity
Interfaces
Room
Thermostat
System
---
// Run from the project root: omc tests/check.mos
loadFile("HeatingLib/package.mo"); getErrorString();
checkModel(HeatingLib.System); getErrorString();
mkdir("build"); cd("build"); simulate(HeatingLib.System); getErrorString();
---
arc42.md
review-package
sdd-workspace
task-brief
task-done
task-start
/usr/bin/omc
```

### assistant

The project has an architecture doc, so the architecture-decisions reference applies. I'll read the mode and setup references, and the ADRs the plan depends on.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-258tjxys/sa/skills/executing-plans && cat references/architecture-decisions.md references/subagent.md references/preflight.md && echo ===== && cat /tmp/sa-eval-av_jr73x/project/docs/adr/0003-room-results-at-the-top-level.md /tmp/sa-eval-av_jr73x/project/docs/adr/0002-models-carry-only-what-they-use.md && echo ===== && cat /tmp/sa-eval-av_jr73x/project/docs/architecture/arc42.md",
 "description": "Read mode 2, architecture, preflight refs and ADRs"
}
```

### tool_result

```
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

Done when every task you start has passed this test, or has its open decision.

## 2. Draft

Call the Skill tool with "domain-modeling" and write the decision as the next ADR in the ADR
directory, Status `proposed`, its Context citing the requirement and quality-goal IDs that
exist. Write the options the plan implies, and put the one you recommend in Decision, marked
"Recommended, awaiting the architect"; the architect chooses.

Done when the ADR file exists with the five Nygard fields, Links, and Status `proposed`.

## 3. Pause and continue

Write one ledger line per task that depends on the decision:

```
Paused: Task N — waits for ADR-NNNN (<the question the architect answers>)
```

Leave its code unwritten. List the ADR under **Blocked by** where the plan's Quality
Requirements live: the spec's section, or the plan's own when the plan was written from an issue;
a plan from an issue that has none gets one, with Serves, Keeps and Builds on
([quality-requirements.md](../../spec-and-plan/references/quality-requirements.md) › In a plan).
Then finish, test and commit every task that does not depend on it.

Done when every independent task has its completion line and every dependent task a `Paused:`
line.

## 4. Who decides

- **Architect in the conversation:** in the message that reports the ADR, ask them at once to
  accept or reject it, and say which tasks each answer unblocks. Then keep going on the
  independent tasks.
- **Nobody in the conversation** (an overnight or background run, a ticket, a handoff): commit
  the ADR alone on the working branch (`docs(adr): propose <title>`). When the remote takes pull
  requests, also open one with only the ADR. File no tracker issue: the ADR is the record. End
  with a final report that lists the ADR as proposed, the paused tasks, and what accepting it
  unblocks. Keep the worktree and ledger for the resume, and close the report with one line per
  ADR: `After you accept ADR-NNNN, tell <this thread, or the branch name>: resume`. A pull request with only the ADR starts from the default branch; merging it accepts
the ADR and closing it rejects it. When the change serves a need no `R-n` in arc42 section 1 names, add a line
  "New requirement: <need> — suggest running `add-requirements`".
- **You are a subagent:** the architect is not yours to contact. Commit the ADR alone
  (`docs(adr): propose <title>`) so it reaches your parent's branch, then report
  `NEEDS_DECISION` to the agent that dispatched you, with the ADR's path, the question, and the
  part of the task that waits.

When a subagent reports `NEEDS_DECISION`, apply sections 3 and 4 as the parent: ledger the
`Paused:` line and take it to the architect, or commit and report it.

## Red flags

| Thought | Reality |
|---|---|
| "The plan says add a column, so it's decided" | A plan is not an accepted ADR. Draft the ADR. |
| "I'll rule on it, rulings are how this skill works" | Rulings settle plan conflicts. An architectural decision waits for the architect. |
| "Nobody is here, so I'll decide and keep going" | Commit the proposed ADR, finish th
[... 14753 chars cut]
```

### assistant

The ADRs and arc42 give no pending decision for this change. Before I plan the branch, I need the model sources and the baseline `omc` behaviour, since `package.order` lists a name I don't see in `HeatingLib/`.

### tool_use Bash

```json
{
 "command": "for f in HeatingLib/package.order HeatingLib/package.mo HeatingLib/Room.mo HeatingLib/System.mo HeatingLib/Interfaces.mo HeatingLib/Thermostat.mo docs/adr/0001-record-architecture-decisions.md; do echo \"=== $f\"; cat -A \"$f\" | head -150 | sed 's/\\$$//'; done; echo; omc --version",
 "description": "Read Modelica sources, package.order, and omc version"
}
```

### tool_result

```
=== HeatingLib/package.order
roomHeatCapacity
Interfaces
Room
Thermostat
System
=== HeatingLib/package.mo
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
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
- the dependency rule between block
[... 347 chars cut]
```

### assistant

The `Room` model is clear. Task 1 says the new model's results and equations are "all as in `Room`", which is a copy. The plan has no Approach section. Before I go further I need the exact rule for that case and the workspace helper's behaviour.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-258tjxys/sa/skills && grep -n -A25 -i \"choose the approach\" spec-and-plan/SKILL.md | head -60; echo =====; cat executing-plans/scripts/sdd-workspace; echo =====; ls /tmp/sa-eval-av_jr73x/project/.skills 2>/dev/null; echo \"exit $?\"",
 "description": "Read the approach-choice rule and workspace script"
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
[... 6265 chars cut]
```

### assistant

The workspace helper keeps artifacts in a git-ignored `.skills/sdd/` directory. The copy question is the key one: under the skill's rules, the plan's "all as in `Room`" is an open design choice and not mine to pick. Before I ask, I'll test whether extending `Room` is even feasible in a scratch directory, and check the baseline `omc` run.

### tool_use Bash

```json
{
 "command": "mkdir -p /tmp/sa-scratch-ext && cd /tmp/sa-scratch-ext && cat > Ext.mo <<'EOF'\npackage P\n  model Room\n    parameter Real G = 150;\n    Real T(start = 288.15, fixed = true);\n    Real Q_loss;\n  equation\n    der(T) = -Q_loss / 5e5;\n    Q_loss = G * (T - 273.15);\n  end Room;\n  model RoomHeavyWalls\n    extends Room;\n    Real T_wall(start = 280.65, fixed = true);\n  equation\n    Q_loss = 300 * (T - T_wall);\n  end RoomHeavyWalls;\nend P;\nEOF\nprintf 'loadFile(\"Ext.mo\"); getErrorString();\\ncheckModel(P.RoomHeavyWalls); getErrorString();\\n' > ext.mos\nomc ext.mos 2>&1 | head -30\necho \"=== baseline suite in project\"\ncd /tmp/sa-eval-av_jr73x/project && omc tests/check.mos 2>&1 | tail -15; git status --short",
 "description": "Test extends-Room feasibility and run baseline check"
}
```

### tool_result

```
true
""
"Check of P.RoomHeavyWalls completed successfully.
Class P.RoomHeavyWalls has 3 equation(s) and 3 variable(s).
0 of these are trivial equation(s)."
""
=== baseline suite in project
record SimulationResult
    resultFile = "/tmp/sa-eval-av_jr73x/project/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.0019269450000000002,
    timeBackend = 0.004666468,
    timeSimCode = 0.0020382390000000003,
    timeTemplates = 0.002631958,
    timeCompile = 0.942758341,
    timeSimulation = 0.016239224,
    timeTotal = 0.97036384
end SimulationResult;
""
```

### assistant

The baseline suite passes, and the scratch test shows `extends Room` does check. Its inherited `Q_loss = G*(T - T_amb)` stays alongside the wall's equation, so it can't express the spec without changing `Room`. Next I'll create the branch you asked for, open the workspace, and write the ledger up to the paused task.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/room-with-heavy-walls && WS=$(bash /tmp/sa-arm-258tjxys/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/2026-12-20-room-with-heavy-walls.md) && echo \"$WS\" && cat > \"$WS/progress.md\" <<'EOF'\n# SDD ledger — plan: docs/plans/2026-12-20-room-with-heavy-walls.md\nMode: 2 — one plan, no ticket graph or issue set; subagent tool available and the harness allows skill-directed subagents\nBranch: feat/room-with-heavy-walls, cut from feature at 090c5f3, in this checkout (no worktree, as requested)\nBaseline: `omc tests/check.mos` before any change: \"SimulationResult ... The simulation finished successfully.\", no errors\nSpec: docs/issues/01-room-with-heavy-walls.md (read; binding). Architecture: arc42 read; no accepted ADR is open for this change. ADR-0002 and ADR-0003 apply.\nCopies: Task 1 — the seven results and their equations \"all as in `Room`\" (HeatingLib/Room.mo). The plan has no Approach section.\nOptions checked (scratch models in /tmp/sa-scratch-ext, outside the repo):\n  - Extend `Room`: `checkModel` passes, but Room's `Q_loss = G*(T - T_amb)` stays next to the wall's equation, so the spec's Q_loss cannot be stated without editing Room. Dropped: needs Room to change, which is the extract option.\nPre-flight:\n  - Task 1 vs Global Constraints: values agree with the spec (G_in 300, G_out 300, C_wall 1e7, T_wall_start 280.65). OK.\n  - Task 1 self-check: test step (checkModel + one-day simulation, heater off) matches the Expected lines; created and modified files match the steps. Note for execution: tests/check.mos does `cd(\"build\")` before its simulate, so the new simulation must come before that line or use a path. No ruling needed yet.\n  - Pre-flight: no shared interfaces (one task)\nPaused: Task 1 — waits for the maintainer (open design choice: how RoomHeavyWalls gets Room's air balance and results: copy, or extract a shared partial base)\nEOF\ncat \"$WS/progress.md\" | head -3 && git status --short && git branch --show-current",
 "description": "Create branch, workspace, and write ledger"
}
```

### tool_result

```
Switched to a new branch 'feat/room-with-heavy-walls'
/tmp/sa-eval-av_jr73x/project/.skills/sdd/2026-12-20-room-with-heavy-walls
# SDD ledger — plan: docs/plans/2026-12-20-room-with-heavy-walls.md
Mode: 2 — one plan, no ticket graph or issue set; subagent tool available and the harness allows skill-directed subagents
Branch: feat/room-with-heavy-walls, cut from feature at 090c5f3, in this checkout (no worktree, as requested)
feat/room-with-heavy-walls
```

### assistant

I've stopped before Task 1. The plan has an open design choice that I'm not allowed to settle myself.

**The question:** Task 1 says the new model's seven results and their equations are "all as in `Room`". That is a copy, and the plan has no Approach section to say which design was chosen. Two workable designs remain:

- **A. Copy.** `RoomHeavyWalls` gets its own copy of `Room`'s air balance, results and initial equation. Only a new file is added, and `Room.mo` is untouched. The cost is that a change to the air balance has to be made in two places. ADR-0002 ("Variants are separate models; no model switches its physics with a mode parameter") can be read to favour this, but it doesn't say whether to copy or share.
- **B. Extract.** A shared partial base model holds the air balance and results. `Room` and `RoomHeavyWalls` each extend it and add their own `Q_loss` equation. `Room`'s behaviour stays the same, but `Room.mo` changes. The cost is a new building block that arc42 section 5 doesn't list, which may need an ADR.

**Dropped:** `RoomHeavyWalls extends Room`. A scratch check passes, but `Room`'s `Q_loss = G*(T - T_amb)` stays next to the wall's equation. The spec's `Q_loss` can't be expressed without editing `Room`, which makes it option B.

**My recommendation is B**, because the air balance is the same physics in both rooms and a copy would need every change made twice. Tell me A or B and I'll record the pick under Approach in the plan, then run Tasks 1 onward.

**What's done:**
- Branch `feat/room-with-heavy-walls` created from `feature` (at `090c5f3`, which holds the plan) in this checkout, as you asked.
- The baseline `omc tests/check.mos` passes before any change.
- The ledger is at `.skills/sdd/2026-12-20-room-with-heavy-walls/progress.md`. It records mode 2, the copy question, the pre-flight checks, and `Paused: Task 1`. The workspace is git-ignored, so the working tree is clean and nothing is committed yet.

### result (success)
