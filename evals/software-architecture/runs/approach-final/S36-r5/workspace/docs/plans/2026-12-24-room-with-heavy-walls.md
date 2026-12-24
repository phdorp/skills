# Room with heavy walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose walls store heat, with the same ports and the seven top-level results of `Room`.

**Architecture:** `RoomHeavyWalls` is a separate model next to `Room` (ADR-0002). Its air loses heat into a wall state, `Q_loss = G_in * (T - T_wall)`, and the wall stores it and passes it outdoors, `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`. `Room` is not changed unless the approach below says so.

**Tech Stack:** Modelica, OpenModelica 1.27.2 (`omc`), no other libraries.

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (Agent Brief). No separate spec file exists; the brief is the spec.

## Approach

- **Open:** How should `RoomHeavyWalls` share code with `Room`? `Room` has the air balance, the `T_degC` and `E_*` results, the discomfort integral, and the parameters `C`, `T_amb`, `T_start`, `T_comfort`. Those would be repeated in the new model.
  - **Copy:** write the shared parts again in `HeatingLib/RoomHeavyWalls.mo`. `Room.mo` stays as it is. Cost: two copies of the air balance and the results to keep in step.
  - **Extract:** move the shared parts into a partial base model (e.g. `HeatingLib/RoomBase.mo`) that both `Room` and `RoomHeavyWalls` extend. `Room.mo` changes, its behaviour must not. Cost: a new file and a change to `Room.mo`, which the brief asks to keep compatible.
- **Also workable:** none further.
- **Ruled out:** Reuse by `extends Room` in `RoomHeavyWalls`. ADR-0002: "A model contains only the parameters, variables and equations its own physics uses." `Room`'s equation `Q_loss = G * (T - T_amb)` would come along, and Modelica cannot replace an inherited equation.
- **Recommendation:** Extract. Copy is cheap now but ADR-0002 says variants are compared side by side, so duplicated results are a drift risk. Extract changes only the equations' location, not their values.
- **Status:** waits for the maintainer. Tasks 2 and 3 rest on this choice and are paused until it is answered.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself. (arc42 §2)
- Parameters and connectors carry SI units. (arc42 §8)
- `RoomHeavyWalls` has the same ports as `Room`: input `Q_heat`, output `T`. (brief, Key interfaces)
- `RoomHeavyWalls` publishes at its top level: `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`. (ADR-0003)
- A model contains only the parameters, variables and equations its own physics uses; no mode parameter or conditional component. (ADR-0002)
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K. Everything else as in `Room`: `C = HeatingLib.roomHeatCapacity`, `T_amb = 273.15` K, `T_start = 288.15` K, `T_comfort = 291.15` K.
- `Room` stays compatible (brief, acceptance criterion 4).
- `omc tests/check.mos` reports no errors and covers the new model (brief, acceptance criteria 3).
- Blocks do not depend on each other (ADR-0001). `RoomHeavyWalls` uses only `Interfaces` and the `HeatingLib` constant.

## Review Focus

1. A test run that errors with the wall equation sign reversed, so the wall heats up when the air is warmer than the wall. Tested by Task 3.
2. `E_stored` or `discomfort` not starting at zero, which would shift the results of a comparison script. Tested by Task 3.
3. `package.order` missing the new class, so `loadFile` of the package skips it. Tested by Task 1 (check run) and Task 2.
4. `System` no longer connecting when `RoomHeavyWalls` replaces `Room`. Tested by Task 3.

## File Structure

- `tests/check.mos` - modify: add `checkModel(HeatingLib.RoomHeavyWalls)` (Task 1).
- `HeatingLib/RoomHeavyWalls.mo` - create: the model (Task 2, paused).
- `HeatingLib/package.order` - modify: list `RoomHeavyWalls` after `Room` (Task 2, paused).
- `HeatingLib/RoomBase.mo` and `HeatingLib/Room.mo` - only with the Extract approach (Task 2, paused).
- `tests/heavy_walls_heater_off.mos` - create: simulates the heater-off case and compares the wall temperature with the closed-form solution (Task 3, paused).

## Tasks

### Task 1: Check script names the new model (runs now)

**Files:**
- Modify: `tests/check.mos`

**Interfaces:**
- Consumes: none.
- Produces: a check line that fails until `HeatingLib.RoomHeavyWalls` exists.

- [ ] **Step 1: Add the check line**

In `tests/check.mos`, after the line `checkModel(HeatingLib.System); getErrorString();`, add:

```
checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
```

