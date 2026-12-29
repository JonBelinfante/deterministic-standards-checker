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
CLAUSE_FAMILY = (
    "Bash builds its clause tables from a family of files; the others "
    "from one table."
)
CLAUSE_OTHER = "Bash builds its clause tables another way."
OTHERS = [COMPOSE, DOCKER]

# Compose against Dockerfile: (module, function) -> reason. Everything
# else shared must be identical.
PAIR = {
    (BUILD_PLUGIN, "copy_references"): (
        "The files the plugin copies: .yaml and .env.example for "
        "Compose, .Dockerfile for Dockerfile."
    ),
    (BUILD_PLUGIN, "marketplace"): (
        "The plugin's description names its own file type."
    ),
    (PLUGIN_INSTALL, CHECK_FUNCTION): ENV_FILE,
    (RELEASE_CHECK, "run_alone"): ENV_FILE,
    (RELEASE_PACK, "write_trail"): ENV_FILE,
}

# Bash against Compose: (module, function) -> reason.
BASH_PAIR = {
    (BUILD_PLUGIN, "copy_references"): BASH_LAYOUT,
    (BUILD_PLUGIN, MAIN): BASH_LAYOUT,
    (BUILD_PLUGIN, "marketplace"): BASH_LAYOUT,
    (BUMP_VERSION, "check"): BASH_ROOT,
    (BUMP_VERSION, "clean_tree"): BASH_ROOT,
    (BUMP_VERSION, "count_tests"): BASH_ROOT,
    (BUMP_VERSION, MAIN): BASH_ROOT,
    (BUMP_VERSION, "previous_tag"): (
        "Bash has no tag prefix to match: its tags are plain vX.Y.Z."
    ),
    (MAKE_CLAUSES, MAIN): CLAUSE_FAMILY,
    (MAKE_CLAUSES, "sample_names"): CLAUSE_FAMILY,
    (MAKE_CLAUSES, "unused_samples"): CLAUSE_FAMILY,
    (PLUGIN_INSTALL, CHECK_FUNCTION): BASH_LAYOUT,
    (RELEASE, "check_versions"): BASH_ROOT,
    (RELEASE, MAIN): "Bash's release tool also installs the plugin.",
    (RELEASE, "publish"): BASH_LAYOUT,
    (RELEASE, "release"): BASH_ROOT,
    (RELEASE, "version_of"): "Bash's tag pattern has no prefix.",
    (RELEASE_CHECK, MAIN): BASH_LAYOUT,
    (RELEASE_CHECK, "run_alone"): BASH_LAYOUT,
    (RELEASE_PACK, "build"): BASH_LAYOUT,
    (RELEASE_PACK, "pack_text"): BASH_LAYOUT,
    (RELEASE_PACK, "write_trail"): BASH_LAYOUT,
    ("release_text.py", "carries"): BASH_LAYOUT,
    (STANDARD_DOCS, "cells"): BASH_LAYOUT,
}

# Defined by some flavours only: (module, name) -> (the flavours that
# have it, reason).
SOME = {
    (BUILD_PLUGIN, "default_target"): ([BASH], BASH_LAYOUT),
    (MAKE_CLAUSES, "load_clauses"): (OTHERS, CLAUSE_OTHER),
    (MAKE_CLAUSES, "missing_samples"): (OTHERS, CLAUSE_OTHER),
    (MAKE_CLAUSES, "write_manifest"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "missing_cases"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "load_tables"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "clauses_by_rule"): ([BASH], CLAUSE_FAMILY),
    (MAKE_CLAUSES, "render"): (OTHERS, CLAUSE_OTHER),
    (RELEASE_PACK, "bash_version"): (
        [BASH], "Only Bash states the version of Bash in its release pack."
    ),
}

# The Python copy is written to the Python standard, as the others now
# are. What is compared with it is the set of function names: a function
# the Dockerfile copy has must be in the Python copy under the same name
# (a leading underscore is ignored), unless it is written down here with
# its reason.
PYTHON_RENAMED: dict[str, str] = {}
PYTHON_MODULES = (BUMP_VERSION, RELEASE, RELEASE_PACK)
DEFINITIONS = (ast.FunctionDef, ast.ClassDef)

# The Markdown copy is the Python copy with the flavour's names changed.
# Every definition of these modules must be the same code once the names
# are set aside, unless it is written down here with its reason:
# (module, function) -> reason.
RELEASE_COMMON = "release_common.py"
RELEASE_TEXT = "release_text.py"
MARKDOWN_MODULES = (BUMP_VERSION, RELEASE, RELEASE_CHECK, RELEASE_COMMON,
                    RELEASE_PACK, RELEASE_TEXT)
MARKDOWN_NAMES = re.compile(
    r"pythoncheck | markdowncheck | python-v | markdown-v | python | markdown",
    re.IGNORECASE | re.VERBOSE,
)
MARKDOWN_PAIR = {
    (RELEASE_CHECK, MAIN): (
        "The reference files of Python are .py files; those of Markdown "
        "are .md files."
    ),
}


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


