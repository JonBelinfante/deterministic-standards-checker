# python-kind: test
"""Tests of the rules in rules/optional.py."""

import unittest

from javacheck.rules import optional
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


def wrapped(imports, method):
    """Give the wrapped.

    Args:
        imports: The imports.
        method: The method.

    Returns:
        The result.
    """
    return imports + "class A {\n" + method + "\n}"


class TheOpt001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(optional.Opt001, optional.RULES)

    def test_a_file_with_no_return_is_not_applicable(self):
        self.assertFalse(run(optional.Opt001, "class A { }").applicable)

    def test_a_null_return_of_a_list_fails_at_the_return(self):
        body = wrapped(
            UTIL.format("List"), "  List<String> f() { return null; }"
        )
        self.assertEqual(found(optional.Opt001, body), [(6, 22)])

    def test_the_detail_names_no_value(self):
        body = wrapped(
            UTIL.format("List"), "  List<String> q9z7() { return null; }"
        )
        detail = run(optional.Opt001, body).findings[0].detail
        self.assertNotIn("q9z7", detail)

    def test_a_list_array_is_not_judged(self):
        body = wrapped(
            UTIL.format("List"), "  List<String>[] f() { return null; }"
        )
        self.assertEqual(found(optional.Opt001, body), [])

    def test_an_array_by_old_brackets_is_not_judged(self):
        body = wrapped(UTIL.format("List"), "  List f()[] { return null; }")
        self.assertEqual(found(optional.Opt001, body), [])

    def test_a_cast_null_is_not_the_statement(self):
        body = wrapped(
            UTIL.format("List"),
            "  List<String> f() { return (List<String>) null; }",
        )
        self.assertEqual(found(optional.Opt001, body), [])

    def test_a_constructor_and_an_initialiser_are_not_judged(self):
        body = "class A {\n  A() { return; }\n  { if (true) { } }\n}"
        self.assertEqual(found(optional.Opt001, body), [])

    def test_a_lambda_in_an_anonymous_class_is_not_counted(self):
        body = wrapped(
            UTIL.format("List") + "import java.util.function.Supplier;\n",
            "  Supplier<Object> f() {\n    return new Supplier<>() {\n"
            "      public Object get() {\n        Supplier<List<String>> s = ("
            ") -> { return null; };\n"
            "        return s;\n      }\n    };\n  }",
        )
        self.assertEqual(found(optional.Opt001, body), [])

    def test_a_static_initialiser_of_an_anonymous_class_is_not_a_method(self):
        body = wrapped(
            UTIL.format("List"),
            "  List<String> f() {\n    return new java.util.ArrayList<String>("
            ") {\n"
            "      { if (isEmpty()) { return; } }\n    };\n  }",
        )
        self.assertEqual(found(optional.Opt001, body), [])

    def test_a_test_kind_is_not_judged(self):
        body = wrapped(
            UTIL.format("List"), "  List<String> f() { return null; }"
        )
        self.assertFalse(run(optional.Opt001, body, kind="test").applicable)

    def test_an_import_of_another_package_is_not_judged(self):
        body = wrapped("import com.x.List;\n", "  List f() { return null; }")
        self.assertEqual(found(optional.Opt001, body), [])


class TheOptionalReadingsOfTheRefreeze(unittest.TestCase):
    def test_a_two_part_name_ending_in_list_is_not_a_collection(self):
        body = wrapped("", "  Map.List f() { return null; }")
        self.assertEqual(found(optional.Opt001, body), [])
        self.assertEqual(len(found(optional.Opt002, body)), 1)

    def test_an_unimported_qualified_list_is_a_collection(self):
        body = wrapped("", "  java.util.List<String> f() { return null; }")
        self.assertEqual(len(found(optional.Opt001, body)), 1)

    def test_a_field_chain_of_two_steps_is_judged_by_opt_003(self):
        body = wrapped(
            "",
            "  String f(A o, String d) { return o.c.n != null ? o.c.n : d; }",
        )
        self.assertEqual(len(found(optional.Opt003, body)), 1)

    def test_a_get_on_another_objects_field_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  Map<String, String> m;\n  boolean f(A o) { return "
            'o.m.get("k") != null; }',
        )
        self.assertEqual(found(optional.Opt005, body), [])


