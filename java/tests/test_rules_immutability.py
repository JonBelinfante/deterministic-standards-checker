# python-kind: test
"""Tests of the rules in immutability.py and immutability_types.py."""

import unittest

from javacheck.rules import immutability, immutability_types
from javacheck.sources import Source
from javacheck.syntax import parse

UTIL = "import java.util.{};\n"


def run(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode(
        "utf-8"
    )
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return [
        (finding.line, finding.column)
        for finding in run(rule, body, **kwargs).findings
    ]


class TheImm001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability.Imm001, immutability.RULES)

    def test_a_private_initialised_field_fails_at_its_name(self):
        body = "class A {\n  private int count = 0;\n}"
        self.assertEqual(found(immutability.Imm001, body), [(5, 15)])

    def test_a_field_set_in_a_constructor_fails(self):
        body = "class A {\n  private int n;\n  A() { this.n = 1; }\n}"
        self.assertEqual(found(immutability.Imm001, body), [(5, 15)])

    def test_a_step_in_a_method_exempts_the_field(self):
        body = "class A {\n  private int n = 0;\n  void m() { n--; --n; }\n}"
        self.assertEqual(found(immutability.Imm001, body), [])

    def test_a_plus_sign_is_not_a_step(self):
        body = "class A {\n  private int n = 0;\n  int m() { return +n; }\n}"
        self.assertEqual(len(found(immutability.Imm001, body)), 1)

    def test_an_array_element_assignment_is_not_a_change_of_the_name(self):
        body = (
            "class A {\n  private int[] n = new int[1];\n  void m() { "
            "n[0] = 1; }\n}"
        )
        self.assertEqual(len(found(immutability.Imm001, body)), 1)

    def test_a_call_result_assignment_target_is_not_a_name(self):
        body = (
            "class A {\n  private int n = 0;\n  void m() { f().x = 1; "
            "g()[0]++; }\n}"
        )
        self.assertEqual(len(found(immutability.Imm001, body)), 1)

    def test_a_field_of_an_interface_is_not_judged(self):
        self.assertEqual(
            found(immutability.Imm001, "interface A {\n  int N = 1;\n}"), []
        )

    def test_a_step_in_a_method_of_a_local_class_exempts(self):
        body = (
            "class A {\n  private int n = 0;\n"
            "  void m() { class L { void k() { n++; } } }\n}"
        )
        self.assertEqual(found(immutability.Imm001, body), [])

    def test_a_set_inside_an_enum_constant_argument_exempts(self):
        body = "enum A {\n  X(n++);\n  private int n = 0;\n  A(int v) { }\n}"
        self.assertEqual(found(immutability.Imm001, body), [])

    def test_a_constructor_of_another_class_does_not_count(self):
        body = (
            "class A {\n  private int n;\n  class B {\n    B() { n = "
            "1; }\n  }\n}"
        )
        self.assertEqual(found(immutability.Imm001, body), [])

    def test_a_test_file_is_not_applicable(self):
        body = "class A {\n  private int n = 0;\n}"
        self.assertFalse(
            run(immutability.Imm001, body, kind="test").applicable
        )

    def test_the_detail_names_no_value(self):
        body = "class A {\n  private int secret = 7;\n}"
        detail = run(immutability.Imm001, body).findings[0].detail
        self.assertNotIn("secret", detail)


class TheImm002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability.Imm002, immutability.RULES)

    def test_a_public_field_fails_at_its_name(self):
        self.assertEqual(
            found(immutability.Imm002, "class A {\n  public int n;\n}"),
            [(5, 14)],
        )

    def test_an_annotation_exempts_it(self):
        body = "class A {\n  @Deprecated public int n;\n}"
        self.assertEqual(found(immutability.Imm002, body), [])

    def test_an_interface_field_is_final(self):
        body = "interface A {\n  public int n = 1;\n}"
        self.assertEqual(found(immutability.Imm002, body), [])

    def test_a_package_field_is_not_judged(self):
        self.assertEqual(
            found(immutability.Imm002, "class A {\n  int n;\n}"), []
        )