def markdown_definitions(flavour: str, module: str) -> dict[str, str]:
    """Normalise a module for the Python and Markdown comparison.

    Args:
        flavour: The flavour's folder.
        module: The file name.

    Returns:
        The code of each definition, with both flavours' names replaced
        by one word, by name.
    """
    found = definitions(ROOT / flavour / "tools" / module)
    return {name: MARKDOWN_NAMES.sub("FLAVOUR", code)
            for name, code in found.items()}


class TheMarkdownCopy(unittest.TestCase):
    def test_the_markdown_copy_is_the_python_copy_with_its_own_names(self):
        found: set[tuple[str, str]] = set()
        for module in MARKDOWN_MODULES:
            python = markdown_definitions("python", module)
            markdown = markdown_definitions("markdown", module)
            self.assertEqual(set(python), set(markdown), module)
            found |= {(module, name) for name in python
                      if python[name] != markdown[name]}
        self.assertEqual(
            sorted(found - set(MARKDOWN_PAIR)), [],
            "drift: make the same change in both copies, or add the "
            "reason to MARKDOWN_PAIR")
        self.assertEqual(
            sorted(set(MARKDOWN_PAIR) - found), [],
            "these copies are now the same: remove the entry from "
            "MARKDOWN_PAIR")


# The Java copy is the Markdown copy with the flavour's names changed.
# Its bump_version keeps the facts of the release record in a module of
# their own, release_facts, to keep each module under 500 lines, so the
# two are read together. A definition may differ, or be only in the Java
# copy, when it is written down here with its reason:
# (module, function) -> reason.
RELEASE_FACTS = "release_facts.py"
JAVA_MOVED = {BUMP_VERSION: RELEASE_FACTS}
JAVA_NAMES = re.compile(
    r"markdowncheck | javacheck | markdown-v | java-v | markdown | java",
    re.IGNORECASE | re.VERBOSE,
)
JAVA_FILES = (
    "The reference files of Java are .java files in the folders of their "
    "packages, so they are found below the comfort folder and named by "
    "their paths."
)
JAVA_PAIR = {
    (RELEASE, MAIN): (
        "Java names the program after its file, as the other tools do."
    ),
    (RELEASE_CHECK, MAIN): JAVA_FILES,
    (RELEASE_PACK, "build"): (
        "Java gathers the facts of the build in build_facts, so that the "
        "function stays short."
    ),
    (RELEASE_PACK, "write_trail"): JAVA_FILES,
}
JAVA_ONLY = {
    (RELEASE_PACK, "build_facts"): (
        "The facts of the build, taken out of build to keep it short."
    ),
    (RELEASE_COMMON, "reference_files"): JAVA_FILES,
}


def java_definitions(flavour: str, module: str) -> dict[str, str]:
    """Normalise a module for the Markdown and Java comparison.

    Args:
        flavour: The flavour's folder.
        module: The file name.

    Returns:
        The code of each definition, with both flavours' names replaced
        by one word, by name. For Java the definitions that were moved
        to another module are included.
    """
    names = [module]
    if flavour == "java" and module in JAVA_MOVED:
        names.append(JAVA_MOVED[module])
    found: dict[str, str] = {}
    for name in names:
        found.update(definitions(ROOT / flavour / "tools" / name))
    return {name: JAVA_NAMES.sub("FLAVOUR", code)
            for name, code in found.items()}


def compare_java() -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
    """Compare the Markdown and Java copies.

    Returns:
        The definitions that differ, and those only Java has. A
        definition that only Markdown has is listed as differing.
    """
    differ: set[tuple[str, str]] = set()
    only: set[tuple[str, str]] = set()
    for module in MARKDOWN_MODULES:
        markdown = java_definitions("markdown", module)
        java = java_definitions("java", module)
        only |= {(module, name) for name in set(java) - set(markdown)}
        differ |= {(module, name) for name in markdown
                   if markdown[name] != java.get(name)}
    return differ, only


class TheJavaCopy(unittest.TestCase):
    def test_the_java_copy_is_the_markdown_copy_with_its_own_names(self):
        differ, _ = compare_java()
        self.assertEqual(
            sorted(differ - set(JAVA_PAIR)), [],
            "drift: make the same change in both copies, or add the "
            "reason to JAVA_PAIR")
        self.assertEqual(
            sorted(set(JAVA_PAIR) - differ), [],
            "these copies are now the same: remove the entry from "
            "JAVA_PAIR")

    def test_what_only_the_java_copy_has_is_written_down(self):
        _, only = compare_java()
        self.assertEqual(sorted(only - set(JAVA_ONLY)), [],
                         "add the function to JAVA_ONLY with its reason")
        self.assertEqual(sorted(set(JAVA_ONLY) - only), [],
                         "the Markdown copy has it now: remove it from "
                         "JAVA_ONLY")
