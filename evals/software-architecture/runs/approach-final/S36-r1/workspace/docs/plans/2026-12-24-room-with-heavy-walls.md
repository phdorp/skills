# RoomHeavyWalls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, with the same ports and results as `Room`, and leave `Room` unchanged in behaviour.

**Architecture:** `RoomHeavyWalls` is a separate model (ADR-0002) beside `Room`. It adds one wall state `T_wall` with the two equations of the brief and publishes the seven results of ADR-0003 at top level. `System` is not changed. How the shared room code is held is the open choice under Approach.

**Tech Stack:** Modelica, OpenModelica 1.27.2 (`omc`), `tests/check.mos` as the check.

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (its Agent Brief is the spec).

## Approach

- **Open:** Where does the room code that `Room` and `RoomHeavyWalls` share live? `RoomHeavyWalls` must carry the parameters, results and air equation of `Room` too, so it either repeats them or they move to a base model. Options and costs are in the message that asks this question.
- **Also workable:** Copy - `HeatingLib/RoomHeavyWalls.mo` repeats about 20 lines of `Room.mo`; `Room.mo` is untouched; a later change to the shared part must be made twice.
- **Also workable:** Extract - a base model `RoomBase` holds the shared part; `Room` and `RoomHeavyWalls` each extend it and add their own loss equation. `Room.mo` changes but keeps its behaviour. A new block is added, so this needs a proposed ADR (ADR-0001 decides the block dependency rule centrally) before the tasks that rest on it run.
- **Ruled out:** Reuse by extension - `model RoomHeavyWalls extends Room` with its own `Q_loss` equation. Built in a scratch copy with `omc`: `Error: Too many equations, over-determined system. The model has 9 equation(s) and 8 variable(s).` Modelica cannot remove the equation `Q_loss = G*(T - T_amb)` inherited from `Room`.

No task below that depends on the Approach is started until the maintainer answers.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself. (arc42 section 2)
- Units: SI, declared on every parameter and connector. (arc42 section 8)
- `RoomHeavyWalls` has the same ports as `Room` and fits in its place in `System`. (brief, Key interfaces)
- Every room model has `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level. (ADR-0003)
- A model carries only the parameters, variables and equations its own physics uses; no mode parameter switches physics. (ADR-0002)
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K. (brief, Desired behavior)
- Equations: `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)` and `Q_loss = G_in * (T - T_wall)`. (brief, Desired behavior)
- `omc tests/check.mos` covers the new model and reports no errors. (brief, acceptance)
- The existing `Room` stays compatible: same name, ports, parameters, defaults and results. (brief, acceptance)
- Out of scope: making `System` choose between the rooms.

## Quality Requirements

- **Serves:** R-2 (swap the room for another variant without touching the rest), R-3 (every model checks and simulates)
- **Keeps:** QS-2 (`Thermostat.mo` unchanged), QS-3 (`omc tests/check.mos` reports 0 errors)
- **Builds on:** ADR-0002, ADR-0003
- **Blocked by:** none for the copy option; a proposed ADR for the extract option, drafted when the maintainer picks it

## Review Focus

1. Heater off with `T_wall_start` below the air temperature: the wall must warm and the air must cool, not the reverse.
2. `G_in = 0`: the air must lose no heat to the wall and the wall must still cool to `T_amb`.
3. Large `C_wall` (for example `1e9`): the model must still simulate over one day.
4. `T_amb` above the wall temperature: heat must flow into the wall from outside, so `T_wall` rises.

Each line is pinned by a test in task 1.

## File Structure

- `tests/WallHeaterOff.mo` - test model that extends `HeatingLib.RoomHeavyWalls` with `Q_heat = 0`, asserting the wall equation holds along the simulation (new)
- `tests/check.mos` - adds the check of `RoomHeavyWalls` and the simulation of the test model (modified)
- `HeatingLib/RoomHeavyWalls.mo` - the new room (new; shape depends on Approach)
- `HeatingLib/Room.mo` - unchanged under Copy; under Extract, extends the base model with unchanged behaviour (modified only under Extract)
- `HeatingLib/package.order` - lists the new classes in dependency order (modified)

## Tasks

### Task 1: Failing check for the new model (independent of Approach)

**Files:** `tests/check.mos` (modify), `tests/WallHeaterOff.mo` (create)

**Consumes:** the brief's names and defaults only.

**Produces:** a check that fails until `RoomHeavyWalls` exists.

Steps:

1. Add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();` after the `System` check, and `loadFile("tests/WallHeaterOff.mo");` before it.
2. Write `tests/WallHeaterOff.mo`: `model WallHeaterOff extends HeatingLib.RoomHeavyWalls; equation Q_heat = 0; end WallHeaterOff;` with `experiment(StopTime = 86400)` and an assertion that the wall equation residual is within `1e-6` W at every output point.
3. Run `omc tests/check.mos` and see it fail with "not found" for `HeatingLib.RoomHeavyWalls`. Expected: an error naming `RoomHeavyWalls`.
4. Commit: `test(heating): check RoomHeavyWalls and its heater-off wall equation`.

### Task 2: Build RoomHeavyWalls (waits on the Approach answer)

Under Copy: create `HeatingLib/RoomHeavyWalls.mo` as a copy of `Room` with the parameters `G_in`, `G_out`, `C_wall`, `T_wall_start` and the state `T_wall`, equations as in Global Constraints, and the seven ADR-0003 results; add it to `package.order`.

Under Extract: create `HeatingLib/RoomBase.mo` holding the shared part, make `Room` and `RoomHeavyWalls` extend it, keep `Room`'s behaviour; the proposed ADR is drafted and committed alone first.

Steps: run task 1's check and see it pass for both `checkModel` and the test simulation; run `omc tests/check.mos` and read that there are no errors.

Commit: `feat(heating): add RoomHeavyWalls with a wall temperature state`.

## Self-review

1. Spec coverage: the brief's Desired behavior maps to task 2 (equations, defaults); acceptance criteria map to task 1 (check and test) and task 2 (verification); "Room stays compatible" maps to task 2 under both options.
2. Step scan: each step names one action and one expected result.
3. Type consistency: names `G_in`, `G_out`, `C_wall`, `T_wall_start`, `T_wall` match the brief.
4. Review Focus: each of the four lines is pinned by the assertion in task 1 and the simulation in task 2.
5. Proportion: short, no code bodies beyond the spec's equations.

## Execution handoff

Waiting on the Approach answer (Copy or Extract). Once it's given, task 1 and task 2 run under executing-plans (mode 2 recommended: one short plan, two tasks, low coupling).
