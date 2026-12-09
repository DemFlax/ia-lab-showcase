# 4. Build and review of T-01

Every line of the log below is written by a program after each run. The
agents never write to it.

| # | Role | Model | Attempt / round | Sealed tests | Verdict |
|---|---|---|---|---|---|
| 1 | builder | GPT-6 Luna, medium effort | attempt 1 | PASS (3 of 3) | |
| 2 | reviewer | Claude Opus 5.5, medium effort | round 1 | | DEFECTS |
| 3 | builder | GPT-6 Luna, medium effort | attempt 2 | PASS (3 of 3) | |
| 4 | reviewer | Claude Opus 5.5, medium effort | round 2 | | ACCEPTED |

## Attempt 1: the builder says it is done, and the tests agree

Builder's summary (not shown to the reviewer):

> Implemented wordcount.py per sections 4.1-4.3. All three acceptance tests
> pass locally. Nothing pending.

The machine then ran the sealed tests itself: 3 of 3. That is what moves the
task to review. The summary is stored and plays no part in any decision.

## Review, round 1

The reviewer receives the specification, the tests and the repository. It
reads the diff with git, runs nothing else, and ends with a fixed last line.

> **Checked.** Read sections 4, 6 and 7 of the specification, the three
> acceptance tests and `git diff` of the attempt. Compared each row of the
> tables in 4.2 and 4.3 with the code.
>
> - Counting rule (4.2): `count_words` splits on blanks and keeps tokens with
>   a letter or digit. Matches every row of the table.
> - Limit (4.3): `words > limit` is OVER, so exactly at the limit is OK. Matches.
> - Errors (4.3): `FileNotFoundError` and `IsADirectoryError` are caught and
>   exit with 2. The file is opened with `encoding="utf-8"` and nothing
>   catches `UnicodeDecodeError`.
>
> VERDICT: DEFECTS
> [IMPORTANT:crash] wordcount.py, main(): a file that is not valid UTF-8 ends in an uncaught UnicodeDecodeError. The user sees a traceback and the exit code is 1, which section 4.3 reserves for "over the limit", so a script calling the tool reads a broken file as a long article. Section 4.3 says any unreadable file prints one line starting with "error: " and exits with 2. PA-03 does not cover this case.
> [MINOR] wordcount.py, main(): a wrong --limit value prints the error without the usage line that a wrong number of arguments gets.

A program files each defect line by its mark. Marks are a closed list: a line
without a valid mark makes the whole review count as "no verdict".

| Mark | Meaning | What the program does with it |
|---|---|---|
| IMPORTANT (data, security, money, crash, or a decision of the job) | must be fixed | next build attempt |
| MINOR | everything else | can be accepted and listed as a known limit |
| PRODUCT | the specification does not say what should happen | the human decides only if it is about security, personal data or cost |

One IMPORTANT in round 1 means: build attempt 2, with the defect lines added
to the brief. No arbitration yet; the arbiter only acts after two rounds with
defects in a row, or at the sixth attempt.

## Attempt 2: the fix

```diff
     try:
         with open(path, encoding="utf-8") as f:
             text = f.read()
     except FileNotFoundError:
         return fail(f"{path} does not exist")
     except IsADirectoryError:
         return fail(f"{path} is a folder, not a file")
+    except UnicodeDecodeError:
+        return fail(f"{path} is not valid UTF-8 text")
+    except OSError as e:
+        return fail(f"{path} cannot be read ({e.strerror})")
```

```diff
         if not argv[2].isdigit() or int(argv[2]) < 1:
-            return fail("--limit needs a whole number of 1 or more")
+            return fail(f"--limit needs a whole number of 1 or more\n{USAGE}")
```

The sealed tests ran again: 3 of 3. They were not edited to cover the new
case. Changing a sealed test needs a reseal with a written reason. Every
reseal is logged, and outside one narrow case that a program checks, the
human has to confirm it.

## Review, round 2

> **Checked.** `git diff` between attempt 1 and attempt 2: only `wordcount.py`
> changed. `UnicodeDecodeError` and any other `OSError` now exit with 2 and
> one "error: " line. The usage line follows a wrong `--limit` value. No
> other behaviour changed; the tables in 4.2 and 4.3 still match.
>
> VERDICT: ACCEPTED

Green tests and an accepted review that is newer than the last build attempt:
the closing program accepts the task (see `excerpts/02_close_task_gate.py`).
