# python-kind: test
"""The layering of the checker (solution design, 4.5).

Held as a table of allowed imports.

A module may import the checker modules in its row and the
standard-library modules allowed to it, and nothing else. A test fails
for any other import, for any module that is not in the table, and for
the calls the design bans.
"""
import ast
from pathlib import Path
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parent.parent / "pythoncheck"
NAME = "pythoncheck"

SYNTAX = {
    "syntax.errors",
    "syntax.decode",
    "syntax.kind",
    "syntax.tokens",
    "syntax.newer",
    "syntax.tree",
}
FACTS = {
    "names",
    "nodes",
    "imports",
    "publicity",
    "complexity",
    "scopes",
    "entrypoint",
    "scope_resolve",
    "scope_builder",
    "scope_model",
    "sensitive",
    "literals",
    "regex",
}
FAMILY_MAY = {"rules.base", "sources", "standard", "syntax.errors"} | FACTS

# Module -> the checker modules it may import. A package's __init__ is
# the package name.
ALLOWED = {
    "": set(),
    "version": set(),
    "standard": set(),
    "exits": set(),
    "syntax": set(),
    "syntax.errors": set(),
    "syntax.decode": {"syntax.errors"},
    "syntax.kind": {"syntax.errors"},
    "syntax.tokens": {"syntax.errors", "syntax.decode"},
    "syntax.newer": {"syntax.errors", "syntax.tokens"},
    "syntax.tree": {"syntax.errors", "syntax.tokens"},
    "syntax.parse": SYNTAX,
    "deadline": {"syntax.errors"},
    "catalogue": {"standard"},
    "sources": {"syntax.parse", "syntax.errors", "deadline"},
    "names": {"standard"},
    "imports": {"standard"},
    "nodes": {"names"},
    "entrypoint": {"nodes"},
    "publicity": set(),
    "complexity": set(),
    "scope_model": {"standard"},
    "scope_builder": {"scope_model", "standard"},
    "scope_resolve": {"scope_builder", "scope_model", "standard"},
    "scopes": {"scope_model", "scope_resolve", "standard"},
    "sensitive": {"standard"},
    "literals": {"standard"},
    "regex": {"standard"},
    "rules": set(),
    "rules.base": {
        "sources", "syntax.parse", "syntax.errors", "syntax.tokens", "standard"
    },
    "rules.registry": {"rules.base"},
    "verdict": {"catalogue", "version", "standard"},
    "orchestrator": {
        "rules.base",
        "catalogue",
        "deadline",
        "verdict",
        "sources",
        "exits",
        "syntax.errors",
    },
    "cli": {
        "orchestrator",
        "rules.base",
        "rules.registry",
        "sources",
        "catalogue",
        "deadline",
        "verdict",
        "exits",
        "version",
        "syntax.errors",
    },
    "__main__": {"cli"},
}

DEFAULT_STANDARD_LIBRARY = {
    "__future__",
    "abc",
    "ast",
    "bisect",
    "collections",
    "dataclasses",
    "enum",
    "functools",
    "hashlib",
    "io",
    "itertools",
    "keyword",
    "operator",
    "string",
    "textwrap",
    "tokenize",
    "types",
    "typing",
    "unicodedata",
    "warnings",
}
EXTRA_STANDARD_LIBRARY = {
    "syntax.decode": {"codecs"},
    "syntax.tree": {"sys"},
    "scope_resolve": {"sys"},
    "deadline": {"time"},
    "regex": {"re"},
    "sources": {"os", "pathlib"},
    "catalogue": {"json", "pathlib", "pkgutil"},
    "verdict": {"json"},
    "orchestrator": {"sys"},
    "cli": {"argparse", "pathlib", "sys"},
    "__main__": {"sys"},
}

BANNED_NAME_CALLS = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "float",
    "globals",
    "locals",
    "vars",
    "breakpoint",
    "input",
}
BANNED_ATTRIBUTES = {
    "system", "popen", "environ", "getenv", "literal_eval", "gethostname"
}
INPUT_CALLS = {
    "open", "read_text", "read_bytes", "write_text", "write_bytes", "get_data"
}
INPUT_MODULES = {"sources", "catalogue"}


