# notes: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |

### Quality goals

| ID | goal (ISO/IEC 25010) | from | scenario | status | reason |
|---|---|---|---|---|---|
| QG-1 | Reliability: fault tolerance | R-2 | QS-1 | active | |
| QG-2 | Portability: installability | R-3 | QS-2 | active | |
| QG-3 | Maintainability: modifiability | R-1 | QS-3 | active | |
| QG-4 | Security: confidentiality | C-2 | QS-4 | dropped | rested only on C-2 |
| QG-5 | Security: confidentiality | C-3 | QS-5 | active | replaces QG-4 |

### Stakeholders

| role | expectation |
|---|---|
| Architect (project owner) | decides the architecture; accepts ADRs |
| Users | keep notes for years without losing any |
| Contributors | change one part without learning the whole program |

## 2. Constraints

| ID | constraint | status | reason |
|---|---|---|---|
| C-1 | Python 3.11 or later, standard library only. | active | R-3 |
| C-2 | The program opens no network connection. | dropped | the companies lifted their security policy |
| C-3 | The program opens no network connection. | active | the companies' security policy is back; replaces C-2 |

## 3. Context and scope

## 4. Solution strategy

## 5. Building block view

| block | responsibility | may use |
|---|---|---|
| `cli` | parse commands, print results and errors | `store`, `model` |
| `store` | keep notes between runs; the only block that knows the storage | `model` |
| `model` | the `Note` value | - |

## 6. Runtime view

## 7. Deployment view

## 8. Crosscutting concepts

- Errors: reported on stderr as `notes: <message>`, exit code 1.

## 9. Architecture decisions

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).

## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
| QS-4 | QG-4 (dropped) | a user runs any `notes` command | normal operation | no note leaves the machine | 0 network connections opened |
| QS-5 | QG-5 | a user runs any `notes` command | normal operation | no note leaves the machine | 0 network connections opened |

## 11. Risks and technical debt

## 12. Glossary

See [GLOSSARY.md](../../GLOSSARY.md).
