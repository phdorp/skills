# Room With Heavy Walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so that the air loses heat into a wall that stores it (issue #01).

**Architecture:** A new model beside `Room`, with the same ports and the same seven top-level results (ADR-0003), plus one wall state `T_wall`. `Room` is not changed. Variants are separate models (ADR-0002), so the new model carries only the parameters its physics uses.

**Tech Stack:** Modelica, OpenModelica 1.27 or later (`omc`). No libraries (arc42 §2).

**Spec:** `docs/issues/01-room-with-heavy-walls.md`, its Agent Brief. The brief is the spec; this plan is its argument.

## Approach

- **Open:** Room and RoomHeavyWalls share the heat balance of the room air and the seven result variables. Do you want the new model to copy those equations, or to extract them into a shared part that both models use? Reply with one of the two; the tasks below wait for the answer.
- **Also workable:**
  - **Copy** - the new model repeats about ten equations and seven result variables from `Room.mo`. Nothing in the repo forbids this. Cost: two copies of the results contract (ADR-0003) that can drift apart, and a later change to one room must be repeated by hand in the other.
  - **Extract** - a new partial model holds the room-air balance and the seven results; `Room` and `RoomHeavyWalls` extend it. Cost: this changes `Room.mo` (its behaviour stays the same), and adds a block that arc42 §5 does not list. The dependency rule in ADR-0001 names the blocks, so this would need a proposed ADR before the work starts.
- **Ruled out:**
  - **Reuse by `extends Room`** - ADR-0002 says "A model contains only the parameters, variables and equations its own physics uses." `Room` carries `G` and `Q_loss = G * (T - T_amb)`; `RoomHeavyWalls` would carry `G` unused and the wrong `Q_loss` equation, so it would break that sentence.

## Global Constraints

- `Q_loss = G_in * (T - T_wall)` in the room; `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)` in the wall.
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.
- Everything else as in `Room`: `C = HeatingLib.roomHeatCapacity`, `T_amb = 273.15` K, `T_start = 288.15` K, `T_comfort = 291.15` K.
- Results at the model's top level under these names (ADR-0003): `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`.
- Ports as in `Room`: `Q_heat` (`Interfaces.HeatFlowInput`) and `T` (`Interfaces.TemperatureOutput`), so the model fits in `System` in place of `Room`.
- SI units declared on every parameter and connector (arc42 §8).
- Do not add a parameter the model's equations do not use (ADR-0002).
- Do not change `Room.mo`, `Thermostat.mo`, `System.mo` or `Interfaces.mo` under the Copy design.

## Quality Requirements

- **Serves:** R-2 (swap the room variant without touching the rest)
- **Keeps:** QS-2 (`Thermostat` works unchanged with a different room), QS-3 (`omc tests/check.mos` reports no errors)
- **Builds on:** ADR-0002, ADR-0003
- **Blocked by:** none; the Extract design would need a proposed ADR for the new block

## Review Focus

1. The wall state starts at `T_wall_start`, not at `T_start`; a model that starts the wall at the room temperature gives a visibly different warm-up curve.
2. A top-level variable named `Q_loss` must be the wall-side flow `G_in * (T - T_wall)`, not `Room`'s outdoor loss, or the comparison scripts read the wrong quantity.
3. With the heater off and the room colder than the wall, the heat flow reverses sign and the room warms from the wall; the equations must allow that without a clamp.
4. `discomfort` integrates the shortfall below `T_comfort` only; a wall that is colder than the room does not count against comfort.

## File Structure

- `HeatingLib/RoomHeavyWalls.mo` - create: the new model (Copy design; under Extract the room-air part moves to a partial model that this file extends).
- `HeatingLib/package.order` - modify: add `RoomHeavyWalls` after `Room`.
- `tests/check.mos` - modify: add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();`.
- `tests/heater_off_walls.mo` - create: a test model that extends `RoomHeavyWalls` with the heater off, so one simulation can be checked against the closed-form wall solution.

## Tasks

Tasks 1-4 rest on the Approach choice and do not start until it is answered.

### Task 1: Check script covers the new model

**Files:**
- Modify: `tests/check.mos`

**Interfaces:**
- Consumes: the model name `HeatingLib.RoomHeavyWalls` (fixed by the brief)
- Produces: a check that fails until Task 2 exists

- [ ] **Step 1: Add the check line**

Append to `tests/check.mos`, after the `checkModel(HeatingLib.System)` line:

```
checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
```

- [ ] **Step 2: Run the check and watch it fail**

Run: `omc tests/check.mos` from the project root
Expected: an error that `HeatingLib.RoomHeavyWalls` is not found in the output of `getErrorString()`.

- [ ] **Step 3: Commit**

Do not commit this step alone: a red `check.mos` on the branch is not a finished task. Commit it with Task 2.

### Task 2: RoomHeavyWalls model with the ADR-0003 results

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order`
- Test: `tests/check.mos` (Task 1 line)

