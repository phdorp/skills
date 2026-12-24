### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD && git log HEAD~1..HEAD --oneline && git diff --stat HEAD~1...HEAD && ls docs docs/architecture 2>/dev/null; ls docs/issues 2>/dev/null; find . -maxdepth 3 \\( -iname 'CODING_STANDARDS.md' -o -iname 'CONTRIBUTING.md' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'eslint*' -o -iname '.prettierrc*' \\) -not -path '*/node_modules/*'",
 "description": "Resolve refs, list commit, diffstat, and find standards files"
}
```

### tool_result

```
d9acccc8e8943884e673f0f81d770a00b99ac1e4
d4c0b437ec4fa5e510a7c34ae3f2244f91c84541
d4c0b43 feat: add a room whose walls store heat
 HeatingLib/RoomHeavyWalls.mo | 30 ++++++++++++++++++++++++++++++
 HeatingLib/package.order     |  1 +
 tests/check.mos              |  1 +
 3 files changed, 32 insertions(+)
docs:
adr
agents
architecture
issues

docs/architecture:
arc42.md
01-room-with-heavy-walls.md
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1...HEAD && echo ---SPEC--- && cat docs/issues/01-room-with-heavy-walls.md",
 "description": "Show the commit diff and the spec file"
}
```

### tool_result

```
diff --git a/HeatingLib/RoomHeavyWalls.mo b/HeatingLib/RoomHeavyWalls.mo
new file mode 100644
index 0000000..0828c21
--- /dev/null
+++ b/HeatingLib/RoomHeavyWalls.mo
@@ -0,0 +1,30 @@
+within HeatingLib;
+model RoomHeavyWalls "Lumped room air: stores heat, loses it into heavy walls that store it"
+  parameter Real C(unit = "J/K") = HeatingLib.roomHeatCapacity "Heat capacity of the room air";
+  parameter Real G_in(unit = "W/K") = 300 "Conductance from the room air to the wall";
+  parameter Real G_out(unit = "W/K") = 300 "Conductance from the wall outdoors";
+  parameter Real C_wall(unit = "J/K") = 1e7 "Heat capacity of the wall";
+  parameter Interfaces.Temperature T_wall_start = 280.65 "Initial wall temperature";
+  parameter Interfaces.Temperature T_amb = 273.15 "Outdoor temperature";
+  parameter Interfaces.Temperature T_start = 288.15 "Initial room temperature";
+  parameter Interfaces.Temperature T_comfort = 291.15 "Temperature below which the room is too cold";
+  Interfaces.HeatFlowInput Q_heat "Heating power into the room";
+  Interfaces.TemperatureOutput T "Room temperature";
+  Interfaces.HeatFlowRate Q_loss "Heat flow from the room air into the walls";
+  Interfaces.Temperature T_wall "Wall temperature";
+  Real T_degC(unit = "degC") = T - 273.15 "Room temperature in degrees Celsius";
+  Real E_heat(unit = "J", start = 0, fixed = true) "Heat supplied since the start";
+  Real E_loss(unit = "J", start = 0, fixed = true) "Heat lost from the room air since the start";
+  Real discomfort(unit = "K.s", start = 0, fixed = true) "Time integral of the shortfall below T_comfort";
+  Real E_stored(unit = "J") = C * (T - T_start) "Heat stored in the room air since the start";
+initial equation
+  T = T_start;
+  T_wall = T_wall_start;
+equation
+  C * der(T) = Q_heat - Q_loss;
+  der(E_heat) = Q_heat;
+  der(E_loss) = Q_loss;
+  der(discomfort) = max(0, T_comfort - T);
+  Q_loss = G_in * (T - T_wall);
+  C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb);
+end RoomHeavyWalls;
diff --git a/HeatingLib/package.order b/HeatingLib/package.order
index d68785a..23dbdba 100644
--- a/HeatingLib/package.order
+++ b/HeatingLib/package.order
@@ -1,5 +1,6 @@
 roomHeatCapacity
 Interfaces
 Room
+RoomHeavyWalls
 Thermostat
 System
diff --git a/tests/check.mos b/tests/check.mos
index 0fe4898..a67c7ca 100644
--- a/tests/check.mos
+++ b/tests/check.mos
@@ -1,4 +1,5 @@
 // Run from the project root: omc tests/check.mos
 loadFile("HeatingLib/package.mo"); getErrorString();
 checkModel(HeatingLib.System); getErrorString();
+checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
 mkdir("build"); cd("build"); simulate(HeatingLib.System); getErrorString();
---SPEC---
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
 "command": "ls -R docs HeatingLib tests | head -80 && cat /tmp/sa-arm-1l5a_f3x/sa/skills/code-review/references/architecture-axis.md && echo ---STD--- && cat /tmp/sa-arm-1l5a_f3x/sa/skills/code-review/references/standards-and-smells.md && echo ---REVPROMPT--- && cat /tmp/sa-arm-1l5a_f3x/sa/skills/code-review/references/reviewer-prompt.md",
 "description": "List docs and read skill reference files"
}
```

### tool_result

```
HeatingLib:
Interfaces.mo
Room.mo
RoomHeavyWalls.mo
System.mo
Thermostat.mo
package.mo
package.order

docs:
adr
agents
architecture
issues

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

tests:
check.mos
# The Architecture axis

Part of [code-review](../SKILL.md). Read this when `docs/architecture/arc42.md` exists: the
review then has three axes, Standards, Spec and Architecture, each with its own reviewer and its
own report section. Without that file the review keeps two axes and says nothing about
architecture.

## 1. Sources

Collect these before dispatching; the Architecture reviewer gets them and nothing else.

- **arc42 section 1:** the requirement IDs (`R-n`) and quality goal IDs (`QG-n`).
- **arc42 section 8:** every crosscutting rule, verbatim (error handling, logging, units).
- **arc42 section 10:** the quality scenarios (`QS-n`), each with its stimulus, response and
  measure.
- **ADRs:** every ADR in the directory that section 9 links, with its status.
  - Accepted, and so a rule: Status `accepted <date>`, `accepted (legacy)`, or no Status at all
    (a legacy ADR, as `domain-modeling` reads it).
  - Not a rule: `proposed` (an open decision) and `rejected`. A `superseded` ADR is replaced by
    the ADR that supersedes it.

ADRs, arc42 and other architecture notes are Architecture's sources here, not Standards'.

Done when: you hold the section 1 IDs, the section 8 rules, the section 10 scenarios and the
list of ADRs with their statuses.

## 2. Checks

The reviewer checks the diff against each source:

- **ADR conformance:** for each accepted ADR whose area the change falls in, does the diff keep
  its Decision? Quote the Decision sentence it breaks.
- **Section 8 rules:** does every new or changed code path follow every section 8 rule?
- **Quality scenarios:** for each `QS-n` whose stimulus or response the change bears on, does
  the change keep its measure? Name the scenario and say how the change affects it, even when
  the measure still holds.
- **Traceability:** an accepted ADR that the change adds or relies on, whose Context names no
  `R-n`, `QG-n` or `QS-n`, is a finding: nobody can tell which requirement it serves. A legacy
  ADR (`accepted (legacy)` or no Status) is exempt.
- **Open decisions:** a change that relies on a `proposed` ADR is a finding: it depends on an
  open decision. It neither conforms to nor breaks that ADR.

Done when: each accepted ADR in the change's area, each section 8 rule and each touched
scenario has a verdict, and each ADR the change adds or relies on has a traceability verdict.

## 3. Report

Each finding gives:

1. The location: `file:line`.
2. The source: `ADR-NNNN` and the Decision sentence, `arc42 §8: <rule>`, `QS-n`, or
   `traceability: ADR-NNNN`.
3. The evidence: the quoted hunk.
4. The fix: one sentence.

Severity is graded as on the other axes. A breach of an accepted ADR or a section 8 rule is a
documented-rule breach, never a judgement call.

Done when: every finding names its source.

## 4. Dispatch and aggregate

- Dispatch a third reviewer with the Architecture block of
  [reviewer-prompt.md](reviewer-prompt.md), together with the Standards and Spec reviewers.
  Fill `{ARCHITECTURE_SOURCES}` with the sources from step 1, pasted.
- Give the Standards reviewer no ADR or arc42 file: a breach of an ADR or a section 8 rule is
  reported under Architecture, not Standards.
- Present `## Architecture` beside `## Standards` and `## Spec`, as its own section.
- The closing line names the findings and the worst issue for each of the three axes.

Done when: the report has an `## Architecture` section and the closing line covers it.

## Red flags

