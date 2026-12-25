# Insured parcels that have to stay cold

Labels: enhancement, ready-for-agent

Pharmacies send insured parcels that have to stay cold. `InsuredParcel` can't say how cold, or how
long the cold packs last.

## Agent Brief

**Category:** enhancement
**Summary:** Add `ChilledParcel` in `src/chilled-parcel.ts`

**Current behavior:**
Every parcel is an `InsuredParcel`: number, weight, value and the terms of its insurance.

**Desired behavior:**
A `ChilledParcel` also has `maxTempC`, the warmest it may get, and `coolHours`, how long its cold
packs last (default 48). `arrivesCold(hours)` tells whether a trip of that many hours is short enough.
A chilled parcel is a total loss once it is damaged: `payout` returns the whole value for any damage
above zero. Everything else about the parcel is as in `InsuredParcel`.

**Key interfaces:**
- `new ChilledParcel({ number, weightKg, valueEur, maxTempC })`; the other values have defaults.

**Acceptance criteria:**
- [ ] `payout` and `arrivesCold` behave as described; `premium`, `label` and the checks on the input are
      as in `InsuredParcel`.
- [ ] `toCsv` exports every value of the new record.
- [ ] `InsuredParcel` behaves as before; `tsc` and the tests pass.

**Out of scope:**
- Chilled parcels without insurance.
