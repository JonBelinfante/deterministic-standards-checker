# python-kind: test
"""What may import what (design 4.5).

The layering is a table: for every module of the checker, the checker
modules and the standard-library modules it may import. A test fails
for any other import and for any module that is not in the table. A new
module, or a new import, is a change to the table here. The bans on
calls, attributes and methods are in `tests/architecture_bans.py` and
run on every module from here. They, the rows of the rule families and
the imports refused in every module are tried in
`tests/test_architecture_bans.py`.
"""

import ast
import itertools
from pathlib import Path
import sys
import tempfile
import unittest

from tests import architecture_bans

PACKAGE = "markdowncheck"
ROOT = Path(__file__).resolve().parent.parent / PACKAGE
# What runs the checker or tells of it: no rule imports any of these.
RUNNERS = ("catalogue", "cli", "orchestrator", "verdict")

_SYNTAX_ROWS = {
    "ascii": "",
    "atx": "cursor tree",
    "autolinks": "",
    "blocks": (
        "atx cursor fences html_blocks indented paragraphs thematic tree"
    ),
    "brackets": "content labels link_targets tree",
    "code_spans": "",
    "containers": "blocks cursor list_items quotes tree",
    "content": "tree",
    "cursor": "ascii tree",
    "decode": "",
    "definitions": "labels link_targets tree",
    "fences": "cursor tree",
    "emails": "",
    "front_matter": "",
    "html_blocks": "ascii cursor scan tree",
    "indented": "cursor tree",
    "inlines": (
        "ascii autolinks brackets code_spans content labels raw_html tree"
    ),
    "labels": "ascii scan",
    "link_targets": "scan",
    "list_items": "cursor",
    "markers": "",
    "paragraphs": "cursor definitions setext tree",
    "parse": "containers decode front_matter inlines tree",
    "quotes": "cursor",
    "raw_html": "scan",
    "scan": "",
    "setext": "cursor tree",
    "thematic": "cursor tree",
    "table_styles": "tables",
    "tables": "tree",
    "tree": "",
}
SYNTAX = {f"syntax.{name}" for name in _SYNTAX_ROWS}
FAMILIES = {"rules.body", "rules.dialect", "rules.files", "rules.headings"}
# A rule reads a file and its tree, and asks the shared facts. It has
# no catalogue (the reason and the fix are not its business), no
# deadline, nothing that runs the checker and no other rule.
FAMILY_MAY = {"rules.base", "sources", "outline", "standard"} | SYNTAX

# Module -> the checker modules it may import. A package's __init__ is
# the package's name, and the top one is the empty name.
ALLOWED = {
    "": set(),
    "version": set(),
    "exits": set(),
    "standard": set(),
    "syntax": set(),
    **{
        f"syntax.{name}": {f"syntax.{other}" for other in row.split(" ")}
        if row
        else set()
        for name, row in _SYNTAX_ROWS.items()
    },
    "catalogue": set(),
    "deadline": set(),
    "sources": {"deadline", "exits", "syntax.parse"},
    "outline": {"standard", "syntax.tree"},
    "rules": set(),
    "rules.base": {"sources", "syntax.tree"},
    **dict.fromkeys(FAMILIES, FAMILY_MAY),
    "rules.registry": {"rules.base"} | FAMILIES,
    "verdict": {"catalogue", "version"},
    "orchestrator": {
        "catalogue", "deadline", "exits", "rules.base", "sources", "verdict"
    },
    "cli": {
        "catalogue",
        "deadline",
        "exits",
        "orchestrator",
        "rules.base",
        "rules.registry",
        "sources",
        "verdict",
        "version",
    },
    "__main__": {"cli"},
}

# What every module may import of the standard library. None of these
# reads a file, a clock, the environment or Unicode data.
DEFAULT_STANDARD_LIBRARY = {
    "__future__",
    "abc",
    "bisect",
    "collections",
    "dataclasses",
    "enum",
    "functools",
    "itertools",
    "operator",
    "types",
    "typing",
}
# Module -> what it may import of the standard library besides. `re` is
# for `syntax/` alone.
EXTRA_STANDARD_LIBRARY = {
    **dict.fromkeys(SYNTAX, {"re"}),
    "syntax.decode": {"codecs", "re"},
    "catalogue": {"hashlib", "json", "pathlib", "pkgutil"},
    "deadline": {"time"},
    "sources": {"pathlib", "stat"},
    "verdict": {"json"},
    "cli": {"argparse", "pathlib", "sys"},
    "__main__": {"sys"},
}
# Refused in every module, whatever a row of the table says.
BANNED_IMPORTS = {
    "subprocess",
    "socket",
    "importlib",
    "runpy",
    "urllib",
    "http",
    "html",
    "unicodedata",
}
CLOCK_IMPORTS = {"time", "datetime", "timeit"}


def module_name(path: Path, root: Path) -> str:
    """Turn a path into the name of its module inside the package.

    Args:
        path: The path of a Python file.
        root: The folder of the package.

    Returns:
        The name, such as `syntax.tree`. A package's `__init__.py` is
        the package, and the top one is the empty name.
    """
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _inside(dotted: str) -> str:
    return dotted[len(PACKAGE) + 1:]


