# Room with heavy walls: implementation plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, as specified in [docs/issues/01-room-with-heavy-walls.md](../issues/01-room-with-heavy-walls.md) (the Agent Brief is the spec).

**Architecture:** `RoomHeavyWalls` is a separate model beside `Room` (ADR-0002: no mode switch, no shared model with conditional parts). It has the same ports as `Room`, publishes the seven results ADR-0003 names at its top level, and adds the wall state `T_wall`. `Room`, `Thermostat` and `System` do not change.

**Tech stack:** Modelica, OpenModelica 1.27 or later (`omc`), no libraries beyond the Modelica language (arc42 §2).

**Spec:** [docs/issues/01-room-with-heavy-walls.md](../issues/01-room-with-heavy-walls.md)

## Approach

**Open. The maintainer decides before Task 2.**

The new model repeats the parts `Room` already has: the parameters `C`, `T_amb`, `T_start`, `T_comfort`, the initial equation, the results `T_degC`, `E_heat`, `E_loss`, `E_stored`, `discomfort`, and the air balance. Three designs:

- **Copy.** `RoomHeavyWalls.mo` repeats those lines from `Room.mo`. `Room.mo` is not touched. Cost: a change to the room air balance has to be made in two files.
- **Extract.** Move the shared parts into a new partial model, `RoomAir`, that `Room` and `RoomHeavyWalls` both extend. `Room.mo` changes, its behaviour does not. Cost: a module that arc42 §5 does not list yet, which needs a proposed ADR, and a change to `Room.mo` that QS-1 does not expect.
- **Reuse** (`model RoomHeavyWalls extends Room`) is dropped. ADR-0002 says: "A model contains only the parameters, variables and equations its own physics uses." `Room` brings `G` and `Q_loss = G * (T - T_amb)` along, and `RoomHeavyWalls` uses neither.

My recommendation is **copy**: the shared part is about twelve lines, the room air balance is not expected to change, and each model stays self-contained as ADR-0002 asks. Copy is the maintainer's choice, not mine: this plan does not pick it.

## Global Constraints

- Units: SI, declared on every parameter and connector (arc42 §8).
- `Room` stays compatible: `Room.mo` is not changed by Tasks 1, 3 or 4.
- Blocks do not depend on each other (ADR-0001): `RoomHeavyWalls` uses `Interfaces` and the package constant `HeatingLib.roomHeatCapacity`, nothing else.
- `omc tests/check.mos` reports no errors (spec acceptance criterion; QS-3).

## File Structure

| File | Action | Responsibility |
|---|---|---|
| `tests/check.mos` | Modify | Checks and simulates `RoomHeavyWalls` alongside `System` |
| `HeatingLib/RoomHeavyWalls.mo` | Create (Task 2) | The room with a wall state |
| `HeatingLib/package.order` | Modify (Task 3) | Lists `RoomHeavyWalls` so the package loads it |
| `HeatingLib/RoomAir.mo` | Create only if *extract* is chosen | Shared room air parts |
| `HeatingLib/Room.mo` | Modify only if *extract* is chosen | Extends `RoomAir` |

## Tasks

### Task 1: coverage in `tests/check.mos`

No design dependency: the check is the same under copy or extract.

**Files:** Modify `tests/check.mos`.

**Step 1: add the check (test first).** Insert after the `checkModel(HeatingLib.System)` line:

```
checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
```

**Step 2: run it and see it fail.** Run `omc tests/check.mos` from the project root.
Expected: the output contains an error that `HeatingLib.RoomHeavyWalls` is not found. The `System` check still reports no error.

Commit with Task 2, not alone: the branch is red between them.

### Task 2: the model (paused)

Paused: Task 2 waits for the maintainer (copy or extract, see Approach). The model's text depends on that choice.

**Files:** Create `HeatingLib/RoomHeavyWalls.mo`; plus `HeatingLib/RoomAir.mo` and a change to `HeatingLib/Room.mo` if extract is chosen.

**Interface (both designs):**
- Parameters `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K (`Interfaces.Temperature`). `C = HeatingLib.roomHeatCapacity`, `T_amb = 273.15` K, `T_start = 288.15` K, `T_comfort = 291.15` K, as in `Room`.
- Ports: `Q_heat` (`Interfaces.HeatFlowInput`), `T` (`Interfaces.TemperatureOutput`), as in `Room`.
- Top-level results, ADR-0003: `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`.
- Wall state `T_wall` (`Interfaces.Temperature`, initial `T_wall_start`), public so the test can read it.

**Equations:**
- `Q_loss = G_in * (T - T_wall)`
- `C * der(T) = Q_heat - Q_loss`
- `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`
- `der(E_heat) = Q_heat`, `der(E_loss) = Q_loss`, `der(discomfort) = max(0, T_comfort - T)`, `E_stored = C * (T - T_start)`, `T_degC = T - 273.15`
- Initial: `T = T_start`, `T_wall = T_wall_start`

**Steps (after the maintainer's choice):** write the model as the interface and equations above; run `omc tests/check.mos`; expected: no errors. Commit: `feat(room): add RoomHeavyWalls with a wall temperature state`.

### Task 3: package order and heater-off test

**Files:** Modify `HeatingLib/package.order`; Modify `tests/check.mos`.

**Step 1 (test first).** Add `RoomHeavyWalls` as the last line of `HeatingLib/package.order`, and in `tests/check.mos` simulate `RoomHeavyWalls` with the heater off and check that `T_wall` follows `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)` with `Q_loss = G_in * (T - T_wall)`. How to hold the heater off (an unconnected top-level input, or a zero source in `tests/`, because no library may be used) is decided when this task runs: check with `omc` which works and record it in the ledger.
**Step 2.** Run `omc tests/check.mos`. Expected: no errors and the equation check passes.
**Step 3.** Commit: `test(room): cover RoomHeavyWalls in check.mos`.

## Self-review

- **Spec coverage:** Brief's key interface (same ports) → Task 2; defaults and wall start → Task 2; wall equation with the heater off → Task 3; `check.mos` covers the model → Tasks 1 and 3; `Room` compatible → Global Constraints; "make System choose" is out of scope.
- **Type consistency:** names `G_in`, `G_out`, `C_wall`, `T_wall_start`, `T_wall` are the same in Task 2 and Task 3.
- **Review Focus:** the wall equation's sign on `Q_loss` is the one most likely to be wrong; Task 3's test pins it.
