# python-kind: test
"""The scope facts (F-6): bindings, reads and the seven queries."""

import ast
import pathlib
import sys
import unittest

from pythoncheck import scope_model, scopes
from tests.scope_helpers import facts, names

PACKAGE = pathlib.Path(__file__).resolve().parent.parent / "pythoncheck"


def kinds(source: str) -> list[object]:
    """List the name and kind of every binding.

    Args:
        source: The file being judged.

    Returns:
        A (name, kind) pair for each binding, in tree order.
    """
    return [(item.name, item.kind) for item in facts(source).bindings]


class TheBindings(unittest.TestCase):
    def test_each_form_binds_its_names(self):
        cases = {
            "import a": [("a", "import")],
            "import a.b.c": [("a", "import")],
            "import a.b as c": [("c", "import")],
            "from m import a, b as c": [("a", "import"), ("c", "import")],
            "from . import a": [("a", "import")],
            "from __future__ import annotations": [("annotations", "future")],
            "a = 1": [("a", "assign")],
            "a = b = 1": [("a", "assign"), ("b", "assign")],
            "a, (b, *c) = x": [("a", "unpack"), ("b", "unpack"),
                               ("c", "unpack")],
            "[a, b] = x": [("a", "unpack"), ("b", "unpack")],
            "a: int = 1": [("a", "annassign")],
            "a: int": [],
            "a += 1": [("a", "augassign")],
            "for a in x: pass": [("a", "for")],
            "for a, b in x: pass": [("a", "for"), ("b", "for")],
            "with x as a: pass": [("a", "with")],
            "with x as (a, b): pass": [("a", "with"), ("b", "with")],
            "try: pass\nexcept E as e: pass": [("e", "except")],
            "try: pass\nexcept E: pass": [],
            "try: pass\nexcept: pass": [],
            "{k: v for k, v in x}": [("k", "comprehension"),
                                     ("v", "comprehension")],
            "{i for i in x}": [("i", "comprehension")],
            "(i for i in x)": [("i", "comprehension")],
            "def f(): pass": [("f", "def")],
            "class C: pass": [("C", "class")],
            "if (a := 1): pass": [("a", "walrus")],
            "type A = int": [("A", "alias")],
            "match x:\n case [1, *r]: pass": [("r", "match")],
            "match x:\n case {1: _, **r}: pass": [("r", "match")],
            "match x:\n case 1 as a: pass": [("a", "match")],
            "match x:\n case 1: pass": [],
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(kinds(source + "\n"), expected)

    def test_a_wildcard_import_binds_nothing_and_is_noted(self):
        found = facts("from m import *\n")
        self.assertEqual(found.bindings, ())
        self.assertTrue(found.wildcard)
        self.assertFalse(facts("from m import a\n").wildcard)

    def test_an_attribute_or_subscript_target_binds_nothing(self):
        found = facts("def f(a, i):\n    a.x = 1\n    a[i] = 2\n")
        self.assertEqual(names(found.bindings), ["f", "a", "i"])
        self.assertEqual(names(found.reads), ["a", "a", "i"])

    def test_a_bare_annotation_of_an_attribute_reads_its_target(self):
        found = facts("def f(a):\n    a.x: int\n")
        self.assertEqual(names(found.reads), ["int", "a"])

    def test_parameters_are_bound_in_the_function(self):
        source = "def f(a, /, b, *c, d, **e): pass\nlambda x, *y: 1\n"
        self.assertEqual(
            kinds(source),
            [("f", "def"), ("a", "param"), ("b", "param"), ("c", "param"),
             ("d", "param"), ("e", "param"), ("x", "param"),
             ("y", "param")],
        )

    def test_type_parameters_are_bound_in_their_own_scope(self):
        found = facts("def f[T: int, *U, **V](x: T): pass\n")
        self.assertEqual(
            [
                (item.name, item.kind, item.scope.kind)
                for item in found.bindings
            ],
            [
                ("f", "def", "module"),
                ("T", "typeparam", "type"),
                ("U", "typeparam", "type"),
                ("V", "typeparam", "type"),
                ("x", "param", "function"),
            ],
        )

    def test_a_position_and_an_end_are_kept(self):
        (binding,) = facts("\nx = (1,\n     2)\n").bindings
        self.assertEqual(binding.position, (2, 0))
        self.assertEqual(binding.after, (3, 7))

    def test_the_blocks_of_statements_are_numbered(self):
        found = facts("a = 1\nif a:\n    b = 1\nelse:\n    c = 1\n")
        blocks = {item.name: item.block for item in found.bindings}
        self.assertEqual(len({blocks["a"], blocks["b"], blocks["c"]}), 3)


class TheScopes(unittest.TestCase):
    def test_every_construct_opens_the_scope_it_should(self):
        source = (
            "def f(): pass\nclass C: pass\nx = lambda: 1\n"
            "y = [i for i in z]\ntype A[T] = int\n"
        )
        found = [item.kind for item in facts(source).scopes]
        self.assertEqual(
            found,
            ["module", "function", "class", "lambda", "comprehension",
             "type"],
        )

    def test_a_walrus_in_a_comprehension_binds_in_the_function(self):
        found = facts("def f(z):\n    [y := i for i in z]\n")
        walrus = [item for item in found.bindings if item.kind == "walrus"]
        self.assertEqual(walrus[0].scope.kind, "function")

    def test_a_global_name_is_bound_in_the_module(self):
        found = facts("def f():\n    global g\n    g = 1\n")
        (binding,) = [item for item in found.bindings if item.name == "g"]
        self.assertEqual((binding.kind, binding.scope.kind),
                         ("global", "module"))

    def test_a_nonlocal_name_is_not_bound_again(self):
        source = (
            "def f():\n    n = 0\n    def g():\n        nonlocal n\n"
            "        n += 1\n    return g\n"
        )
        found = facts(source)
        self.assertEqual(
            [item.name for item in found.bindings if item.name == "n"], ["n"]
        )
        self.assertEqual(scopes.unused_locals(found), ())


class TheLookup(unittest.TestCase):
    def status(self, source: str) -> list[object]:
        return [(raw.name, raw.status) for raw in facts(source).reads]

    def test_a_name_is_defined_wherever_its_scope_binds_it(self):
        source = "def f():\n    return g()\ndef g(): pass\n"
        self.assertEqual(self.status(source), [("g", "scope")])

    def test_a_forward_reference_in_an_annotation_is_defined(self):
        source = "def f(x: Later) -> Later: pass\nclass Later: pass\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_builtins_and_implicit_names_are_not_undefined(self):
        source = "print(len, __name__, __file__, PythonFinalizationError)\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_a_scope_name_hides_a_builtin(self):
        self.assertEqual(self.status("def f(list): return list\n"),
                         [("list", "scope")])

    def test_an_unknown_name_is_undefined(self):
        found = facts("x = nothing\n")
        self.assertEqual(names(scopes.undefined(found)), ["nothing"])

    def test_a_class_scope_is_seen_only_from_its_own_body(self):
        source = (
            "class C:\n    a = 1\n    b = a\n"
            "    def m(self):\n        return a\n"
            "    c = [a for _ in x]\n    d = [i for i in a]\n"
        )
        found = facts(source)
        self.assertEqual(names(scopes.undefined(found)), ["a", "x", "a"])
        self.assertEqual(
            [(raw.name, raw.status) for raw in found.reads if raw.name == "a"],
            [("a", "scope"), ("a", "undefined"), ("a", "undefined"),
             ("a", "scope")],
        )

    def test_a_method_signature_sees_the_class(self):
        source = "class C:\n    A = int\n    def m(self, x: A = A): pass\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_type_parameters_are_seen_by_the_signature_and_the_body(self):
        source = "def f[T](x: T) -> T:\n    y: T = x\n    return y\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_a_generic_method_sees_its_type_parameters_and_class_names(self):
        source = (
            "class C[T]:\n    A = int\n    def m[U](self, x: A, y: T) -> U:\n"
            "        return A\n"
        )
        found = facts(source)
        self.assertEqual(names(scopes.undefined(found)), ["A"])

    def test_a_type_alias_sees_its_type_parameters(self):
        self.assertEqual(
            scopes.undefined(facts("type A[T] = list[T]\n")), ()
        )


class TheLookupAcrossScopes(unittest.TestCase):
    """The lookup of a name that goes beyond its own scope."""

    def test_a_global_read_looks_in_the_module_only(self):
        source = "def f():\n    global g\n    return g\ng = 1\n"
        self.assertEqual(scopes.undefined(facts(source)), ())
        source = "def f():\n    global g\n    return g\n"
        self.assertEqual(names(scopes.undefined(facts(source))), ["g"])

    def test_a_nonlocal_read_looks_in_the_scopes_around(self):
        source = (
            "def f():\n    n = 1\n    def g():\n        nonlocal n\n"
            "        return n\n"
        )
        found = facts(source)
        self.assertEqual(scopes.undefined(found), ())
        self.assertEqual(scopes.unused_locals(found), ())

    def test_a_comprehension_variable_does_not_leak(self):
        found = facts("x = []\n[i for i in x]\ny = i\n")
        self.assertEqual(names(scopes.undefined(found)), ["i"])

    def test_the_first_iterable_of_a_comprehension_is_read_outside(self):
        source = "def f(z):\n    return [i for i in z for j in i]\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_a_wildcard_import_silences_undefined(self):
        self.assertEqual(
            scopes.undefined(facts("from m import *\nx = nothing\n")), ()
        )

    def test_a_deleted_name_counts_as_read(self):
        found = facts("def f():\n    x = 1\n    del x\n")
        self.assertEqual(scopes.unused_locals(found), ())


class TheStringAnnotations(unittest.TestCase):
    def test_a_name_in_a_string_annotation_counts_as_a_use(self):
        source = (
            "import a\nimport b\n"
            "def f(x: 'a', y: list['b']) -> None: pass\n"
        )
        self.assertEqual(scopes.unused_imports(facts(source)), ())

    def test_an_unknown_name_in_a_string_is_not_undefined(self):
        source = "from typing import Literal\nx: Literal['nothing'] = 1\n"
        self.assertEqual(scopes.undefined(facts(source)), ())

    def test_a_string_outside_an_annotation_is_not_read(self):
        source = "import a\nx = 'a'\n"
        self.assertEqual(names(scopes.unused_imports(facts(source))), ["a"])

    def test_a_string_that_is_not_an_expression_gives_no_names(self):
        for text in ("not valid", "", "a b", "\\x00", "1 is 1", "(" * 5):
            with self.subTest(text=text):
                found = facts(f"x: {text!r} = 1\n")
                self.assertEqual(scopes.undefined(found), ())

    def test_a_string_with_a_null_byte_gives_no_names(self):
        tree = ast.parse("x: 'a' = 1\n")
        tree.body[0].annotation.value = "a\x00b"
        self.assertEqual(scopes.undefined(scopes.analyse(tree)), ())

    def test_a_very_long_integer_in_a_string_gives_no_names(self):
        text = "1" * 5000
        self.assertEqual(scopes.undefined(facts(f"x: '{text}' = 1\n")), ())


class TheLimits(unittest.TestCase):
    def test_the_deepest_elif_chain_the_checker_accepts(self):
        lines = ["if a0:\n    pass\n"]
        lines += [f"elif a{number}:\n    pass\n" for number in range(1, 1000)]
        found = facts("".join(lines))
        self.assertEqual(len(found.reads), 1000)

    def test_the_longest_expression_the_checker_accepts(self):
        found = facts("x = " + " + ".join(["a"] * 2400) + "\n")
        self.assertEqual(len(found.reads), 2400)

    def test_the_recursion_limit_is_restored(self):
        before = sys.getrecursionlimit()
        facts("x = 1\n")
        self.assertEqual(sys.getrecursionlimit(), before)

    def test_the_recursion_limit_is_restored_after_a_fault(self):
        before = sys.getrecursionlimit()
        with self.assertRaises(AttributeError):
            scopes.analyse(
                ast.Module(body=[ast.Expr(value=ast.Name())], type_ignores=[])
            )
        self.assertEqual(sys.getrecursionlimit(), before)


def _checked_names(tree: ast.Module) -> list[ast.Name]:
    # List the names that the analysis must have noted.
    bare = {
        id(number.target)
        for number in ast.walk(tree)
        if isinstance(number, ast.AnnAssign) and number.value is None
    }
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Name) and id(node) not in bare
    ]


class TheCheckerItself(unittest.TestCase):
    def test_every_target_and_read_in_the_package_is_noted(self):
        total = 0
        for path in sorted(PACKAGE.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            found = scopes.analyse(tree)
            targets = {item.position for item in found.bindings}
            reads = {scope_model.place(raw.node) for raw in found.reads}
            for node in _checked_names(tree):
                noted = reads if isinstance(node.ctx, ast.Load) else targets
                with self.subTest(path=path.name, line=node.lineno):
                    self.assertIn(scope_model.place(node), noted)
                total += 1
            with self.subTest(path=path.name):
                self.assertEqual(scopes.undefined(found), ())
        self.assertGreater(total, 1000)
