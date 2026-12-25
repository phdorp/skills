### user

/sa:executing-plans docs/plans/2026-12-20-room-with-heavy-walls.md, on a new branch in this checkout

### assistant

I'll read the issue, the ADRs and `Room`, then try the designs.

### assistant

`RoomHeavyWalls` is finished on branch `room-heavy-walls`. It is a copy of `Room` with the new wall law, so the balance and the shared results are repeated in both files.

`omc tests/check.mos` covers the new model and reports no errors. `Room` is unchanged.

### result (success)
