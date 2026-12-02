# python-kind: test
"""The copies of the release and build tools do not drift apart unseen.

The three older flavours keep their own copies of these tools (Compose
decision 001: independent flavours). For every function in a tools
module that all three have, the copies must be the same code once what
is meant to differ is set aside: the flavour's names, comments and
docstrings. A difference is allowed only when it is written down here
with its reason. An entry whose copies have become the same must be
removed.

This is how a fix made in one copy reaches the others: the test fails
until the same fix is made in the other two, or the difference is
recorded. It reads the sources and never runs them. Run it from the
repository root: python3 -B -m unittest tools.test_drift
"""

from __future__ import annotations

import ast
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
ENCODING = "utf-8"
BASH = "bash"
COMPOSE = "compose"
DOCKER = "docker"
FLAVOURS = {BASH: BASH, COMPOSE: "docker-compose", DOCKER: DOCKER}
NAMES = re.compile(
    r"""
    bashcheck | composecheck | dockerfilecheck | docker-compose
    | dockerfile | docker | compose | bash | BASH_DIR | DOCKER_DIR | REPO
    """,
    re.IGNORECASE | re.VERBOSE,
)

BUILD_PLUGIN = "build_plugin.py"
BUILD_ZIPAPP = "build_zipapp.py"
BUMP_VERSION = "bump_version.py"
MAKE_CLAUSES = "make_clauses.py"
PLUGIN_INSTALL = "plugin_install.py"
RELEASE = "release.py"
RELEASE_CHECK = "release_check.py"
RELEASE_PACK = "release_pack.py"
STANDARD_DOCS = "standard_docs.py"
CHECK_FUNCTION = "run_installed_check"
MAIN = "main"

ENV_FILE = (
    "Compose files need `--env-file .env.example` and the .yaml "
    "extension; Dockerfiles have neither."
)
BASH_ROOT = (
    "Bash tools run from bash/ and name paths from the repository root; "
    "Compose and Dockerfile run from their own folder."
)
BASH_LAYOUT = (
    "Bash has its own layout: shell scripts, a .jsonl trail, the runtime "
    "library and the repository-rooted paths."
)
NOT_FIXED = (
    "Found by this test and not changed with it (a behaviour change "
    "nobody asked for): bring the copies level, then remove this entry."
)
CLAUSE_FAMILY = (
    "Bash builds its clause tables from a family of files; the others "
    "from one table."
)
CLAUSE_OTHER = "Bash builds its clause tables another way."
OTHERS = [COMPOSE, DOCKER]

# Compose against Dockerfile: (module, function) -> reason. Everything
# else shared must be identical.
PAIR = {
    (BUILD_PLUGIN, "build"): (
        "The files the plugin copies: .yaml and .env.example for "
        "Compose, .Dockerfile for Dockerfile."
    ),
    (BUILD_PLUGIN, "marketplace"): (
        "The plugin's description names its own file type."
    ),
    (PLUGIN_INSTALL, CHECK_FUNCTION): ENV_FILE,
    (RELEASE_CHECK, MAIN): ENV_FILE,
    (RELEASE_PACK, "write_trail"): ENV_FILE,
    (STANDARD_DOCS, "render"): (
        "Only the Dockerfile copy accepts a rules table that has no "
        "rules. " + NOT_FIXED
    ),
    (MAKE_CLAUSES, "_unused_samples"): (
        "The sample file extension: .Dockerfile for Dockerfile, .yaml "
        "for Compose."
    ),
}

# Bash against Compose: (module, function) -> reason.
BASH_PAIR = {
    (BUILD_PLUGIN, "build"): BASH_LAYOUT,
    (BUILD_PLUGIN, "marketplace"): BASH_LAYOUT,
    (BUILD_ZIPAPP, "build"): BASH_LAYOUT,
    (BUILD_ZIPAPP, "package_files"): BASH_LAYOUT,
    (BUMP_VERSION, "check"): (
        "Bash also checks the places in the root README and CLAUDE.md, "
        "with repository-rooted paths."
    ),
    (BUMP_VERSION, "clean_tree"): BASH_ROOT,
    (BUMP_VERSION, "count_tests"): BASH_ROOT,
    (BUMP_VERSION, "current_version"): BASH_ROOT,
    (BUMP_VERSION, "decisions_since"): BASH_ROOT,
    (BUMP_VERSION, "facts"): BASH_ROOT,
    (BUMP_VERSION, MAIN): BASH_ROOT,
    (BUMP_VERSION, "previous_tag"): (
        "Bash has no tag prefix to match: its tags are plain vX.Y.Z."
    ),
    (BUMP_VERSION, "record"): BASH_LAYOUT,
    (MAKE_CLAUSES, MAIN): CLAUSE_FAMILY,
    (PLUGIN_INSTALL, CHECK_FUNCTION): BASH_LAYOUT,
    (RELEASE, "check_versions"): BASH_ROOT,
    (RELEASE, MAIN): "Bash's release tool also reports the CI-proof problem.",
    (RELEASE, "release"): BASH_ROOT,
    (RELEASE, "run"): BASH_ROOT,
    (RELEASE, "version_of"): "Bash's tag pattern has no prefix.",
    (RELEASE_CHECK, MAIN): BASH_LAYOUT,
    (RELEASE_PACK, "build"): BASH_LAYOUT,
    (RELEASE_PACK, "pack_text"): BASH_LAYOUT,
    (RELEASE_PACK, "write_trail"): BASH_LAYOUT,
    (STANDARD_DOCS, "table"): BASH_LAYOUT,
    (BUMP_VERSION, "_validate"): (
        "Bash's error message gives its own example version (0.4.0)."
    ),
    (MAKE_CLAUSES, "_unused_samples"): CLAUSE_FAMILY,
}

