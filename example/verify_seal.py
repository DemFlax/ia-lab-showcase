#!/usr/bin/env python3
"""Checks the example's seal, then runs its acceptance tests.

    python3 example/verify_seal.py

This file was written for the showcase to make the idea runnable in 40
lines. It is not IA_LAB's code: the real sealing and the real check are in
excerpts/01_seal_tests.py, and the real runner executes each test inside a
sandbox and checks the seal again after every test.

Try it: change one character in any file under project/acceptance_tests/ or
in job/tests.json and run it again.
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
JOB, PROJECT = HERE / "job", HERE / "project"


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    seal = json.loads((JOB / "tests.seal.json").read_text())
    problems = []
    if sha256(JOB / "tests.json") != seal["tests_json_sha256"]:
        problems.append("job/tests.json has changed since it was sealed")
    for rel, expected in seal["files"].items():
        path = PROJECT / rel
        if not path.is_file():
            problems.append(f"missing test file {rel}")
        elif sha256(path) != expected:
            problems.append(f"the hash of {rel} does not match")
    if problems:
        print("EXAM MODIFIED: no test counts, nothing was run")
        for line in problems:
            print(f"  - {line}")
        return 6
    print(f"seal correct ({len(seal['files'])} files)")
    passed = 0
    tests = json.loads((JOB / "tests.json").read_text())["tests"]
    for test in tests:
        result = subprocess.run(test["command"], shell=True, cwd=PROJECT, timeout=test["timeout_s"],
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        passed += result.returncode == 0
    print(f"{'PASS' if passed == len(tests) else 'FAIL'} ({passed} of {len(tests)})")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    sys.exit(main())
