# Example job, start to finish

One small job, invented for this repository and written in English. It follows
the same steps and produces the same kinds of files as a real IA_LAB job, at a
size that can be read in five minutes. No real job, client or code is copied
here.

| Step | File | Written by |
|---|---|---|
| 1. The vague request | [`job/01-request.md`](job/01-request.md) | the client |
| 2. Interview and research | [`job/02-interview.md`](job/02-interview.md) | orchestrator (AI) |
| 3. Specification, plan, caps | [`job/03-specification.md`](job/03-specification.md) | orchestrator (AI), approved by the human |
| 4. Acceptance tests | [`project/acceptance_tests/`](project/acceptance_tests) and [`job/tests.json`](job/tests.json) | orchestrator (AI) |
| 5. The seal | [`job/tests.seal.json`](job/tests.seal.json) | a program |
| 6. Task brief | [`job/tasks/T-01.md`](job/tasks/T-01.md) | orchestrator (AI) |
| 7. Build, review with a defect, fix, second review | [`job/04-review-T-01.md`](job/04-review-T-01.md) | builder and reviewer (AI), logged by a program |
| 8. The row in the task table | [`job/05-table-row.md`](job/05-table-row.md) | a program |
| The result | [`project/wordcount.py`](project/wordcount.py) | builder (AI) |

## Run it

```bash
python3 example/verify_seal.py
```

It checks the sha256 of every test file against the seal and then runs the
three acceptance tests:

```
seal correct (4 files)
PA-01: PASS (24 checks)
PA-02: PASS (18 checks)
PA-03: PASS (16 checks)
PASS (3 of 3)
```

Now change one character in any file under `project/acceptance_tests/` and run
it again:

```
EXAM MODIFIED: no test counts, nothing was run
  - the hash of acceptance_tests/pa_02_limit.py does not match
```

That is the point of the seal: a builder that edits a test to get a green
result gets no result at all.

## What to look at

- **The interview adds four decisions the request did not contain**, and each
  one becomes a test.
- **The builder said "done" and the tests agreed**, yet the reviewer found a
  case the tests did not cover: a file that is not UTF-8 crashed with exit
  code 1, the code that means "over the limit".
- **Nobody negotiated.** The defect carried a mark from a closed list, a
  program read the mark and scheduled attempt 2.
- **The task closed on evidence**: green sealed tests and an accepted review
  newer than the last attempt.

## Differences from a real job

- Real jobs are in Spanish; keywords such as `VEREDICTO: DEFECTOS`, `PASA` or
  `EXAMEN MODIFICADO` appear here as `VERDICT: DEFECTS`, `PASS` and
  `EXAM MODIFIED`.
- Real acceptance tests are kept twice, the originals in the job file and the
  sealed copies in the project. Here there is one copy.
- Real test runs happen inside a sandbox, with the test folder mounted
  read-only. `verify_seal.py` is a 40-line illustration written for this
  repository, not the real runner.
- Every real job ends with a fixed documentation test and a delivery step.
  Both are left out.
