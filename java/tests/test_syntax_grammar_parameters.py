# python-kind: test
"""The grammar of type parameters, nesting and random input."""

import random
import unittest

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex
from tests.test_syntax_grammar_types import (
    PRODUCTIONS,
    Grammar,
    _grammar,
    _read,
    _refused,
    shape,
)


class Parameters(unittest.TestCase):
    def test_one_parameter(self):
        (found,) = _read("parse_type_parameters", "<T>")
        self.assertEqual(
            (found.name, found.bounds, found.first, found.last), (1, (), 1, 1)
        )

    def test_several_with_bounds(self):
        found = _read("parse_type_parameters", "<K extends A & b.B<C>, V>")
        self.assertEqual(len(found), 2)
        self.assertEqual(len(found[0].bounds), 2)
        self.assertEqual(shape(found[0].bounds[1]), "N5.N7<N9>")
        self.assertEqual((found[0].first, found[0].last), (1, 10))

    def test_annotations_on_a_parameter(self):
        (found,) = _read("parse_type_parameters", "<@A T>")
        self.assertEqual(
            (len(found.annotations), found.first, found.name), (1, 1, 3)
        )

    def test_a_bound_may_be_another_parameter_and_closes_with_two_brackets(
        self,
    ):
        parser = _grammar("<T extends List<T>> x")
        found = parser.parse_type_parameters()
        self.assertEqual(shape(found[0].bounds[0]), "N3<N5>")
        self.assertEqual(parser.pos, 8)

    def test_refusals(self):
        for text in (
            "",
            "<",
            "<>",
            "<T",
            "<T,>",
            "<,T>",
            "<1>",
            "<T extends>",
            "<T extends int>",
            "<T extends A[]>",
            "<T extends A &>",
            "<T super A>",
            "<T & A>",
            "<? extends A>",
            "T",
        ):
            with self.subTest(text=text):
                _refused(self, "parse_type_parameters", text)


def generic(levels):
    """A type with its argument nested this many levels.

    Args:
        levels: The number of levels of angle brackets.

    Returns:
        The Java text, such as `A<A<B>>`.
    """
    return "A<" * levels + "B" + ">" * levels


class Nesting(unittest.TestCase):
    def test_sixty_four_levels_of_generics_are_read(self):
        found = _read("parse_type", generic(64))
        self.assertEqual(found.last, 64 * 3)

    def test_sixty_five_levels_of_generics_are_refused(self):
        _refused(self, "parse_type", generic(65), kind="nesting")

    def test_the_levels_are_the_same_in_type_parameters(self):
        text = "<T extends " + generic(62) + ">"
        self.assertEqual(len(_read("parse_type_parameters", text)), 1)
        _refused(
            self,
            "parse_type_parameters",
            "<T extends " + generic(64) + ">",
            kind="nesting",
        )

    def test_levels_open_beside_each_other_are_not_added(self):
        text = "A<" + ", ".join(generic(63) for _ in range(5)) + ">"
        self.assertEqual(
            len(_read("parse_type", text).segments[0].arguments), 5
        )

    def test_speculation_keeps_the_refusal_of_nesting(self):
        parser = _grammar(generic(65))
        with self.assertRaises(RefusalError) as caught:
            parser.speculate("t", parser.parse_type)
        self.assertEqual(caught.exception.kind, "nesting")


class AnyInput(unittest.TestCase):
    WORDS = (
        "A",
        "b",
        "int",
        "void",
        "<",
        ">",
        "[",
        "]",
        ",",
        ".",
        "&",
        "?",
        "extends",
        "super",
        "@",
        "(",
        ")",
        "{",
        "}",
        "=",
        "1",
        "...",
        "class",
    )

    def test_random_input_gives_a_node_or_a_named_refusal(self):
        rng = random.Random(20261223)
        methods = (
            "parse_type",
            "parse_reference_type",
            "parse_result_type",
            "parse_class_type_list",
            "parse_type_parameters",
            "parse_type_arguments",
            "parse_annotations",
            "parse_annotation",
            "parse_dimensions",
            "parse_qualified_name",
            "parse_element_value",
        )
        for _ in range(1500):
            text = " ".join(
                rng.choice(self.WORDS) for _ in range(rng.randint(0, 9))
            )
            lexed = lex(text)
            for method in methods:
                parser = Grammar(lexed.tokens)
                try:
                    PRODUCTIONS[method](parser)
                except RefusalError as refusal:
                    self.assertIn(refusal.kind, KINDS)
                self.assertLessEqual(parser.pos, len(parser.tokens))
                self.assertEqual(parser.depth, 0)