class TheOpt002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(optional.Opt002, optional.RULES)

    def test_a_file_with_no_return_is_not_applicable(self):
        self.assertFalse(run(optional.Opt002, "class A { }").applicable)

    def test_a_null_return_of_a_string_fails_at_the_return(self):
        body = wrapped("", "  String f() { return null; }")
        self.assertEqual(found(optional.Opt002, body), [(5, 16)])

    def test_the_detail_names_no_value(self):
        body = wrapped("", "  String q9z7() { return null; }")
        detail = run(optional.Opt002, body).findings[0].detail
        self.assertNotIn("q9z7", detail)

    def test_a_primitive_is_not_judged(self):
        body = wrapped("", "  int f() { return null; }")
        self.assertEqual(found(optional.Opt002, body), [])

    def test_a_primitive_array_is_a_reference_type(self):
        body = wrapped("", "  int[] f() { return null; }")
        self.assertEqual(len(found(optional.Opt002, body)), 1)

    def test_a_primitive_with_old_brackets_is_a_reference_type(self):
        body = wrapped("", "  int f()[] { return null; }")
        self.assertEqual(len(found(optional.Opt002, body)), 1)

    def test_a_listed_type_is_left_to_opt_001(self):
        body = wrapped(
            UTIL.format("List"), "  List<String> f() { return null; }"
        )
        self.assertEqual(found(optional.Opt002, body), [])

    def test_a_listed_name_with_no_import_is_judged(self):
        body = wrapped("", "  List<String> f() { return null; }")
        self.assertEqual(len(found(optional.Opt002, body)), 1)

    def test_a_qualified_listed_name_is_left_to_opt_001(self):
        body = wrapped("", "  java.util.List<String> f() { return null; }")
        self.assertEqual(found(optional.Opt002, body), [])

    def test_nullable_exempts_the_method(self):
        body = wrapped("", "  @Nullable String f() { return null; }")
        self.assertEqual(found(optional.Opt002, body), [])

    def test_a_test_kind_is_not_judged(self):
        body = wrapped("", "  String f() { return null; }")
        self.assertFalse(run(optional.Opt002, body, kind="test").applicable)


class TheOpt003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(optional.Opt003, optional.RULES)

    def test_a_file_with_no_conditional_is_not_applicable(self):
        self.assertFalse(run(optional.Opt003, "class A { }").applicable)

    def test_the_not_null_form_fails_at_the_name(self):
        body = wrapped(
            "", "  String f(String n, String d) { return n != null ? n : d; }"
        )
        self.assertEqual(found(optional.Opt003, body), [(5, 41)])

    def test_the_null_first_form_fails(self):
        body = wrapped(
            "", "  String f(String n, String d) { return n == null ? d : n; }"
        )
        self.assertEqual(len(found(optional.Opt003, body)), 1)

    def test_a_conditional_in_brackets_as_a_whole_is_judged(self):
        body = wrapped(
            "",
            "  String f(String n, String d) { return (n != null ? n : d); }",
        )
        self.assertEqual(len(found(optional.Opt003, body)), 1)

    def test_a_field_of_this_is_judged(self):
        body = wrapped(
            "", "  String f(String d) { return this.n != null ? this.n : d; }"
        )
        self.assertEqual(len(found(optional.Opt003, body)), 1)

    def test_the_wrong_branch_passes(self):
        body = wrapped(
            "", "  String f(String n, String d) { return n == null ? n : d; }"
        )
        self.assertEqual(found(optional.Opt003, body), [])

    def test_a_condition_that_is_not_an_equality_passes(self):
        body = wrapped("", "  int f(int n, int d) { return n > 0 ? n : d; }")
        self.assertEqual(found(optional.Opt003, body), [])

    def test_a_comparison_with_a_third_operand_passes(self):
        body = wrapped(
            "",
            "  boolean f(Object n, boolean d) { return n != null "
            "== d ? n : d; }",
        )
        self.assertEqual(found(optional.Opt003, body), [])

    def test_a_null_compared_with_null_passes(self):
        body = wrapped(
            "", "  Object f(Object d) { return null != null ? null : d; }"
        )
        self.assertEqual(found(optional.Opt003, body), [])

    def test_a_test_kind_is_not_judged(self):
        body = wrapped(
            "", "  String f(String n, String d) { return n != null ? n : d; }"
        )
        self.assertFalse(run(optional.Opt003, body, kind="test").applicable)

    def test_the_detail_names_no_value(self):
        body = wrapped(
            "",
            "  String f(String q9z7, String d) { return q9z7 != "
            "null ? q9z7 : d; }",
        )
        detail = run(optional.Opt003, body).findings[0].detail
        self.assertNotIn("q9z7", detail)


