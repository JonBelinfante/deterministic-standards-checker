"""Write the clause manifests: python3 -B -m tools.make_clauses

Each file in tools/clauses/ defines CLAUSES = [(rule short ID, 0, what the clause says, pass case, fail case); clauses are numbered in the order the files and rows appear].
A case is the name of a file (without .sh) in testdata/golden/BSH-<ID>/pass or /fail. The manifest of each rule is written
to testdata/golden/BSH-<ID>/clauses.txt, one clause per line, tab-separated: id, description, pass case, fail case.
The tool stops if a case does not exist or a clause number repeats (decision 010).
"""
import glob
import importlib.util
import os
import sys
from collections import defaultdict

GOLDEN = os.path.join("testdata", "golden")


def main() -> int:
    by_rule = defaultdict(list)
    tables = []
    for path in sorted(glob.glob(os.path.join("tools", "clauses", "*.py"))):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        tables.append((os.path.basename(path), module.CLAUSES))
    # A rule written again for version 2 (files named v2_*.py) uses only those clauses; older tables no longer speak for it.
    rewritten = {row[0] for name, rows in tables if name.startswith("v2_") for row in rows}
    for name, rows in tables:
        for short, _, text, positive, negative in rows:
            if short in rewritten and not name.startswith("v2_"):
                continue
            by_rule[short].append((len(by_rule[short]) + 1, text, positive, negative))  # numbered in order of appearance
    bad = 0
    for short, clauses in sorted(by_rule.items()):
        folder = os.path.join(GOLDEN, "BSH-" + short)
        numbers = [c[0] for c in clauses]
        if len(set(numbers)) != len(numbers):
            print(f"{short}: a clause number repeats")
            bad += 1
        lines = []
        for number, text, positive, negative in sorted(clauses):
            for kind, name in (("pass", positive), ("fail", negative)):
                if not os.path.exists(os.path.join(folder, kind, name + ".sh")):
                    print(f"{short}.c{number}: no {kind} case called {name}")
                    bad += 1
            lines.append(f"{short}.c{number}\t{text}\t{positive}\t{negative}")
        with open(os.path.join(folder, "clauses.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    for short in sorted(rewritten):
        used = {(kind, name) for row in by_rule[short] for kind, name in (("pass", row[2]), ("fail", row[3]))}
        for kind in ("pass", "fail"):
            for path in sorted(glob.glob(os.path.join(GOLDEN, "BSH-" + short, kind, "*.sh"))):
                if (kind, os.path.basename(path)[:-3]) not in used:
                    print(f"{short}: the {kind} sample {os.path.basename(path)[:-3]} proves no clause")
                    bad += 1
    print(f"{len(by_rule)} rules, {sum(len(v) for v in by_rule.values())} clauses, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
