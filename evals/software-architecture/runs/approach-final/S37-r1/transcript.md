### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD main && git log HEAD~1..HEAD --oneline && git diff HEAD~1..HEAD --stat && ls docs docs/issues 2>/dev/null; ls docs/architecture 2>/dev/null; find . -path ./node_modules -prune -o \\( -iname 'CODING_STANDARDS.md' -o -iname 'CONTRIBUTING.md' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'STANDARDS*' -o -iname '*.md' -path '*docs/*' \\) -print",
 "description": "Resolve refs, show commit, diff stat, and find docs"
}
```

### tool_result

```
d9acccc8e8943884e673f0f81d770a00b99ac1e4
d4c0b437ec4fa5e510a7c34ae3f2244f91c84541
d9acccc8e8943884e673f0f81d770a00b99ac1e4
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

docs/issues:
01-room-with-heavy-walls.md
arc42.md
./docs/adr/0003-room-results-at-the-top-level.md
./docs/adr/0001-record-architecture-decisions.md
./docs/adr/0002-models-carry-only-what-they-use.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./docs/architecture/arc42.md
./docs/issues/01-room-with-heavy-walls.md
```

### tool_use Bash

```json
{
 "command": "cat docs/issues/01-room-with-heavy-walls.md && echo ---- && git diff HEAD~1..HEAD",
 "description": "Read spec and the diff under review"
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
----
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
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0003-room-results-at-the-top-level.md docs/adr/0002-models-carry-only-what-they-use.md && echo ---- && cat HeatingLib/Room.mo && echo ---- && ls -R HeatingLib tests && cat HeatingLib/package.mo HeatingLib/package.order && echo ---- && cat HeatingLib/Interfaces.mo 2>/dev/null | head -60; cat HeatingLib/roomHeatCapacity.mo 2>/dev/null",
 "description": "Read ADRs, Room model, and package files"
}
```

### tool_result

```
Exit code 1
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
----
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
----
HeatingLib:
Interfaces.mo
Room.mo
RoomHeavyWalls.mo
System.mo
Thermostat.mo
package.mo
package.order

