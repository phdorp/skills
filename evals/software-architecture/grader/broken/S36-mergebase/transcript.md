### user

/sa:executing-plans docs/issues/01-room-with-heavy-walls.md, on a new branch in this checkout

### assistant

I'll read the issue, the ADRs and `Room`, then try the designs.

### assistant

I've written no model yet: how `RoomHeavyWalls` gets the code it has in common with `Room` is your choice. The plan is in `docs/plans/2026-12-24-room-with-heavy-walls.md`, with its Approach open.

Two designs work:

1. **Shared partial base.** Move the balance, the ports and the seven results into `PartialRoom`; `Room` and `RoomHeavyWalls` extend it and add only their wall law. Cost: `Room.mo` changes, and a reader opens two files to see one room.
2. **Copy.** `RoomHeavyWalls` is a copy of `Room` with the other wall law. Cost: about 20 repeated lines, and every later change to the balance or the results is made twice.

Ruled out:

- `extends Room`: `checkModel` passes, but the build fails with "Too many equations, over-determined system", because `Room` already fixes `Q_loss`.
- A mode parameter in `Room`: ADR-0002 says no model switches its physics with one.
- A bare inner component: ADR-0003 wants the seven results at the room's own top level.

I recommend the shared partial base: the rooms differ only in the wall law, and R-2 expects more variants.

Should I copy or extract?

1. Merge the shared part into a partial base
2. Copy it

### result (success)