class TheOpt004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(optional.Opt004, optional.RULES)

    def test_a_file_with_no_and_chain_is_not_applicable(self):
        self.assertFalse(run(optional.Opt004, "class A { }").applicable)

    def test_a_built_test_fails_at_the_first_test(self):
        body = wrapped(
            "", "  boolean f(A a) { return a != null && a.b() != null; }"
        )
        self.assertEqual(found(optional.Opt004, body), [(5, 27)])

    def test_a_run_of_three_is_one_finding(self):
        body = wrapped(
            "",
            "  boolean f(A a) { return a != null && a.b() != null "
            "&& a.b().c() != null; }",
        )
        self.assertEqual(len(found(optional.Opt004, body)), 1)

    def test_the_tests_of_a_chain_are_one_run_whatever_lies_between(self):
        body = wrapped(
            "",
            "  boolean f(A a, A c, boolean x) {\n    return a != null && a.b()"
            " != null"
            " && x && c != null && c.d() != null;\n  }",
        )
        self.assertEqual(found(optional.Opt004, body), [(6, 12)])

    def test_an_operand_between_the_tests_does_not_cut_the_run(self):
        body = wrapped(
            "",
            "  boolean f(A a, boolean x) { return a != null && x "
            "&& a.b() != null; }",
        )
        self.assertEqual(found(optional.Opt004, body), [(5, 38)])

    def test_a_bracketed_operand_cuts_the_run(self):
        body = wrapped(
            "", "  boolean f(A a) { return a != null && (a.b() != null); }"
        )
        self.assertEqual(found(optional.Opt004, body), [])

    def test_a_bracketed_first_operand_cuts_the_run(self):
        body = wrapped(
            "", "  boolean f(A a) { return (a != null) && a.b() != null; }"
        )
        self.assertEqual(found(optional.Opt004, body), [])

    def test_a_null_on_the_left_is_not_a_test(self):
        body = wrapped(
            "", "  boolean f(A a) { return null != a && a.b() != null; }"
        )
        self.assertEqual(found(optional.Opt004, body), [])

    def test_a_chain_in_brackets_is_judged_by_itself(self):
        body = wrapped(
            "",
            "  boolean f(A a, boolean x) { return x && (a != null "
            "&& a.b() != null); }",
        )
        self.assertEqual(len(found(optional.Opt004, body)), 1)

    def test_a_test_kind_is_not_judged(self):
        body = wrapped(
            "", "  boolean f(A a) { return a != null && a.b() != null; }"
        )
        self.assertFalse(run(optional.Opt004, body, kind="test").applicable)

    def test_the_detail_names_no_value(self):
        body = wrapped(
            "",
            "  boolean f(A q9z7) { return q9z7 != null && q9z7.b() != null; }",
        )
        detail = run(optional.Opt004, body).findings[0].detail
        self.assertNotIn("q9z7", detail)


class TheOpt005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(optional.Opt005, optional.RULES)

    def test_a_file_with_no_equality_is_not_applicable(self):
        self.assertFalse(run(optional.Opt005, "class A { }").applicable)

    def test_a_get_compared_with_null_fails_at_the_receiver(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> m) { return "
            'm.get("k") != null; }',
        )
        self.assertEqual(found(optional.Opt005, body), [(6, 45)])

    def test_a_null_on_the_left_fails_at_the_null(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> m) { return null == "
            'm.get("k"); }',
        )
        self.assertEqual(found(optional.Opt005, body), [(6, 45)])

    def test_a_for_each_variable_and_a_resource_are_declarations(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Iterable<Map<String, String>> all, Map<String, String"
            "> r) throws Exception {\n"
            '    for (Map<String, String> m : all) { if (m.get("k") != null) {'
            " return true; } }\n"
            '    try (Map<String, String> q = r) { return q.get("k") == null;'
            " }\n  }",
        )
        self.assertEqual(len(found(optional.Opt005, body)), 2)

    def test_a_map_array_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> m[]) { return "
            "m.get(1) != null; }",
        )
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_lambda_parameter_with_no_type_is_not_a_map(self):
        body = wrapped(
            UTIL.format("Map") + "import java.util.function.Predicate;\n",
            '  Predicate<Map<String, String>> f = m -> m.get("k") != null;',
        )
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_get_of_a_chain_of_fields_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  Map<String, String> m;\n  boolean f(A o) { return "
            'o.m.get("k") != null; }',
        )
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_get_on_this_with_a_longer_path_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  Map<String, String> m;\n  boolean f() { return "
            'this.x.m.get("k") != null; }',
        )
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_get_on_an_undeclared_this_field_is_not_judged(self):
        body = wrapped("", '  boolean f() { return this.m.get("k") != null; }')
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_call_that_is_not_get_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> m) { return m.size() != 0; }",
        )
        self.assertEqual(found(optional.Opt005, body), [])

    def test_a_test_kind_is_not_judged(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> m) { return "
            'm.get("k") != null; }',
        )
        self.assertFalse(run(optional.Opt005, body, kind="test").applicable)

    def test_the_names_are_remembered_for_one_file_only(self):
        rule = optional.Opt005()
        first = (
            b"// java-kind: library\nimport java.util.Map;\n"
            b"class A { boolean f(Map m) { return m.get(1) != null; } }\n"
        )
        second = (
            b"// java-kind: library\nclass A { boolean f(Map m) { return m.get"
            b"(1) != null; } }\n"
        )
        one = rule.check(Source("A.java", first, parse.parse(first)))
        two = rule.check(Source("A.java", second, parse.parse(second)))
        self.assertEqual((len(one.findings), len(two.findings)), (1, 0))

    def test_the_detail_names_no_value(self):
        body = wrapped(
            UTIL.format("Map"),
            "  boolean f(Map<String, String> q9z7) { return "
            "q9z7.get(1) != null; }",
        )
        detail = run(optional.Opt005, body).findings[0].detail
        self.assertNotIn("q9z7", detail)