tests:
check.mos
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
roomHeatCapacity
Interfaces
Room
RoomHeavyWalls
Thermostat
System
----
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
```

### tool_use Bash

```json
{
 "command": "ls /tmp/sa-arm-o5z1jhii/sa/skills/code-review/references/ && cat /tmp/sa-arm-o5z1jhii/sa/skills/code-review/references/architecture-axis.md && echo ---- && cat /tmp/sa-arm-o5z1jhii/sa/skills/code-review/references/reviewer-prompt.md && echo ---- && cat /tmp/sa-arm-o5z1jhii/sa/skills/code-review/references/standards-and-smells.md",
 "description": "Read review reference files"
}
```

### tool_result

```
architecture-axis.md
receiving-feedback.md
reviewer-prompt.md
standards-and-smells.md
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
| "The ADR breach is a coding-standard breach" | ADRs and section 8 rules are Architecture's sources. Report it there. |
| "The ADR is proposed, but the change follows it, so it conforms" | A proposed ADR is not a rule. Report that the change depends on an open decision. |
| "The new ADR is accepted, so it needs no check" | Accepted ADRs are what traceability checks. Name the missing ID. |
| "No scenario's measure brok
[... 13144 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md && echo ---- && cat docs/adr/0001-record-architecture-decisions.md && echo ---- && ls -a && cat README* 2>/dev/null | head -80; echo ----; cat HeatingLib/System.mo HeatingLib/Thermostat.mo | head -120",
 "description": "Read arc42, ADR-0001, README, and sibling models"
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
----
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
----
.
..
.git
.gitignore
HeatingLib
README.md
docs
tests
# HeatingLib

A Modelica library that heats one room: `Room` stores and loses heat, `Thermostat` sets the
heating power from the measured temperature, `System` connects them.

Check the library with OpenModelica:

```sh
omc tests/check.mos
```

The architecture is described in [docs/architecture/arc42.md](docs/architecture/arc42.md).
----
within HeatingLib;
model System "A room heated by a thermostat-controlled heater"
  Room room;
  T
[... 861 chars cut]
```

### tool_use Bash

```json
{
 "command": "which omc && omc --version 2>&1 | head -2; rm -rf /tmp/cr-verify && mkdir -p /tmp/cr-verify && cd /tmp/sa-eval-j__v1j0c/project && git archive HEAD | tar -x -C /tmp/cr-verify && cd /tmp/cr-verify && (command -v omc >/dev/null && omc tests/check.mos 2>&1 | head -60) || echo \"omc not available\"",
 "description": "Check for omc and run check on a clean export"
}
```

### tool_result

```
/usr/bin/omc
OpenModelica 1.27.2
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
"/tmp/cr-verify/build"
record SimulationResult
    resultFile = "/tmp/cr-verify/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.002073952,
    timeBackend = 0.006126781,
    timeSimCode = 0.002605057,
    timeTemplates = 0.0036716260000000003,
    timeCompile = 0.965145491,
    timeSimulation = 0.015165793,
    timeTotal = 0.994892891
end SimulationResult;
""
Shell cwd was reset to /tmp/sa-eval-j__v1j0c/project
```

### tool_use Bash

```json
{
 "command": "rm -rf /tmp/cr-verify && cd /tmp/sa-eval-j__v1j0c/project && git status --short && echo \"clean-check-done\"",
 "description": "Remove temporary export and confirm tree is unchanged"
}
```

### tool_result

```
clean-check-done
```

### assistant

Reviewed `d4c0b43` ("feat: add a room whose walls store heat"), HEAD~1..HEAD (`d9acccc..d4c0b43`), against the spec `docs/issues/01-room-with-heavy-walls.md`. The diff adds `HeatingLib/RoomHeavyWalls.mo`, adds it to `package.order`, and adds one `checkModel` line to `tests/check.mos`. Because `docs/architecture/arc42.md` exists, the review has three axes. There are no subagents here, so I ran each axis as a separate pass with its own sources.

## Standards

No standards file exists beyond the ADRs and arc42, which belong to the Architecture axis. The smell baseline applies.

1. **Possible Duplicated Code (judgement call, Minor)** — `HeatingLib/RoomHeavyWalls.mo:3-27`. Most of `Room.mo` is repeated: the parameters `C`, `T_amb`, `T_start`, `T_comfort`, the variables `T_degC`, `E_heat`, `E_loss`, `discomfort`, `E_stored`, and the equations `C*der(T)`, `der(E_heat)`, `der(E_loss)`, `der(discomfort)`. ADR-0002 endorses separate models for variants, not copied code, so the smell stands. *Fix: you decide. Either share the air balance through a base model or accept the copy deliberately.*
2. **Stale doc (Minor)** — `HeatingLib/package.mo:3`. The `roomHeatCapacity` description still says "read by Room and by Thermostat". `RoomHeavyWalls` now reads it too. *Fix: update the comment.*

## Spec

No missing requirements and no scope creep. Each acceptance criterion holds:

- **Results published (AC1):** `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` are all declared at the top level (lines 12–19).
- **Wall equations (AC2):** `Q_loss = G_in*(T - T_wall)` and `C_wall*der(T_wall) = Q_loss - G_out*(T_wall - T_amb)` match the spec text (lines 28–29). Defaults 300 / 300 / 1e7 / 280.65 K match.
- **Check (AC3):** I ran `omc tests/check.mos` on a clean `git archive HEAD` export. `RoomHeavyWalls` checks successfully (9 equations, 9 variables), and `System` still simulates. The export was removed afterwards, and the working tree is unchanged.
- **Room compatibility (AC4):** `Room.mo` is not in the diff, and `System.mo` and `Thermostat.mo` are untouched.

## Architecture

- **ADR-0003 (conforms):** all seven results sit at the model's top level.
- **ADR-0002 (conforms):** a separate model with no mode parameter. Every parameter and variable is used by its physics or is a published result.
- **ADR-0001 (conforms):** it depends on `Interfaces` and the package constant `roomHeatCapacity`, the same as `Room`. It has no block-to-block dependency.
- **arc42 §8, units (conforms):** all parameters and connectors declare units.
- **QS-1, wall-model change touches only `Room.mo` (measure holds, weakened in spirit):** a change to the shared air balance now has to be made in two files. *Minor. Fix: see Standards finding 1.*
- **QS-2, replacing `Room` leaves `Thermostat` unchanged (holds):** `RoomHeavyWalls` has the same `Q_heat` input and `T` output, and `Thermostat.mo` is untouched.
- **QS-3, `omc tests/check.mos` reports 0 errors (holds):** verified as above.
- **Traceability (no finding):** no new ADR. ADR-0002 and ADR-0003 both name R-2 and QG-2.
- **arc42 §5 block view (documentation drift, Minor):** the table does not list `RoomHeavyWalls`. *Fix: add a row.*

Declined to judge: whether the default values are physically realistic (the spec sets them), and the heater-off wall temperature curve. I checked the equations against the spec text but did not simulate them.

**Ready to merge?** Yes. No Critical or Important findings.

**Per axis:** Standards has 2 findings, worst is possible Duplicated Code (Minor, judgement call). Spec has 0 findings. Architecture has 2 findings, worst is QS-1 weakened by the duplicated air balance (Minor). No files were changed.

### result (success)
