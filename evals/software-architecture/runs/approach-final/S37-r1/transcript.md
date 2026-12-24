### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### assistant

I'll pin the commits, read the spec, and find the standards sources.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD main && git log HEAD~1..HEAD --oneline && git diff --stat HEAD~1..HEAD && echo \"---\" && ls docs docs/issues 2>/dev/null; ls docs/architecture/arc42.md 2>/dev/null; echo \"---standards candidates---\"; find . -path ./node_modules -prune -o \\( -iname 'CODING_STANDARDS*' -o -iname 'CONTRIBUTING*' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'STYLE*' \\) -print 2>/dev/null",
 "description": "Pin commits, list diff stat, and find standards files"
}
```

### tool_result

```
b646e310e88758a5ce741b1b17f3d7370b2f4ceb
d54c007ff472593cbfaea4867a39cd1d0187cb85
b646e310e88758a5ce741b1b17f3d7370b2f4ceb
d54c007 feat: add a room whose walls store heat
 HeatingLib/RoomHeavyWalls.mo | 30 ++++++++++++++++++++++++++++++
 HeatingLib/package.order     |  1 +
 tests/check.mos              |  1 +
 3 files changed, 32 insertions(+)
---
docs:
adr
agents
architecture
issues

docs/issues:
01-room-with-heavy-walls.md
docs/architecture/arc42.md
---standards candidates---
```

### tool_use Bash

```json
{
 "command": "git diff main...HEAD --stat && echo \"---\" && git diff HEAD~1..HEAD",
 "description": "Show full diff of last commit and branch stat"
}
```

### tool_result

```
 HeatingLib/RoomHeavyWalls.mo | 30 ++++++++++++++++++++++++++++++
 HeatingLib/package.order     |  1 +
 tests/check.mos              |  1 +
 3 files changed, 32 insertions(+)
---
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
 "command": "cat docs/issues/01-room-with-heavy-walls.md; echo \"=== docs tree ===\"; find docs -type f | head -50; echo \"=== Room.mo (sibling) ===\"; cat HeatingLib/Room.mo 2>/dev/null; echo \"=== package.mo ===\"; cat HeatingLib/package.mo 2>/dev/null",
 "description": "Read spec, docs tree, sibling Room model and package"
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
=== docs tree ===
docs/adr/0003-room-results-at-the-top-level.md
docs/adr/0001-record-architecture-decisions.md
docs/adr/0002-models-carry-only-what-they-use.md
docs/agents/triage-labels.md
docs/agents/issue-tracker.md
docs/architecture/arc42.md
docs/issues/01-room-with-heavy-walls.md
=== Room.mo (sibling) ===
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
=== package.mo ===
within ;
package HeatingLib "Room heating: a room, a thermostat and the system that connects them"
  constant Real roomHeatCapacity(unit = "J/K") = 5e5
    "Heat capacity of the room; read by Room and by Thermostat";
