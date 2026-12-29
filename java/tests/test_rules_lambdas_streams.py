# python-kind: test
"""Tests of the rules in rules/lambdas_streams.py."""

import unittest

from javacheck.rules import lambdas_streams
from javacheck.sources import Source
from javacheck.syntax import parse

IMPORTS = "import java.util.Arrays;\nimport java.util.stream.Stream;\n"


def tail(count):
    """Write a chain of stream calls to repeat.

    Args:
        count: How many times to repeat the part.

    Returns:
        The text of the calls.
    """
    return "".join(f".map(f{index})" for index in range(count))


def outcome(body, kind="library", imports=IMPORTS):
    """Run a rule on a file made of a header and a body.

    Args:
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        imports: The import lines.

    Returns:
        The outcome of the rule.
    """
    data = (
        f"// java-kind: {kind}\n\npackage " f"com.example;\n{imports}{body}\n"
    ).encode()
    source = Source("A.java", data, parse.parse(data))
    return lambdas_streams.Lambda005().check(source)


def found(body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(body, **kwargs).findings
    ]


def method(expression):
    """Wrap code as a method of a class.

    Args:
        expression: The expression, as text.

    Returns:
        The source of the class.
    """
    return f"class A {{\nObject m() {{\nreturn {expression};\n}}\n}}"


class TheLambda005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(lambdas_streams.Lambda005, lambdas_streams.RULES)

    def test_a_file_with_no_chain_is_not_applicable(self):
        self.assertFalse(outcome("class A { }").applicable)

    def test_six_calls_pass_and_seven_fail(self):
        self.assertEqual(found(method(f"v.stream(){tail(6)}")), [])
        self.assertEqual(found(method(f"v.stream(){tail(7)}")), [(8, 8)])

    def test_parallel_stream_is_a_source(self):
        self.assertEqual(
            found(method(f"v.parallelStream(){tail(7)}")), [(8, 8)]
        )

    def test_a_source_with_an_argument_is_not_a_source(self):
        self.assertEqual(found(method(f"v.stream(1){tail(9)}")), [])

    def test_stream_of_and_arrays_stream_are_sources(self):
        self.assertEqual(found(method(f"Stream.of(1){tail(7)}")), [(8, 8)])
        self.assertEqual(
            found(method(f"Arrays.stream(v, 0, 1){tail(7)}")), [(8, 8)]
        )

    def test_an_unqualified_stream_call_is_a_source(self):
        self.assertEqual(found(method(f"stream(){tail(7)}")), [(8, 8)])
        self.assertEqual(found(method(f"stream(){tail(6)}")), [])

    def test_an_unqualified_stream_with_an_argument_is_not_a_source(self):
        self.assertEqual(found(method(f"stream(1){tail(7)}")), [])

    def test_a_field_access_in_the_chain_is_not_a_call(self):
        self.assertEqual(found(method(f"v.stream(){tail(6)}.size")), [])

    def test_a_field_access_ends_the_chain(self):
        text = f"v.stream(){tail(3)}.size{tail(9)}"
        self.assertEqual(found(method(text)), [])

    def test_an_array_index_ends_the_chain(self):
        text = f"v.stream(){tail(3)}[0]{tail(9)}"
        self.assertEqual(found(method(text)), [])

    def test_brackets_are_transparent(self):
        text = f"(v.stream(){tail(4)}){tail(3)}"
        self.assertEqual(found(method(text)), [(8, 9)])
        text = f"((v.stream(){tail(4)})){tail(2)}"
        self.assertEqual(found(method(text)), [])

    def test_brackets_round_the_receiver_are_transparent(self):
        self.assertEqual(found(method(f"(v).stream(){tail(7)}")), [(8, 9)])
        self.assertEqual(found(method(f"(stream()){tail(7)}")), [(8, 9)])
        self.assertEqual(found(method(f"(Stream).of(1){tail(7)}")), [(8, 9)])


class TheLambda005RuleSecond(unittest.TestCase):
    def test_a_chain_in_brackets_is_judged_as_one(self):
        self.assertEqual(found(method(f"(v.stream(){tail(7)})")), [(8, 9)])
        self.assertEqual(found(method(f"(v.stream(){tail(6)}).x")), [])

    def test_the_first_source_decides(self):
        self.assertEqual(
            found(method(f"v.stream(){tail(3)}.stream(){tail(3)}")), [(8, 8)]
        )

    def test_a_source_after_a_receiver_that_is_not_a_name_is_not_stream_of(
        self,
    ):
        self.assertEqual(found(method(f"f().of(1){tail(9)}")), [])
        self.assertEqual(found(method(f"(v).of(1){tail(9)}")), [])

    def test_a_call_in_the_receiver_path_is_not_a_jdk_name(self):
        self.assertEqual(found(method(f"a.b().Stream.of(1){tail(9)}")), [])

    def test_a_stream_that_is_not_a_jdk_name_is_not_a_source(self):
        self.assertEqual(
            found(method(f"Stream.of(1){tail(9)}"), imports=""), []
        )
        other = "import com.example.util.Stream;\n"
        self.assertEqual(
            found(method(f"Stream.of(1){tail(9)}"), imports=other), []
        )

    def test_a_fully_qualified_stream_is_a_jdk_name(self):
        text = f"java.util.stream.Stream.of(1){tail(7)}"
        self.assertEqual(found(method(text), imports=""), [(6, 8)])
        text = f"com.example.Stream.of(1){tail(7)}"
        self.assertEqual(found(method(text), imports=""), [])

    def test_another_method_name_on_stream_is_not_a_source(self):
        self.assertEqual(found(method(f"Stream.concat(1){tail(9)}")), [])

    def test_a_test_file_is_not_applicable(self):
        self.assertFalse(
            outcome(method(f"v.stream(){tail(7)}"), kind="test").applicable
        )

    def test_an_application_file_is_judged(self):
        text = method(f"v.stream(){tail(7)}")
        self.assertEqual(found(text, kind="application"), [(8, 8)])

    def test_two_chains_are_two_findings(self):
        text = (
            "class A "
            f"{{\nvoid m() {{\nx(v.stream(){tail(7)}, w.stream(){tail(7)});\n"
            "}\n}"
        )
        self.assertEqual(len(found(text)), 2)

    def test_a_lambda_chain_is_judged_on_its_own(self):
        inner = f"w.stream(){tail(3)}"
        text = method(f"v.stream(){tail(3)}.map(x -> {inner})")
        self.assertEqual(found(text), [])

    def test_facts_are_made_again_for_another_file(self):
        rule = lambdas_streams.Lambda005()
        for kind in ("library", "application"):
            data = (
                f"// java-kind: {kind}\n\npackage com.example;\n"
                f"{method(f'v.stream(){tail(7)}')}\n"
            ).encode()
            source = Source("A.java", data, parse.parse(data))
            self.assertEqual(len(rule.check(source).findings), 1)

    def test_the_detail_names_no_value_of_the_file(self):
        [finding] = outcome(method(f"secret.stream(){tail(7)}")).findings
        self.assertNotIn("secret", finding.detail)