def _own(name: str) -> bool:
    return name.split(".")[0] == PACKAGE


def _from_imports(node: ast.ImportFrom, known: set[str]) -> list[str]:
    if node.level:
        return ["." * node.level + (node.module or "")]
    module = node.module or ""
    if not _own(module):
        return [module]
    found = []
    for alias in node.names:
        dotted = f"{module}.{alias.name}"
        found.append(dotted if _inside(dotted) in known else module)
    return found


def imported(node: ast.AST, known: set[str]) -> list[str]:
    """List the modules that an import statement brings in.

    Each name of `from package import a, b` is judged on its own.

    Args:
        node: A node of a syntax tree.
        known: The names of the modules of the checker.

    Returns:
        The full name of each module, and nothing for a node that is
        not an import.
    """
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom):
        return _from_imports(node, known)
    return []


def _outside_problem(module: str, name: str) -> str:
    root = name.split(".")[0]
    allowed = DEFAULT_STANDARD_LIBRARY | EXTRA_STANDARD_LIBRARY.get(
        module, set()
    )
    problem = "" if root in allowed else f"imports {root}"
    if root in CLOCK_IMPORTS and problem:
        problem = f"imports {root}, a clock"
    if root in BANNED_IMPORTS:
        problem = f"imports {root}, which is banned"
    return problem


def _import_problem(module: str, name: str) -> str:
    if name.startswith("."):
        return "imports relatively"
    if not _own(name):
        return _outside_problem(module, name)
    allowed = _inside(name) in ALLOWED[module]
    return "" if allowed else f"imports {name}"


def _import_problems(module: str, tree: ast.AST, known: set[str]) -> list[str]:
    names = itertools.chain.from_iterable(
        imported(node, known) for node in ast.walk(tree)
    )
    found = [_import_problem(module, name) for name in names]
    return [f"{module or PACKAGE} {problem}" for problem in found if problem]


def _module_problems(module: str, path: Path, known: set[str]) -> list[str]:
    if module not in ALLOWED:
        return [f"{module} is not in the table of allowed imports"]
    tree = ast.parse(path.read_bytes())
    return _import_problems(module, tree, known) + architecture_bans.problems(
        module, tree
    )


def known_modules(root: Path) -> set[str]:
    """Name every module of a package.

    Args:
        root: The folder of the package.

    Returns:
        The names, such as `syntax.tree`, that `imported` needs to judge
        `from markdowncheck import standard` by the module it brings in.
    """
    return {module_name(path, root) for path in root.rglob("*.py")}


def problems(root: Path) -> list[str]:
    """List everything in a package that the design does not allow.

    Args:
        root: The folder of the package.

    Returns:
        A line for each module that is not in the table, each import
        outside its row and each banned use. Empty when there is none.
    """
    known = known_modules(root)
    found = []
    for path in sorted(root.rglob("*.py")):
        found += _module_problems(module_name(path, root), path, known)
    return found


def _written(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def problems_in(files: dict[str, str]) -> list[str]:
    """List the problems of a small package made for a test.

    Args:
        files: The text of each module, by its path in the package.

    Returns:
        What `problems` says of a folder that holds those files.
    """
    with tempfile.TemporaryDirectory() as folder:
        _written(Path(folder), files)
        return problems(Path(folder))


def _imports(folder: Path, known: set[str]) -> list[str]:
    found = []
    for path in sorted(folder.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_bytes())):
            found += imported(node, known)
    return found


def runner_imports(root: Path) -> list[str]:
    """List the imports of a rule that bring in what runs the checker.

    Args:
        root: The folder of the package.

    Returns:
        The full name of each such module that a module of `rules/`
        imports, however the statement is written. Empty when none.
    """
    names = filter(_own, _imports(root / "rules", known_modules(root)))
    return [name for name in names if _inside(name).split(".")[0] in RUNNERS]


def runner_imports_in(files: dict[str, str]) -> list[str]:
    """List the runner imports of a small package made for a test.

    Args:
        files: The text of each module, by its path in the package.

    Returns:
        What `runner_imports` says of a folder that holds those files.
    """
    with tempfile.TemporaryDirectory() as folder:
        _written(Path(folder), files)
        return runner_imports(Path(folder))


KNOWN = known_modules(ROOT)


class TheLayers(unittest.TestCase):
    def test_the_parser_imports_only_its_own_package(self):
        for name in filter(_own, _imports(ROOT / "syntax", KNOWN)):
            with self.subTest(name=name):
                self.assertTrue(name.startswith(f"{PACKAGE}.syntax"))

    def test_the_outline_imports_only_the_foundation(self):
        allowed = (f"{PACKAGE}.syntax", f"{PACKAGE}.standard")
        source = ast.parse((ROOT / "outline.py").read_bytes())
        for node in ast.walk(source):
            for name in filter(_own, imported(node, KNOWN)):
                with self.subTest(name=name):
                    self.assertTrue(name.startswith(allowed))

    def test_no_rule_imports_what_runs_the_checker(self):
        self.assertEqual(runner_imports(ROOT), [])

    def test_only_the_standard_library_is_imported(self):
        allowed = sys.stdlib_module_names | {PACKAGE}
        for name in _imports(ROOT, KNOWN):
            with self.subTest(name=name):
                self.assertIn(name.split(".")[0], allowed)


