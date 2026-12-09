# 5. The row in the task table

When the task closes, a program computes one row from the attempt log and the
last test result, appends it to the task table and commits. No model writes
this table. The row for this invented task, with a selection of the real
columns (names translated):

| Column | Value |
|---|---|
| date | 2026-01-01 |
| job | ENC-20260101-01 |
| job_type | desktop |
| task | T-01 |
| difficulty | simple |
| model | gpt-6-luna |
| effort | medium |
| attempts | 2 |
| escalated_model | no |
| reviews_with_defects | 1 |
| review_rounds | 2 |
| builder_minutes | 2.1 |
| reviewer_minutes | 1.6 |
| arbiter | (empty: no arbitration) |
| minor_defects_accepted | 0 |

All values on this page are invented, like the rest of the example.

Two hundred real rows like this one are what `scripts/metricas.py` aggregates
into [`metrics.md`](../../metrics.md). They are also what the system uses on
itself: a rule for a project type is only changed after enough tasks of that
type are in the table.
