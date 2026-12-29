# python-kind: test
"""Tests of the rules in rules/idioms_data.py."""

import unittest

from javacheck.rules import idioms_data
from javacheck.sources import Source
from javacheck.syntax import parse

KIND = b"// java-kind: library\n"


def places(rule, text, kind=KIND):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        text: The snippet to wrap.
        kind: The `java-kind` of the file.

    Returns:
        The line and column of each finding.
    """
    data = kind + text.encode("utf-8")
    outcome = rule().check(Source("A.java", data, parse.parse(data)))
    return [(finding.line, finding.column) for finding in outcome.findings]


def holder(
    fields="private final String name;\n",
    ctor="this.name = name;",
    params="String name",
    methods="String name() { return name; }",
    *,
    head="final class A",
    extra="",
):
    """Write the source of a class that holds one value.

    Args:
        fields: The field declarations of the class.
        ctor: The body of the constructor.
        params: The parameters of the constructor.
        methods: The method declarations of the class.
        head: The declaration of the class, up to its opening brace.
        extra: More members, put after the constructor.

    Returns:
        The source of a class that holds a value.
    """
    return (
        head
        + " {\n"
        + fields
        + "A("
        + params
        + ") { "
        + ctor
        + " }\n"
        + methods
        + "\n"
        + extra
        + "}\n"
    )


def test008(text, kind=KIND):
    return places(idioms_data.Idiom008, text, kind)


class TheIdiom008Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_data.Idiom008, idioms_data.RULES)

    def test_a_plain_holder_fails_at_the_name_of_the_class(self):
        self.assertEqual(test008(holder()), [(2, 13)])

    def test_a_declaration_of_two_fields_is_two_fields(self):
        text = holder(
            "private final int a, b;\n",
            "this.a = a; this.b = b;",
            "int a, int b",
            "int a() { return a; } int b() { return this.b; }",
        )
        self.assertEqual(len(test008(text)), 1)

    def test_a_parameter_of_another_type_passes(self):
        self.assertEqual(test008(holder(params="Object name")), [])
        self.assertEqual(test008(holder(params="String... name")), [])
        self.assertEqual(test008(holder(params="String[] name")), [])

    def test_a_constructor_with_a_missing_parameter_or_one_more_passes(self):
        self.assertEqual(test008(holder(params="")), [])
        self.assertEqual(test008(holder(params="String name, int more")), [])

    def test_a_statement_that_is_not_an_assignment_passes(self):
        self.assertEqual(test008(holder(ctor="name.length();")), [])
        self.assertEqual(test008(holder(ctor="return;")), [])

    def test_an_assignment_that_is_not_plain_or_not_to_this_passes(self):
        self.assertEqual(test008(holder(ctor="this.name += name;")), [])
        self.assertEqual(test008(holder(ctor="name = name;")), [])
        self.assertEqual(test008(holder(ctor="this.other = name;")), [])
        self.assertEqual(test008(holder(ctor="this.name.x = name;")), [])
        self.assertEqual(test008(holder(ctor="this.name = name.trim();")), [])

    def test_a_field_with_an_initialiser_passes(self):
        self.assertEqual(
            test008(holder('private final String name = "";\n')), []
        )

    def test_an_instance_initialiser_passes_and_a_static_one_does_not_matter(
        self,
    ):
        self.assertEqual(test008(holder(extra="{ }\n")), [])
        self.assertEqual(len(test008(holder(extra="static { }\n"))), 1)


class TheIdiom008RuleSecond(unittest.TestCase):
    def test_an_accessor_with_a_parameter_or_without_a_body_passes(self):
        self.assertEqual(
            test008(holder(methods="String name(int n) { return name; }")), []
        )

    def test_an_accessor_that_does_more_passes(self):
        self.assertEqual(
            test008(holder(methods="String name() { log(); return name; }")),
            [],
        )
        self.assertEqual(test008(holder(methods="void name() { log(); }")), [])
        self.assertEqual(test008(holder(methods="String name() { }")), [])
        self.assertEqual(
            test008(
                holder(methods="String name() { return name; return name; }")
            ),
            [],
        )
        self.assertEqual(
            test008(holder(methods="String name() { return; }")), []
        )

    def test_an_accessor_of_another_object_passes(self):
        self.assertEqual(
            test008(holder(methods="String name() { return other.name; }")), []
        )

    def test_a_class_with_an_annotation_on_a_method_is_judged(self):
        self.assertEqual(
            len(
                test008(
                    holder(
                        methods="@Override public String name() { return "
                        "name; }"
                    )
                )
            ),
            1,
        )

    def test_a_class_with_a_generic_parameter_is_judged(self):
        self.assertEqual(len(test008(holder(head="final class A<T>"))), 1)

    def test_a_class_with_a_nested_class_is_judged_and_so_is_the_nested_one(
        self,
    ):
        text = holder(
            extra="static final class B { private final int c; B(int c) "
            "{ this.c = c; } int c() { return c; } }\n"
        )
        self.assertEqual(test008(text), [(2, 13), (6, 20)])

    def test_an_interface_an_enum_and_a_record_are_not_judged(self):
        self.assertEqual(test008("interface A { String name(); }\n"), [])
        self.assertEqual(
            test008("enum A { X; private final int n = 1; }\n"), []
        )
        self.assertEqual(test008("record A(String name) { }\n"), [])

    def test_a_class_that_has_no_modifier_passes(self):
        self.assertEqual(test008(holder(head="class A")), [])

    def test_the_applicable_kinds_are_application_and_library(self):
        self.assertEqual(
            len(test008(holder(), b"// java-kind: application\n")), 1
        )
        self.assertEqual(test008(holder(), b"// java-kind: test\n"), [])
        self.assertEqual(test008(holder(), b""), [])


def loop(
    declaration="List<String> names = new ArrayList<>();",
    header="for (String s : items)",
    body="names.add(s);",
    between="",
):
    """Write a loop that fills a list from the items.

    Args:
        declaration: The declaration before the loop.
        header: The package line before the body.
        body: The Java source after the header.
        between: The text between the declaration and the loop.

    Returns:
        The source of the class.
    """
    return (
        "class A {\n  List<String> f(List<String> items) {\n"
        + declaration
        + "\n"
        + between
        + header
        + " "
        + body
        + "\nreturn names;\n  }\n}\n"
    )


def test009(text, kind=KIND):
    return places(idioms_data.Idiom009, text, kind)


class TheIdiom009Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_data.Idiom009, idioms_data.RULES)

    def test_a_filling_loop_fails_at_the_for_keyword(self):
        self.assertEqual(test009(loop()), [(5, 1)])

    def test_a_declaration_with_var_is_judged(self):
        self.assertEqual(
            len(test009(loop("var names = new ArrayList<String>();"))), 1
        )

    def test_a_raw_creation_passes(self):
        self.assertEqual(test009(loop("List names = new ArrayList();")), [])

    def test_a_qualified_class_or_a_class_with_a_body_passes(self):
        self.assertEqual(
            test009(loop("List<String> names = new java.util.ArrayList<>();")),
            [],
        )
        self.assertEqual(
            test009(loop("List<String> names = new ArrayList<>() { };")), []
        )

    def test_two_declarations_in_one_statement_pass(self):
        self.assertEqual(
            test009(
                loop(
                    "List<String> names = new ArrayList<>(), "
                    "other = new ArrayList<>();"
                )
            ),
            [],
        )

    def test_a_declaration_without_a_value_passes(self):
        self.assertEqual(test009(loop("List<String> names;")), [])

    def test_a_declaration_of_something_else_passes(self):
        self.assertEqual(test009(loop("List<String> names = items;")), [])

    def test_a_block_that_is_empty_or_holds_a_block_passes(self):
        self.assertEqual(test009(loop(body="{ }")), [])
        self.assertEqual(test009(loop(body="{ { names.add(s); } }")), [])


class TheIdiom009RuleSecond(unittest.TestCase):
    def test_a_braced_body_and_a_braced_if_are_judged(self):
        self.assertEqual(
            len(test009(loop(body="{ if (s.isEmpty()) { names.add(s); } }"))),
            1,
        )

    def test_an_else_if_chain_passes(self):
        text = loop(
            body="{ if (a) { names.add(s); } else if (b) { names.add(s); } }"
        )
        self.assertEqual(test009(text), [])

    def test_an_add_that_is_not_a_call_of_the_name_passes(self):
        self.assertEqual(test009(loop(body="names.x.add(s);")), [])
        self.assertEqual(test009(loop(body="names.add(s).add(s);")), [])
        self.assertEqual(test009(loop(body="add(s);")), [])
        self.assertEqual(test009(loop(body="names.<String>add(s);")), [])
        self.assertEqual(test009(loop(body="names.add();")), [])
        self.assertEqual(test009(loop(body="names.size();")), [])
        self.assertEqual(test009(loop(body="names.x;")), [])
        self.assertEqual(test009(loop(body="return;")), [])

    def test_a_loop_in_a_colon_case_is_judged(self):
        text = (
            "class A { void f(int k, List<String> items) { switch (k) { case 1"
            ":\n"
            "List<String> names = new ArrayList<>();\n"
            "for (String s : items) names.add(s);\n"
            "break; default: break; } } }\n"
        )
        self.assertEqual(test009(text), [(4, 1)])

    def test_a_loop_in_an_arrow_case_block_is_judged(self):
        text = (
            "class A { void f(int k, List<String> items) { switch (k) { case 1"
            " -> {\n"
            "List<String> names = new ArrayList<>();\n"
            "for (String s : items) names.add(s);\n"
            "} default -> { } } } }\n"
        )
        self.assertEqual(test009(text), [(4, 1)])

    def test_a_loop_in_an_arrow_case_with_no_block_is_not_a_sequence(self):
        text = (
            "class A { void f(int k) { switch (k) { case 1 -> log(); "
            "default -> log(); } } }\n"
        )
        self.assertEqual(test009(text), [])

    def test_a_labelled_loop_passes(self):
        self.assertEqual(
            test009(loop(header="outer: for (String s : items)")), []
        )

    def test_the_kinds(self):
        self.assertEqual(
            len(test009(loop(), b"// java-kind: application\n")), 1
        )
        self.assertEqual(test009(loop(), b"// java-kind: test\n"), [])
        self.assertEqual(test009(loop(), b""), [])
