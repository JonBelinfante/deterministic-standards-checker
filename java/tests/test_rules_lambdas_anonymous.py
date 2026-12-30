# python-kind: test
"""The tests of the lambda rule LAMBDA-002."""

import unittest

from javacheck.rules import lambdas
from tests.test_rules_lambdas import found, outcome


class _TheLambda002RuleSetup(unittest.TestCase):
    """The helpers shared by the tests of TheLambda002Rule."""

    def wrap(self, lambda_text, extra=""):
        return (
            "class A "
            f"{{\n{extra}\nObject m() {{\nreturn {lambda_text};\n}}\n}}"
        )


class TheLambda002Rule(_TheLambda002RuleSetup):
    """The first part of the tests of TheLambda002Rule."""

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(lambdas.Lambda002, lambdas.RULES)

    def test_a_file_with_no_lambda_is_not_applicable(self):
        self.assertFalse(outcome(lambdas.Lambda002, "class A { }").applicable)

    def test_a_call_on_a_type_is_reported_at_the_first_token(self):
        body = self.wrap(
            "(Function<String, Integer>) x -> Integer.parseInt(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [(9, 36)])

    def test_this_receiver_is_a_look_alike_and_is_not_judged(self):
        body = self.wrap("(Function<String, String>) x -> this.check(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_an_overloaded_name_is_not_judged_whatever_the_form(self):
        extra = "int p(int a) { return a; }\nint p(long a) { return 0; }"
        plain = self.wrap("(Function<Integer, Integer>) x -> p(x)", extra)
        typed = self.wrap("(Function<Integer, Integer>) x -> A.p(x)", extra)
        self.assertEqual(found(lambdas.Lambda002, plain), [])
        self.assertEqual(found(lambdas.Lambda002, typed), [])

    def test_a_constructor_declared_twice_does_not_exempt_a_creation(self):
        extra = "A(int a) { }\nA(long a) { }"
        body = self.wrap("(Function<Integer, A>) x -> new A(x)", extra)
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_creation_of_an_inner_class_through_an_outer_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> this.new Inner(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_call_with_two_links_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Type.sub.run(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_lambda_in_brackets_is_judged_at_its_own_token(self):
        body = self.wrap(
            "((Function<String, Integer>) (x) -> Integer.parseInt(x))"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [(9, 37)])

    def test_a_block_body_is_not_an_expression_lambda(self):
        body = self.wrap(
            "(Function<String, Integer>) x -> { return Integer.parseInt(x); }"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_receiver_that_is_a_field_is_not_a_type(self):
        body = self.wrap(
            "(Function<String, Object>) x -> System.out.println(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])


class TheLambda002RuleSecond(_TheLambda002RuleSetup):
    """The second part of the tests of TheLambda002Rule."""

    def test_a_qualified_type_receiver_is_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Outer.Inner.make(x)")
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_qualified_type_in_a_creation_is_judged(self):
        body = self.wrap("(Function<String, Object>) x -> new Outer.Inner(x)")
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_lower_case_first_name_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> pkg.Inner.make(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_different_number_of_arguments_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Type.make(x, x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_creation_with_a_class_body_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> new Item(x) { }")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_body_that_is_not_a_call_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> x")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_an_unqualified_call_of_a_method_declared_once_is_judged(self):
        extra = "int p(int a) { return a; }"
        body = self.wrap("(Function<Integer, Integer>) x -> p(x)", extra)
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_call_in_the_middle_of_the_chain_is_not_judged(self):
        body = self.wrap(
            "(Function<String, Object>) x -> Type.make().Inner.use(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_creation_of_a_type_that_starts_in_lower_case_is_not_judged(
        self,
    ):
        for name in ("java.util.ArrayList<>", "box"):
            body = self.wrap(f"(Function<String, Object>) x -> new {name}(x)")
            self.assertEqual(found(lambdas.Lambda002, body), [], name)

    def test_a_creation_through_an_object_is_not_judged(self):
        for outer in ("Outer", "holder"):
            body = self.wrap(
                f"(Function<String, Object>) x -> {outer}.new Inner(x)"
            )
            self.assertEqual(found(lambdas.Lambda002, body), [], outer)
