# A room whose walls store heat Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose air loses heat into a wall that stores it and passes it on outdoors, with the results ADR-0003 names.

**Architecture:** `RoomHeavyWalls` is a separate model beside `Room` (ADR-0002: variants are separate models), with the same ports and the same top-level results. It adds one state, `T_wall`, and two conductances. `Room.mo`, `Thermostat.mo` and `System.mo` do not change in the copy design.

**Tech Stack:** Modelica, OpenModelica 1.27 (`omc`), the `tests/check.mos` script.

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (its Agent Brief).

## Approach

- **Open:** How `RoomHeavyWalls` obtains the air balance and the results Room already has (`C * der(T) = Q_heat - Q_loss`, `der(E_heat)`, `der(E_loss)`, `der(discomfort)`, `E_stored`, `T_degC`, the `T_comfort` and `T_start` parameters). Two designs are left, and the maintainer picks:
  - **Copy:** `RoomHeavyWalls.mo` repeats those declarations and equations. `Room.mo` stays unchanged, so `Room` is compatible in the strictest sense. Cost: about 15 duplicated lines; a change to the air balance has to be made in two files.
  - **Extract:** a new `partial` model `RoomAir` (in its own file, listed in `package.order` before `Room`) holds the shared air balance and results. `Room` and `RoomHeavyWalls` both extend it. Cost: `Room.mo` changes (its behaviour must not), a new module the documents do not list yet, and a proposed ADR for the new block (see Quality Requirements).
- **Also workable:** none.
- **Ruled out:** `RoomHeavyWalls extends Room` - ADR-0002: "A model contains only the parameters, variables and equations its own physics uses." Extending `Room` inherits `G` and the equation `Q_loss = G * (T - T_amb)`, which the heavy-wall physics does not use, and that equation cannot be removed in a subclass.

The steps of Task 1 are written for the copy design. For extract, Task 1 gets one extra file (`RoomAir.mo`), one changed file (`Room.mo`), and the same tests. **Task 1 waits for the maintainer's answer.** Nothing in Task 1 is written before the answer.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself (arc42 section 2).
- SI units declared on every parameter and connector (arc42 section 8).
- Blocks exchange signals only through the connectors in `Interfaces`; `System` wires them (arc42 section 4).
- A model carries only the parameters, variables and equations its own physics uses; no mode parameter or conditional component (ADR-0002).
- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored` and `discomfort` at its own top level, under these names (ADR-0003).
- `omc tests/check.mos` reports no errors (spec acceptance criterion; QS-3).
- The existing `Room` stays compatible: same parameters, same results, same behaviour (spec).
- Test scripts and parameter defaults are left to the building blocks (ADR-0001).

## Quality Requirements

- **Serves:** R-2 (swap the room for another variant without touching the rest), R-3 (every model checks and simulates).
- **Keeps:** QS-2 (`Thermostat` works unchanged with the new room: same `T` and `Q_heat` ports), QS-3 (`omc tests/check.mos` runs with 0 errors).
- **Builds on:** ADR-0001, ADR-0002, ADR-0003.
- **Blocked by:** none for the copy design. For the extract design: a new block `RoomAir` is a new building block and needs a proposed ADR, to be drafted with `domain-modeling` and committed alone before Task 1 starts.

## Review Focus

1. Heat flow direction: with the air warmer than the wall, heat must flow into the wall (`Q_loss > 0`), and the wall must lose it to the outdoors. A sign error here still checks and simulates. Test: Task 1, Step 3 (wall equation check).
2. Heater on: a non-zero `Q_heat` must warm the air, not the wall. Test: Task 1, Step 3 (heater-on check: air rises faster with `Q_heat = 3000` W than with `Q_heat = 0`).
3. Results under ADR-0003 names are present at the top level of the result file, so the comparison scripts can read them. Test: Task 1, Step 3 (names check).
4. The wall starts at `T_wall_start` (280.65 K), below the air start (288.15 K), so heat leaves the air at `t = 0`. Test: Task 1, Step 3 (initial value check).
5. `Room` is unchanged in behaviour. Test: Task 1, Step 3 (existing `System` still checks and simulates, as in the current script).

## File Structure

- `HeatingLib/RoomHeavyWalls.mo` - Create. The model.
- `HeatingLib/package.order` - Modify. Add `RoomHeavyWalls` after `Room`.
- `tests/check.mos` - Modify. Add the checks for the new model.
- `docs/architecture/arc42.md` - Modify. One row in the section 5 building block table.
- (extract only) `HeatingLib/RoomAir.mo` - Create; `HeatingLib/Room.mo` - Modify (extend `RoomAir`, behaviour unchanged).

## Tasks

### Task 1: `RoomHeavyWalls` model

**Status:** Paused: Task 1 — waits for the maintainer (copy or extract, see Approach).

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order` (add the line `RoomHeavyWalls` after `Room`)
- Modify: `tests/check.mos`
- Modify: `docs/architecture/arc42.md` (section 5 table: row `RoomHeavyWalls` - "heat balance of the room air and a heavy wall" - "`Interfaces`")