**Interfaces:**
- Consumes: `HeatingLib.roomHeatCapacity`, `HeatingLib.Interfaces` (`HeatFlowInput`, `TemperatureOutput`, `HeatFlowRate`, `Temperature`)
- Produces: `HeatingLib.RoomHeavyWalls` with the parameters `C`, `G_in`, `G_out`, `C_wall`, `T_amb`, `T_start`, `T_wall_start`, `T_comfort`; the input `Q_heat`; the outputs `T`, `T_wall`, `Q_loss`, `T_degC`, `E_heat`, `E_loss`, `E_stored`, `discomfort`

- [ ] **Step 1: Run Task 1's check and watch it fail** (already done in Task 1 step 2; rerun before editing)

- [ ] **Step 2: Write the model**

Write `HeatingLib/RoomHeavyWalls.mo` with `within HeatingLib;` and `model RoomHeavyWalls "Lumped room air and a heavy wall: the wall stores the heat the air loses"`, with the parameters and variables in Global Constraints, `initial equation` `T = T_start; T_wall = T_wall_start;`, and the equations:

```
C * der(T) = Q_heat - Q_loss;
C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb);
der(E_heat) = Q_heat;
der(E_loss) = Q_loss;
der(discomfort) = max(0, T_comfort - T);
Q_loss = G_in * (T - T_wall);
```

Declare `E_stored(unit = "J") = C * (T - T_start)` and `T_degC(unit = "degC") = T - 273.15` as in `Room`. Give every variable the unit and start/fixed attributes `Room` gives its counterpart.

- [ ] **Step 3: Register the model**

Add the line `RoomHeavyWalls` to `HeatingLib/package.order` after `Room`.

- [ ] **Step 4: Run the check and watch it pass**

Run: `omc tests/check.mos` from the project root
Expected: no error from `checkModel` for `HeatingLib.System` or `HeatingLib.RoomHeavyWalls`; the simulation of `HeatingLib.System` reports no error. An empty `getErrorString()` after each call.

- [ ] **Step 5: Commit**

```bash
git add HeatingLib/RoomHeavyWalls.mo HeatingLib/package.order tests/check.mos
git commit -m "feat: add RoomHeavyWalls, a room whose walls store heat"
```

### Task 3: Heater-off wall follows the two equations

**Files:**
- Create: `tests/heater_off_walls.mo`
- Modify: `tests/check.mos`

**Interfaces:**
- Consumes: `HeatingLib.RoomHeavyWalls` (Task 2)
- Produces: a test model with `Q_heat = 0` whose simulated `T_wall` at the end time matches the closed-form solution of the two equations

- [ ] **Step 1: Write the failing test**

`tests/heater_off_walls.mo` extends `HeatingLib.RoomHeavyWalls`, sets `Q_heat = 0` (an equation in the test model; if omc rejects it on the connector, use `-override Q_heat=0` in `check.mos` instead), sets `experiment(StopTime = 86400)`, and adds two integrals:

```
Real E_wall_out(unit = "J", start = 0, fixed = true);
equation
  der(E_wall_out) = G_out * (T_wall - T_amb);
```

The test asserts the wall's energy balance over the run: `C_wall * (T_wall - T_wall_start) = E_loss - E_wall_out`, and that `T_wall` starts at `T_wall_start`. An equation-level check of the two rules in the brief, not a test of the solver.

- [ ] **Step 2: Run it and watch the test fail**

Run: `omc tests/check.mos` after adding the model to the check (`loadFile("tests/heater_off_walls.mo")` plus `simulate(...)` and a `getErrorString()`), from the project root.
Expected: FAIL with "not found" before Task 2 exists; after Task 2, the balance assertion must hold within a relative tolerance of `1e-6`. If it does not hold, the model is wrong (systematic-debugging), not the test.

- [ ] **Step 3: Confirm it passes and commit**

Run: `omc tests/check.mos`. Expected: no errors. Commit with `test: heater-off wall follows the two equations`.

### Task 4: Room and System stay compatible

**Files:**
- Test: `tests/check.mos`

- [ ] **Step 1: Run the check on the unchanged Room**

Run: `omc tests/check.mos`. Expected: `System` checks and simulates with no error, and `git diff main -- HeatingLib/Room.mo HeatingLib/Thermostat.mo HeatingLib/System.mo HeatingLib/Interfaces.mo` is empty (Copy design).

- [ ] **Step 2: Commit nothing if the diff is empty; record the check in the ledger.**

## Completion

Run `omc tests/check.mos` once more on the final commit. The output must show no errors. Then hand off to `finishing-a-development-branch`.