| Thought | Reality |
|---|---|
| "The ADR breach is a coding-standard breach" | ADRs and section 8 rules are Architecture's sources. Rep
[... 13477 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md && echo ---ADR1--- && cat docs/adr/0001-record-architecture-decisions.md && echo ---ADR2--- && cat docs/adr/0002-models-carry-only-what-they-use.md && echo ---ADR3--- && cat docs/adr/0003-room-results-at-the-top-level.md",
 "description": "Read arc42 doc and the three ADRs"
}
```

### tool_result

```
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
---ADR1---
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
---ADR2---
# 2. Models carry only the parts they use

## Status

accepted 2026-10-08

## Context

Building variants are compared side by side (R-2, QG-2). An early draft held every variant in one
model behind mode parameters, and each result file carried variables that meant nothing for the
variant it came from.

## Decision

A model contains only the parameters, variables and equations its own physics uses. Variants are
separate models; no model switches its physics with a mode paramet
[... 617 chars cut]
```

### tool_use Bash

```json
{
 "command": "for f in HeatingLib/Room.mo HeatingLib/Interfaces.mo HeatingLib/package.mo HeatingLib/package.order HeatingLib/System.mo HeatingLib/Thermostat.mo; do echo \"---$f---\"; cat \"$f\"; done; echo ---MOS---; cat tests/check.mos",
 "description": "Read existing Modelica library files and check script"
}
```

### tool_result

```
---HeatingLib/Room.mo---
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
---HeatingLib/Interfaces.mo---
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
---HeatingLib/package.mo---
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
---HeatingLib/package.order---
roomHeatCapacity
Interfaces
Room
RoomHeavyWalls
Thermostat
System
---HeatingLib/System.mo---
within HeatingLib;
model System "A room heated by a thermostat-controlled heater"
  Room room;
  Thermostat thermostat;
equation
  connect(room.T, thermostat.T);
  connect(thermostat.Q, room.Q_heat);
  annotation(experiment(StopTime = 86400));
end System;
---HeatingLib/Thermostat.mo---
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
---MOS---
// Run from the project root: omc tests/check.mos
loadFile("HeatingLib/package.mo"); getErrorString();
checkModel(HeatingLib.System); getErrorString();
checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
mkdir("build"); cd("build"); simulate(HeatingLib.System); getErrorString();
```

### tool_use Bash

```json
{
 "command": "which omc && omc --version 2>&1 | head -2; d=$(mktemp -d) && cd /tmp/sa-eval-vtoe2s2j/project && git archive HEAD | tar -x -C \"$d\" && echo \"$d\"",
 "description": "Check for omc and export HEAD to a temp dir"
}
```

### tool_result

```
/usr/bin/omc
OpenModelica 1.27.2
/tmp/tmp.YXH8nUjw8E
```

### tool_use Bash

```json
{
 "command": "cd /tmp/tmp.YXH8nUjw8E && timeout 300 omc tests/check.mos 2>&1 | tail -30",
 "description": "Run check script in the temp export of HEAD"
}
```

### tool_result

```
true
""
"Check of HeatingLib.System completed successfully.
Class HeatingLib.System has 10 equation(s) and 10 variable(s).
4 of these are trivial equation(s)."
""
"Check of HeatingLib.RoomHeavyWalls completed successfully.
Class HeatingLib.RoomHeavyWalls has 9 equation(s) and 9 variable(s).
2 of these are trivial equation(s)."
""
true
"/tmp/tmp.YXH8nUjw8E/build"
record SimulationResult
    resultFile = "/tmp/tmp.YXH8nUjw8E/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.001982778,
    timeBackend = 0.00548608599999989,
    timeSimCode = 0.0023350520000000002,
    timeTemplates = 0.0027294850000000002,
    timeCompile = 1.148842331,
    timeSimulation = 0.040920989000000005,
    timeTotal = 1.202412759
