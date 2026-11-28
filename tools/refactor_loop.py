"""Drive the refactor of the functions over the complexity limit, one file at a time. Everything here is deterministic; only
the edit between `show` and `accept` is not, and `accept` judges that edit by local checks alone.

    python3 tools/refactor_loop.py next [--count N]     the next files to refactor, most excess first (parsers last)
    python3 tools/refactor_loop.py begin FLAVOUR        save the verdict snapshot the files of FLAVOUR are checked against
    python3 tools/refactor_loop.py show FILE            the file's listed functions: line span, score and a hint each
    python3 tools/refactor_loop.py accept FILE          check the edit; on a pass tighten the baseline and commit the file,
                                                        on a fail put the file back as it was in git

The recipe for an edit: the same behaviour; no change to public names, rule text or messages; named helpers (a predicate for
a compound condition, a function for a loop body, a guard clause for a nested `if`); stop when every function in the file
is at most 8. `accept` runs tools/refactor_check.py (complexity, the suite, byte-identical verdicts). Coverage is not run
here: run the flavour's branch coverage once per batch. Commits are local; nothing is pushed.
"""
import ast
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools import complexity, refactor_check  # noqa: E402

SNAPSHOTS = os.path.join(ROOT, ".git", "refactor")
FLAVOUR_OF = {"bash/": "bash", "docker-compose/": "docker-compose", "docker/": "dockerfile"}
# State machines and parsers: a split there is a design change, so they come last and are best done one by one.
PARSERS = ("bash/bashcheck/outline/", "docker-compose/composecheck/yaml/", "docker/dockerfilecheck/parser/")


def flavour_of(path: str) -> str:
    for prefix, flavour in FLAVOUR_OF.items():
        if path.startswith(prefix):
            return flavour
    raise SystemExit(f"refactor_loop: {path} is not in a flavour (only the packages and tools of a flavour are looped)")


def ranked(baseline: dict) -> list:
    """(file, excess over the limit, functions) for every file in the baseline: parsers last, then most excess first."""
    files = {}
    for key, value in baseline.items():
        path = key.split("::", 1)[0]
        excess, count = files.get(path, (0, 0))
        files[path] = (excess + value - complexity.LIMIT, count + 1)
    return sorted(((path, excess, count) for path, (excess, count) in files.items()),
                  key=lambda row: (row[0].startswith(PARSERS), -row[1], row[0]))


def hints(function: ast.AST) -> list:
    """What the shape of a function suggests: the deterministic part of choosing a refactor."""
    found = [hint for hint in (each(function) for each in HINTS) if hint]
    return found or ["several branches: guard clauses (return or continue early) and one helper per concern"]


def _condition_hint(function: ast.AST) -> str:
    conditions = [n for n in ast.walk(function) if isinstance(n, ast.BoolOp) and len(n.values) >= 3]
    return f"{len(conditions)} compound condition(s) of 3+ terms: extract a named predicate" if conditions else ""


def _nesting_hint(function: ast.AST) -> str:
    return "loops nested 3 deep: extract the inner loop as a helper" if _loop_depth(function) >= 3 else ""


def _chain_hint(function: ast.AST) -> str:
    chain = max((_elif_length(n) for n in ast.walk(function) if isinstance(n, ast.If)), default=0)
    return f"an if/elif chain of {chain}: a lookup table or one helper per branch" if chain >= 3 else ""


def _length_hint(function: ast.AST) -> str:
    lines = function.end_lineno - function.lineno + 1
    return f"{lines} lines: split into named steps" if lines > 31 else ""


HINTS = (_condition_hint, _nesting_hint, _chain_hint, _length_hint)


def _loop_depth(node: ast.AST, depth: int = 0) -> int:
    here = depth + isinstance(node, (ast.For, ast.While, ast.comprehension))
    return max([here] + [_loop_depth(child, here) for child in ast.iter_child_nodes(node)
                         if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))])


def _elif_length(node: ast.If) -> int:
    length = 1
    while len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
        node, length = node.orelse[0], length + 1
    return length


def show(path: str) -> int:
    baseline = complexity.read_baseline()
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    nodes = {}

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nodes.setdefault(prefix + child.name, child)
                visit(child, prefix + child.name + ".")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    listed = sorted(((key.split("::", 1)[1], value) for key, value in baseline.items() if key.startswith(path + "::")),
                    key=lambda item: -item[1])
    for name, value in listed:
        node = nodes[name.split("#")[0]]
        print(f"{value:3d}  {path}:{node.lineno}-{node.end_lineno}  {name}")
        for hint in hints(node):
            print(f"       - {hint}")
    print(f"{len(listed)} listed functions; flavour {flavour_of(path)}")
    return 0


def snapshot_path(flavour: str) -> str:
    return os.path.join(SNAPSHOTS, f"{flavour}.json")


def begin(flavour: str) -> int:
    if subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        print("refactor_loop: commit or stash first, so the snapshot is of committed code", file=sys.stderr)
        return 1
    os.makedirs(SNAPSHOTS, exist_ok=True)
    return refactor_check.main(["save", flavour, snapshot_path(flavour)])


def accept(path: str) -> int:
    flavour = flavour_of(path)
    snapshot = snapshot_path(flavour)
    if not os.path.exists(snapshot):
        print(f"refactor_loop: no snapshot for {flavour}: run `begin {flavour}` before the edit", file=sys.stderr)
        return 1
    if refactor_check.main(["check", flavour, snapshot, path]) != 0:
        patch = os.path.join(SNAPSHOTS, os.path.basename(path) + ".rejected.patch")
        with open(patch, "w", encoding="utf-8") as f:
            f.write(subprocess.run(["git", "diff", "--", path], cwd=ROOT, capture_output=True, text=True).stdout)
        subprocess.run(["git", "checkout", "--", path], cwd=ROOT, check=True)
        print(f"refactor_loop: rejected; {path} is back as it was in git. The edit is kept: `git apply {patch}`, fix, accept again")
        return 1
    complexity.main(["--tighten"])
    baseline = os.path.relpath(complexity.BASELINE, ROOT)
    subprocess.run(["git", "add", path, baseline], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"Refactor {path}: every function at most {complexity.LIMIT}\n\n"
                    "Behaviour unchanged: verdicts byte-identical on every sample file, suite passing "
                    "(tools/refactor_check.py).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
                   cwd=ROOT, check=True)
    print(f"accepted and committed {path}")
    return 0


def next_files(count: int) -> int:
    for path, excess, functions in ranked(complexity.read_baseline())[:count]:
        print(f"{excess:4d} over  {functions:2d} functions  {path}")
    return 0


def main(argv: list) -> int:
    if argv[:1] == ["next"]:
        return next_files(int(argv[2]) if argv[1:2] == ["--count"] else 10)
    actions = {"begin": begin, "show": show, "accept": accept}
    if len(argv) == 2 and argv[0] in actions and (argv[0] != "begin" or argv[1] in refactor_check.FLAVOURS):
        return actions[argv[0]](argv[1])
    print(__doc__.strip().split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
