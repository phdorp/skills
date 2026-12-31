# birdlog: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Birders log a sighting (species, place, time, count) from the command line. | 3 | active | Core function; the data model every other part uses. |
| R-2 | Once the tool reports a sighting as saved, it is never lost, even if the laptop powers off during a write. | 1 | active | Decides the write path to storage; the hardest part to change later. |
| R-3 | Sightings export to the eBird CSV format (Record Format). | 4 | active | Fixes an external export format; the export reads what storage holds. |
| R-4 | A correction never overwrites what was recorded first: the original species, the correction and when each was entered remain visible. | 2 | deferred | Decides the storage model together with R-2: a correction adds a record. |

### Quality goals

| ID | goal (ISO/IEC 25010) | from | scenario |
|---|---|---|---|
| QG-1 | Reliability: recoverability | R-2 | QS-1 |
| QG-2 | Functional correctness: earlier values stay retrievable after a correction | R-4 | QS-2 |
| QG-3 | Functional completeness | R-1 | QS-3 |
| QG-4 | Functional correctness: export is accepted by eBird | R-3 | QS-4 |

QG-4's measure names the template: the eBird Record Format, from
[eBird's import help](https://support.ebird.org/support/solutions/articles/48000907878). Its
column headers and order are checked against that template at build time.

### Stakeholders

- Club members (about 30), each with their own laptop and their own sightings.
- The maintainer (one person, who builds and maintains the tool alone).
- The bird club, owner of the photo gallery that sightings may link to.

## 2. Constraints

- **Cost:** the tool costs nothing to run. No paid services, no hosting.
- **Deadline:** ready by 1 April 2027, for the spring migration. "Ready" means R-1 to R-4 meet
  their measures and the eBird export is accepted by the Record Format template.
- **Maintenance:** one maintainer. No mandated language or runtime; members install nothing beyond the release file.
- **Platforms:** Windows, macOS and Linux, installed from a release file, with no admin rights needed.
- **External format:** the export is the eBird Record Format CSV. Its rows carry the outing fields
  (location, date, time, protocol, duration), so the club groups sightings into outings.
- **Law:** sightings are personal data of each member. GDPR applies to members in the EU (assumed; confirm if it changes).

## 3. Context and scope

**System boundary:** the command-line tool on a member's laptop, with its local store.

**Outside the system:**

- eBird: the member uploads the exported file by hand. The tool never submits.
- The club's photo gallery: a sighting may hold an optional link to its gallery entry.
- The member's own backup storage: a backup export the member makes, at no cost.

**Out of scope:**

- Storing photos.
- Network access and sync between laptops.
- Submitting to eBird.
- Combining sightings across laptops, or a club-wide view.

**Use:** the tool runs offline, in the field, for one birder per laptop.

**First version:** add, list, export to eBird, and correction history (R-4). Edit and delete beyond
correction, and import from other tools, are not in the first version.

**Figures (not measured by a scenario):** about 30 members, one laptop each, a few thousand
sightings a year per laptop.

**Characteristics not covered by a goal:** no goal for confidentiality, time behaviour,
operability, testability or installability. The architect has not ruled them out; they are
open for a later round.

## 4. Solution strategy

Not yet written.

## 5. Building block view

| block | responsibility | may use |
|---|---|---|

## 6. Runtime view

Not yet written.

## 7. Deployment view

Not yet written.

## 8. Crosscutting concepts

Not yet written.

## 9. Architecture decisions

Decisions are recorded as ADRs in [`docs/adr/`](../adr/). The list of decisions made centrally is in
[0001-record-architecture-decisions.md](../adr/0001-record-architecture-decisions.md).

## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | the process is killed (SIGKILL) or power is cut during `add` | normal operation | the sighting is either fully stored or absent; the store still opens | 0 lost acknowledged sightings and 0 unreadable stores in 100 kill trials |
| QS-2 | QG-2 | a sighting's species is corrected | normal operation | the original value and the time it was entered remain retrievable | 0 of 100 random corrections after which the original cannot be retrieved |
| QS-3 | QG-3 | `add` with species, place, time and count | normal operation | all four are stored and shown back unchanged | 100% of 1,000 generated sightings round-trip unchanged |
| QS-4 | QG-4 | `export` runs on stored sightings | normal operation | the CSV is accepted by the eBird Record Format import | 0 import errors on a reference set of 50 sightings |

"Acknowledged" in QS-1 means the command has returned success.

## 11. Risks and technical debt

Not yet written.

## 12. Glossary

`GLOSSARY.md` is created with the first resolved term.
