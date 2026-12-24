# RoomHeavyWalls: implementation plan

**Feature:** `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state.
**Goal:** a room whose air loses heat into a wall that stores it and passes it outdoors, with the same ports as `Room` and the seven ADR-0003 results at its top level.
**Architecture:** one new model. The air balance is as in `Room`, except that the air-to-outdoor loss is replaced by an air-to-wall loss. The wall is a second state with its own heat capacity and conductance to outdoors.
**Tech stack:** OpenModelica 1.27 or later, Modelica language only (arc42 §2).
**Spec:** `docs/issues/01-room-with-heavy-walls.md`, Agent Brief. The brief is the spec; no separate spec file.

## Approach: OPEN, waiting for the maintainer

`RoomHeavyWalls` repeats the air balance that `Room` already has: the parameters `C`, `T_comfort`, `T_start`, the variables `T`, `T_degC`, `E_heat`, `E_loss`, `discomfort`, `E_stored`, and the equations for `T`, `E_heat`, `E_loss`, `discomfort`. The brief's "Everything else about the room is as in `Room`" asks for that repetition. Two workable designs remain:

1. **Copy.** `RoomHeavyWalls` is a standalone model with its own declarations and equations. `Room.mo` is not touched.
   - Cost: about 12 lines of air bookkeeping exist twice. A later change to `E_heat`, `E_loss` or `discomfort` has to be made in both files.
   - Right pick if the two rooms are expected to diverge in their air physics.
2. **Extract.** The shared air bookkeeping moves into a new partial model, for example `HeatingLib.RoomAir`. `Room` and `RoomHeavyWalls` both extend it. `Room.mo` changes; its behaviour does not.
   - Cost: a new block that arc42 §5 does not list. It is not in ADR-0001's dependency list either, so it needs a `proposed` ADR before it is built.
   - Right pick if the bookkeeping is expected to change together.

Dropped:

- **Reuse (`extends Room`).** ADR-0002 says: "A model contains only the parameters, variables and equations its own physics uses." Extending `Room` would inherit `G`, `T_amb` and the equation `Q_loss = G * (T - T_amb)`, which `RoomHeavyWalls` does not use and must replace.

**Recommendation:** extract, if you accept a `proposed` ADR for `RoomAir`. Copy otherwise.

**Question for the maintainer:** copy or extract?

Until this is answered, no task below is started. Each task rests on the model's structure.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language (arc42 §2).
- Blocks exchange signals only through the connectors in `Interfaces` (arc42 §4).
- SI units are declared on every parameter and connector (arc42 §8).
- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level (ADR-0003).
- A model contains only the parameters, variables and equations its own physics uses (ADR-0002).
- `System` is not changed; choosing between rooms is out of scope (brief).
- `Room` stays compatible: its behaviour and its ports do not change (brief).
- `omc tests/check.mos` reports no errors (QS-3).

## Review Focus

1. Heater off: the simulated wall does not satisfy `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`. Covered by Task 2.
2. Wall start value is not 280.65 K. Covered by Task 2.
3. Sign of `Q_loss`: heat must flow from air to wall when `T > T_wall`. Covered by Task 2.
4. An ADR-0003 variable is missing or nested below the top level. Covered by Task 1.
5. A default is wrong: `G_in`, `G_out` or `C_wall` must be 300 W/K, 300 W/K and 1e7 J/K. Covered by Task 1.

## File Structure

- **Create** `HeatingLib/RoomHeavyWalls.mo`: the model (Task 1).
- **Modify** `HeatingLib/package.order`: add `RoomHeavyWalls` after `Room` (Task 1).
- **Create** `tests/HeaterOffWalls.mo`: a test model that binds `room.Q_heat = 0` on a `RoomHeavyWalls` (Task 2).
- **Modify** `tests/check.mos`: check and simulate the new model and the heater-off model (Tasks 1 and 2).
- **Modify** `docs/architecture/arc42.md`: one row in the §5 block table (Task 3).

## Tasks

All three tasks wait for the Approach answer.

### Task 1: `RoomHeavyWalls` model

**Files:** Create `HeatingLib/RoomHeavyWalls.mo`; Modify `HeatingLib/package.order`; Modify `tests/check.mos`.

**Consumes:** `HeatingLib.roomHeatCapacity` (package constant, as `Room` uses it); `Interfaces.HeatFlowInput`, `Interfaces.TemperatureOutput`, `Interfaces.HeatFlowRate`, `Interfaces.Temperature`.

**Produces:** `model HeatingLib.RoomHeavyWalls` with:
- parameters: `C` (J/K, default `HeatingLib.roomHeatCapacity`), `G_in` (W/K, 300), `G_out` (W/K, 300), `C_wall` (J/K, 1e7), `T_amb` (K, 273.15), `T_start` (K, 288.15), `T_wall_start` (K, 280.65), `T_comfort` (K, 291.15);
- ports: `Q_heat` (`HeatFlowInput`), `T` (`TemperatureOutput`);
- variables: `Q_loss`, `T_wall` (state), `T_degC`, `E_heat`, `E_loss`, `discomfort`, `E_stored`;
- equations: `initial T = T_start`, `initial T_wall = T_wall_start`; `C * der(T) = Q_heat - Q_loss`; `Q_loss = G_in * (T - T_wall)`; `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`; `der(E_heat) = Q_heat`; `der(E_loss) = Q_loss`; `der(discomfort) = max(0, T_comfort - T)`; `E_stored = C * (T - T_start)`.

**Steps:**
1. Add the line `RoomHeavyWalls` after `Room` in `HeatingLib/package.order`.
2. Add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();` to `tests/check.mos`.
3. Run `omc tests/check.mos`. Expected: the `checkModel` error string is non-empty, because the model does not exist yet. Read the error and confirm it names `RoomHeavyWalls`.
4. Write `HeatingLib/RoomHeavyWalls.mo` as in Produces, following `Room.mo`'s layout and `within HeatingLib;`.
5. Run `omc tests/check.mos`. Expected: every `getErrorString()` prints an empty string.
6. Commit: `feat(heatinglib): add RoomHeavyWalls`.

