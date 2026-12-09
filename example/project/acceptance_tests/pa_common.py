"""Shared helpers of the acceptance tests (declared and sealed with them)."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

PROJECT = pathlib.Path(__file__).resolve().parent.parent


class Checks:
    def __init__(self, test_id: str):
        self.test_id = test_id
        self.failed = []
        self.total = 0
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="wordcount_pa_"))

    def write(self, name: str, content, binary: bool = False) -> str:
        path = self.tmp / name
        if binary:
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return str(path)

    def run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(PROJECT / "wordcount.py"), *args],
                              capture_output=True, text=True, timeout=20)

    def equal(self, what: str, got, expected) -> None:
        self.total += 1
        if got != expected:
            self.failed.append(f"{what}: got {got!r}, expected {expected!r}")

    def true(self, what: str, condition: bool) -> None:
        self.total += 1
        if not condition:
            self.failed.append(what)

    def finish(self) -> int:
        shutil.rmtree(self.tmp, ignore_errors=True)
        if self.failed:
            print(f"{self.test_id}: FAIL ({len(self.failed)} of {self.total} checks)")
            for line in self.failed:
                print(f"  - {line}")
            return 1
        print(f"{self.test_id}: PASS ({self.total} checks)")
        return 0
