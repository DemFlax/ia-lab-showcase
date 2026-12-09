# Code excerpts

Four short pieces of the real system, copied unchanged from the private
repository. Each file starts with an English header that says what it shows;
the code and its comments are in Spanish, as written. Line numbers refer to
the private files at the time of the copy. Gaps between blocks are marked by
the `--- file, lines a-b ---` separators; nothing inside a block is edited.

These are excerpts, not runnable modules: they call helpers that are not
included.

| File | What it shows |
|---|---|
| [`01_seal_tests.py`](01_seal_tests.py) | Acceptance tests are copied, hashed with sha256 and sealed before any builder runs; the check that turns any later change into "exam modified". |
| [`02_close_task_gate.py`](02_close_task_gate.py) | The closing program refuses unless the last review is newer than the last attempt, says accepted, and the last test run is green. |
| [`03_model_routing.jsonc`](03_model_routing.jsonc) | The single file that assigns model and effort to each role, with the escalation chain and the forbidden effort levels. |
| [`04_write_lock_hook.py`](04_write_lock_hook.py) | A pre-tool hook that blocks a subagent's write unless the target is the one file it is allowed to write. |

Recurring Spanish terms: `encargo` job or project, `expediente` job file,
`prueba` test, `sello` seal, `huella` hash, `intento` attempt, `revisor`
reviewer, `constructor` builder, `arbitro` arbiter, `cerradura` lock,
`muere` exit with an error, `Dan` the author. References such as `D107` or
`C37` point to numbered decisions in the private design log.
