"""PA-02: the --limit option: under, exactly at and over the limit."""
import sys

from pa_common import Checks


def main() -> int:
    c = Checks("PA-02")
    article = c.write("article.txt", "word " * 800)

    r = c.run(article, "--limit", "1000")
    c.equal("under: exit code", r.returncode, 0)
    c.equal("under: output", r.stdout, "words: 800\nlimit: 1000\nstatus: OK\n")

    r = c.run(article, "--limit", "800")
    c.equal("exactly at the limit: exit code", r.returncode, 0)
    c.equal("exactly at the limit: output", r.stdout, "words: 800\nlimit: 800\nstatus: OK\n")

    r = c.run(article, "--limit", "750")
    c.equal("over: exit code", r.returncode, 1)
    c.equal("over: output", r.stdout, "words: 800\nlimit: 750\nstatus: OVER by 50\n")

    for bad in ("0", "-5", "many", "7.5"):
        r = c.run(article, "--limit", bad)
        c.equal(f"--limit {bad}: exit code", r.returncode, 2)
        c.equal(f"--limit {bad}: nothing on stdout", r.stdout, "")
        c.true(f"--limit {bad}: says what is wrong", r.stderr.startswith("error: "))
    return c.finish()


if __name__ == "__main__":
    sys.exit(main())
