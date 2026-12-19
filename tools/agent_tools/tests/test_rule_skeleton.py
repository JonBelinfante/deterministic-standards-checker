# python-kind: test
"""Tests of rule_skeleton."""

from __future__ import annotations

import contextlib
import io
import json
import runpy
import unittest
from unittest import mock

from tools.agent_tools import rule_skeleton
from tools.agent_tools.tests import fixtures

PKG = "python/pythoncheck"
REGISTRY = f"{PKG}/rules/registry.py"
MODULE = f"{PKG}/rules/docstrings.py"
TESTS = "python/tests/test_rules_docstrings.py"
RULES = ["PYT-DOC-001", "PYT-DOC-002", "PYT-RE-001"]
START = """from pythoncheck.rules import (
    base,
    header,
)

FAMILIES: tuple[object, ...] = (
    header,
)
"""


def _repository(case: unittest.TestCase) -> fixtures.Repository:
    repo = fixtures.Repository(case, rule_skeleton)
    entries = [{"id": rule} for rule in RULES]
    repo.write(f"{PKG}/data/rules.json", json.dumps({"rules": entries}))
    repo.write(REGISTRY, START)
    (repo.root / "python" / "tests").mkdir()
    return repo


def _create(repo, rule="PYT-DOC-001", base="TreeRule"):
    return repo.call("python", rule, "--base", base,
                     "--module", "docstrings", "--apply")


def _text(repo, name: str) -> str:
    return (repo.root / name).read_text(encoding="utf-8")