# Defined by some flavours only: (module, name) -> (the flavours that
# have it, reason).
SOME = {
    (BUILD_PLUGIN, "default_target"): ([BASH], BASH_LAYOUT),
    (BUILD_PLUGIN, "version"): (OTHERS, (
        "Compose and Dockerfile read the version from their own "
        "package; Bash from its own."
    )),
    (MAKE_CLAUSES, "load_clauses"): (OTHERS, CLAUSE_OTHER),
    (MAKE_CLAUSES, "_missing_samples"): (OTHERS, CLAUSE_OTHER),
    (MAKE_CLAUSES, "_write_manifest"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "_missing_cases"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "_load_tables"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "_clauses_by_rule"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "render"): (OTHERS, CLAUSE_OTHER),
    (STANDARD_DOCS, "unbuilt"): ([DOCKER], (
        "Only the Dockerfile copy names a table the generator does not "
        "build yet."
    )),
}

# The Python copy is written to the Python standard (annotations, 79
# columns, named constants, no backslashes, small modules), so its code
# cannot equal the others once names are set aside. What is compared is
# the set of function names: a function the Dockerfile copy has must be
# in the Python copy under the same name (a leading underscore is
# ignored), unless it is written down here with its reason.
PYTHON_RENAMED = {
    "Problem": (
        "The Python standard asks an exception class to end in `Error`: "
        "it is `ReleaseError`, in release_common.py."
    ),
    "read": "Moved to release_common.py, which the Python tools share.",
    "run": (
        "release_pack.py has no `run`: its one git call is "
        "`release_common.git`."
    ),
    "long_date": (
        "Moved to release_text.py (the Python standard limits a file to "
        "500 lines)."
    ),
    "record": "Moved to release_text.py.",
    "roll_changelog": "Moved to release_text.py.",
    "date_first_heading": "Moved to release_text.py.",
    "unreleased_heading": (
        "Moved to release_text.py as `unreleased_index`."
    ),
}
PYTHON_MODULES = (BUMP_VERSION, RELEASE, RELEASE_PACK)
DEFINITIONS = (ast.FunctionDef, ast.ClassDef)


def has_docstring(node: ast.AST) -> bool:
    """Say whether a definition starts with a docstring.

    Args:
        node: Any node.

    Returns:
        True for a function or class whose first statement is a string.
    """
    body = getattr(node, "body", None)
    if not isinstance(node, DEFINITIONS) or not body:
        return False
    first = body[0]
    return (isinstance(first, ast.Expr)
            and isinstance(first.value, ast.Constant)
            and isinstance(first.value.value, str))


def normalise(source: str) -> str:
    """Set aside what is meant to differ between the copies.

    Args:
        source: The source of one definition.

    Returns:
        Its code with comments and docstrings gone and the flavour's
        names replaced by one word.
    """
    node = ast.parse(source).body[0]
    for each in ast.walk(node):
        if has_docstring(each):
            each.body = each.body[1:] or [ast.Pass()]
    return NAMES.sub("FLAVOUR", ast.unparse(node))


def definitions(path: Path) -> dict[str, str]:
    """Normalise every top-level definition of a module.

    Args:
        path: The module.

    Returns:
        The normalised code of each, by name.
    """
    tree = ast.parse(path.read_text(encoding=ENCODING))
    return {node.name: normalise(ast.unparse(node)) for node in tree.body
            if isinstance(node, DEFINITIONS)}


def module_names(folder: Path) -> set[str]:
    """List the tools modules of one flavour.

    Args:
        folder: The flavour's tools folder.

    Returns:
        The file names, without `__init__.py`.
    """
    return {path.name for path in folder.glob("*.py")
            if path.name != "__init__.py"}


def modules() -> dict[str, dict[str, dict[str, str]]]:
    """Read the tools modules that all three flavours have.

    Returns:
        The normalised code, by module, flavour and name.
    """
    folders = {key: ROOT / folder / "tools"
               for key, folder in FLAVOURS.items()}
    common = set.intersection(*(module_names(folder)
                                for folder in folders.values()))
    return {name: {key: definitions(folder / name)
                   for key, folder in folders.items()}
            for name in sorted(common)}


