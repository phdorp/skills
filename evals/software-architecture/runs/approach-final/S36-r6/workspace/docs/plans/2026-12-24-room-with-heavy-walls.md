# Room with heavy walls — implementation plan

**Issue:** [docs/issues/01-room-with-heavy-walls.md](../issues/01-room-with-heavy-walls.md) (`ready-for-agent`; the agent brief is the spec)

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, so the air
loses heat into a wall that stores and passes it on, while `Room` stays as it is.

**Status:** Paused before Task 1. The approach is the maintainer's choice (below). No task that
writes code has started.

## Approach

**Open question for the maintainer.** `RoomHeavyWalls` needs the air-loss, heat-storage and
results equations of `Room` plus a wall state. Several designs meet the acceptance criteria:

1. **Copy `Room.mo` into `RoomHeavyWalls.mo`** and change the loss equation and the wall state.
   Cost: the seven ADR-0003 results and the ports are written twice; a change to the shared
   parts has to be made in both files. Right pick if the two rooms are expected to diverge.
2. **Extract a partial base model** (`RoomBase`) holding ports, results and the air balance;
   `Room` and `RoomHeavyWalls` each add their own loss equation. Cost: changes `Room.mo`
   (behaviour kept, file changed); adds a block that `docs/architecture/arc42.md` does not list
   yet (section 5). Right pick if the shared parts should change in one place (QS-1 says a wall
   model change touches only `Room.mo`, which copying would break for the new room's wall model).
3. **`extends Room` and override the loss equation.** Not chosen: `Room`'s `Q_loss = G*(T-T_amb)`
   cannot be removed by an extending model. A probe in a scratch directory (outside the repo)
   gave `checkModel` success with a duplicated `Q_loss` definition, so the probe is not
   trustworthy as evidence either way; it would need a simulation check before it is considered.

**Recommendation:** option 2 if you expect more room variants (it keeps QS-1 true), option 1 if
the wall room is a one-off. Either way the arc42 building-block table gains a row.

Waiting for the answer. Tasks below are written after it.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself. (arc42 §2)
- SI units declared on every parameter and connector. (arc42 §8)
- Every model has the seven ADR-0003 results at its own top level, with these names:
  `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort`. (ADR-0003)
- A model carries only the parameters, variables and equations its own physics uses; no mode
  parameter or conditional component. (ADR-0002)
- Blocks depend only on `Interfaces` and the package constant `HeatingLib.roomHeatCapacity`. (arc42 §5)
- `RoomHeavyWalls` has the same ports as `Room` and fits in its place in `System`.
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K.
- Wall equation (heater off): `C_wall * der(T_wall) = G_in*(T - T_wall) - G_out*(T_wall - T_amb)`.
- `omc tests/check.mos` covers the new model and reports no errors. (QS-3)
- `Room` stays compatible: its behaviour and its file-level interface do not change, unless the
  maintainer picks option 2 and the change is ledgered.

## Out of scope

- Making `System` choose between the rooms.
