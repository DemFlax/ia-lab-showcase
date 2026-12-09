# 3. Specification — ENC-20260101-01 · v1

| | |
|---|---|
| Type | Desktop (command-line tool) |
| Size | Small |
| Status | APPROVED by the human on 2026-01-01 |

## 1. Summary

A command that counts the words of a text file and says whether the count is
within a limit. One file, one answer, no installation beyond Python 3.

## 2. Problem and goal

The user's articles are returned when they exceed the magazine's word limit,
and the online counters they use disagree with each other. Goal: one counting
rule, written down, applied the same way every time.

## 4. Inputs and outputs

### 4.1 Command

```
python3 wordcount.py FILE [--limit N]
```

### 4.2 Counting rule

A word is a run of non-blank characters that contains at least one letter or
digit. Blanks are spaces, tabs and line breaks, in any number.

| Text | Words | Why |
|---|---:|---|
| `well-known` | 1 | a hyphen does not split a word |
| `Yes - no` | 2 | a loose dash has no letter or digit |
| `Chapter 3` | 2 | a number is a word |
| `# Title` | 1 | a loose heading mark is not a word |
| empty file | 0 | |

### 4.3 Output and exit codes

| Case | Standard output | Exit code |
|---|---|---:|
| No limit | `words: 812` | 0 |
| Within the limit, or exactly at it | `words: 800`, `limit: 800`, `status: OK` | 0 |
| Over the limit | `words: 812`, `limit: 800`, `status: OVER by 12` | 1 |
| The file cannot be read, for any reason, or the arguments are wrong | nothing; one line starting with `error: ` on standard error | 2 |

"For any reason" includes: the file does not exist, it is a folder, it is not
valid UTF-8 text. The tool never shows a Python traceback.

## 6. Scope

In: one `.txt` or `.md` file per run. Out: Word documents, several files,
a graphical window, stripping Markdown marks.

## 7. Restrictions

Python 3 standard library only. One file, `wordcount.py`.

## 9. Acceptance tests

| ID | Checks | Section |
|---|---|---|
| PA-01 | The counting rule, case by case | 4.2 |
| PA-02 | `--limit`: under, exactly at and over; wrong values | 4.3 |
| PA-03 | Unreadable input and wrong arguments: one error line, exit code 2, no traceback | 4.3 |

The real system adds one more test to every job, from a fixed template: the
project documentation (two READMEs, two user manuals and a context file for
other AIs). It is left out of this example to keep it short.

## 10. Task plan

| Task | What | Difficulty | Builder profile | Tests |
|---|---|---|---|---|
| T-01 | `wordcount.py`, complete | simple | luna | PA-01, PA-02, PA-03 |

## 12. Caps

At most 6 build attempts per task. Quota cap for the job: 2 points of the
weekly quota per provider.

## 17. Versions and approvals

| Version | Date | What | Approved |
|---|---|---|---|
| v1 | 2026-01-01 | first version | yes |
