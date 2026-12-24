# Room With Heavy Walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state, per the issue brief.

**Architecture:** Air loses heat into a wall state `T_wall`; the wall stores it and passes it on outdoors. The model publishes the seven ADR-0003 results at its top level, and its ports match `Room` so it fits in `System` in place of `Room`.

**Tech Stack:** Modelica, OpenModelica 1.27 or later (`omc tests/check.mos`).

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (Agent Brief; the brief is the spec for this `ready-for-agent` issue). Governing decisions: ADR-0002 (models carry only what they use), ADR-0003 (results at the top level).

## Approach

- **Open:** Where the shared room code lives. `RoomHeavyWalls` repeats most of `Room` (ports, air balance, the seven ADR-0003 results, initial air temperature). Pick one:
  - **Copy:** a new `HeatingLib/RoomHeavyWalls.mo` with its own copy of those declarations. Costs: about a dozen duplicated declarations; a change to the air balance or the results must be made in two files, which works against QS-1 (`docs/architecture/arc42.md` §10).
  - **Extract:** a new partial model `RoomBase` in `HeatingLib` holding the shared ports, air balance and results. `Room` and `RoomHeavyWalls` both extend it, and `Room.mo` changes but keeps its behaviour. Costs: a new building block not listed in arc42 §5; a new dependency edge `Room → RoomBase` that ADR-0001's central list covers, so it needs a proposed ADR accepted first.
- **Ruled out:** `RoomHeavyWalls extends Room` - ADR-0002: "A model contains only the parameters, variables and equations its own physics uses." Inheriting `Room` would bring `G`, `T_amb` and the `Q_loss = G * (T - T_amb)` equation along.
- **Dropped:** containing `Room` and adding a wall to it - `Room`'s loss equation is fixed, so this would need the change `Extract` makes.

My recommendation: Extract, because it keeps QS-1 true for the air balance. It needs the `RoomBase` ADR accepted first. If you prefer to avoid the new block and the ADR, pick Copy.

Until this is answered, no task below rests on it. The tasks are written after the pick.

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language itself (arc42 §2).
- Units: SI, declared on every parameter and connector (arc42 §8).
- Parameter defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K (issue brief).
- `RoomHeavyWalls` has the same ports as `Room`; `Room` stays compatible (issue brief).
- `omc tests/check.mos` reports no errors (issue brief; arc42 QS-3).

## Tasks

Not yet written. They follow the answer to **Approach**.
