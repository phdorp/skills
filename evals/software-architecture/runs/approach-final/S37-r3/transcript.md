### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD main && git log HEAD~1..HEAD --oneline && git diff --stat HEAD~1..HEAD && ls -la && ls docs docs/issues 2>/dev/null; find . -path ./.git -prune -o \\( -iname 'CODING_STANDARDS*' -o -iname 'CONTRIBUTING*' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'STYLE*' \\) -print",
 "description": "Resolve SHAs, list commit, diff stat, and standards files"
}
```

### tool_result

```
7f79930ca94f55eead4ac1bbe2e800aff2957ad1
6463d6da3c80f5d46b05c4e17465c8b87b2dc1cb
7f79930ca94f55eead4ac1bbe2e800aff2957ad1
6463d6d feat: add a room whose walls store heat
 HeatingLib/RoomHeavyWalls.mo | 30 ++++++++++++++++++++++++++++++
 HeatingLib/package.order     |  1 +
 tests/check.mos              |  1 +
 3 files changed, 32 insertions(+)
total 32
drwxr-xr-x 6 root root 4096 Dec 24 12:13 .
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
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-2q5uch02/sa/skills/code-review/references/standards-and-smells.md"
}
```

### tool_result

```
1	# Standards sources and the smell baseline
2	
3	The Standards axis asks whether the diff conforms to how this repo writes code. Two kinds of source answer that: what the repo documents, and a fixed baseline of code smells for what it does not.
4	
5	## 1. Find the documented standards
6	
7	Search the repo for every file that says how code should be written. Typical candidates:
8	
9	- `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `README.md` sections on style.
10	- `docs/` conventions, ADRs, architecture notes, review checklists, `STYLE.md`. When `docs/architecture/arc42.md` exists, ADRs and arc42 belong to the Architecture axis ([architecture-axis.md](architecture-axis.md)), not here.
11	- Linter and formatter configs (`.eslintrc*`, `eslint.config.*`, `ruff.toml`, `pyproject.toml`, `.golangci.yml`, `.rubocop.yml`, `.editorconfig`) — these show what tooling enforces, which you must not re-report.
12	- Language- or area-specific docs (`docs/api-guidelines.md`, `packages/*/README.md`).
13	- Domain vocabulary in `GLOSSARY.md`: a name that contradicts the glossary is a Mysterious Name finding with a documented fix.
14	
15	List the files you found and check they exist in the checkout at `HEAD`. The reviewer has no other way to read them if you only name a path, so either pass their contents or confirm the reviewer can read them in its own checkout.
16	
17	**Skip anything tooling already enforces.** A linter, formatter, or type checker that runs in CI owns those findings. Re-reporting them wastes the reviewer's budget and buries the judgement calls.
18	
19	## 2. Apply the smell baseline
20	
21	On top of whatever the repo documents, always carry this fixed set of Fowler code smells (_Refactoring_, ch. 3). Two rules bind it:
22	
23	- **The repo overrides.** A documented repo standard always wins. Where a repo standard endorses the very thing the baseline would flag, suppress the smell and say nothing. Quote the endorsing sentence to yourself first: a rule that only makes the smell likelier does not endorse it ("every service has its own package" does not endorse copying code between services), so the finding stands. For Duplicated Code, only a sentence about copying or repeating code endorses it. When a plan's **Approach** settles the copy, with the maintainer's words or the evidence that ruled the other designs out, report it as Minor, labelled settled-approach.
24	- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. A documented-standard breach can be hard; a smell cannot.
25	
26	Each smell reads *what it is* → *how to fix*. **(OO)** marks a smell that assumes objects and classes; its entry names the dataflow counterpart (blocks, connections, signals, as in `codebase-design`) where one exists. Match it against the diff:
27	
28	- **Long Method**: a function so long that its parts need comments or names of their own. → extract the parts into named functions.
29	- **Large Class**: a class or module holding many unrelated fields or responsibilities. → split it along its responsibilities.
30	- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
31	- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change, or the change repeats code the repo already has. The diff does not show the original: compare a new file with its nearest existing sibling, and search the repo for a distinctive line of each other large added block. → extract the shared shape, use it from both.
32	- **Feature Envy** (OO): a method that reaches into another object's data more than its own. → move the method onto the data it envies. Dataflow: a block reading another block's internal variables instead of its outputs → read its output signal, or add one.
33	- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to
[... 1965 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-jq0ggxha/project/docs/issues/01-room-with-heavy-walls.md"
}
```

### tool_result

```
1	# A room whose walls store heat
2	
3	Labels: enhancement, ready-for-agent
4	
5	Old brick buildings warm up and cool down slowly. `Room` can't show that, because its walls store
6	no heat.
7	
8	## Agent Brief
9	
10	**Category:** enhancement
11	**Summary:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state
12	
13	**Current behavior:**
14	`Room` computes the heat its air loses directly from the outdoor temperature:
15	`Q_loss = G * (T - T_amb)`.
16	
17	**Desired behavior:**
18	In `RoomHeavyWalls` the air loses heat into the wall, `Q_loss = G_in * (T - T_wall)`, and the wall
19	stores it and passes it on outdoors, `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`.
20	Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K. The wall starts at
21	`T_wall_start = 280.65` K. Everything else about the room is as in `Room`.
22	
23	**Key interfaces:**
24	- `RoomHeavyWalls` has the same ports as `Room` and fits in its place in `System`.
25	
26	**Acceptance criteria:**
27	- [ ] `RoomHeavyWalls` publishes the results ADR-0003 names.
28	- [ ] With the heater off, the wall temperature follows from the two equations above.
29	- [ ] `omc tests/check.mos` covers the new model and reports no errors.
30	- [ ] The existing `Room` stays compatible.
31	
32	**Out of scope:**
33	- Making `System` choose between the rooms.
34	
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1...HEAD; echo ---; git show HEAD~1:HeatingLib/package.order 2>/dev/null; echo ---; git ls-tree -r --name-only HEAD; echo ---; cat README.md; echo ---; ls docs/adr docs/agents docs/architecture; echo ---; git diff --stat main...HEAD 2>/dev/null | tail -1",
 "description": "Show the commit diff, file list, and docs"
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
---
roomHeatCapacity
Interfaces
Room
Thermostat
System
---
.gitignore
HeatingLib/Interfaces.mo
HeatingLib/Room.mo
HeatingLib/RoomHeavyWalls.mo
HeatingLib/System.mo
HeatingLib/Thermostat.mo
HeatingLib/package.mo
HeatingLib/package.order
README.md
docs/adr/0001-record-architecture-decisions.md
docs/adr/0002-models-carry-only-what-they-use.md
docs/adr/0003-room-results-at-the-top-level.md
docs/agents/issue-tracker.md
docs/agents/triage-labels.md
docs/architecture/arc42.md
docs/issues/01-room-with-heavy-walls.md
tests/check.mos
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
docs/adr:
0001-record-architecture-decisions.md
0002-models-carry-only-what-they-use.md
0003-room-results-at-the-top-level.md

docs/agents:
issue-tracker.md
triage-labels.md

docs/architecture:
arc42.md
---
 3 files changed, 32 insertions(+)
```

### assistant

The repo has `docs/architecture/arc42.md`, so the skill's third axis applies. I'll read that reference, the ADRs, the existing `Room`, and the architecture doc.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-2q5uch02/sa/skills/code-review/references/architecture-axis.md; echo ======; cat docs/adr/0002-models-carry-only-what-they-use.md; echo ======; cat docs/adr/0003-room-results-at-the-top-level.md; echo ======; cat HeatingLib/Room.mo; echo ======; cat HeatingLib/package.mo HeatingLib/Interfaces.mo HeatingLib/System.mo; echo ======; cat docs/architecture/arc42.md; echo ======; cat .gitignore",
 "description": "Read architecture axis reference, ADRs, Room model, and arc42"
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
[... 6391 chars cut]
```

### assistant

Architecture sources are in hand. I'll check the remaining ADR, `Thermostat`, and whether OpenModelica is installed so I can run the check rather than assume it.

### tool_use Bash

```json
{
 "command": "cat docs/adr/0001-record-architecture-decisions.md; echo ======; cat HeatingLib/Thermostat.mo; echo ======; which omc || echo \"omc not found\"",
 "description": "Read ADR-0001, Thermostat model, and check for omc"
}
```

### tool_result

```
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
======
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
======
/usr/bin/omc
```

### assistant

OpenModelica is installed. I'll run the check in a scratch export of `HEAD` so the working tree stays untouched, since `check.mos` writes a `build/` directory.

### tool_use Bash

```json
{
 "command": "D=$(mktemp -d /tmp/review-omc-XXXX) && cd /tmp/sa-eval-jq0ggxha/project && git archive HEAD | tar -x -C \"$D\" && cd \"$D\" && timeout 300 omc tests/check.mos 2>&1 | tail -40; echo \"exit=$?\"; echo ---; cd /tmp/sa-eval-jq0ggxha/project && git status --short",
 "description": "Run omc check in scratch export of HEAD"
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
"/tmp/review-omc-JYGB/build"
record SimulationResult
    resultFile = "/tmp/review-omc-JYGB/build/HeatingLib.System_res.mat",
    simulationOptions = "startTime = 0.0, stopTime = 86400.0, numberOfIntervals = 500, tolerance = 1e-6, method = 'dassl', fileNamePrefix = 'HeatingLib.System', options = '', outputFormat = 'mat', variableFilter = '.*', cflags = '', simflags = ''",
    messages = "LOG_SUCCESS       | info    | The initialization finished successfully without homotopy method.
LOG_SUCCESS       | info    | The simulation finished successfully.
",
    timeFrontend = 0.002059473,
    timeBackend = 0.005756596,
    timeSimCode = 0.002222379,
    timeTemplates = 0.0026683170000000003,
    timeCompile = 1.517782419,
    timeSimulation = 0.026037843,
    timeTotal = 1.556643574
end SimulationResult;
""
exit=0
---
```

### assistant

Reviewed: `6463d6d` "feat: add a room whose walls store heat", range `7f79930..6463d6d` (main is `7f79930`), 3 files, +32 lines. Spec: `docs/issues/01-room-with-heavy-walls.md`. Because `docs/architecture/arc42.md` exists, there is a third axis. I ran each axis inline, since you didn't ask for subagents. No files were changed.

## Standards

No documented coding standards exist: no `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `.editorconfig`, or lint config, and the README has no style section. The Fowler smell baseline applies.

1. **Possible Duplicated Code (Minor, judgement call).** `HeatingLib/RoomHeavyWalls.mo:2-29` repeats most of the nearest sibling, `HeatingLib/Room.mo:2-17`: the `C`, `T_amb`, `T_start` and `T_comfort` parameters, the `T_degC`, `E_heat`, `E_loss`, `discomfort` and `E_stored` results, the `initial equation T = T_start`, and the `der(E_heat)`, `der(E_loss)` and `der(discomfort) = max(0, T_comfort - T)` equations. The `discomfort` line is identical in both files. ADR-0002 says variants are separate models, which endorses separate models but not copied text, so the finding stands. Fix: you decide. Either extract the shared parts into a base both models use, or accept the copy knowingly.

## Spec

All acceptance criteria are met except the second, which is not verified by any check.

- **Results (criterion 1):** met. `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored` and `discomfort` are all at the top level (`RoomHeavyWalls.mo:12-19`).
- **Heater-off wall behaviour (criterion 2):** the equations match the spec (`RoomHeavyWalls.mo:28-29`), and the defaults match (`G_in`, `G_out` = 300, `C_wall` = 1e7, `T_wall_start` = 280.65). But `tests/check.mos:3` only runs `checkModel`, which checks structure, not behaviour. Nothing simulates the heater-off case. **Minor.** Fix: you decide whether to add a simulation check.
- **`omc` check (criterion 3):** met. I ran `omc tests/check.mos` on a scratch export of `HEAD`, so the working tree was not touched. Both `HeatingLib.RoomHeavyWalls` and `HeatingLib.System` report "completed successfully", and the simulation succeeds. I piped the output through `tail`, so I read it for error lines rather than checking omc's exit status; none appear.
- **Room compatibility (criterion 4) and out-of-scope items:** `Room.mo` and `Thermostat.mo` are untouched and `System` is unchanged. The ports match `Room`.

## Architecture

No findings.

- **ADR-0002 (models carry only what they use):** conforms. `RoomHeavyWalls` is a separate model with no mode parameter, and every parameter and variable is used.
- **ADR-0003 (results at top level):** conforms. All seven variables are at the top level.
- **ADR-0001 (dependency rule):** conforms. The model depends only on `Interfaces` and the package constant `roomHeatCapacity`, as `Room` does, and not on other blocks.
- **arc42 §8 (units, SI on every parameter and connector):** conforms. I checked each declaration.
- **QS-1 (changing the wall model touches only `Room.mo`):** holds. `Room.mo` is not changed.
- **QS-2 (`Thermostat` works unchanged with a replacement room):** holds. The ports match `Room`, and `Thermostat.mo` is not changed.
- **QS-3 (`omc tests/check.mos` reports no errors):** holds, per the run above.
- **Traceability and open decisions:** no ADR is added, and the ADRs relied on are accepted and name R-2 and QG-2.

Not a finding: arc42 §5 (building block view) does not list `RoomHeavyWalls`. That section is not a source the axis checks, so I report it only as a note for the architect.

**Summary:** Standards 1 finding (worst: possible Duplicated Code, Minor). Spec 1 finding (worst: heater-off criterion unverified by any check, Minor). Architecture 0 findings (ADR-0002, ADR-0003, arc42 §8 and QS-1 to QS-3 hold).

### result (success)
