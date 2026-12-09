# 2. Interview (summary)

The orchestrator first writes down what it can deduce, then researches, and
only then asks. Each question comes with a recommended option, one at a time.

## Deduced from the request, not asked

- The user is not technical: no installation steps beyond what they already have.
- "Each one gives me a different number" means the counting rule must be
  written down, because that is where the tools disagree.
- "Tell me if I've gone over" means the limit is an input and the answer must
  be unambiguous.

## Research

| Question | Finding | Decision |
|---|---|---|
| Why do word counters disagree? | They differ on hyphenated words, on numbers and on loose symbols such as a dash between spaces. | State one rule in the specification and test each of those cases. |
| Is there something to reuse? | `wc -w` counts loose symbols as words and is not on every Windows machine. | Write a small script; no third-party packages. |

## Questions asked and answers

| # | Question (recommended option first) | Answer |
|---|---|---|
| 1 | Which files do you write in? Plain text and Markdown (recommended), or also Word documents? | "Plain text. I write in a notes app and export .txt or .md." |
| 2 | Does "well-known" count as one word (recommended) or two? | "One. That's how the magazine counts." |
| 3 | Where will you run it? A terminal command (recommended: smallest thing that works) or a window with a button? | "A command is fine if you tell me exactly what to type." |
| 4 | If the file is exactly at the limit, is that OK (recommended) or over? | "OK. The limit is a maximum." |

## Assumptions recorded for approval

- Markdown marks are not stripped. A heading mark on its own (`#`) is not a
  word because it has no letter or digit; `**bold**` counts as one word.
- Files are UTF-8, which is what the user's notes app exports.
- Out of scope for the beta: Word documents, several files at once, a window.

## What the interview added to the request

Four decisions the request did not contain: the counting rule, the file
formats, how the tool is started, and what "at the limit" means. All four end
up as acceptance tests.