class TheTable(unittest.TestCase):
    def test_the_checker_follows_the_table_and_the_bans(self):
        self.assertEqual(problems(ROOT), [])

    def test_every_row_is_a_module_or_a_rule_family_of_the_design(self):
        self.assertEqual(set(ALLOWED) - KNOWN - FAMILIES, set())

    def test_every_row_names_modules_of_the_table(self):
        for module, allowed in ALLOWED.items():
            with self.subTest(module=module):
                self.assertLessEqual(allowed, set(ALLOWED))

    def test_the_foundation_imports_nothing_outside_its_own_package(self):
        for module in ("standard", "exits", "version"):
            with self.subTest(module=module):
                self.assertEqual(ALLOWED[module], set())
        for module in SYNTAX:
            with self.subTest(module=module):
                self.assertLessEqual(ALLOWED[module], SYNTAX)

    def test_no_row_allows_a_banned_import(self):
        listed = DEFAULT_STANDARD_LIBRARY.union(
            *EXTRA_STANDARD_LIBRARY.values()
        )
        self.assertEqual(listed & BANNED_IMPORTS, set())

    def test_re_is_allowed_to_the_parser_alone(self):
        self.assertNotIn("re", DEFAULT_STANDARD_LIBRARY)
        allowed = {
            module
            for module, names in EXTRA_STANDARD_LIBRARY.items()
            if "re" in names
        }
        self.assertEqual(allowed, SYNTAX)


class AModuleOutsideTheTable(unittest.TestCase):
    def test_a_module_that_has_no_row_is_refused(self):
        for path, name in (
            ("surprise.py", "surprise"),
            ("syntax/emphasis.py", "syntax.emphasis"),
            ("rules/tables.py", "rules.tables"),
            ("facts/lines.py", "facts.lines"),
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    problems_in({path: ""}),
                    [f"{name} is not in the table of allowed imports"],
                )

    def test_each_rule_family_of_the_design_has_a_row(self):
        for family in ("body", "dialect", "files", "headings"):
            with self.subTest(family=family):
                self.assertEqual(problems_in({f"rules/{family}.py": ""}), [])


class AnImportOutsideTheTable(unittest.TestCase):
    def test_a_module_may_import_what_its_row_allows(self):
        files = {
            "catalogue.py": "import json\n",
            "version.py": "",
            "verdict.py": "from markdowncheck import catalogue, version\n",
        }
        self.assertEqual(problems_in(files), [])

    def test_a_checker_module_outside_the_row_is_refused(self):
        files = {
            "standard.py": "from markdowncheck import exits\n",
            "exits.py": "",
        }
        self.assertEqual(
            problems_in(files), ["standard imports markdowncheck.exits"]
        )

    def test_each_name_of_one_statement_is_judged(self):
        text = "from markdowncheck import catalogue, cli, version\n"
        files = {
            "catalogue.py": "",
            "cli.py": "",
            "version.py": "",
            "verdict.py": text,
        }
        self.assertEqual(
            problems_in(files), ["verdict imports markdowncheck.cli"]
        )

    def test_a_name_from_inside_a_module_is_judged_by_its_module(self):
        files = {
            "sources.py": "",
            "outline.py": "from markdowncheck.sources import Source\n",
        }
        self.assertEqual(
            problems_in(files), ["outline imports markdowncheck.sources"]
        )

    def test_a_plain_import_of_a_checker_module_is_judged(self):
        self.assertEqual(
            problems_in({"exits.py": "import markdowncheck.cli\n"}),
            ["exits imports markdowncheck.cli"],
        )

    def test_the_package_itself_is_not_a_module_to_import(self):
        self.assertEqual(
            problems_in({"exits.py": "from markdowncheck import anything\n"}),
            ["exits imports markdowncheck"],
        )

    def test_a_relative_import_is_refused(self):
        self.assertEqual(
            problems_in({"exits.py": "from . import version\n"}),
            ["exits imports relatively"],
        )

    def test_the_parser_may_not_import_outside_its_package(self):
        files = {
            "standard.py": "",
            "syntax/atx.py": "from markdowncheck import standard\n",
        }
        self.assertEqual(
            problems_in(files), ["syntax.atx imports markdowncheck.standard"]
        )

    def test_a_standard_library_module_outside_the_row_is_refused(self):
        for name in ("os", "io", "json", "pathlib", "sys", "ast", "random"):
            with self.subTest(name=name):
                self.assertEqual(
                    problems_in({"standard.py": f"import {name}\n"}),
                    [f"standard imports {name}"],
                )

    def test_a_module_from_outside_the_standard_library_is_refused(self):
        self.assertEqual(
            problems_in({"standard.py": "import yaml\n"}),
            ["standard imports yaml"],
        )
