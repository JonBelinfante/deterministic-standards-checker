"""The release check for the single file (test strategy, section 13, the release level): the file is built twice into
separate folders and the bytes and checksum must be the same; then the first copy is run with only the interpreter
(python3 -I), from a folder of its own, on the reference scripts, and must exit 0 with every script conforming.

    python3 -B -m tools.release_check        (run by `make release-check`)
"""
import glob
import hashlib
import os
import subprocess
import sys
import tempfile

from tools import build_zipapp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMFORT = os.path.join(ROOT, "testdata", "comfort")


def fail(message: str) -> int:
    print(f"release-check: {message}", file=sys.stderr)
    return 1


def main() -> int:
    scripts = sorted(glob.glob(os.path.join(COMFORT, "*.sh")))
    with tempfile.TemporaryDirectory() as folder:
        first = build_zipapp.build(os.path.join(folder, "one"))
        second = build_zipapp.build(os.path.join(folder, "two"))
        if first != second:
            return fail("two builds give different checksums")
        pyz = os.path.join(folder, "one", "bashcheck.pyz")
        with open(pyz, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != first:
                return fail("the checksum does not match the bytes")
        run = subprocess.run(
            [sys.executable, "-I", pyz, "check", "--root", COMFORT, *scripts],
            cwd=folder, capture_output=True, text=True)
        if run.returncode != 0:
            return fail(f"the file exited {run.returncode}:\n{run.stdout}{run.stderr}")
        if run.stdout.count("conforms to") != len(scripts):
            return fail(f"expected {len(scripts)} scripts to conform:\n{run.stdout}")
    print(f"release-check: reproducible ({first[:16]}...), and it runs alone with the interpreter on the reference scripts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