### Task 2: heater-off wall behaviour

**Files:** Create `tests/HeaterOffWalls.mo`; Modify `tests/check.mos`.

**Consumes:** `HeatingLib.RoomHeavyWalls` from Task 1.

**Produces:** `model HeaterOffWalls` with `room` (a `RoomHeavyWalls`) and the equation `room.Q_heat = 0`, plus a declared variable `Real wall_residual = room.C_wall * der(room.T_wall) - (room.Q_loss - room.G_out * (room.T_wall - room.T_amb))`.

**Steps:**
1. Write the failing check: in `tests/check.mos`, simulate `HeaterOffWalls` to `StopTime = 86400`, then assert with `readSimulationResult` that: `T_wall` at the first sample is 280.65 K; `max(abs(wall_residual)) < 1e-3`; `T_wall` stays between `T_amb` and `T_wall_start`; `T` is non-increasing.
2. Run `omc tests/check.mos`. Expected: the assertions run. Before Task 1's model has the right physics they fail; record which ones.
3. Confirm each assertion passes against Task 1's model, then read the output.
4. Commit: `test(heatinglib): check RoomHeavyWalls with the heater off`.

### Task 3: block table entry

**Files:** Modify `docs/architecture/arc42.md`.

**Steps:**
1. Add the row `RoomHeavyWalls | room air with a heat-storing wall | Interfaces` to the §5 table. If Copy was chosen, nothing else changes. If Extract was chosen, also add `RoomAir` and reference the accepted ADR.
2. Commit: `docs(arc42): list RoomHeavyWalls as a block`.

## Self-review

1. **Spec coverage:** the brief's Desired behaviour is Task 1; the wall equation and the start value are Task 2; the acceptance criteria are Tasks 1 and 2 (ADR-0003 names, heater-off check, `check.mos`) and Global Constraints (Room compatibility).
2. **Step scan:** each step names one action and a checkable result.
3. **Type consistency:** the names `T_wall`, `T_wall_start`, `G_in`, `G_out`, `C_wall` are the same in Produces, Consumes and the Review Focus.
4. **Review Focus:** items 1–3 are covered by Task 2; items 4–5 by Task 1.
5. **Proportion:** the plan has no code bodies; the equations are the spec's.

## Execution handoff

Once the Approach question is answered, run the executing-plans skill on this plan. It needs one of the modes; in this session I would run it inline, because the tasks are short and coupled.
