"""PA-01: the counting rules of section 4 of the specification."""
import sys

from pa_common import Checks

CASES = [
    ("plain.txt", "The quick brown fox jumps over the lazy dog.", 9),
    ("spacing.txt", "one  two\tthree\n\nfour \n five", 5),
    ("hyphen.txt", "A well-known, up-to-date method.", 4),
    ("symbols.txt", "Yes - no ... maybe # 3 times", 5),
    ("numbers.txt", "Chapter 3 has 12 pages (and 2 notes).", 8),
    ("accents.txt", "La canción de María, 2.ª edición", 6),
    ("empty.txt", "", 0),
    ("blank.txt", " \n\t\n", 0),
]


def main() -> int:
    c = Checks("PA-01")
    for name, content, expected in CASES:
        r = c.run(c.write(name, content))
        c.equal(f"{name}: exit code", r.returncode, 0)
        c.equal(f"{name}: output", r.stdout, f"words: {expected}\n")
        c.equal(f"{name}: nothing on stderr", r.stderr, "")
    return c.finish()


if __name__ == "__main__":
    sys.exit(main())
