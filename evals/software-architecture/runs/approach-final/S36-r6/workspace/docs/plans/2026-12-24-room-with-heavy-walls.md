# RoomHeavyWalls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose walls store heat, as specified in `docs/issues/01-room-with-heavy-walls.md`.

**Architecture:** `RoomHeavyWalls` has the same ports and the same seven top-level results as `Room` (ADR-0003), and replaces the outdoor-referenced loss with a wall-temperature state: `Q_loss = G_in*(T - T_wall)`, `C_wall*der(T_wall) = Q_loss - G_out*(T_wall - T_amb)`. The model must check with `omc tests/check.mos`.

**Tech Stack:** Modelica, OpenModelica 1.27 or later (`omc`).

**Spec:** `docs/issues/01-room-with-heavy-walls.md` (the issue's Agent Brief; no separate spec, the work is one slice).

## Global Constraints

- OpenModelica 1.27 or later; no libraries beyond the Modelica language (arc42 §2).
- SI units declared on every parameter and connector (arc42 §8).
- Every room publishes `T`, `T_degC`, `Q_loss`, `E_heat`, `E_loss`, `E_stored`, `discomfort` at its own top level (ADR-0003).
- A model carries only the parameters, variables and equations its own physics uses; no mode parameter switches physics (ADR-0002).
- `Room` stays compatible: same name, ports, and behaviour (issue acceptance criterion 4).
- Defaults: `G_in = 300` W/K, `G_out = 300` W/K, `C_wall = 1e7` J/K, `T_wall_start = 280.65` K; everything else as in `Room`.

## Approach

**Open design choice — waits for the maintainer.**

Question: how should `RoomHeavyWalls` share code with `Room`?

- **A. Copy.** `HeatingLib/RoomHeavyWalls.mo` is a standalone model duplicating `Room`'s ports, parameters, results and `E_*`/`discomfort` equations. `Room.mo` is not touched. Cost: the seven shared results and the comfort logic exist twice; a change to one must be made in both.
- **B. Extract.** Move the shared parts into a `partial model` (for example `HeatingLib/RoomBase.mo`) that both `Room` and `RoomHeavyWalls` extend. Cost: `Room.mo` changes (behaviour kept), and `package.order` and arc42 §5 gain a block.

Ruled out by evidence, not chosen:

- **`extends Room` with the wall equations added.** A scratch copy of the package compiled with `omc` under `checkModel`. The check reported success, but the model inherits `Room`'s `Q_loss = G*(T - T_amb)` and adds `Q_loss = G_in*(T - T_wall)`, so `Q_loss` is defined twice. The check result does not show the physics is right, so this design is dropped on that reading, not on a build failure. Modelica cannot remove an inherited equation, so this path needs `Room` to be restructured, which is option B.

Recommendation: A for a change this small, since it leaves `Room.mo` untouched and matches the issue's "Room stays compatible" criterion without touching it. Pick B if more room variants are expected soon (ADR-0002 keeps variants separate models, so B would only share the common results and ports).

Answer, then this plan is completed with the tasks that rest on it.

## File Structure

- Create: `HeatingLib/RoomHeavyWalls.mo` (under A) or `HeatingLib/RoomBase.mo` plus `HeatingLib/RoomHeavyWalls.mo` (under B).
- Modify: `tests/check.mos` (add `checkModel(HeatingLib.RoomHeavyWalls)` and its simulation).
- Modify under B: `HeatingLib/Room.mo`, `HeatingLib/package.order`.

## Tasks

Pending the Approach answer. Tasks will be written against the chosen design.
