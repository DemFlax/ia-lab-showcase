"""PA-03: a file that cannot be read is an error message, never a traceback."""
import sys

from pa_common import Checks


def main() -> int:
    c = Checks("PA-03")
    missing = str(c.tmp / "no-such-file.txt")
    cases = [
        ("missing file", [missing]),
        ("a folder instead of a file", [str(c.tmp)]),
        ("no arguments", []),
        ("too many arguments", [missing, "--limit", "10", "extra"]),
    ]
    for what, args in cases:
        r = c.run(*args)
        c.equal(f"{what}: exit code", r.returncode, 2)
        c.equal(f"{what}: nothing on stdout", r.stdout, "")
        c.true(f"{what}: starts with 'error: '", r.stderr.startswith("error: "))
        c.true(f"{what}: no traceback", "Traceback" not in r.stderr)
    return c.finish()


if __name__ == "__main__":
    sys.exit(main())
