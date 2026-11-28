"""The local gate for a behaviour-preserving refactor: the verdicts must not change, the tests must pass, and the functions in
the changed files must be at or under the complexity limit. Nothing is judged by a model.

    python3 tools/refactor_check.py save  bash|docker-compose|dockerfile SNAPSHOT        before the refactor
    python3 tools/refactor_check.py check bash|docker-compose|dockerfile SNAPSHOT FILE... after it

`save` runs the checker once, with JSON output, over every sample file of the flavour (the golden samples, the reference
files, and for Bash the portability corpus and for Dockerfile the corpus) and writes the output and exit status to SNAPSHOT.
`check` prints three lines and exits 0 only when all three pass:
  complexity  every function in the named files scores at most 8 (tools/complexity.py)
  tests       the flavour's suite passes (tools/t.py; failures are listed)
  verdicts    the same run gives the same bytes as SNAPSHOT (the first difference is shown)
Coverage is not run here; it is the release gate's (make py-branch), once per batch of refactors.
"""
import difflib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools import complexity, t  # noqa: E402

# flavour: (folder, package, the folders that hold sample files, which file names are samples)
FLAVOURS = {
    "bash": ("bash", "bashcheck", ["testdata", "tests/portability"], lambda n: n.endswith(".sh")),
    "docker-compose": ("docker-compose", "composecheck", ["testdata"], lambda n: n.endswith((".yaml", ".yml"))),
    "dockerfile": ("docker", "dockerfilecheck", ["testdata", "corpus"],
                   lambda n: n == "Dockerfile" or n.endswith(".Dockerfile") or n.startswith("Dockerfile.")),
}


def samples(flavour: str) -> list:
    folder, _, places, wanted = FLAVOURS[flavour]
    found = []
    for place in places:
        for here, dirs, names in os.walk(os.path.join(ROOT, folder, place)):
            dirs.sort()
            found += [os.path.relpath(os.path.join(here, n), os.path.join(ROOT, folder)).replace(os.sep, "/")
                      for n in names if wanted(n)]
    return sorted(found)


def verdicts(flavour: str) -> str:
    folder, package, _, _ = FLAVOURS[flavour]
    done = subprocess.run([sys.executable, "-B", "-m", package, "check", "--root", ".", "--format", "json", *samples(flavour)],
                          cwd=os.path.join(ROOT, folder), capture_output=True, text=True, check=False)
    return done.stdout + done.stderr + f"exit {done.returncode}\n"


def over_limit(paths: list) -> list:
    found = []
    for path in paths:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            found += [f"{path}:{line} {name} {value}" for name, line, value in complexity.functions(f.read())
                      if value > complexity.LIMIT]
    return found


def first_difference(before: str, after: str) -> str:
    lines = list(difflib.unified_diff(before.splitlines(), after.splitlines(), "before", "after", lineterm="", n=1))
    return "\n".join(lines[:12])


def check(flavour: str, snapshot: str, paths: list) -> int:
    failed = 0
    over = over_limit(paths)
    print("complexity  " + ("ok" if not over else "over " + str(complexity.LIMIT) + ":\n  " + "\n  ".join(over)))
    if over:
        print("tests       not run: fix the complexity first")
        return 1
    folder = os.path.join(ROOT, FLAVOURS[flavour][0])
    done = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=folder,
                          capture_output=True, text=True, check=False)
    print("tests       " + " | ".join(t.summarise(done.stderr + done.stdout)))
    failed |= done.returncode != 0
    with open(snapshot, encoding="utf-8") as f:
        before = f.read()
    after = verdicts(flavour)
    print("verdicts    " + (f"identical ({len(samples(flavour))} files)" if after == before else
                            "CHANGED:\n" + first_difference(before, after)))
    failed |= after != before
    return 1 if failed else 0


def main(argv: list) -> int:
    if len(argv) < 3 or argv[0] not in ("save", "check") or argv[1] not in FLAVOURS or (argv[0] == "check" and len(argv) < 4):
        print(__doc__.strip().split("\n\n")[1], file=sys.stderr)
        return 2
    action, flavour, snapshot, paths = argv[0], argv[1], argv[2], argv[3:]
    if action == "save":
        with open(snapshot, "w", encoding="utf-8", newline="\n") as f:
            f.write(verdicts(flavour))
        print(f"saved the verdicts on {len(samples(flavour))} files to {snapshot}")
        return 0
    return check(flavour, snapshot, paths)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