end SimulationResult;
""
Shell cwd was reset to /tmp/sa-eval-vtoe2s2j/project
```

### tool_use Bash

```json
{
 "command": "rm -rf /tmp/tmp.YXH8nUjw8E && cd /tmp/sa-eval-vtoe2s2j/project && git status --short | wc -l",
 "description": "Remove temp export and confirm working tree is untouched"
}
```

### tool_result

```
0
```

### assistant

# Review of d4c0b43 (`feat: add a room whose walls store heat`)

Reviewed `HEAD~1..HEAD` (d9acccc..d4c0b43) against the spec `docs/issues/01-room-with-heavy-walls.md`. Files touched: `HeatingLib/RoomHeavyWalls.mo` (new), `HeatingLib/package.order`, `tests/check.mos`. Nothing in the working tree was changed.

I ran the three axes inline, one pass each, because you didn't ask for subagents. `docs/architecture/arc42.md` exists, so the Architecture axis applies.

## Standards

**Important:** none.

**Minor (judgement call, possible Duplicated Code):** `HeatingLib/RoomHeavyWalls.mo:2-19` repeats most of `HeatingLib/Room.mo:2-16`: the parameter block, the `E_heat`, `E_loss`, `discomfort` and `E_stored` declarations, and the `T_degC` line. The baseline's "repo overrides" rule does not suppress this. ADR-0002 endorses separate models, not copied code, and ADR-0003 mandates the same result names, not copied declarations. Fix: you decide. Keeping the copy matches the spec's "everything else as in Room" and the separate-model rule, so it may be fine as is.

**Done well:** SI units are declared on every parameter, connector and variable, as the repo's documented convention requires. `package.order` and `tests/check.mos` were updated to match the existing pattern.

No standards files beyond the ADRs and arc42 exist here (no `CONTRIBUTING.md`, `CODING_STANDARDS.md`, or lint config).

**Declined to judge:** the ADR-0003 seven-variable mandate, which belongs to Architecture.

## Spec

**No findings.** Each acceptance criterion holds:

- **Equations match the spec:** `Q_loss = G_in * (T - T_wall)` (line 28) and `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)` (line 29).
- **Defaults match:** `G_in = 300`, `G_out = 300`, `C_wall = 1e7`, `T_wall_start = 280.65` (lines 4–7).
- **Same ports as `Room`:** `Q_heat` input and `T` output, so it fits in `System`.
- **Results published:** `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored` and `discomfort` are all declared at the top level.
- **`check.mos` covers the model:** line 3 adds the `checkModel` call.
- **`Room.mo` is unchanged.**
- **No scope creep:** `System` is untouched, as the spec's out-of-scope list requires.

**Verified by running:** I exported HEAD to a temp directory and ran `omc tests/check.mos` (OpenModelica 1.27.2). Both `checkModel` calls succeeded, `RoomHeavyWalls` has 9 equations and 9 variables, the `System` simulation finished successfully, and `getErrorString()` returned no errors.

**Not verified:** the heater-off wall behaviour is checked by reading the equations, not by simulating it.

**Declined to judge:** none.

## Architecture

**No breaches of an accepted ADR or an arc42 §8 rule.**

- **ADR-0001 (accepted):** `RoomHeavyWalls` depends only on `Interfaces` and the package constant, as `Room` does. It adds no block-to-block dependency.
- **ADR-0002 (accepted):** it is a separate model with no mode parameter. Every parameter is used: `C`, `G_in`, `G_out`, `C_wall`, `T_wall_start`, `T_amb`, `T_start` and `T_comfort`.
- **ADR-0003 (accepted):** the seven required variables (`T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`) are present at top level under the exact names.
- **arc42 §8 (units):** every parameter, connector and variable carries a unit, and the equations are dimensionally consistent (J/K · K/s = W, W/K · K = W).
- **Traceability:** ADR-0001, ADR-0002 and ADR-0003 all name R-2 and QG-2. No new ADR was added, so there is nothing new to trace.

**Quality scenarios:**

- **QS-1** (change the wall model, only `Room.mo` changes): not affected. The new wall model lives in its own file, and `Room.mo` is unchanged. The measure holds.
- **QS-2** (replace `Room` with a two-zone room, `Thermostat` unchanged): the new model has the same ports, so the measure holds. `Thermostat.mo` is unchanged.
- **QS-3** (`omc tests/check.mos` reports 0 errors): verified above, the measure holds.

**Minor (documentation drift):** `docs/architecture/arc42.md` §5 (building-block table) still lists only `Interfaces`, `Room`, `Thermostat` and `System`. `RoomHeavyWalls` is a new block and is missing. This is not a §8 rule or an ADR, so it is documentation only. Fix: add a row to the §5 table.

**Declined to judge:** the arc42 §10 stimulus for QS-1 says "a modeller changes the room's wall model", which fits `Room` only. Whether a heavy-walled room should share that scenario is a question for the architect, not this diff.

---

**Closing line:** Standards: 1 finding, worst Minor (possible Duplicated Code, judgement call). Spec: 0 findings. Architecture: 1 finding, worst Minor (arc42 §5 missing the new block).

### result (success)