class TheImm003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability.Imm003, immutability.RULES)

    def test_a_static_field_fails_even_with_an_annotation(self):
        body = "class A {\n  @Deprecated static int n;\n}"
        self.assertEqual(found(immutability.Imm003, body), [(5, 26)])

    def test_a_static_final_field_passes(self):
        body = "class A {\n  static final int N = 1;\n}"
        self.assertEqual(found(immutability.Imm003, body), [])

    def test_an_interface_field_passes(self):
        self.assertEqual(
            found(immutability.Imm003, "interface A {\n  int N = 1;\n}"), []
        )


class TheImm004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability.Imm004, immutability.RULES)

    def test_a_new_imported_collection_fails_at_the_name(self):
        body = UTIL.format("ArrayList") + (
            "class A {\n  static final ArrayList<String> L = new "
            "ArrayList<>();\n}"
        )
        self.assertEqual(found(immutability.Imm004, body), [(6, 34)])

    def test_a_qualified_name_fails(self):
        body = (
            "class A {\n  static final Object L = new "
            "java.util.ArrayList<>();\n}"
        )
        self.assertEqual(len(found(immutability.Imm004, body)), 1)

    def test_an_interface_field_fails(self):
        body = (
            UTIL.format("HashMap")
            + "interface A {\n  Object L = new HashMap<>();\n}"
        )
        self.assertEqual(len(found(immutability.Imm004, body)), 1)

    def test_a_field_with_no_initialiser_passes(self):
        body = "class A {\n  static final Object L;\n  static { L = null; }\n}"
        self.assertEqual(found(immutability.Imm004, body), [])

    def test_a_type_of_a_name_that_is_not_a_class_passes(self):
        body = "class A {\n  static final Object L = new int[1];\n}"
        self.assertEqual(found(immutability.Imm004, body), [])

    def test_an_unimported_name_passes(self):
        body = "class A {\n  static final Object L = new ArrayList<>();\n}"
        self.assertEqual(found(immutability.Imm004, body), [])

    def test_a_non_static_field_passes(self):
        body = (
            UTIL.format("ArrayList")
            + "class A {\n  final Object L = new ArrayList<>();\n}"
        )
        self.assertEqual(found(immutability.Imm004, body), [])

    def test_a_priority_queue_is_not_judged(self):
        body = UTIL.format("PriorityQueue") + (
            "class A {\n  static final Object L = new PriorityQueue<>();\n}"
        )
        self.assertEqual(found(immutability.Imm004, body), [])

    def test_an_array_deque_is_judged(self):
        body = UTIL.format("ArrayDeque") + (
            "class A {\n  static final Object L = new ArrayDeque<>();\n}"
        )
        self.assertEqual(len(found(immutability.Imm004, body)), 1)