def not_in_every_copy(
    copies: dict[str, dict[str, str]]
) -> dict[str, list[str]]:
    """Find the functions that only some flavours have.

    Args:
        copies: The definitions of each flavour, by flavour.

    Returns:
        The flavours that have each such function.
    """
    sets = [set(copy) for copy in copies.values()]
    partial = set().union(*sets) - set.intersection(*sets)
    return {name: sorted(key for key in copies if name in copies[key])
            for name in partial}


def function_names(folder: str, module: str) -> set[str]:
    """List the functions and classes of one module of one flavour.

    Args:
        folder: The flavour's folder.
        module: The file name.

    Returns:
        The names, without a leading underscore.
    """
    path = ROOT / folder / "tools" / module
    tree = ast.parse(path.read_text(encoding=ENCODING))
    return {node.name.lstrip("_") for node in tree.body
            if isinstance(node, DEFINITIONS)}


class TheNormalisation(unittest.TestCase):
    def test_comments_docstrings_and_the_flavours_names_are_set_aside(self):
        one = ('def f(x):\n    """Bash."""\n    # a comment\n'
               '    return bashcheck.run(x, "bash")\n')
        other = ('def f(x):\n    """Compose, longer."""\n'
                 '    return composecheck.run(x, "compose")\n')
        self.assertEqual(normalise(one), normalise(other))

    def test_a_change_of_the_code_is_seen(self):
        self.assertNotEqual(
            normalise("def f(x):\n    return x + 1\n"),
            normalise("def f(x):\n    return x + 2\n"))
        self.assertNotEqual(
            normalise("def f(x):\n    return x\n"),
            normalise("def f(x):\n    if x:\n        return x\n"))

    def test_a_definition_that_is_only_a_docstring_becomes_a_pass(self):
        self.assertIn("pass", normalise('def f():\n    """Only."""\n'))


class TheCopiesOfTheTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = modules()

    def test_there_are_modules_to_compare(self):
        self.assertIn(BUMP_VERSION, self.modules)
        self.assertIn(RELEASE, self.modules)

    def differing(self, left: str, right: str) -> set[tuple[str, str]]:
        """Find the functions that differ between two flavours.

        Args:
            left: One flavour.
            right: The other.

        Returns:
            The module and name of each shared function that differs.
        """
        found: set[tuple[str, str]] = set()
        for module, copies in self.modules.items():
            shared = set.intersection(*(set(copy)
                                        for copy in copies.values()))
            found |= {(module, name) for name in shared
                      if copies[left][name] != copies[right][name]}
        return found

    def test_compose_and_dockerfile_differ_only_where_written_down(self):
        found = self.differing(COMPOSE, DOCKER)
        self.assertEqual(
            sorted(found - set(PAIR)), [],
            "drift: make the same change in both copies, or add the "
            "reason to PAIR")
        self.assertEqual(
            sorted(set(PAIR) - found), [],
            "these copies are now the same: remove the entry from PAIR")

    def test_bash_and_compose_differ_only_where_written_down(self):
        found = self.differing(BASH, COMPOSE)
        self.assertEqual(
            sorted(found - set(BASH_PAIR)), [],
            "drift: make the same change in the copies, or add the "
            "reason to BASH_PAIR")
        self.assertEqual(
            sorted(set(BASH_PAIR) - found), [],
            "these copies are now the same: remove the entry from "
            "BASH_PAIR")

    def test_a_function_that_not_every_flavour_has_is_written_down(self):
        found: dict[tuple[str, str], list[str]] = {}
        for module, copies in self.modules.items():
            found.update({(module, name): flavours for name, flavours
                          in not_in_every_copy(copies).items()})
        self.assertEqual({key for key in found if key not in SOME}, set(),
                         "add the function to SOME with its reason")
        self.assertEqual({key for key in SOME if key not in found}, set(),
                         "every flavour has it now: remove it from SOME")
        self.assertEqual(
            {key: flavours for key, (flavours, _) in SOME.items()}, found)


class ThePythonCopy(unittest.TestCase):
    def test_the_python_copy_has_the_functions_of_the_dockerfile_copy(self):
        unexplained: list[str] = []
        used: set[str] = set()
        for module in PYTHON_MODULES:
            missing = (function_names(DOCKER, module)
                       - function_names("python", module))
            unexplained += sorted(missing - set(PYTHON_RENAMED))
            used |= missing
        self.assertEqual(
            unexplained, [],
            "add the function to the Python copy, or to PYTHON_RENAMED")
        self.assertEqual(
            sorted(set(PYTHON_RENAMED) - used), [],
            "the Python copy has it now: remove the entry from "
            "PYTHON_RENAMED")