def module_name(path: Path, root: Path) -> str:
    """Turn a path into a dotted module name.

    A package's `__init__.py` is the package, and the top `__init__.py`
    is empty.

    Args:
        path: The path.
        root: The root folder.

    Returns:
        The module name, `syntax.errors` for `syntax/errors.py`.
    """
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _known_modules(root: Path) -> set[object]:
    return {module_name(path, root) for path in root.rglob("*.py")}


def imported(node: ast.AST, known: set[object]) -> list[object]:
    """List the modules that an import statement brings in.

    Kind is `own` for a checker module and `other` otherwise.

    Args:
        node: The syntax node.
        known: The names that imports bind, from `aliases`.

    Returns:
        A (kind, name) pair for each module.
    """
    if isinstance(node, ast.Import):
        return [_classify(alias.name, [], known) for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module:
        return [
            _classify(node.module, [alias.name for alias in node.names], known)
        ]
    return []


def _classify(dotted: str, names: list[object], known: set[object]) -> tuple[
    object, ...
]:
    if dotted != NAME and not dotted.startswith(NAME + "."):
        return ("other", dotted.split(".")[0])
    inside = dotted[len(NAME) + 1:]
    for name in names:
        candidate = f"{inside}.{name}" if inside else name
        if candidate in known:
            return ("own", candidate)
    return ("own", inside)


def allowed_modules(module: str, known: set[object]) -> set[object]:
    """List the checker modules that a module may import.

    A module has its own row, a rule family has the row of the
    families, and the registry may import every family.

    Args:
        module: The syntax tree of a file.
        known: The names that imports bind, from `aliases`.

    Returns:
        The names of the modules it may import.
    """
    if module == "rules.registry":
        return ALLOWED[module] | {
            name for name in known if family_module(name)
        }
    return FAMILY_MAY if family_module(module) else ALLOWED.get(module, set())


def _import_problems(module: str, tree: ast.AST, known: set[object]) -> list[
    object
]:
    allowed = allowed_modules(module, known)
    standard = DEFAULT_STANDARD_LIBRARY | EXTRA_STANDARD_LIBRARY.get(
        module, set()
    )
    found = []
    for node in ast.walk(tree):
        for kind, name in imported(node, known):
            if kind == "own" and name not in allowed:
                found.append(f"{module or NAME} imports {name}")
            if kind == "other" and name not in standard:
                found.append(f"{module or NAME} imports {name}")
    return found


def _call_problems(module: str, tree: ast.AST) -> list[object]:
    found = []
    for node in ast.walk(tree):
        found += _name_call_problems(module, node)
        found += _attribute_problems(module, node)
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            found.append(f"{module or NAME} has a float")
    return found


def _name_call_problems(module: str, node: ast.AST) -> list[object]:
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
        return []
    name = node.func.id
    if name in BANNED_NAME_CALLS or reads_input(name, module):
        return [f"{module or NAME} calls {name}"]
    return []


def _attribute_problems(module: str, node: ast.AST) -> list[object]:
    if isinstance(node, ast.Attribute) and (
        node.attr in BANNED_ATTRIBUTES or reads_input(node.attr, module)
    ):
        return [f"{module or NAME} uses {node.attr}"]
    return []


def reads_input(name: str, module: str) -> bool:
    """A call that opens or reads a file.

    Outside the two modules that are allowed to.

    Args:
        name: The name.
        module: The syntax tree of a file.

    Returns:
        True when it is, and False when it is not.
    """
    return name in INPUT_CALLS and module not in INPUT_MODULES


def _problems(root: Path) -> list[object]:
    known = _known_modules(root)
    found = []
    for path in sorted(root.rglob("*.py")):
        module = module_name(path, root)
        if module not in ALLOWED and not family_module(module):
            found.append(f"{module} is not in the table of allowed imports")
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        found += _import_problems(module, tree, known)
        found += _call_problems(module, tree)
    return found


def family_module(module: str) -> bool:
    """A rule family module, `rules.<family>`.

    Other than the base and the registry.

    Args:
        module: The syntax tree of a file.

    Returns:
        True when it is, and False when it is not.
    """
    return module.startswith("rules.") and module not in (
        "rules.base", "rules.registry"
    )


class TheLayering(unittest.TestCase):
    def test_the_checker_follows_the_table_of_allowed_imports(self):
        self.assertEqual(_problems(PACKAGE), [])

    def test_every_row_names_modules_of_the_design(self):
        for module, allowed in ALLOWED.items():
            with self.subTest(module=module):
                self.assertLessEqual(allowed, set(ALLOWED))


class TheChecks(unittest.TestCase):
    """The checks themselves, on small invented packages."""

    def check(self, files: dict[str, object]) -> list[object]:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, text in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return _problems(root)

    def test_a_module_may_import_what_its_row_allows(self):
        self.assertEqual(
            self.check(
                {
                    "standard.py": "import ast\n",
                    "names.py": "from pythoncheck import standard\n",
                }
            ),
            [],
        )

    def test_a_module_may_not_import_what_its_row_does_not_allow(self):
        self.assertEqual(
            self.check(
                {
                    "standard.py": "from pythoncheck import names\n",
                    "names.py": "",
                }
            ),
            ["standard imports names"],
        )

    def test_a_standard_library_module_outside_the_list_is_refused(self):
        for name in (
            "subprocess",
            "socket",
            "importlib",
            "runpy",
            "symtable",
            "os",
            "pickle",
            "urllib",
            "random",
            "datetime",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    self.check({"standard.py": f"import {name}\n"}),
                    ["standard imports " + name],
                )

    def test_time_is_for_the_deadline_alone(self):
        self.assertEqual(self.check({"deadline.py": "import time\n"}), [])
        self.assertEqual(
            self.check({"standard.py": "import time\n"}),
            ["standard imports time"],
        )

    def test_re_is_for_the_regex_module_alone(self):
        self.assertEqual(self.check({"regex.py": "import re\n"}), [])
        self.assertEqual(
            self.check(
                {"rules/__init__.py": "", "rules/doc.py": "import re\n"}
            ),
            ["rules.doc imports re"],
        )

    def test_a_rule_family_may_use_the_base_the_facts_and_the_house_lists(
        self
    ):
        source = (
            "from pythoncheck.rules import base\n"
            "from pythoncheck import names, standard\n"
        )
        files = {
            "rules/__init__.py": "",
            "rules/base.py": "",
            "standard.py": "",
            "names.py": "",
            "rules/doc.py": source,
        }
        self.assertEqual(self.check(files), [])

    def test_the_registry_may_import_every_rule_family_and_nothing_else(self):
        files = {
            "rules/__init__.py": "",
            "rules/base.py": "",
            "rules/doc.py": "",
            "rules/registry.py": "from pythoncheck.rules import base, doc\n",
            "names.py": "",
        }
        self.assertEqual(self.check(files), [])
        files["rules/registry.py"] = "from pythoncheck import names\n"
        self.assertEqual(self.check(files), ["rules.registry imports names"])

    def test_a_rule_may_not_import_another_rule(self):
        files = {
            "rules/__init__.py": "",
            "rules/doc.py": "",
            "rules/type.py": "from pythoncheck.rules import doc\n",
        }
        self.assertEqual(self.check(files), ["rules.type imports rules.doc"])

    def test_a_module_missing_from_the_table_is_refused(self):
        self.assertEqual(
            self.check({"surprise.py": ""}),
            ["surprise is not in the table of allowed imports"],
        )

    def test_the_banned_calls_are_found(self):
        for call in (
            "eval('1')",
            "exec('1')",
            "compile('1', 'x', 'exec')",
            "__import__('os')",
            "float(1)",
            "input()",
        ):
            with self.subTest(call=call):
                self.assertEqual(
                    self.check({"standard.py": f"x = {call}\n"}),
                    [f"standard calls {call.split('(')[0]}"],
                )

    def test_the_environment_the_shell_and_a_float_are_found(self):
        self.assertEqual(
            self.check({"standard.py": "x = y.environ\n"}),
            ["standard uses environ"],
        )
        self.assertEqual(
            self.check({"standard.py": "x = y.system('ls')\n"}),
            ["standard uses system"],
        )
        self.assertEqual(
            self.check({"standard.py": "x = 1.5\n"}), ["standard has a float"]
        )

    def test_only_the_input_modules_open_files(self):
        self.assertEqual(
            self.check(
                {"sources.py": "x = open('f')\n", "syntax/__init__.py": ""}
            ),
            [],
        )
        self.assertEqual(
            self.check({"standard.py": "x = open('f')\n"}),
            ["standard calls open"],
        )
        self.assertEqual(
            self.check({"standard.py": "x = p.read_text()\n"}),
            ["standard uses read_text"],
        )