class ANewModule(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def test_it_writes_the_module_the_test_and_the_registry(self):
        code, report, _ = _create(self.repo)
        self.assertEqual(code, 0)
        self.assertEqual(report["files"], sorted([REGISTRY, MODULE, TESTS]))

    def test_the_class_is_named_for_the_rule(self):
        _create(self.repo)
        text = _text(self.repo, MODULE)
        self.assertIn("class Doc001(base.TreeRule):", text)
        self.assertIn('rule_id = "PYT-DOC-001"', text)
        self.assertIn("RULES: tuple[type[base.Rule], ...] = (\n    Doc001,",
                      text)

    def test_the_registry_entries_are_sorted(self):
        _create(self.repo)
        text = _text(self.repo, REGISTRY)
        self.assertIn("(\n    base,\n    docstrings,\n    header,\n)", text)
        self.assertIn("= (\n    docstrings,\n    header,\n)", text)

    def test_each_base_class_gets_its_own_hook(self):
        for base, hook in (("Rule", "check_source"),
                           ("TokenRule", "check_tokens")):
            with self.subTest(base=base):
                repo = _repository(self)
                _create(repo, base=base)
                text = _text(repo, MODULE)
                self.assertIn(f"def {hook}(", text)
                self.assertNotIn("import ast", text)

    def test_without_apply_nothing_is_written(self):
        code, report, _ = self.repo.call(
            "python", "PYT-DOC-001", "--base", "TreeRule",
            "--module", "docstrings",
        )
        self.assertEqual((code, report["applied"]), (0, False))
        self.assertFalse((self.repo.root / MODULE).exists())
        self.assertEqual(_text(self.repo, REGISTRY), START)


class AFlavourWithADocumentTree(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        self.repo.write(f"{PKG}/rules/base.py", "\nclass NodeRule:\n")

    def test_each_base_class_gets_its_own_hook(self):
        for base, hook in (("TreeRule", "document: tree.Document"),
                           ("NodeRule", "node: tree.Node")):
            with self.subTest(base=base):
                (self.repo.root / MODULE).unlink(missing_ok=True)
                (self.repo.root / TESTS).unlink(missing_ok=True)
                self.assertEqual(_create(self.repo, base=base)[0], 0)
                text = _text(self.repo, MODULE)
                self.assertIn(hook, text)
                self.assertIn("from pythoncheck.syntax import tree", text)
                self.assertNotIn("import ast", text)

    def test_a_source_rule_does_not_import_the_tree(self):
        _create(self.repo, base="Rule")
        self.assertNotIn("import tree", _text(self.repo, MODULE))

    def test_a_base_class_it_does_not_have_is_refused(self):
        code, _, err = _create(self.repo, base="TokenRule")
        self.assertEqual(code, 2)
        self.assertIn("no base class TokenRule", err)


class AnExistingModule(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        _create(self.repo)

    def test_the_second_rule_joins_the_first(self):
        code = _create(self.repo, "PYT-DOC-002")[0]
        self.assertEqual(code, 0)
        text = _text(self.repo, MODULE)
        self.assertIn('    "Doc001",\n    "Doc002",\n    "RULES",', text)
        self.assertIn("    Doc001,\n    Doc002,\n)", text)
        self.assertLess(text.index("class Doc002"), text.index("\nRULES"))

    def test_the_registry_is_left_alone(self):
        report = _create(self.repo, "PYT-DOC-002")[1]
        self.assertEqual(report["files"], sorted([MODULE, TESTS]))

    def test_a_test_class_is_added_to_the_test_file(self):
        _create(self.repo, "PYT-DOC-002")
        text = _text(self.repo, TESTS)
        self.assertIn("class TheDoc001Rule", text)
        self.assertIn("class TheDoc002Rule", text)


class TheRegisterMode(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        self.repo.write(MODULE, 'rule_id = "PYT-DOC-001"\n')
        self.repo.write(f"{PKG}/rules/patterns.py", 'rule_id = "PYT-RE-001"\n')

    def test_only_the_registry_is_written(self):
        code, report, _ = self.repo.call(
            "python", "PYT-DOC-001", "--register", "--apply"
        )
        self.assertEqual((code, report["files"]), (0, [REGISTRY]))

    def test_two_families_one_after_the_other_are_both_registered(self):
        self.repo.call("python", "PYT-DOC-001", "--register", "--apply")
        self.repo.call("python", "PYT-RE-001", "--register", "--apply")
        self.assertIn(
            "= (\n    docstrings,\n    header,\n    patterns,\n)",
            _text(self.repo, REGISTRY),
        )

    def test_registering_twice_changes_nothing(self):
        self.repo.call("python", "PYT-DOC-001", "--register", "--apply")
        report = self.repo.call(
            "python", "PYT-DOC-001", "--register", "--apply"
        )[1]
        self.assertEqual(report["files"], [])

    def test_a_rule_with_no_class_is_refused(self):
        code, _, err = self.repo.call("python", "PYT-DOC-002", "--register")
        self.assertEqual(code, 2)
        self.assertIn("no class to register", err)


class TheRefusals(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def _refused(self, *arguments):
        code, report, err = self.repo.call("python", *arguments, "--apply")
        self.assertEqual((code, report), (2, None))
        return err

    def _refused_create(self, rule="PYT-DOC-001", module="docstrings"):
        return self._refused(rule, "--base", "TreeRule", "--module", module)

    def test_a_rule_not_in_the_catalogue(self):
        self.assertIn("not in the flavour's rules.json",
                      self._refused_create("PYT-DOC-999"))

    def test_a_class_that_already_exists(self):
        _create(self.repo)
        self.assertIn("already has a class", self._refused_create())

    def test_a_create_with_no_base(self):
        self.assertIn("give one RULE-ID", self._refused("PYT-DOC-001"))

    def test_a_module_name_that_is_a_path(self):
        self.assertIn("not a module name", self._refused_create(module="../x"))

    def test_a_registry_that_lists_classes(self):
        self.repo.write(REGISTRY, "RULES = [Doc001]\n")
        self.assertIn("lists classes", self._refused_create())

    def test_a_registry_with_no_import_block(self):
        self.repo.write(REGISTRY, "\nFAMILIES = (\n)\n")
        self.assertIn("found 0", self._refused_create())

    def test_an_existing_module_without_the_imports(self):
        self.repo.write(MODULE, "RULES = ()\n")
        self.assertIn("add this import to the module",
                      self._refused_create())

    def test_an_existing_module_with_no_rules_tuple(self):
        _create(self.repo)
        text = _text(self.repo, MODULE).replace("\nRULES:", "\nOTHER:")
        self.repo.write(MODULE, text)
        self.assertIn("one RULES", self._refused_create("PYT-DOC-002"))

    def test_an_existing_test_file_without_the_import(self):
        self.repo.write(TESTS, "import unittest\n")
        self.assertIn("add this import to test_rules_docstrings.py",
                      self._refused_create())

    def test_a_refusal_writes_nothing(self):
        self.repo.write(TESTS, "import unittest\n")
        self._refused_create()
        self.assertFalse((self.repo.root / MODULE).exists())
        self.assertEqual(_text(self.repo, REGISTRY), START)


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["rule_skeleton", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(rule_skeleton.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
