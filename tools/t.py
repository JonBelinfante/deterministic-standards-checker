"""Run a flavour's tests and print only what matters: the failing tests, the first line of each failure, and the summary.

    python3 tools/t.py bash|docker-compose|dockerfile [--coverage]

--coverage (docker-compose and dockerfile) then runs the line and branch coverage gates and prints their last line. Exit 0 all passed, 1 a
failure, 2 usage error.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAVOURS = {"bash": "bash", "docker-compose": "docker-compose", "dockerfile": "docker"}


def summarise(output: str) -> list:
    """The lines worth reading from a unittest run: each FAIL/ERROR header, its error line, and the closing line."""
    lines = output.splitlines()
    kept = []
    for i, line in enumerate(lines):
        if re.match(r"^(FAIL|ERROR): ", line):
            kept.append(line)
            for later in lines[i + 1:]:
                if re.match(r"^\w*(Error|Exception)\b.*", later) or later.startswith("AssertionError"):
                    kept.append("    " + later[:200])
                    break
                if re.match(r"^(FAIL|ERROR): ", later):
                    break
    kept += [line for line in lines if re.match(r"^(Ran \d+ tests?|OK|FAILED)\b", line)]
    return kept


def run(flavour: str, coverage: bool) -> int:
    if coverage and flavour == "bash":
        print("t: --coverage is for docker-compose and dockerfile only", file=sys.stderr)
        return 2
    folder = os.path.join(ROOT, FLAVOURS[flavour])
    done = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=folder,
                          capture_output=True, text=True, check=False)
    print("\n".join(summarise(done.stderr + done.stdout)))
    code = 0 if done.returncode == 0 else 1
    if coverage and code == 0:
        for target in ("py-coverage", "py-branch"):
            gate = subprocess.run(["make", target], cwd=folder, capture_output=True, text=True, check=False)
            print((gate.stdout.strip().splitlines() or [target])[-1])
            code = code or (0 if gate.returncode == 0 else 1)
    return code


def main(argv: list) -> int:
    if not argv or argv[0] not in FLAVOURS:
        print(__doc__.strip().splitlines()[0] + "\nusage: t.py bash|docker-compose|dockerfile [--coverage]", file=sys.stderr)
        return 2
    return run(argv[0], "--coverage" in argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
