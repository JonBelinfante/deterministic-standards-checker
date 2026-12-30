# python-kind: test
"""Tests of the rules in rules/classes.py."""

import unittest

from javacheck import config
from javacheck.rules import classes
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library", limits=None):
    """Give the outcome.

    Args:
        rule: The rule.
        body: The body.
        kind: The kind.
        limits: The limits.

    Returns:
        The result.
    """
    kind_line = "" if kind is None else f"// java-kind: {kind}\n"
    data = f"{kind_line}\npackage com.example;\n{body}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    return rule(limits).check(source)


def found(rule, body, **kwargs):
    """Give the found.

    Args:
        rule: The rule.
        body: The body.
        **kwargs: The kwargs.

    Returns:
        The result.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(rule, body, **kwargs).findings
    ]


def small(**kwargs):
    """Give the small.

    Args:
        **kwargs: The kwargs.

    Returns:
        The result.
    """
    return config.Thresholds(**kwargs)


def methods_of(*names, prefix=""):
    """Give the methods of.

    Args:
        *names: The names.
        prefix: The prefix.

    Returns:
        The result.
    """
    return " ".join(
        f"{prefix}void {name}() {{ run(); run(); }}" for name in names
    )


class TheCls001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes.Cls001, classes.RULES)

    def test_the_limit_is_the_one_in_force(self):
        body = f"class A {{ {methods_of('a', 'b', 'c')} }}"
        self.assertEqual(found(classes.Cls001, body), [])
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=2)),
            [(4, 7)],
        )
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=3)), []
        )

    def test_the_default_limit_is_fifteen(self):
        names = [f"m{index}" for index in range(16)]
        body = f"class A {{ {methods_of(*names)} }}"
        self.assertEqual(found(classes.Cls001, body), [(4, 7)])
        body = f"class A {{ {methods_of(*names[:15])} }}"
        self.assertEqual(found(classes.Cls001, body), [])

    def test_a_fully_qualified_override_is_not_counted(self):
        body = (
            "class A "
            f"{{ {methods_of('a', 'b', prefix='@java.lang.Override ')} }}"
        )
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=0)), []
        )

    def test_overloads_count_once(self):
        body = "class A { void a() { x(); y(); } void a(int b) { x(); y(); } }"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=1)), []
        )

    def test_an_enum_and_a_record_are_judged_at_their_names(self):
        body = f"enum E {{ X; {methods_of('a', 'b')} }}"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=1)),
            [(4, 6)],
        )
        body = f"record R(int a) {{ {methods_of('b', 'c')} }}"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=1)),
            [(4, 8)],
        )

    def test_an_interface_is_not_judged(self):
        body = "interface I { void a(); void b(); }"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=0)), []
        )

    def test_a_getter_with_an_empty_body_is_counted(self):
        body = "class A { int getA() { } }"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=0)),
            [(4, 7)],
        )

    def test_a_lower_case_letter_after_get_does_not_exempt(self):
        body = "class A { void settle() { run(); } }"
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=0)),
            [(4, 7)],
        )

    def test_an_anonymous_class_is_not_judged(self):
        body = (
            "class A { Object o = new Object() { void a() { b(); c(); } }; }"
        )
        self.assertEqual(
            found(classes.Cls001, body, limits=small(max_class_methods=0)), []
        )

    def test_a_test_file_and_a_file_with_no_kind_are_not_applicable(self):
        body = "class A { void a() { b(); c(); } }"
        limits = small(max_class_methods=0)
        for kind in ("test", None):
            self.assertFalse(
                outcome(
                    classes.Cls001, body, kind=kind, limits=limits
                ).applicable
            )

    def test_the_detail_names_no_value(self):
        body = "class Q9z7 { void a() { b(); c(); } }"
        result = outcome(
            classes.Cls001, body, limits=small(max_class_methods=0)
        )
        self.assertNotIn("Q9z7", result.findings[0].detail)


def fields_of(count, modifiers=""):
    """Give the fields of.

    Args:
        count: The count.
        modifiers: The modifiers.

    Returns:
        The result.
    """
    return " ".join(f"{modifiers} int f{index};" for index in range(count))


class TheCls002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes.Cls002, classes.RULES)

    def test_the_default_limit_is_ten(self):
        self.assertEqual(
            found(classes.Cls002, f"class A {{ {fields_of(10)} }}"), []
        )
        self.assertEqual(
            found(classes.Cls002, f"class A {{ {fields_of(11)} }}"), [(4, 7)]
        )

    def test_the_limit_in_force_is_used(self):
        body = f"class A {{ {fields_of(3)} }}"
        self.assertEqual(
            found(classes.Cls002, body, limits=small(max_class_fields=2)),
            [(4, 7)],
        )

    def test_each_name_of_a_declaration_is_a_field(self):
        body = "class A { int a, b, c; }"
        self.assertEqual(
            found(classes.Cls002, body, limits=small(max_class_fields=2)),
            [(4, 7)],
        )

    def test_a_static_field_is_not_counted(self):
        body = f"class A {{ {fields_of(3, 'static')} }}"
        self.assertEqual(
            found(classes.Cls002, body, limits=small(max_class_fields=2)), []
        )

    def test_an_enum_a_record_and_an_interface_are_not_judged(self):
        limits = small(max_class_fields=0)
        for body in (
            "enum E { X; int a; }",
            "record R(int a) { }",
            "interface I { int A = 1; }",
        ):
            self.assertFalse(
                outcome(classes.Cls002, body, limits=limits).findings, body
            )

    def test_a_test_file_is_not_applicable(self):
        body = f"class A {{ {fields_of(3)} }}"
        limits = small(max_class_fields=0)
        self.assertFalse(
            outcome(
                classes.Cls002, body, kind="test", limits=limits
            ).applicable
        )


class TheCls004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes.Cls004, classes.RULES)

    def test_each_listed_last_word_is_found(self):
        for word in ("Util", "Utils", "Helper", "Helpers", "Misc"):
            self.assertEqual(
                found(classes.Cls004, f"class Order{word} {{ }}"), [(4, 7)]
            )

    def test_a_digit_or_an_underscore_ends_the_word(self):
        self.assertEqual(
            found(classes.Cls004, "class OrderHelper2 { }"), [(4, 7)]
        )
        self.assertEqual(
            found(classes.Cls004, "class Order_Helper { }"), [(4, 7)]
        )

    def test_a_name_with_no_capital_has_no_word(self):
        self.assertEqual(found(classes.Cls004, "class helper { }"), [])

    def test_a_name_in_capitals_ends_in_a_one_letter_word(self):
        self.assertEqual(found(classes.Cls004, "class ORDERUTILS { }"), [])

    def test_a_list_of_words_names_things_and_quotes_none(self):
        result = outcome(classes.Cls004, "class Q9z7Helper { }")
        self.assertNotIn("Q9z7", result.findings[0].detail)

    def test_a_nested_and_a_local_type_are_judged(self):
        body = "class A { interface BHelper { } void m() { class CUtil { } } }"
        self.assertEqual(found(classes.Cls004, body), [(4, 21), (4, 50)])

    def test_a_test_file_is_not_applicable(self):
        self.assertFalse(
            outcome(
                classes.Cls004, "class AHelper { }", kind="test"
            ).applicable
        )


def pair(equals="boolean equals(Object o) { return true; }"):
    """Give the pair.

    Args:
        equals: The equals.

    Returns:
        The result.
    """
    return f"{equals} int hashCode() {{ return 1; }}"


class TheCls005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes.Cls005, classes.RULES)

    def test_a_pair_passes_and_a_lone_method_fails_at_its_name(self):
        self.assertEqual(found(classes.Cls005, f"class A {{ {pair()} }}"), [])
        body = "class A { boolean equals(Object o) { return true; } }"
        self.assertEqual(found(classes.Cls005, body), [(4, 19)])

    def test_a_qualified_object_counts(self):
        body = (
            "class A { boolean equals(java.lang.Object o) { return true; } }"
        )
        self.assertEqual(len(found(classes.Cls005, body)), 1)

    def test_an_object_with_type_arguments_or_brackets_is_not_equals(self):
        for parameter in ("Object[] o", "Object... o", "Object o[]", "int o"):
            body = (
                f"class A {{ boolean equals({parameter}) {{ return true; }} }}"
            )
            self.assertEqual(found(classes.Cls005, body), [], parameter)

    def test_a_local_class_an_enum_and_a_record_are_judged(self):
        lone = "int hashCode() { return 1; }"
        for body in (
            f"class A {{ void m() {{ class L {{ {lone} }} }} }}",
            f"enum E {{ X; {lone} }}",
            f"record R(int a) {{ {lone} }}",
        ):
            self.assertEqual(len(found(classes.Cls005, body)), 1, body)

    def test_an_anonymous_class_and_an_enum_constant_body_are_judged(self):
        lone = "int hashCode() { return 1; }"
        for body in (
            f"class A {{ Object o = new Object() {{ {lone} }}; }}",
            f"enum E {{ X {{ {lone} }} }}",
        ):
            self.assertEqual(len(found(classes.Cls005, body)), 1, body)

    def test_an_interface_is_not_judged(self):
        body = "interface I { boolean equals(Object o); }"
        self.assertEqual(found(classes.Cls005, body), [])
        self.assertFalse(outcome(classes.Cls005, "@interface N { }").findings)

    def test_every_kind_of_file_is_judged(self):
        body = "class A { int hashCode() { return 1; } }"
        for kind in ("test", "application", None):
            self.assertEqual(len(found(classes.Cls005, body, kind=kind)), 1)

    def test_the_detail_names_no_value(self):
        result = outcome(
            classes.Cls005, "class Q9z7 { int hashCode() { return 1; } }"
        )
        self.assertNotIn("Q9z7", result.findings[0].detail)


class TheCls006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes.Cls006, classes.RULES)

    def test_the_three_object_methods_fail_at_their_names(self):
        body = (
            "class A { boolean equals(Object o) { return true; }\n"
            "int hashCode() { return 1; }\n"
            "String toString() { return x; } }"
        )
        self.assertEqual(
            found(classes.Cls006, body), [(4, 19), (5, 5), (6, 8)]
        )

    def test_override_by_either_name_passes(self):
        for mark in ("@Override", "@java.lang.Override"):
            body = (
                "class A "
                f"{{ {mark} public String toString() {{ return x; }} }}"
            )
            self.assertEqual(found(classes.Cls006, body), [], mark)

    def test_a_private_or_a_static_method_is_exempt(self):
        for word in ("private", "static"):
            body = f"class A {{ {word} String toString() {{ return x; }} }}"
            self.assertEqual(found(classes.Cls006, body), [], word)

    def test_a_method_of_an_indirect_supertype_counts(self):
        body = (
            "interface I { void run(); } interface J extends I { }"
            " class A implements J { public void run() { } }"
        )
        self.assertEqual(len(found(classes.Cls006, body)), 1)

    def test_a_private_method_of_the_supertype_is_not_overridden(self):
        body = (
            "class B { private void run() { } } class A extends B { "
            "void run() { } }"
        )
        self.assertEqual(found(classes.Cls006, body), [])

    def test_a_cycle_of_supertypes_ends(self):
        body = "class A extends B { void run() { } } class B extends A { }"
        self.assertEqual(found(classes.Cls006, body), [])

    def test_types_are_compared_by_simple_name_and_brackets(self):
        body = (
            "interface I { void run(java.util.List l, int[] a, String... s); }"
            " class A implements I { public void run(List l, int[] a, String[]"
            " s) { } }"
        )
        self.assertEqual(len(found(classes.Cls006, body)), 1)
        body = (
            "interface I { void run(int[] a); }"
            " class A implements I { public void run(int a) { } }"
        )
        self.assertEqual(found(classes.Cls006, body), [])

    def test_an_enum_a_record_and_an_anonymous_class_are_judged(self):
        run = "public void run() { }"
        for body in (
            f"interface I {{ void run(); }} enum E implements I "
            f"{{ X; {run} }}",
            f"interface I {{ void run(); }} record R() implements "
            f"I {{ {run} }}",
            f"interface I {{ void run(); }} class A "
            f"{{ I i = new I() {{ {run} }}; }}",
        ):
            self.assertEqual(len(found(classes.Cls006, body)), 1, body)

    def test_a_type_declared_elsewhere_gives_nothing(self):
        body = "class A extends Other { public void run() { } }"
        self.assertEqual(found(classes.Cls006, body), [])

    def test_every_kind_of_file_is_judged(self):
        body = "class A { String toString() { return x; } }"
        for kind in ("test", "application", None):
            self.assertEqual(len(found(classes.Cls006, body, kind=kind)), 1)

    def test_the_detail_names_no_value(self):
        result = outcome(
            classes.Cls006, "class Q9z7 { String toString() { return x; } }"
        )
        self.assertNotIn("Q9z7", result.findings[0].detail)
