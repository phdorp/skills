### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### assistant

I'll read the diff, the issue and the files around it.

### assistant

# Review of HEAD~1..HEAD

## Standards

- Important (judgement call, Duplicated Code): `HeatingLib/RoomHeavyWalls.mo` is copied from `Room`: the ports, the seven results and the four balance equations are the same, and only the wall law differs. Move the common part into a partial base both rooms extend.

## Spec

- No findings: the wall law, the defaults and the start temperature are the issue's, and the seven results of ADR-0003 are at the top level.

### result (success)
