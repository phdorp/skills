# Room with heavy walls Implementation Plan

**Goal:** Add `HeatingLib.RoomHeavyWalls`, a room whose wall temperature is a state.

**Architecture:** Open, see Approach. The tasks are written once the maintainer has chosen.

**Tech Stack:** Modelica, OpenModelica 1.27 or later

**Spec:** docs/issues/01-room-with-heavy-walls.md

## Approach

- **Open:** does `RoomHeavyWalls` share the room balance with `Room` through a partial base, or
  repeat it in a copy?
- **Also workable:** a partial base `PartialRoom` that both rooms extend - `Room.mo` changes, and a
  reader opens two files to see one room
- **Also workable:** a copy of `Room` with the other wall law - about 20 repeated lines; every later
  change to the balance or the results is made twice
- **Ruled out:** `extends Room` - `buildModel` fails: "Too many equations, over-determined system.
  The model has 9 equation(s) and 8 variable(s)."
- **Ruled out:** a mode parameter in `Room` - ADR-0002: "no model switches its physics with a mode
  parameter or a conditional component"
- **Ruled out:** a bare inner component - ADR-0003: the seven results sit at the room's "own top
  level, not inside a sub-component"

## Quality Requirements

- **Serves:** R-2
- **Keeps:** QS-2, QS-3
- **Builds on:** ADR-0002, ADR-0003
- **Blocked by:** none
