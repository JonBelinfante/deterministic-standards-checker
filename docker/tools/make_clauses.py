"""Write the clause manifests: python3 -B -m tools.make_clauses (P0-3; test strategy section 1).

Each file in tools/clauses/ defines CLAUSES = [(rule short ID, 0, what the clause says, pass case, fail case)]. A case
is a sample name (without .Dockerfile) in testdata/golden/DKF-<ID>/pass or /fail. Clauses are numbered in the order the files
and rows appear. The manifest of each rule is written to testdata/golden/DKF-<ID>/clauses.txt, one clause per line,
tab-separated: id, description, pass case, fail case. The tool stops (exit 1, nothing written) if a case does not exist,
or if a sample proves no clause.
"""
import glob
import importlib.util
import os
import sys
from collections import defaultdict
from typing import Dict, List, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUSES_DIR = os.path.join(ROOT, "tools", "clauses")
GOLDEN = os.path.join(ROOT, "testdata", "golden")


def load_clauses(clauses_dir: str = CLAUSES_DIR) -> Dict[str, List[tuple]]:
    by_rule: Dict[str, List[tuple]] = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(clauses_dir, "*.py"))):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for short, _, text, positive, negative in module.CLAUSES:
            by_rule[short].append((len(by_rule[short]) + 1, text, positive, negative))
    return dict(by_rule)


def render(golden: str = GOLDEN, clauses_dir: str = CLAUSES_DIR) -> Tuple[Dict[str, str], List[str]]:
    """The manifest text for each rule, and the problems found. Nothing is written."""
    problems: List[str] = []
    manifests: Dict[str, str] = {}
    by_rule = load_clauses(clauses_dir)
    for short, clauses in sorted(by_rule.items()):
        folder = os.path.join(golden, "DKF-" + short)
        lines = []
        for number, text, positive, negative in clauses:
            problems += _missing_samples(folder, short, number, positive, negative)
            lines.append(f"{short}.c{number}\t{text}\t{positive}\t{negative}")
        manifests[os.path.join(folder, "clauses.txt")] = "\n".join(lines) + "\n"
        problems += _unused_samples(folder, short, clauses)
    return manifests, problems


def _missing_samples(folder: str, short: str, number: int, positive: str, negative: str) -> List[str]:
    """A clause names a passing and a failing sample; each must exist."""
    return [f"{short}.c{number}: no {kind} sample called {name}" for kind, name in (("pass", positive), ("fail", negative))
            if not os.path.exists(os.path.join(folder, kind, name + ".Dockerfile"))]


def _unused_samples(folder: str, short: str, clauses: list) -> List[str]:
    """A sample that no clause names proves nothing."""
    used = {(kind, name) for _, _, positive, negative in clauses for kind, name in (("pass", positive), ("fail", negative))}
    found = []
    for kind in ("pass", "fail"):
        for path in sorted(glob.glob(os.path.join(folder, kind, "*.Dockerfile"))):
            name = os.path.basename(path)[:-len(".Dockerfile")]
            if (kind, name) not in used:
                found.append(f"{short}: the {kind} sample {name} proves no clause")
    return found


def main() -> int:
    manifests, problems = render()
    if problems:
        for problem in problems:
            print(problem)
        print(f"{len(problems)} problems; nothing written")
        return 1
    for path, text in manifests.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"{len(manifests)} rules written, {sum(t.count(chr(10)) for t in manifests.values())} clauses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