**Interfaces:**
- Consumes: `HeatingLib.roomHeatCapacity` (package constant, `HeatingLib/package.mo`); `Interfaces.Temperature`, `Interfaces.HeatFlowRate`, `Interfaces.HeatFlowInput`, `Interfaces.TemperatureOutput` (`HeatingLib/Interfaces.mo`).
- Produces: `HeatingLib.RoomHeavyWalls` with these public names:
  - parameters `C` (J/K, default `HeatingLib.roomHeatCapacity`), `C_wall` (J/K, `1e7`), `G_in` (W/K, `300`), `G_out` (W/K, `300`), `T_amb` (K, `273.15`), `T_start` (K, `288.15`), `T_wall_start` (K, `280.65`), `T_comfort` (K, `291.15`);
  - connectors `Q_heat` (`Interfaces.HeatFlowInput`), `T` (`Interfaces.TemperatureOutput`);
  - variables `T_wall` (`Interfaces.Temperature`), `Q_loss`, `T_degC`, `E_heat`, `E_loss`, `discomfort`, `E_stored`, all with the same units and meaning as in `Room`.
  - No `G` parameter (ADR-0002).

- [ ] **Step 1: Write the failing structural check**

In `tests/check.mos`, after the existing `checkModel(HeatingLib.System); getErrorString();` line, add:

```modelica
checkModel(HeatingLib.RoomHeavyWalls); getErrorString();
```

- [ ] **Step 2: Run it and see it fail**

Run: `omc tests/check.mos`
Expected: the `getErrorString()` output after `checkModel(HeatingLib.RoomHeavyWalls)` names `HeatingLib.RoomHeavyWalls` as not found. The `System` check still passes.

- [ ] **Step 3: Implement the model and the wall check**

Create `HeatingLib/RoomHeavyWalls.mo` with the interface above, and these equations (copy design: the air balance and results are written out, as in `Room.mo`):

```modelica
initial equation
  T = T_start;
  T_wall = T_wall_start;
equation
  C * der(T) = Q_heat - Q_loss;
  C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb);
  Q_loss = G_in * (T - T_wall);
  der(E_heat) = Q_heat;
  der(E_loss) = Q_loss;
  der(discomfort) = max(0, T_comfort - T);
```

with `T_degC` and `E_stored` declared as in `Room.mo`.

Add the line `RoomHeavyWalls` to `HeatingLib/package.order`, after `Room`.

Append to `tests/check.mos`:

```modelica
simulate(HeatingLib.RoomHeavyWalls, stopTime = 86400); getErrorString();
```

Then, in the same file, check the wall equation at four times (heater off: `Q_heat` is unconnected and defaults to 0). Use a finite difference over ±1 s for `der(T_wall)`, and require the residual of `C_wall * der(T_wall) - (G_in * (T - T_wall) - G_out * (T_wall - T_amb))` to be below 5 W at `t` = 3600, 21600, 43200, 86400 s. Print the residuals.

Check the names: after the simulation, `readSimulationResultVars` or `val()` on each of `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` must succeed.

Check the heater-on case: a second `RoomHeavyWalls` model instance with `Q_heat = 3000` W (set in a test wrapper such as `HeatingLib.RoomHeavyWalls` modified with `Q_heat` as a fixed input in a small `tests/` model) gives a larger `T` at 3600 s than the heater-off run.

Check the initial value: `val(T_wall, 0) = 280.65` and `val(T, 0) = 288.15`.

Keep `checkModel(HeatingLib.System)` in place: it proves `Room` is unchanged in behaviour.

- [ ] **Step 4: Run it and see it pass**

Run: `omc tests/check.mos`
Expected: every `getErrorString()` returns the empty string; the residuals are below 5 W; `Check of HeatingLib.RoomHeavyWalls completed successfully.` appears; `System` still checks.

If OMC rejects an unconnected top-level input for `RoomHeavyWalls`, do not change the model's ports. Record the error and the chosen workaround in the ledger as a Ruling.

- [ ] **Step 5: Update arc42 and commit**

Add the section 5 row (see Files). Then:

```bash
git add HeatingLib/RoomHeavyWalls.mo HeatingLib/package.order tests/check.mos docs/architecture/arc42.md
git commit -m "feat: add RoomHeavyWalls, a room whose walls store heat"
```

## Self-review

1. **Spec coverage:** Desired behaviour (equations, defaults) - Task 1 Step 3. Acceptance: ADR-3 results - Step 3 names check; heater-off wall equation - Step 3 residual check; `omc` reports no errors - Step 4; `Room` compatible - Step 3 (`System` check). Out of scope (`System` choosing) - not touched.
2. **Step scan:** each step names its file, its check and its expected output. The model body is given in full; the check items are concrete values.
3. **Type consistency:** the names `T`, `T_wall`, `Q_loss`, `Q_heat`, `C_wall`, `G_in`, `G_out`, `T_wall_start` are the same in Interfaces, Steps 3 and 4.
4. **Review Focus:** each of the five lines has a check in Task 1 Step 3.
5. **Proportion:** one task, one model file; the spec is about 30 lines.

## Execution handoff

Task 1 is paused on the Approach question. Run continues once the maintainer picks copy or extract.
