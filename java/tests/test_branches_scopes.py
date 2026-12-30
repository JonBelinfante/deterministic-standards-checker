# python-kind: test
"""The last branches of the rules that look up a node's scope (A-5).

A call, a creation or a step can stand in an annotation of the package
declaration, outside every type and every method. The rules then walk
up to the top of the tree without meeting a scope, and answer for that
case. Where no file reaches a helper, it is called with what a parsed
file gives.
"""

import dataclasses
import unittest

from javacheck.rules import (
    api,
    concurrency,
    idioms_strings,
    immutability,
    optional,
)
from javacheck.syntax import tree_exprs, tree_stmts, tree_types
from tests.test_branches_support import first_of, source_of

EXIT = "the process is ended outside the main method of an application"
THREAD = "a thread is created with new"
NOT_FINAL = (
    "a private field that never changes after construction is not final"
)


def _details(rule, body, kind="library"):
    source = source_of(body, kind)
    assert source.parsed.state == "parsed"
    return [found.detail for found in rule().check(source).findings]


class TheApi004Scope(unittest.TestCase):
    def test_a_call_in_an_annotation_of_the_package_has_no_member(self):
        body = "@A(System.exit(0)) package p;\nclass B {}"
        self.assertEqual(_details(api.Api004, body, "application"), [EXIT])

    def test_an_argument_of_an_anonymous_class_belongs_to_the_member(self):
        main = "class B { public static void main(String[] a) { %s } }"
        argument = main % "new Object(System.exit(0)) { void g() { } };"
        inside = main % "new Object() { void g() { System.exit(0); } };"
        self.assertEqual(_details(api.Api004, argument, "application"), [])
        self.assertEqual(_details(api.Api004, inside, "application"), [EXIT])


class TheApi001Use(unittest.TestCase):
    def test_a_type_with_no_parent_but_arrays_is_judged(self):
        source = source_of("class A { String[] s; }")
        array = first_of(source, tree_types.ArrayType)
        self.assertTrue(api._is_judged_use(()))
        self.assertTrue(api._is_judged_use((array,)))


class TheConc001Scope(unittest.TestCase):
    def test_a_creation_in_an_annotation_of_the_package_is_not_in_a_factory(
        self,
    ):
        body = "@A(new Thread()) package p;\nclass B {}"
        self.assertEqual(_details(concurrency.Conc001, body), [THREAD])


class TheImm001Scope(unittest.TestCase):
    def test_a_step_in_an_annotation_of_the_package_is_a_change_elsewhere(
        self,
    ):
        field = "class B { private int x; B() { x = 1; } }"
        self.assertEqual(_details(immutability.Imm001, field), [NOT_FINAL])
        stepped = "@A(x++) package p;\n" + field
        self.assertEqual(_details(immutability.Imm001, stepped), [])

    def test_a_step_of_a_call_result_changes_no_name(self):
        for step in ("a.b()++", "f()++", "++f()"):
            with self.subTest(step=step):
                body = (
                    "class B { private int x; B() { x = 1; } "
                    f"void f() {{ {step}; }} }}"
                )
                self.assertEqual(
                    _details(immutability.Imm001, body), [NOT_FINAL]
                )

    def test_a_creation_of_a_primitive_type_is_no_new_collection(self):
        source = source_of("class A { static final Object o = new Object(); }")
        creation = first_of(source, tree_exprs.ClassCreation)
        primitive = first_of(
            source_of("class A { int x; }"), tree_types.PrimitiveType
        )
        made = dataclasses.replace(creation, type=primitive)
        rule = immutability.Imm004()
        self.assertFalse(rule._is_new_collection(made, source))


class TheOptionalScope(unittest.TestCase):
    def test_a_return_with_no_method_or_lambda_round_it_has_no_method(self):
        source = source_of("class A { void f() { return; } }")
        self.assertIsNone(optional._enclosing_method((source.parsed.unit,)))
        self.assertIsNone(optional._enclosing_method(()))

    def test_only_a_return_statement_returns_null(self):
        source = source_of("class A { Object f() { return null; } }")
        self.assertTrue(
            optional._returns_null(
                first_of(source, tree_stmts.ReturnStatement)
            )
        )
        self.assertFalse(
            optional._returns_null(first_of(source, tree_exprs.Literal))
        )

    def test_a_map_with_dimensions_in_a_local_is_not_judged(self):
        body = (
            "import java.util.Map;\nclass A {\n"
            "  boolean f(String k) {\n"
            "    Map<String, String> m[] = null;\n"
            "    return m.get(k) != null;\n  }\n}"
        )
        self.assertEqual(_details(optional.Opt005, body), [])
        plain = body.replace("m[]", "m")
        self.assertEqual(len(_details(optional.Opt005, plain)), 1)


class TheIdiom011Loop(unittest.TestCase):
    def test_a_statement_with_no_loop_or_boundary_round_it_has_no_loop(self):
        source = source_of("class A { void f() { s += 1; } }")
        self.assertIsNone(
            idioms_strings._innermost_loop((source.parsed.unit,))
        )
        self.assertIsNone(idioms_strings._innermost_loop(()))