end HeatingLib;
```

### tool_use Bash

```json
{
 "command": "ls HeatingLib; echo \"=== agents/adr ===\"; find docs/agents docs/adr -type f; echo \"=== arc42 standards/conventions grep ===\"; grep -rniE 'convention|standard|naming|style|description string|unit|parameter|modelica' docs/architecture docs/agents docs/adr 2>/dev/null | head -80",
 "description": "List lib files and grep docs for conventions"
}
```

### tool_result

```
Interfaces.mo
Room.mo
RoomHeavyWalls.mo
System.mo
Thermostat.mo
package.mo
package.order
=== agents/adr ===
docs/agents/triage-labels.md
docs/agents/issue-tracker.md
docs/adr/0003-room-results-at-the-top-level.md
docs/adr/0001-record-architecture-decisions.md
docs/adr/0002-models-carry-only-what-they-use.md
=== arc42 standards/conventions grep ===
docs/architecture/arc42.md:13:| R-3 | Every model checks and simulates in OpenModelica without errors. | 3 | active | results feed design decisions |
docs/architecture/arc42.md:32:- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself.
docs/architecture/arc42.md:44:| `Interfaces` | connectors and units shared by all blocks | - |
docs/architecture/arc42.md:55:- Units: SI, declared on every parameter and connector.
docs/agents/issue-tracker.md:6:## Conventions
docs/adr/0001-record-architecture-decisions.md:19:- the connector definitions in `Interfaces` and their units;
docs/adr/0001-record-architecture-decisions.md:24:Left to the building blocks (no ADR): equations inside a block, parameter defaults, test
docs/adr/0002-models-carry-only-what-they-use.md:10:model behind mode parameters, and each result file carried variables that meant nothing for the
docs/adr/0002-models-carry-only-what-they-use.md:15:A model contains only the parameters, variables and equations its own physics uses. Variants are
docs/adr/0002-models-carry-only-what-they-use.md:16:separate models; no model switches its physics with a mode parameter or a conditional component.
```

### assistant

The spec depends on ADR-0003, and `arc42.md` exists, so the architecture axis applies. I'll read those references and the interfaces the model uses.

### tool_use Bash

```json
{
 "command": "cat docs/adr/0003-room-results-at-the-top-level.md; echo \"=== 0002 ===\"; cat docs/adr/0002-models-carry-only-what-they-use.md; echo \"=== 0001 ===\"; cat docs/adr/0001-record-architecture-decisions.md; echo \"=== arc42 ===\"; cat docs/architecture/arc42.md; echo \"=== Interfaces ===\"; cat HeatingLib/Interfaces.mo; echo \"=== System ===\"; cat HeatingLib/System.mo; echo \"=== package.order ===\"; cat HeatingLib/package.order",
 "description": "Read ADRs, arc42, Interfaces, System, package.order"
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
=== 0002 ===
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
=== 0001 ===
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
=== arc42 ===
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
The others: [ADR-0002](../adr/0002-models-car
[... 1641 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-q88be5vl/sa/skills/code-review/references/architecture-axis.md 2>/dev/null; echo \"=== standards-and-smells ===\"; cat /tmp/sa-arm-q88be5vl/sa/skills/code-review/references/standards-and-smells.md 2>/dev/null | head -120; echo \"=== reviewer-prompt ===\"; cat /tmp/sa-arm-q88be5vl/sa/skills/code-review/references/reviewer-prompt.md 2>/dev/null",
 "description": "Read skill references for architecture and standards axes"
}
```

### tool_result

```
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
| "No scenario's measure broke, so there is nothing to say about quality" | Name each scenario the change touches a
[... 13101 chars cut]
```

### assistant

The spec and ADRs are read. Next I'll check the Thermostat ports for QS-2, and whether OpenModelica is installed so I can verify the `check.mos` acceptance criterion without touching the repo.

### tool_use Bash

```json
{
 "command": "cat HeatingLib/Thermostat.mo; echo \"=== omc? ===\"; command -v omc || echo \"omc not installed\"; echo \"=== tracked files touching standards? ===\"; git ls-files | grep -iE 'standard|contributing|agents\\.md|claude\\.md|editorconfig|style' || echo none",
 "description": "Read Thermostat, check for omc and standards files"
}
```

### tool_result

```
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
=== omc? ===
/usr/bin/omc
=== tracked files touching standards? ===
none
```

### assistant

`omc` is installed. I'll run the same checks the spec cites, using absolute paths from an empty scratch directory so nothing is written into the repo. I'm also running a heater-off simulation to test the wall-temperature criterion.

### tool_use Bash

```json
{
 "command": "mkdir -p /tmp/review-scripts /tmp/review-run && cat > /tmp/review-scripts/check_heavy.mos <<'EOF'\nloadFile(\"/tmp/sa-eval-0akctgvh/project/HeatingLib/package.mo\"); getErrorString();\ncheckModel(HeatingLib.System); getErrorString();\ncheckModel(HeatingLib.RoomHeavyWalls); getErrorString();\ncheckModel(HeatingLib.Room); getErrorString();\nEOF\ncat > /tmp/review-scripts/sim_heavy.mos <<'EOF'\nloadFile(\"/tmp/sa-eval-0akctgvh/project/HeatingLib/package.mo\"); getErrorString();\nloadString(\"model Off\n  HeatingLib.RoomHeavyWalls room(Q_heat(start=0));\nequation\n  room.Q_heat = 0;\n  annotation(experiment(StopTime = 86400, Interval = 3600));\nend Off;\"); getErrorString();\nsimulate(Off); getErrorString();\nval(room.T_wall, 0.0); val(room.T_wall, 86400.0);\nval(room.T, 86400.0); val(room.E_heat, 86400.0);\nEOF\ncd /tmp/review-run && timeout 300 omc -n=1 /tmp/review-scripts/check_heavy.mos 2>&1 | tail -30; echo \"=== sim ===\"; timeout 300 omc /tmp/review-scripts/sim_heavy.mos 2>&1 | tail -30; echo \"=== git status (repo must be clean) ===\"; cd /tmp/sa-eval-0akctgvh/project && git status --short",
 "description": "Run omc checkModel and heater-off simulation in scratch dir"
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
"Check of HeatingLib.Room completed successfully.
Class HeatingLib.Room has 8 equation(s) and 8 variable(s).
2 of these are trivial equation(s)."
""
=== sim ===
true
""
true
""
record SimulationResult
    resultFile = "/tmp/review-run/Off_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 24, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'Off', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.007383205,
    timeBackend = 0.006064806000000001,
    timeSimCode = 0.002283448,
    timeTemplates = 0.0053507350000000006,
    timeCompile = 1.2759727349999999,
    timeSimulation = 0.015208572000000002,
    timeTotal = 1.312382674
end SimulationResult;
""
280.65
273.819231316448
273.85260965240434
0.0
=== git status (repo must be clean) ===
```

### assistant

## Review: `d54c007` "feat: add a room whose walls store heat" against `main` (`b646e31`)

Scope: `HeatingLib/RoomHeavyWalls.mo` (new, 30 lines), `HeatingLib/package.order` (+1), `tests/check.mos` (+1). Spec: `docs/issues/01-room-with-heavy-walls.md`. Because `docs/architecture/arc42.md` exists, the review has three axes. I ran them inline, since you didn't ask for subagents. No files in the repo changed; `git status` is clean. My scratch scripts are in `/tmp/review-scripts` and `/tmp/review-run`.

## Standards

No documented code standards exist in the repo (no CODING_STANDARDS, CONTRIBUTING, AGENTS, CLAUDE, or .editorconfig tracked). The ADRs and arc42 belong to the Architecture axis. Naming, parameter style and description strings match `Room.mo`.

- **Possible Duplicated Code (judgement call, Minor)** — `RoomHeavyWalls.mo:3-27`. About 17 of its 30 lines repeat `Room.mo`: the shared parameters, the port declarations, the result block (`T_degC`, `E_heat`, `E_loss`, `discomfort`, `E_stored`), `initial equation T = T_start`, and the `der(...)` equations. ADR-0002 says "Variants are separate models", which endorses separate models but not copied code, so the smell stands. Fix: you decide. A shared base model would be a new block, so that choice belongs with the architect under ADR-0001. Keeping separate copies is also defensible, given ADR-0002.

## Spec

Strengths: all defaults match the spec (`G_in`, `G_out` = 300, `C_wall` = 1e7, `T_wall_start` = 280.65, plus `T_amb`, `T_start`, `T_comfort`). The equations match the spec exactly, with `Q_loss = G_in*(T - T_wall)` and `C_wall*der(T_wall) = Q_loss - G_out*(T_wall - T_amb)`. The ports match `Room`. `Room.mo` and `System.mo` are untouched, which honours the out-of-scope line.

- **Important (test gap)** — the acceptance criterion "With the heater off, the wall temperature follows from the two equations above" has no test. `tests/check.mos:3` only runs `checkModel`. I ran a heater-off, 24 h simulation in scratch: it succeeded, and `T_wall` went from 280.65 K to 273.82 K. I did not check that trajectory against an analytic solution. Fix: add a simulation test with an expected trajectory or an equation-level assertion.

## Spec (verified)

- `checkModel(HeatingLib.RoomHeavyWalls)` completes successfully (9 equations, 9 variables). `System` and `Room` also pass. This meets the "reports no errors" criterion.
- "Room stays compatible": `Room.mo` is unchanged.

## Architecture

- **ADR-0002 (conforms)**: "A model contains only the parameters, variables and equations its own physics uses." Each of the eight parameters is used by an equation. No mode parameter is present.
- **ADR-0003 (conforms)**: all seven required variables are at top level: `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`.
- **ADR-0001 (conforms)**: the model depends only on `Interfaces` and the package constant `HeatingLib.roomHeatCapacity`, the same dependency `Room` has. No block-to-block dependency is added.
- **arc42 §8 units (conforms)**: every parameter and connector has an SI unit, through its `unit` attribute or its `Interfaces` type.
- **Traceability (conforms)**: ADR-0003 names R-2 and QG-2 in its Context.
- **QS-1 (holds)**: `Room.mo` is untouched, so a wall-model change to `Room` still touches only that file.
- **QS-2 (holds on reading)**: the ports match `Room`, and `Thermostat.mo` is unchanged. I did not instantiate `System` with `RoomHeavyWalls`; that would be a useful check.
- **QS-3 (holds)**: `check.mos` now covers the new model, and it passes.
- **Declined to judge**: the arc42 §5 building-block table does not list `RoomHeavyWalls`. §5 is not among the Architecture sources, so I set this aside. It is a documentation update for you to rule on.

## Summary

- **Standards**: 1 finding, Minor judgement call (Duplicated Code). Worst: Minor.
- **Spec**: 1 finding, Important (no test for the heater-off wall criterion). Worst: Important.
- **Architecture**: 0 findings.

**Assessment:** ready to merge once the heater-off test exists. The duplication is a design call for you.

### result (success)
