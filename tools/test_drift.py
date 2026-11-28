"""The three flavours keep their own copies of the release and build tools (Compose decision 001: independent flavours), so
the copies must not drift apart unseen. For every function in a tools module that all three flavours have, the copies must
be the same code once what is meant to differ is set aside (the flavour's names, comments and docstrings); a difference is
allowed only when it is written down here with its reason. An entry whose copies have become the same must be removed.

This is how a fix made in one copy reaches the others: the test fails until the same fix is made in the other two, or the
difference is recorded. It reads the sources and never runs them: python3 -B -m unittest tools.test_drift (repository root).
"""
import ast
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAVOURS = {"bash": "bash", "compose": "docker-compose", "docker": "docker"}
NAMES = re.compile(r"bashcheck|composecheck|dockerfilecheck|docker-compose|dockerfile|docker|compose|bash|BASH_DIR|DOCKER_DIR|REPO",
                   re.IGNORECASE)

ENV_FILE = "Compose files need `--env-file .env.example` and the .yaml extension; Dockerfiles have neither."
BASH_ROOT = "Bash tools run from bash/ and name paths from the repository root; Compose and Dockerfile run from their own folder."
BASH_LAYOUT = "Bash has its own layout: shell scripts, a .jsonl trail, the runtime library and the repository-rooted paths."
BASH_COVERAGE = ("Bash measures coverage in one traced run for lines and branches (Bash decision 027); Compose and Dockerfile "
                 "run it twice and are far faster.")
NOT_FIXED = "Found by this test and not changed with it (a behaviour change nobody asked for): bring the copies level, then remove this entry."

# Compose against Dockerfile: (module, function) -> reason. Everything else shared must be identical.
PAIR = {
    ("branch.py", "main"): "Only the Dockerfile copy guards a total of zero in the percentage. " + NOT_FIXED,
    ("build_plugin.py", "build"): "The files the plugin copies: .yaml and .env.example for Compose, .Dockerfile for Dockerfile.",
    ("build_plugin.py", "marketplace"): "The plugin's description names its own file type.",
    ("plugin_install.py", "run_installed_check"): ENV_FILE,
    ("release_check.py", "main"): ENV_FILE,
    ("release_pack.py", "write_trail"): ENV_FILE,
    ("standard_docs.py", "render"): "Only the Dockerfile copy accepts a rules table that has no rules. " + NOT_FIXED,
    ("make_clauses.py", "_unused_samples"): "The sample file extension: .Dockerfile for Dockerfile, .yaml for Compose.",
}

# Bash against Compose: (module, function) -> reason.
BASH = {
    ("branch.py", "main"): BASH_COVERAGE,
    ("build_plugin.py", "build"): BASH_LAYOUT,
    ("build_plugin.py", "marketplace"): BASH_LAYOUT,
    ("build_zipapp.py", "build"): BASH_LAYOUT,
    ("build_zipapp.py", "package_files"): BASH_LAYOUT,
    ("bump_version.py", "check"): "Bash also checks the places in the root README and CLAUDE.md, with repository-rooted paths.",
    ("bump_version.py", "clean_tree"): BASH_ROOT,
    ("bump_version.py", "count_tests"): BASH_ROOT,
    ("bump_version.py", "current_version"): BASH_ROOT,
    ("bump_version.py", "decisions_since"): BASH_ROOT,
    ("bump_version.py", "facts"): BASH_ROOT,
    ("bump_version.py", "main"): BASH_ROOT,
    ("bump_version.py", "previous_tag"): "Bash has no tag prefix to match: its tags are plain vX.Y.Z.",
    ("bump_version.py", "record"): BASH_LAYOUT,
    ("coverage.py", "main"): BASH_COVERAGE,
    ("make_clauses.py", "main"): "Bash builds its clause tables from a family of files; the others from one table.",
    ("plugin_install.py", "run_installed_check"): BASH_LAYOUT,
    ("release.py", "check_versions"): BASH_ROOT,
    ("release.py", "main"): "Bash's release tool also reports the CI-proof problem.",
    ("release.py", "release"): BASH_ROOT,
    ("release.py", "run"): BASH_ROOT,
    ("release.py", "version_of"): "Bash's tag pattern has no prefix.",
    ("release_check.py", "main"): BASH_LAYOUT,
    ("release_pack.py", "build"): BASH_LAYOUT,
    ("release_pack.py", "pack_text"): BASH_LAYOUT,
    ("release_pack.py", "write_trail"): BASH_LAYOUT,
    ("standard_docs.py", "table"): BASH_LAYOUT,
    ("branch.py", "_ArcTracer"): BASH_COVERAGE,
    ("bump_version.py", "_validate"): "Bash's error message gives its own example version (0.4.0).",
    ("make_clauses.py", "_unused_samples"): "Bash builds its clause tables from a family of files; the others from one table.",
}

