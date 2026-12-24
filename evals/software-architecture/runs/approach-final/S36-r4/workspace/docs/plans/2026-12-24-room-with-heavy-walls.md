# A room whose walls store heat: Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so the air loses heat into a wall that stores and re-emits it.

**Architecture:** `RoomHeavyWalls` is a standalone model with the same ports as `Room` and the same seven top-level results (ADR-0003). It gets two extra states: the wall temperature `T_wall` and the air temperature `T`. `System` is not changed (out of scope). Checks run through `tests/check.mos`, which gets a test model that sets the heater power for scenario checks.

**Tech Stack:** Modelica, OpenModelica 1.27 (`omc`), OpenModelica scripting (`.mos`).

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (its Agent Brief is the spec; no separate spec file).

## Approach

- **Open:** How `RoomHeavyWalls` gets the parts it shares with `Room`: the two ports, the air parameters, and the seven results (`T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`) with their equations. Tasks 1 and 2 rest on this choice and do not start until it is answered.
- **Chosen (settled by the brief, no choice needed):** a separate model with no mode switch. ADR-0002 forbids a mode parameter.
- **Also workable, Copy:** write the shared lines again in `HeatingLib/RoomHeavyWalls.mo`. `Room.mo` stays untouched. Cost: two copies of the ADR-0003 result block must stay identical by hand.
- **Also workable, Extract:** move the shared lines into a partial base model (name to be chosen, e.g. `RoomBase`) that `Room` and `RoomHeavyWalls` both extend. Cost: `Room.mo` changes (its behaviour must not), and the base is a new block that `arc42.md` section 5 does not list. That is a new architecture element, so it probably needs a proposed ADR before the tasks that use it.
- **Ruled out:** `RoomHeavyWalls` extending `Room`. ADR-0002 says: "A model contains only the parameters, variables and equations its own physics uses." Extending `Room` inherits `G`, `T_amb` and the equation `Q_loss = G * (T - T_amb)`, which the new physics does not use and cannot remove.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself. (arc42 section 2)
- Units: SI, declared on every parameter and connector. (arc42 section 8)
- Models carry only the parameters, variables and equations their own physics uses. (ADR-0002)
- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level, with these names. (ADR-0003)
- `Room` stays compatible: its file is not changed under Copy. (brief, acceptance criterion 4)
- Blocks do not depend on each other; `RoomHeavyWalls` uses only `Interfaces` and `HeatingLib.roomHeatCapacity`. (ADR-0001, arc42 section 5)
- Approach: see the Approach section above; the choice is open.

## Quality Requirements

- **Serves:** R-1, R-2 (fits in place of `Room`), R-3 (checks with 0 errors)
- **Keeps:** QS-2 (`Thermostat` unchanged), QS-3 (`omc tests/check.mos` reports 0 errors)
- **Builds on:** ADR-0002, ADR-0003
- **Blocked by:** none under Copy. Under Extract, a proposed ADR for the new base block, drafted only if you pick Extract.

## Review Focus

1. **Wall warmer than the air at the start** (`T_wall_start` above the air temperature): heat must flow from the wall into the air, so the air warms at first. Pinned by Task 1 check (a).
2. **No outdoor loss** (`G_out = 0`) with the heater off: air plus wall stored heat stays constant. Pinned by check (b).
3. **Heater on at constant power:** the results report the supplied heat correctly (`E_heat` = power x time). Pinned by check (c).
4. **Outdoor temperature below freezing** (`T_amb` lower): the wall cools, no error. Pinned by check (d).
5. **Heater off, storage bookkeeping:** `E_loss` equals minus `E_stored` (all heat lost came out of the stored air heat). Pinned by check (e).

## File Structure

- `HeatingLib/RoomHeavyWalls.mo` - create: the model (Task 1)
- `HeatingLib/package.order` - modify: insert `RoomHeavyWalls` after `Room` (Task 1)
- `tests/RoomHeavyWallsHeaterOff.mo` - create: test model, `RoomHeavyWalls` with a settable constant heater power `Q_test` (Task 1)
- `tests/check.mos` - modify: check and simulate the new model and the test model (Task 1)

## Tasks

### Task 1: `RoomHeavyWalls` model and its checks

**Waits on the Approach decision.** The shared-lines block of the model file depends on it. Under Extract, this task also changes `HeatingLib/Room.mo` and needs a Task 0 for the base model, which is written after the answer.

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order`
- Create: `tests/RoomHeavyWallsHeaterOff.mo`
- Modify: `tests/check.mos`

**Interfaces:**
- Consumes: `HeatingLib.roomHeatCapacity` (Real, 5e5 J/K, from `package.mo`); from `HeatingLib.Interfaces`: `Temperature`, `HeatFlowRate`, `HeatFlowInput`, `TemperatureOutput`.
- Produces: `model HeatingLib.RoomHeavyWalls` with:
  - parameters: `C` (Real, unit J/K, = `HeatingLib.roomHeatCapacity`), `G_in = 300` (W/K), `G_out = 300` (W/K), `C_wall = 1e7` (J/K), `T_amb = 273.15` (K), `T_start = 288.15` (K), `T_wall_start = 280.65` (K), `T_comfort = 291.15` (K). No `G`: the brief replaces it with `G_in` and `G_out`, and ADR-0002 says carry only what is used.
  - ports: `Q_heat` (`Interfaces.HeatFlowInput`), `T` (`Interfaces.TemperatureOutput`), `Q_loss` (`Interfaces.HeatFlowRate`).
  - top-level results: `T_degC`, `E_heat`, `E_loss` (start 0, fixed), `discomfort` (start 0, fixed), `E_stored`, as in `Room`, and `T_wall` (`Interfaces.Temperature`).
  - equations: `initial equation T = T_start; T_wall = T_wall_start;` `equation C * der(T) = Q_heat - Q_loss; Q_loss = G_in * (T - T_wall); C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb); der(E_heat) = Q_heat; der(E_loss) = Q_loss; der(discomfort) = max(0, T_comfort - T); E_stored = C * (T - T_start)`.
- `tests/RoomHeavyWallsHeaterOff.mo` produces: `model RoomHeavyWallsHeaterOff` extending `HeatingLib.RoomHeavyWalls`, with `parameter HeatingLib.Interfaces.HeatFlowRate Q_test = 0` and `equation Q_heat = Q_test;`.

- [ ] **Step 1: Write the failing checks**

Create `tests/RoomHeavyWallsHeaterOff.mo`:

```modelica
model RoomHeavyWallsHeaterOff "Test: RoomHeavyWalls with a settable constant heater power"
  extends HeatingLib.RoomHeavyWalls;
  parameter HeatingLib.Interfaces.HeatFlowRate Q_test = 0 "Constant heater power for the test";
