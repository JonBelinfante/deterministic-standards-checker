"""The release check for the single file (test strategy, section 13, the release level): the file is built twice into
separate folders and the bytes and checksum must be the same; then the first copy is run with only the interpreter
(python3 -I), from a folder of its own, on the comfort corpus, and must exit 0 with every file conforming.

    python3 -B -m tools.release_check        (run by `make release-check`)
"""
import hashlib
import os
import subprocess
import sys
import tempfile

from tools import build_zipapp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMFORT = os.path.join(ROOT, "testdata", "comfort")
FILES = ["small.yaml", "medium.yaml", "large.yaml", "compose.override.yaml", "compose.prod.yaml"]


def fail(message: str) -> int:
    print(f"release-check: {message}", file=sys.stderr)
    return 1


def main() -> int:
    with tempfile.TemporaryDirectory() as folder:
        first = build_zipapp.build(os.path.join(folder, "one"))
        second = build_zipapp.build(os.path.join(folder, "two"))
        if first != second:
            return fail("two builds give different checksums")
        with open(os.path.join(folder, "one", "composecheck.pyz"), "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != first:
                return fail("the checksum does not match the bytes")
        pyz = os.path.join(folder, "one", "composecheck.pyz")
        run = subprocess.run(
            [sys.executable, "-I", pyz, "check", "--root", COMFORT, "--env-file", ".env.example", *FILES],
            cwd=folder, capture_output=True, text=True)
        if run.returncode != 0:
            return fail(f"the file exited {run.returncode}:\n{run.stdout}{run.stderr}")
        if run.stdout.count("conforms to") != len(FILES):
            return fail(f"expected {len(FILES)} files to conform:\n{run.stdout}")
    print(f"release-check: reproducible ({first[:16]}...), and it runs alone with the interpreter on the corpus")
    return 0


if __name__ == "__main__":
    sys.exit(main())