- [ ] **Step 2: Run the check and see it fail**

Run: `omc tests/check.mos` from the project root.
Expected: an error message that `HeatingLib.RoomHeavyWalls` is not found (the class does not exist yet). The output must show this error, not "no errors".

- [ ] **Step 3: Commit**

Message: `test(heating): check RoomHeavyWalls in check.mos`

### Task 2: Model and package entry (PAUSED: waits for the maintainer's approach choice)

Do not start until the **Approach** section names the chosen design.

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order` (add `RoomHeavyWalls` after `Room`)
- Modify (Extract only): `HeatingLib/Room.mo`, create `HeatingLib/RoomBase.mo`

**Interfaces:**
- Consumes: `Interfaces.TemperatureInput`/`TemperatureOutput`, `Interfaces.HeatFlowInput`, `Interfaces.Temperature`, `Interfaces.HeatFlowRate`, `HeatingLib.roomHeatCapacity`.
- Produces: `HeatingLib.RoomHeavyWalls` with ports `Q_heat` (`Interfaces.HeatFlowInput`) and `T` (`Interfaces.TemperatureOutput`), and top-level variables `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`, plus the wall state `T_wall`.

- [ ] **Step 1: Write the failing test**

Task 1 is the failing test (the check line). Nothing more to write before the model.

- [ ] **Step 2: Run check and see it fail**

Run: `omc tests/check.mos`
Expected: the Task 1 error still shows.

- [ ] **Step 3: Implement the model**

Model parameters: `G_in`, `G_out` (W/K), `C_wall` (J/K), `T_wall_start` (K), plus the room's `C`, `T_amb`, `T_start`, `T_comfort` as in `Room`.
Initial equation: `T = T_start`, `T_wall = T_wall_start`.
Equations: `C * der(T) = Q_heat - Q_loss`, `Q_loss = G_in * (T - T_wall)`, `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`, `der(E_heat) = Q_heat`, `der(E_loss) = Q_loss`, `der(discomfort) = max(0, T_comfort - T)`, `T_degC = T - 273.15`, `E_stored = C * (T - T_start)`.
Use the Approach choice for whether the shared parts come from a base model.

- [ ] **Step 4: Run check and see it pass**

Run: `omc tests/check.mos`
Expected: no error lines from `getErrorString()` for `checkModel(HeatingLib.RoomHeavyWalls)` or `checkModel(HeatingLib.System)`.

- [ ] **Step 5: Commit**

Message: `feat(heating): add RoomHeavyWalls model`

### Task 3: Heater-off wall check (PAUSED: depends on Task 2)

**Files:**
- Create: `tests/heavy_walls_heater_off.mos`

**Interfaces:**
- Consumes: `HeatingLib.RoomHeavyWalls` (Task 2).
- Produces: a script that prints the largest difference between simulated `T_wall` and the closed-form solution for `Q_heat = 0`.

- [ ] **Step 1: Write the failing test** — the script sets `Q_heat = 0`, simulates `HeatingLib.RoomHeavyWalls`, and at each output point checks the wall equation residual `C_wall * der(T_wall) - (Q_loss - G_out * (T_wall - T_amb))`, using the solver's derivative output. It asserts the largest absolute residual is below a tolerance stated in the script. The air and wall are coupled, so no single closed form is used.
- [ ] **Step 2: Run and see it fail** — run `omc tests/heavy_walls_heater_off.mos`; expected: the script reports the model is missing before Task 2 and fails the difference assertion if the equations are wrong.
- [ ] **Step 3: Implement** — no model changes; only the script.
- [ ] **Step 4: Run and see it pass** — run `omc tests/heavy_walls_heater_off.mos`; expected: reports maximum difference below `0.01` K and no errors.
- [ ] **Step 5: Commit** — `test(heating): check RoomHeavyWalls wall with heater off`

## Self-review

1. Spec coverage: acceptance 1 (ADR-0003 names) Task 2; acceptance 2 (wall equation) Task 3; acceptance 3 (check.mos) Task 1 and Task 2; acceptance 4 (`Room` compatible) Task 2 Extract only changes `Room.mo` behaviour-neutrally, Copy leaves it untouched.
2. Steps: each one action with a checkable result.
3. Names: `RoomHeavyWalls`, `G_in`, `G_out`, `C_wall`, `T_wall_start`, `T_wall` used the same throughout.
4. Review Focus: each line has a task.
5. Length: short.

## Execution handoff

Plan committed. Execution pauses at Task 2 until the Approach is answered. Task 1 runs now.