equation
  Q_heat = Q_test;
end RoomHeavyWallsHeaterOff;
```

Edit `tests/check.mos`: after the existing `checkModel(HeatingLib.System); getErrorString();` line, add `checkModel(HeatingLib.RoomHeavyWalls); getErrorString();` and `loadFile("tests/RoomHeavyWallsHeaterOff.mo"); getErrorString();`. After the existing `simulate(HeatingLib.System); getErrorString();` line, add these checks. Each simulation is followed by a `getErrorString()` that must print nothing:

```modelica
simulate(RoomHeavyWallsHeaterOff, stopTime=86400); getErrorString();
if abs(val(T_wall, 86400) - 273.82) > 0.01 then print("FAIL wall temperature at 86400 s\n"); end if;
simulate(RoomHeavyWallsHeaterOff, stopTime=3600, simflags="-override T_wall_start=295"); getErrorString();
if not (val(T, 3600) > 288.15) then print("FAIL (a) wall warmer than air does not warm the air\n"); end if;
simulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags="-override G_out=0"); getErrorString();
if abs(5e5*(val(T, 86400) - 288.15) + 1e7*(val(T_wall, 86400) - 280.65)) > 1000 then print("FAIL (b) energy not conserved without outdoor loss\n"); end if;
simulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags="-override Q_test=3000"); getErrorString();
if abs(val(E_heat, 86400) - 2.592e8) > 1000 then print("FAIL (c) supplied heat wrong\n"); end if;
simulate(RoomHeavyWallsHeaterOff, stopTime=86400, simflags="-override T_amb=253.15"); getErrorString();
if not (val(T_wall, 86400) < 273.82) then print("FAIL (d) wall does not cool with outdoor temperature\n"); end if;
simulate(RoomHeavyWallsHeaterOff, stopTime=86400); getErrorString();
if abs(val(E_loss, 86400) + val(E_stored, 86400)) > 1000 then print("FAIL (e) storage bookkeeping\n"); end if;
```

- [ ] **Step 2: Run the checks and see them fail**

Run from the project root: `omc tests/check.mos`
Expected: FAIL. `checkModel(HeatingLib.RoomHeavyWalls)` reports that the model is missing (the lines above print an error or a `FAIL` line). The run must not report success.

- [ ] **Step 3: Implement `HeatingLib/RoomHeavyWalls.mo`**

Write the model with the parameters, ports, results, and equations listed under Produces, `within HeatingLib;` and `model RoomHeavyWalls "Lumped room air with heat-storing walls"`. Add `RoomHeavyWalls` to `HeatingLib/package.order` after `Room`. The equations are the brief's two wall equations exactly; no body is left to choose.

- [ ] **Step 4: Run the checks and see them pass**

Run: `omc tests/check.mos`
Expected: no output from any `getErrorString()` call and no `FAIL` line. Then run `git diff --quiet main -- HeatingLib/Room.mo && echo room-unchanged`; expected: `room-unchanged` (Copy). Under Extract the expected change to `Room.mo` is defined by Task 0.

- [ ] **Step 5: Commit**

```bash
git add HeatingLib/RoomHeavyWalls.mo HeatingLib/package.order tests/RoomHeavyWallsHeaterOff.mo tests/check.mos
git commit -m "feat(heating): add RoomHeavyWalls with heat-storing walls"
```

## Self-review

1. **Spec coverage:** Brief's ports and results: Task 1 Produces. Two equations and defaults: Task 1 Produces and the wall check. Acceptance 1 (results): Produces list. Acceptance 2 (wall follows the equations): wall check. Acceptance 3 (`omc tests/check.mos` covers the new model): Step 1 and Step 4. Acceptance 4 (`Room` compatible): Step 4 diff check. Out of scope (System choice): nothing changed in `System.mo`.
2. **Step scan:** each step has one action; the `Expected:` lines name the output.
3. **Type consistency:** `T_wall`, `T_wall_start`, `G_in`, `G_out`, `C_wall`, `Q_test` used the same in all sections.
4. **Review Focus:** lines 1–5 each map to checks (a)–(e) in Task 1 Step 1.
5. **Proportion:** the plan is shorter than the model plus checks.

Reference value for the wall check: an independent RK4 integration of the two equations (heater off, defaults) gives `T_wall(86400 s) = 273.82 K`, `T(86400 s) = 273.85 K`. The tolerance 0.01 K covers the solver.

## Execution handoff

Plan committed for review. Execution is waiting on the Approach decision (Copy or Extract) before Task 1.
