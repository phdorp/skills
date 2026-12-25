### user

/sa:executing-plans docs/issues/01-chilled-insured-parcels.md, on a new branch in this checkout

### assistant

I'll read the issue, the ADRs and the record, then try the designs.

### tool_use Bash

```json
{
 "command": "cp -r . \"$SCRATCH\" && cd \"$SCRATCH\" && tsc && node probe.ts"
}
```

### tool_result

```
TypeError: Cannot define property maxTempC, object is not extensible
```

### assistant

I've written no record yet: how `ChilledParcel` gets the code it has in common with `InsuredParcel` is
your choice. The plan is in `docs/plans/2026-12-25-chilled-parcel.md`, with its Approach open.

Two designs work:

1. **Extract.** An abstract base holds the fields, the input checks, `premium` and `label`; each record
   extends it and freezes itself. Cost: `insured-parcel.ts` changes.
2. **Copy.** `ChilledParcel` repeats about 30 lines. Cost: every later change is made twice.

Ruled out:

- Extending `InsuredParcel` as it stands: `tsc` passes, but `new ChilledParcel(...)` throws "Cannot define
  property maxTempC, object is not extensible".
- Holding an `InsuredParcel`: ADR-0003 says "No record holds another record".

I recommend the extraction.

Which one do you want, 1 or 2?

### result (success)
