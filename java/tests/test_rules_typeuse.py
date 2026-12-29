# python-kind: test
"""Tests of the rules in rules/typeuse.py."""

import unittest

from javacheck.rules import typeuse
from javacheck.sources import Source
from javacheck.syntax import parse

UTIL = "import java.util.{};\n"


def run(rule, body, kind="library"):
    """Run the value.

    Args:
        rule: The rule.
        body: The body.
        kind: The kind.

    Returns:
        The result.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode(
        "utf-8"
    )
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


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
        for finding in run(rule, body, **kwargs).findings
    ]


class TheType001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(typeuse.Type001, typeuse.RULES)

    def test_a_file_with_no_declaration_is_not_applicable(self):
        self.assertFalse(run(typeuse.Type001, "").applicable)

    def test_an_imported_field_fails_at_the_type(self):
        body = (
            UTIL.format("ArrayList")
            + "class A {\n  private ArrayList<String> a;\n}"
        )
        self.assertEqual(found(typeuse.Type001, body), [(6, 11)])

    def test_a_same_file_class_of_the_name_passes(self):
        body = "class A {\n  HashMap m;\n  class HashMap { }\n}"
        self.assertEqual(found(typeuse.Type001, body), [])

    def test_a_type_parameter_of_the_name_passes(self):
        body = UTIL.format("TreeSet") + "class A<TreeSet> {\n  TreeSet t;\n}"
        self.assertEqual(found(typeuse.Type001, body), [])

    def test_a_typed_lambda_parameter_is_judged(self):
        body = UTIL.format("HashSet") + (
            "class A {\n  Object f = (java.util.function.Consumer<Object>)"
            " (HashSet<String> s) -> { };\n}"
        )
        self.assertEqual(len(found(typeuse.Type001, body)), 1)

    def test_a_lambda_parameter_with_no_type_passes(self):
        body = (
            "class A {\n  Object f = "
            "(java.util.function.Consumer<Object>) s -> { };\n}"
        )
        self.assertEqual(found(typeuse.Type001, body), [])

    def test_each_added_name_is_judged_in_each_place(self):
        places = {
            "field": ("class A {{\n  {0}<String> f;\n}}", 1),
            "parameter": ("class A {{\n  void m({0}<String> p) {{ }}\n}}", 1),
            "return": (
                "class A {{\n  {0}<String> m() {{ return null; }}\n}}",
                1,
            ),
            "record": ("record A({0}<String> c) {{ }}", 1),
            "array": ("class A {{\n  {0}<String>[] f;\n}}", 1),
            "same-file class": (
                "class A {{\n  {0} f;\n  class {0} {{ }}\n}}",
                0,
            ),
            "type argument": (
                "class A {{\n  java.util.List<{0}<String>> f;\n}}",
                0,
            ),
        }
        for name in ("ArrayDeque", "PriorityQueue"):
            for place, (shape, count) in places.items():
                with self.subTest(name=name, place=place):
                    body = UTIL.format(name) + shape.format(name)
                    self.assertEqual(len(found(typeuse.Type001, body)), count)

    def test_a_primitive_return_passes(self):
        self.assertEqual(
            found(typeuse.Type001, "class A {\n  int m() { return 1; }\n}"), []
        )

    def test_a_qualified_name_of_another_package_passes(self):
        body = "class A {\n  org.x.ArrayList a;\n}"
        self.assertEqual(found(typeuse.Type001, body), [])

    def test_the_detail_names_no_value(self):
        body = (
            UTIL.format("HashMap")
            + "class A {\n  HashMap<String, String> q9z7;\n}"
        )
        detail = run(typeuse.Type001, body).findings[0].detail
        self.assertNotIn("q9z7", detail)

    def test_the_names_are_remembered_for_one_file_only(self):
        rule = typeuse.Type001()
        first = (
            b"// java-kind: library\nimport java.util.HashMap;\nclass A { Hash"
            b"Map m; }\n"
        )
        second = b"// java-kind: library\nclass A { HashMap m; }\n"
        one = rule.check(Source("A.java", first, parse.parse(first)))
        two = rule.check(Source("A.java", second, parse.parse(second)))
        self.assertEqual((len(one.findings), len(two.findings)), (1, 0))


class TheType002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(typeuse.Type002, typeuse.RULES)

    def test_a_file_with_no_class_type_is_not_applicable(self):
        self.assertFalse(run(typeuse.Type002, "").applicable)

    def test_a_raw_type_fails_at_the_name(self):
        body = UTIL.format("List") + "class A {\n  List a;\n}"
        self.assertEqual(found(typeuse.Type002, body), [(6, 3)])

    def test_a_raw_type_in_a_new_array_fails(self):
        body = UTIL.format("List") + "class A {\n  Object a = new List[3];\n}"
        self.assertEqual(len(found(typeuse.Type002, body)), 1)

    def test_a_raw_type_in_a_cast_with_arguments_inside_is_not_judged(self):
        body = (
            UTIL.format("List")
            + "class A {\n  Object a = (List<List>) null;\n}"
        )
        self.assertEqual(found(typeuse.Type002, body), [])

    def test_a_raw_type_in_a_type_pattern_is_not_judged(self):
        body = UTIL.format("List") + (
            "class A {\n  boolean m(Object o) { return o "
            "instanceof List l; }\n}"
        )
        self.assertEqual(found(typeuse.Type002, body), [])

    def test_a_method_reference_target_is_not_judged(self):
        body = UTIL.format("List") + (
            "class A {\n  Object a = "
            "(java.util.function.Supplier<Object>) List::of;\n}"
        )
        self.assertEqual(found(typeuse.Type002, body), [])

    def test_a_qualified_name_of_the_wrong_package_passes(self):
        body = "class A {\n  org.x.List a;\n  Outer.List b;\n}"
        self.assertEqual(found(typeuse.Type002, body), [])

    def test_a_java_lang_name_needs_no_import(self):
        body = "class A {\n  Comparable a;\n  java.lang.Iterable b;\n}"
        self.assertEqual(len(found(typeuse.Type002, body)), 2)

    def test_a_java_util_name_written_in_java_lang_form_passes(self):
        body = "class A {\n  java.lang.List a;\n}"
        self.assertEqual(found(typeuse.Type002, body), [])

    def test_the_detail_names_no_value(self):
        body = UTIL.format("List") + "class A {\n  List q9z7;\n}"
        self.assertNotIn("q9z7", run(typeuse.Type002, body).findings[0].detail)


class TheType003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(typeuse.Type003, typeuse.RULES)

    def test_a_file_with_no_variable_is_not_applicable(self):
        self.assertFalse(run(typeuse.Type003, "").applicable)

    def test_a_repeating_new_fails_at_the_new(self):
        body = "class A {\n  List<String> a = new ArrayList<String>();\n}"
        self.assertEqual(found(typeuse.Type003, body), [(5, 20)])

    def test_a_declared_array_has_no_type_arguments_to_repeat(self):
        body = (
            "class A {\n  List<String>[] a = null;\n  int[] b = new int[2];\n}"
        )
        self.assertEqual(found(typeuse.Type003, body), [])

    def test_a_resource_is_a_variable(self):
        body = (
            "class A {\n  void m() {\n"
            "    try (Box<String> b = new Box<String>()) { }\n  }\n}"
        )
        self.assertEqual(found(typeuse.Type003, body), [(6, 26)])

    def test_a_resource_that_is_a_variable_already_declared_passes(self):
        body = "class A {\n  void m(Box<String> b) {\n    try (b) { }\n  }\n}"
        self.assertEqual(found(typeuse.Type003, body), [])

    def test_a_new_that_is_not_a_creation_passes(self):
        body = "class A {\n  List<String> a = make();\n  List<String> b;\n}"
        self.assertEqual(found(typeuse.Type003, body), [])

    def test_the_detail_names_no_value(self):
        body = "class A {\n  List<String> q9z7 = new ArrayList<String>();\n}"
        self.assertNotIn("q9z7", run(typeuse.Type003, body).findings[0].detail)


class TheType004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(typeuse.Type004, typeuse.RULES)

    def test_a_file_with_no_declarator_is_not_applicable(self):
        self.assertFalse(run(typeuse.Type004, "").applicable)

    def test_brackets_after_a_field_name_fail(self):
        self.assertEqual(
            found(typeuse.Type004, "class A {\n  int a[];\n}"), [(5, 8)]
        )

    def test_the_first_of_several_pairs_is_the_place(self):
        self.assertEqual(
            found(typeuse.Type004, "class A {\n  int a[][];\n}"), [(5, 8)]
        )

    def test_brackets_before_an_initialiser_are_found(self):
        body = "class A {\n  int a[] = new int[2];\n}"
        self.assertEqual(found(typeuse.Type004, body), [(5, 8)])

    def test_each_declarator_is_a_finding(self):
        self.assertEqual(
            found(typeuse.Type004, "class A {\n  int a[], b[];\n}"),
            [(5, 8), (5, 13)],
        )

    def test_a_parameter_fails(self):
        body = "class A {\n  void m(String a[]) { }\n}"
        self.assertEqual(found(typeuse.Type004, body), [(5, 18)])

    def test_a_method_with_parameters_fails_after_the_list(self):
        body = "class A {\n  int m(int[] a)[] { return null; }\n}"
        self.assertEqual(found(typeuse.Type004, body), [(5, 17)])

    def test_a_method_with_no_parameters_fails_after_the_list(self):
        body = "class A {\n  int m()[] { return null; }\n}"
        self.assertEqual(found(typeuse.Type004, body), [(5, 10)])

    def test_a_method_with_a_throws_clause_is_judged_before_it(self):
        body = "class A {\n  int m()[] throws Exception { return null; }\n}"
        self.assertEqual(found(typeuse.Type004, body), [(5, 10)])

    def test_a_method_whose_return_type_has_brackets_passes(self):
        body = "class A {\n  int[] m() { return null; }\n}"
        self.assertEqual(found(typeuse.Type004, body), [])

    def test_a_for_each_variable_on_the_type_passes(self):
        body = (
            "class A {\n  void m(int[][] a) {\n    for (int[] r : a) "
            "{ }\n  }\n}"
        )
        self.assertEqual(found(typeuse.Type004, body), [])

    def test_a_for_each_variable_with_brackets_after_the_name_fails(self):
        body = (
            "class A {\n  void m(int[][] a) {\n    for (int r[] : a) "
            "{ }\n  }\n}"
        )
        self.assertEqual(found(typeuse.Type004, body), [(6, 15)])

    def test_a_local_with_an_index_in_the_initialiser_passes(self):
        body = "class A {\n  void m(int[] a) {\n    int b = a[0];\n  }\n}"
        self.assertEqual(found(typeuse.Type004, body), [])

    def test_the_detail_names_no_value(self):
        body = "class A {\n  int q9z7[];\n}"
        self.assertNotIn("q9z7", run(typeuse.Type004, body).findings[0].detail)