# Defined by some flavours only: (module, name) -> (the flavours that have it, reason).
SOME = {
    ("build_plugin.py", "default_target"): (["bash"], BASH_LAYOUT),
    ("build_plugin.py", "version"): (["compose", "docker"], "Compose and Dockerfile read the version from their own package; Bash from its own."),
    ("coverage.py", "not_code"): (["bash"], BASH_COVERAGE),
    ("coverage.py", "_abstract_body"): (["bash"], BASH_COVERAGE),
    ("coverage.py", "_is_docstring"): (["bash"], BASH_COVERAGE),
    ("coverage.py", "_raises_not_implemented"): (["bash"], BASH_COVERAGE),
    ("coverage.py", "report"): (["bash"], BASH_COVERAGE),
    ("make_clauses.py", "load_clauses"): (["compose", "docker"], "Bash builds its clause tables another way."),
    ("make_clauses.py", "_missing_samples"): (["compose", "docker"], "Bash builds its clause tables another way."),
    ("make_clauses.py", "_write_manifest"): (["bash"], "Bash builds its clause tables from a family of files; the others from one table."),
    ("make_clauses.py", "_missing_cases"): (["bash"], "Bash builds its clause tables from a family of files; the others from one table."),
    ("make_clauses.py", "_load_tables"): (["bash"], "Bash builds its clause tables from a family of files; the others from one table."),
    ("make_clauses.py", "_clauses_by_rule"): (["bash"], "Bash builds its clause tables from a family of files; the others from one table."),
    ("make_clauses.py", "render"): (["compose", "docker"], "Bash builds its clause tables another way."),
    ("standard_docs.py", "unbuilt"): (["docker"], "Only the Dockerfile copy names a table the generator does not build yet."),
}


def normalise(source: str) -> str:
    """The code of a definition with comments and docstrings gone and the flavour's names replaced by one word."""
    node = ast.parse(source).body[0]
    for each in ast.walk(node):
        if _has_docstring(each):
            each.body = each.body[1:] or [ast.Pass()]
    return NAMES.sub("FLAVOUR", ast.unparse(node))


def _has_docstring(node: ast.AST) -> bool:
    """A function or class whose first statement is a string."""
    body = getattr(node, "body", None)
    return (isinstance(node, (ast.FunctionDef, ast.ClassDef)) and isinstance(body, list) and bool(body)
            and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant)
            and isinstance(body[0].value.value, str))


def definitions(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return {node.name: normalise(ast.unparse(node)) for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def modules() -> dict:
    """The tools modules all three flavours have, as {file name: {flavour: {name: normalised code}}}."""
    folders = {key: os.path.join(ROOT, folder, "tools") for key, folder in FLAVOURS.items()}
    common = set.intersection(*[{n for n in os.listdir(folder) if n.endswith(".py") and n != "__init__.py"}
                                for folder in folders.values()])
    return {name: {key: definitions(os.path.join(folder, name)) for key, folder in folders.items()} for name in sorted(common)}


def _not_in_every_copy(copies: dict) -> dict:
    """{name: the flavours that have it} for each function that some flavours have and others do not."""
    sets = [set(copy) for copy in copies.values()]
    return {name: sorted(key for key in copies if name in copies[key]) for name in set().union(*sets) - set.intersection(*sets)}


class TheNormalisation(unittest.TestCase):
    def test_comments_docstrings_and_the_flavours_names_are_set_aside(self):
        one = 'def f(x):\n    """Bash."""\n    # a comment\n    return bashcheck.run(x, "bash")\n'
        other = 'def f(x):\n    """Compose, longer."""\n    return composecheck.run(x, "compose")\n'
        self.assertEqual(normalise(one), normalise(other))

    def test_a_change_of_the_code_is_seen(self):
        self.assertNotEqual(normalise("def f(x):\n    return x + 1\n"), normalise("def f(x):\n    return x + 2\n"))
        self.assertNotEqual(normalise("def f(x):\n    return x\n"), normalise("def f(x):\n    if x:\n        return x\n"))


class TheCopiesOfTheTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = modules()

    def test_there_are_modules_to_compare(self):
        self.assertIn("bump_version.py", self.modules)
        self.assertIn("release.py", self.modules)

    def differing(self, left: str, right: str) -> set:
        found = set()
        for module, copies in self.modules.items():
            shared = set(copies[left]) & set(copies[right]) & set(copies["bash"]) & set(copies["compose"]) & set(copies["docker"])
            found |= {(module, name) for name in shared if copies[left][name] != copies[right][name]}
        return found

    def test_compose_and_dockerfile_copies_differ_only_where_it_is_written_down(self):
        found = self.differing("compose", "docker")
        self.assertEqual(sorted(found - set(PAIR)), [], "drift: make the same change in both copies, or add the reason to PAIR")
        self.assertEqual(sorted(set(PAIR) - found), [], "these copies are now the same: remove the entry from PAIR")

    def test_bash_and_compose_copies_differ_only_where_it_is_written_down(self):
        found = self.differing("bash", "compose")
        self.assertEqual(sorted(found - set(BASH)), [], "drift: make the same change in the copies, or add the reason to BASH")
        self.assertEqual(sorted(set(BASH) - found), [], "these copies are now the same: remove the entry from BASH")

    def test_a_function_that_not_every_flavour_has_is_written_down(self):
        found = {}
        for module, copies in self.modules.items():
            found.update({(module, name): flavours for name, flavours in _not_in_every_copy(copies).items()})
        self.assertEqual({key for key in found if key not in SOME}, set(), "add the function to SOME with its reason")
        self.assertEqual({key for key in SOME if key not in found}, set(), "every flavour has it now: remove it from SOME")
        self.assertEqual({key: flavours for key, (flavours, _) in SOME.items()}, found)


if __name__ == "__main__":
    unittest.main()
