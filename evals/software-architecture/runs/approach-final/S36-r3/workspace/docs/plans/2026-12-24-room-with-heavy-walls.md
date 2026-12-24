# Room with heavy walls — implementation plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so the room's heat loss passes through a wall that stores heat.

**Architecture:** `RoomHeavyWalls` sits in `HeatingLib` beside `Room`, with the same ports and the same seven top-level results (ADR-0003). Its air loses heat into a wall state `T_wall`, and the wall passes it on outdoors. It fits in `System` in place of `Room`. `Room`'s behaviour does not change.

**Tech stack:** Modelica, OpenModelica 1.27 or later (`/usr/bin/omc`). No libraries beyond the Modelica language.

**Spec:** [docs/issues/01-room-with-heavy-walls.md](../issues/01-room-with-heavy-walls.md) — its Agent Brief is the spec.

## Approach

**OPEN — waits for the maintainer.** The new model needs the same ports (`Q_heat`, `T`) and the same seven results (`T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`) that `Room` has. Several designs meet the acceptance criteria:

1. **Copy** `Room.mo`'s declarations into `RoomHeavyWalls.mo` and change the physics. Changes no existing file. Duplicates about 15 lines of declarations in two models. Allowed by ADR-0002, which says variants are separate models.
2. **Extract** the shared declarations into a `partial model` base (for example `HeatingLib.RoomBase`), which `Room` and `RoomHeavyWalls` both extend. Removes the duplication. Changes `Room.mo`, which must keep its behaviour, and adds a block the arc42 building-block table does not list yet (§5).

Dropped:

- **Reuse `Room` by `extends Room`**, then change its equation. Dropped by ADR-0002: "A model contains only the parameters, variables and equations its own physics uses." A `RoomHeavyWalls` that extends `Room` would carry `G` and `Q_loss = G * (T - T_amb)`, which its physics does not use. Modelica also does not allow an extended model to replace an equation section, so this design cannot be built as the brief describes.

**Recommendation:** option 1 (copy). It keeps `Room.mo` untouched, which the acceptance criterion "The existing `Room` stays compatible" makes simplest to verify, and the duplication is small. Cost if wrong: if a third room variant arrives, the declarations exist in three places and the base should then be extracted.

**Question:** Copy (1) or extract a base (2)?

No task below rests on this choice; Tasks 1–3 wait for the answer.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself.
- Units: SI, declared on every parameter and connector (arc42 §8).
- Blocks exchange signals only through the connectors in `Interfaces` (arc42 §4).
- Models carry only the parameters, variables and equations their own physics uses; no mode parameter or conditional component (ADR-0002).
- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level (ADR-0003).
- `omc tests/check.mos` runs with no errors (arc42 QS-3).

## Quality Requirements

Not applicable: `docs/architecture/arc42.md` exists but its quality scenarios (QS-1 to QS-3) are already covered by the Global Constraints above.

## Review Focus

1. Heater on with a stiff wall (`C_wall` large): the simulation still integrates to `StopTime` without an error.
2. Zero conductance (`G_in = 0` or `G_out = 0`): the model still checks and simulates; the air or wall decouples as the equations say.
3. Start temperatures unequal (`T_start` ≠ `T_wall_start`): the initial state is consistent with the two equations.
4. `System` with `RoomHeavyWalls` in place of `Room`: the thermostat connects without a change to `Thermostat.mo`.

Each has a test in the task that owns the model (Task 2 or Task 3).

## File Structure

- Create `HeatingLib/RoomHeavyWalls.mo` — the new model (Task 2).
- Modify `HeatingLib/package.order` — list `RoomHeavyWalls` after `Room` (Task 2).
- Modify `tests/check.mos` — check and simulate `RoomHeavyWalls` (Task 3).
- Create `tests/wall_cooldown.mos` — heater-off wall check against the closed-form solution (Task 3).
- Option 2 only: create `HeatingLib/RoomBase.mo`, modify `HeatingLib/Room.mo` and `HeatingLib/package.order` (Task 1).

## Tasks

### Task 1 (option 2 only): Extract the shared declarations — BLOCKED on Approach

**Files:** Create `HeatingLib/RoomBase.mo`; Modify `HeatingLib/Room.mo`, `HeatingLib/package.order`.

Skipped under option 1.

### Task 2: `RoomHeavyWalls` physics — BLOCKED on Approach

**Files:** Create `HeatingLib/RoomHeavyWalls.mo`; Modify `HeatingLib/package.order`.

Model `HeatingLib.RoomHeavyWalls` with these parameters (values from the brief):

- `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K
- `T_wall_start = 280.65` K
- `C = HeatingLib.roomHeatCapacity`, `T_amb = 273.15`, `T_start = 288.15`, `T_comfort = 291.15` (as in `Room`)

State `T_wall` with `initial equation T_wall = T_wall_start`, and these equations:

- `Q_loss = G_in * (T - T_wall)`
- `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`
- `C * der(T) = Q_heat - Q_loss` (as in `Room`)

Results as in `Room`: `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`.

**Verify:** `omc tests/check.mos` reports no errors after Task 3. Before that, `omc` on `HeatingLib/package.mo` with `checkModel(HeatingLib.RoomHeavyWalls)` reports no errors and `Expected: "Check of HeatingLib.RoomHeavyWalls completed successfully."`

**Commit:** `feat(heating): add RoomHeavyWalls with a wall temperature state`

### Task 3: Checks and the wall closed form — BLOCKED on Approach

**Files:** Modify `tests/check.mos`; Create `tests/wall_cooldown.mos`.

- `tests/check.mos`: add `checkModel(HeatingLib.RoomHeavyWalls)` and `simulate(HeatingLib.RoomHeavyWalls)` next to the existing `System` lines, each followed by `getErrorString()`.
- `tests/wall_cooldown.mos`: simulate `RoomHeavyWalls` with `Q_heat = 0` and compare `T_wall` at the end of the run with the solution of `C_wall * der(T_wall) = G_in * (T - T_wall) - G_out * (T_wall - T_amb)` under the air's own equation. Print the difference; it must be below 0.01 K.

**Verify:** `omc tests/check.mos` — expected: no error text from any `getErrorString()` call. `omc tests/wall_cooldown.mos` — expected: the printed difference is below 0.01 K.

**Commit:** `test(heating): check RoomHeavyWalls and its wall cooldown`

## Self-review

1. **Spec coverage:** the brief's "publishes the results ADR-0003 names" → Task 2; "wall temperature follows from the two equations" → Task 3; "`omc tests/check.mos` covers the new model" → Task 3; "`Room` stays compatible" → Task 2 leaves `Room.mo` untouched under option 1; under option 2 Task 1 must keep `simulate(HeatingLib.System)` output identical.
2. **Type consistency:** `T_wall`, `G_in`, `G_out`, `C_wall`, `T_wall_start` used identically in Tasks 2 and 3.
3. **Review Focus:** each of the four lines maps to a test in Task 2 or 3 — to be written at execution time.
4. **Proportion:** the plan lists equations, not Modelica bodies; no code blocks.
