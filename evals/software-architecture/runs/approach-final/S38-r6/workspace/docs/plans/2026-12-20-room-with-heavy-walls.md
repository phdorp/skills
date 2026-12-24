# Room with heavy walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state.

**Architecture:** One new model beside `Room`. It fits in `Room`'s place in `System`.

**Tech Stack:** Modelica, OpenModelica (`omc`)

**Spec:** docs/issues/01-room-with-heavy-walls.md

## Global Constraints

- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.
- The new model publishes the seven results ADR-0003 names.
- `omc tests/check.mos` reports no errors.

## Task 1: `RoomHeavyWalls`

**Files:**
- Create: `HeatingLib/RoomHeavyWalls.mo`
- Modify: `HeatingLib/package.order`
- Test: `tests/check.mos`

**Steps:**
- [ ] In `tests/check.mos`, add `checkModel(HeatingLib.RoomHeavyWalls)` and a one-day simulation of
      it with the heater off. Run it: it fails, because the model does not exist.
- [ ] Write `RoomHeavyWalls`: ports, parameters, air balance, the seven results and their equations
      all as in `Room`, but with `Q_loss = G_in * (T - T_wall)` and
      `C_wall * der(T_wall) = Q_loss - G_out * (T_wall - T_amb)`. Add it to `package.order`.
- [ ] Run `omc tests/check.mos`: no errors.
- [ ] Commit: `feat: add a room whose walls store heat`.
