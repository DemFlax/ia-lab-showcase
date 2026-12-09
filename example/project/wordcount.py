#!/usr/bin/env python3
"""wordcount: count the words of a text file and check them against a limit.

    python3 wordcount.py FILE [--limit N]

Exit codes: 0 within the limit (or no limit given), 1 over the limit,
2 the file cannot be read or the arguments are wrong.
"""
import sys

USAGE = "usage: wordcount.py FILE [--limit N]"


def is_word(token: str) -> bool:
    """A word is a run of non-blank characters with at least one letter or digit."""
    return any(ch.isalnum() for ch in token)


def count_words(text: str) -> int:
    return sum(1 for token in text.split() if is_word(token))


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 2


def main(argv: list[str]) -> int:
    limit = None
    if len(argv) == 3 and argv[1] == "--limit":
        if not argv[2].isdigit() or int(argv[2]) < 1:
            return fail(f"--limit needs a whole number of 1 or more\n{USAGE}")
        limit = int(argv[2])
    elif len(argv) != 1:
        return fail(USAGE)
    path = argv[0]
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return fail(f"{path} does not exist")
    except IsADirectoryError:
        return fail(f"{path} is a folder, not a file")
    except UnicodeDecodeError:
        return fail(f"{path} is not valid UTF-8 text")
    except OSError as e:
        return fail(f"{path} cannot be read ({e.strerror})")

    words = count_words(text)
    print(f"words: {words}")
    if limit is None:
        return 0
    print(f"limit: {limit}")
    if words > limit:
        print(f"status: OVER by {words - limit}")
        return 1
    print("status: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
