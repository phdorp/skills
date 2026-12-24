# Room with Heavy Walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose walls store heat, with the same ports as `Room`.

**Architecture:** `RoomHeavyWalls` is a separate model (ADR-0002) with the room-air balance of `Room` plus one wall state `T_wall`. Air loses heat into the wall, the wall stores it and passes it outdoors. The seven results of ADR-0003 are top-level variables. `Room` and `Thermostat` do not change; `System` keeps wiring `Room`.

**Tech Stack:** Modelica, OpenModelica 1.27 (`omc`), no external libraries.

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (Agent Brief)

## Approach

- **Open:** How is the air balance shared between `Room` and `RoomHeavyWalls`? Both need the same `C * der(T)`, `E_heat`, `E_loss`, `discomfort`, `E_stored` equations and the `T`, `T_degC`, `Q_loss` results; only the `Q_loss` equation differs.
- **Also workable:**
  - **Extend `Room`:** `RoomHeavyWalls extends Room` and adds the wall equations. Cost: `Room`'s `Q_loss = G * (T - T_amb)` is inherited, so `Q_loss` would be defined twice. A scratch `omc` check passed `checkModel` anyway, reporting 9 equations for 8 variables, so the check does not catch it. Needs a redeclare of `Q_loss` or a different base to be clean.
  - **Copy:** `RoomHeavyWalls.mo` repeats the air balance of `Room.mo` (about 10 lines). Leaves `Room.mo` untouched. Two copies to keep in step when the air balance changes.
  - **Extract:** a partial base model `RoomAir` (air balance, results, `Q_loss` left open) in its own file; `Room` and `RoomHeavyWalls` each `extends` it and add their `Q_loss` equation. Changes `Room.mo` (behaviour kept) and adds a file that `docs/architecture/arc42.md` section 5 does not list yet.
- No task below starts until the maintainer answers. Tasks 1-4 all rest on this choice, because each writes into the model's equations.

## Global Constraints

- `RoomHeavyWalls` has the same ports as `Room`: `Q_heat` (input), `T` (output), and fits in `System` in place of `Room`.
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K. Everything else as in `Room`.
- Equations: `Q_loss = G_in * (T - T_wall)`; `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`.
- ADR-0002: no mode parameter, no conditional component; `RoomHeavyWalls` carries only its own parameters and equations.
- ADR-0003: top-level `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` in `RoomHeavyWalls`.
- The existing `Room` stays compatible: same name, ports and results, no change to `Thermostat.mo` (QS-2).
- Units: SI, declared on every parameter and connector (arc42 section 8).
- `omc tests/check.mos` runs with no errors (QS-3).

## Quality Requirements

- **Serves:** R-1, R-2, R-3
- **Keeps:** QS-1 (only the room model changes), QS-2 (`Thermostat` unchanged), QS-3 (every model checks)
- **Builds on:** ADR-0002, ADR-0003
- **Blocked by:** none

## Review Focus

1. Walls cooler than the air: `Q_loss` must become negative and the wall must warm, not stall. Expected: wall temperature rises toward the air temperature.
2. Heater on for a whole day with default values: the simulation must finish with no assertion or solver error.
3. `C_wall` changed to a very small value: the model still simulates (stiff wall dynamics), no division by zero.
4. `T_amb` above `T_wall_start`: the wall warms from outdoors, heat flows out of the room only when `T > T_wall`.
5. `RoomHeavyWalls` used in `System` in place of `Room`: `Thermostat` regulates it to `T_set` without change.

## File Structure

- `HeatingLib/RoomHeavyWalls.mo` - create: the room with heavy walls (copy or extract variant, per Approach)
- `HeatingLib/Room.mo` - unchanged under Copy; under Extract, `extends RoomAir` with behaviour kept
- `HeatingLib/RoomAir.mo` - create only under Extract: partial air balance
- `HeatingLib/package.order` - modify: list `RoomHeavyWalls` after `Room`
- `tests/check.mos` - modify: check and simulate `RoomHeavyWalls`
- `tests/HeaterOffWalls.mo` - create: test model `within HeatingLib;` that sets `Q_heat = 0` and extends `RoomHeavyWalls`, for the analytic wall check
- `docs/architecture/arc42.md` - modify: add `RoomHeavyWalls` to the building-block table in section 5

## Tasks

### Task 1: `RoomHeavyWalls` model (waits for the Approach answer)

**Files:** Create `HeatingLib/RoomHeavyWalls.mo`; Modify `HeatingLib/package.order`.

**Interfaces:**
- **Produces:** `model HeatingLib.RoomHeavyWalls` with parameters `C`, `G_in`, `G_out`, `C_wall`, `T_amb`, `T_start`, `T_wall_start`, `T_comfort`; input `Q_heat`; outputs `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`; state `T_wall`.

**Steps:**
1. Write the failing check: add `checkModel(HeatingLib.RoomHeavyWalls)` to `tests/check.mos` (Task 2 writes the file change; here run it).
2. Run `omc tests/check.mos`. Expected: error that `HeatingLib.RoomHeavyWalls` is not found.
3. Write the model per the chosen Approach, with the Global Constraints values.
4. Run `omc tests/check.mos`. Expected: no errors for `RoomHeavyWalls`.
5. Commit: `feat(room): add RoomHeavyWalls with a wall state`.

### Task 2: Check and simulate `RoomHeavyWalls` (depends on Task 1)

**Files:** Modify `tests/check.mos`.

**Steps:**
1. Add `checkModel` and `simulate` of `HeatingLib.RoomHeavyWalls` to `tests/check.mos` in the same form as the `System` lines.
2. Run `omc tests/check.mos`. Expected: every `getErrorString()` returns `""`.
3. Commit: `test(room): check and simulate RoomHeavyWalls`.

### Task 3: Heater-off wall temperature (depends on Task 1)

**Files:** Create `tests/HeaterOffWalls.mo`; Modify `tests/check.mos`.

**Steps:**
1. Write `tests/HeaterOffWalls.mo`: `model HeaterOffWalls extends RoomHeavyWalls; equation Q_heat = 0; end HeaterOffWalls;` with `experiment(StopTime = 86400)`.
2. Write the assertion in `tests/check.mos`: simulate it, read `T` and `T_wall` from the result file, and compare `T_wall(t)` with the closed-form solution of the two equations (`T_wall` ODE with `T` from `C * der(T) = -Q_loss`). Expected: maximum absolute error below 0.01 K.
3. Run `omc tests/check.mos`. Expected: the comparison prints `OK`.
4. Commit: `test(room): wall temperature with the heater off`.

### Task 4: Architecture description (depends on Task 1)

**Files:** Modify `docs/architecture/arc42.md`.

**Steps:**
1. Add a row for `RoomHeavyWalls` (responsibility: heat balance of the room air and its heavy walls; may use `Interfaces`) to the table in section 5.
2. Check the table renders: `grep -n RoomHeavyWalls docs/architecture/arc42.md`. Expected: one line in section 5.
3. Commit: `docs(arch): add RoomHeavyWalls to the building blocks`.

## Self-review

- Spec coverage: model and results (Task 1), ports and `System` fit (Task 1, Review Focus 5), defaults and equations (Task 1), heater-off check (Task 3), `check.mos` coverage (Task 2), `Room` compatibility (Global Constraints, QS-2).
- Type consistency: names match the Interfaces block of Task 1.
- Review Focus: lines 1-5 each map to a Task 1-3 check; lines 1, 3, 4 need checks added in the task that owns them, to be written when the approach is picked.