class TheImm005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability_types.Imm005, immutability_types.RULES)

    def test_returning_a_list_field_fails_at_return(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  List<String> xs() {\n    return xs;\n  }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [(8, 5)])

    def test_this_field_fails(self):
        body = UTIL.format("Set") + (
            "class A {\n  private Set<String> xs;\n"
            "  public Set<String> xs() { return this.xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_local_of_the_same_name_passes(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  List<String> m() {\n    List<String> xs = null;\n    return xs;"
            "\n  }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_this_field_is_not_hidden_by_a_local(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  List<String> m(List<String> xs) {\n    return this.xs;\n  }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_private_method_passes(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  private List<String> m() { return xs; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_an_abstract_method_passes(self):
        body = UTIL.format("List") + "interface A {\n  List<String> m();\n}"
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_return_with_no_value_passes(self):
        body = "class A {\n  void m() { return; }\n}"
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_an_array_return_type_passes(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String>[] xs;\n  "
            "List<String>[] m() { return xs; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_field_set_to_a_factory_passes(self):
        body = UTIL.format("List") + (
            "class A {\n  private final List<String> xs = List.of();\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_qualified_factory_passes(self):
        body = UTIL.format("Map") + (
            "class A {\n  private final Map<String, String> xs = java.util.Map"
            ".ofEntries();\n"
            "  Map<String, String> m() { return xs; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])


class TheImm005RuleSecond(unittest.TestCase):
    def test_a_factory_of_a_method_call_chain_fails(self):
        body = UTIL.format("List") + (
            "class A {\n  private final List<String> xs = a().List.of();\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_list_ofentries_is_not_a_factory(self):
        body = UTIL.format("List") + (
            "class A {\n  private final List<String> xs = List.ofEntries();\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_field_set_to_a_non_call_in_a_constructor_fails(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n  A(List<String> p) { this"
            ".xs = p; }\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_field_set_to_a_field_access_in_a_constructor_fails(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n  A(B p) { this.xs = p.ite"
            "ms; }\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_copy_in_a_constructor_passes(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  A(List<String> p) { this.xs = List.copyOf(p); xs = copy(p); }\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_bare_name_of_a_parameter_is_not_the_field(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  A(List<String> xs) { xs = List.of(); }\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_compound_assignment_or_other_target_does_not_exempt(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  A(A o) { o.xs = List.of(); xs += 1; xs[0] = null; }\n"
            "  List<String> m() { return xs; }\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm005, body)), 1)

    def test_a_lambda_return_is_not_counted(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  Object m() {\n    Object o = (java.util.function.Supplier<List<"
            "String>>) () -> {\n"
            "      return xs;\n    };\n    return o;\n  }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_for_each_or_catch_variable_hides_the_field(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  List<String> m() {\n    for (List<String> xs : all) {\n      re"
            "turn xs;\n    }\n"
            "    return null;\n  }\n"
            "  List<String> k() {\n    try { f(); } catch (RuntimeException xs"
            ") { return xs; }\n"
            "    return null;\n  }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_pattern_variable_hides_the_field(self):
        body = UTIL.format("List") + (
            "class A {\n  private List<String> xs;\n"
            "  List<String> m(Object o) {\n    if (o instanceof List<?> xs) { "
            "return null; }\n"
            "    return xs;\n  }\n}"
        )
        self.assertEqual(found(immutability_types.Imm005, body), [])

    def test_a_test_file_is_not_applicable(self):
        body = "class A {\n  void m() { }\n}"
        self.assertFalse(
            run(immutability_types.Imm005, body, kind="test").applicable
        )


class TheImm006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(immutability_types.Imm006, immutability_types.RULES)

    def test_a_field_fails_at_the_type(self):
        body = (
            UTIL.format("Optional")
            + "class A {\n  private Optional<String> o;\n}"
        )
        self.assertEqual(found(immutability_types.Imm006, body), [(6, 11)])

    def test_a_parameter_of_a_method_and_a_constructor_fail(self):
        body = UTIL.format("OptionalInt") + (
            "class A {\n  A(OptionalInt a) { }\n  void m(OptionalInt b) { }\n}"
        )
        self.assertEqual(
            found(immutability_types.Imm006, body), [(6, 5), (7, 10)]
        )

    def test_a_record_component_fails(self):
        body = UTIL.format("OptionalLong") + "record A(OptionalLong a) { }"
        self.assertEqual(len(found(immutability_types.Imm006, body)), 1)

    def test_an_array_is_judged_by_its_element(self):
        body = (
            UTIL.format("Optional") + "class A {\n  Optional<String>[] a;\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm006, body)), 1)

    def test_a_declaration_of_two_names_is_one_finding(self):
        body = (
            UTIL.format("Optional") + "class A {\n  Optional<String> a, b;\n}"
        )
        self.assertEqual(len(found(immutability_types.Imm006, body)), 1)

    def test_a_qualified_name_fails_at_its_first_part(self):
        body = "class A {\n  java.util.Optional<String> a;\n}"
        self.assertEqual(found(immutability_types.Imm006, body), [(5, 3)])

    def test_a_return_type_and_a_local_pass(self):
        body = UTIL.format("Optional") + (
            "class A {\n  Optional<String> m() { Optional<String> "
            "x = null; return x; }\n}"
        )
        self.assertEqual(found(immutability_types.Imm006, body), [])

    def test_a_lambda_parameter_and_a_type_argument_pass(self):
        body = UTIL.format("Optional") + (
            "class A {\n  java.util.List<Optional<String>> a;\n"
            "  Object f = (java.util.function.Consumer<Object>) (Optional<Stri"
            "ng> s) -> { };\n}"
        )
        self.assertEqual(found(immutability_types.Imm006, body), [])

    def test_a_primitive_parameter_passes(self):
        body = "class A {\n  void m(int a) { }\n}"
        self.assertEqual(found(immutability_types.Imm006, body), [])

    def test_a_declared_class_of_the_name_passes(self):
        body = (
            UTIL.format("Optional")
            + "class A {\n  Optional a;\n  class Optional { }\n}"
        )
        self.assertEqual(found(immutability_types.Imm006, body), [])
