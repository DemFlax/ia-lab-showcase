# IA_LAB metrics

Aggregates only, computed by `scripts/metricas.py` on 2026-12-09 from the private tracking tables. Period covered: 2026-09-25 to 2026-12-03.

The tables themselves are private and are not in this repository. Every row in them is written by a program when a task is closed or a job is delivered, never by a model.

## Work delivered

| Figure | Value |
|---|---:|
| Tasks closed | 200 |
| Deliveries (beta or report handed over) | 54 |
| - new jobs | 17 |
| - changes on an already delivered job | 37 |
| Projects (chains of a first delivery and its changes) | 17 |

### Deliveries by type

| Type | Deliveries |
|---|---:|
| Web | 29 |
| Desktop | 16 |
| Continue an existing project | 5 |
| Trading | 3 |
| Audit | 1 |

### Deliveries by size

| Size | Deliveries |
|---|---:|
| Small | 30 |
| Medium | 19 |
| Large | 5 |

### Tasks by type and by difficulty

| Type | Tasks |
|---|---:|
| Web | 123 |
| Desktop | 36 |
| Continue an existing project | 32 |
| Trading | 7 |
| Audit | 1 |
| Other | 1 |

| Difficulty | Tasks |
|---|---:|
| Normal | 135 |
| Hard | 34 |
| Simple | 31 |

## Build and review loop

| Figure | Value |
|---|---:|
| Numbered build attempts (cap: 6 per task) | 519 |
| Tasks that escalated to a stronger builder model | 8 |
| Review rounds | 456 |
| - returned with defects | 308 |
| - accepted | 148 |
| Minor defects accepted and listed as known limits | 99 |

A review round only starts after the sealed acceptance tests pass, so every round returned with defects is code that had already passed its tests.

### Builder runs by model (56 attempt logs)

| Model | Runs |
|---|---:|
| GPT-6 Sol | 418 |
| GPT-6 Luna | 63 |
| Claude Sonnet 5 | 59 |
| Gemini 3.8 Flash | 8 |
| **Total** | **548** |

29 of those runs ended with a recorded cause (out of quota, provider overloaded or a launch error) and did not use up one of the six attempts.

### Arbitration

| Figure | Value |
|---|---:|
| Arbitration decisions | 141 |
| - decided by the program | 85 |
|   - retry | 68 |
|   - accept with known limits | 17 |
| - decided by the human | 56 |

### Agent run time

| Role | Hours |
|---|---:|
| Builder | 29.1 |
| Reviewer | 13.5 |

## The system itself

| Figure | Value |
|---|---:|
| Programs (Python and Bash) | 33 |
| - Python | 5 |
| - Bash | 28 |
| Lines in those programs | 78873 |
| Largest program (lines) | 41190 |
| Self-check program (lines) | 23768 |
| Assertions in the self-check (static count of call sites) | 1247 |

### Backlog the system keeps about itself

Whenever a run hits something that can only be fixed in the system's own programs or rules, one line is added to a single list. Entries are closed by maintenance work, never by the orchestrator.

| Figure | Value |
|---|---:|
| Entries | 270 |
| - done | 174 |
| - discarded with a reason | 2 |
| - open | 94 |

## Not reported

The first-pass approval rate is not published. Unit costs are not published either: the system runs on subscription plans and tracks weekly quota points, not money.
