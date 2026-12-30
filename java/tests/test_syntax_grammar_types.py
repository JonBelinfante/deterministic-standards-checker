# python-kind: test
"""The grammar of names and types."""

import unittest

from javacheck.syntax import tree_stmts, tree_types
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_types import PRIMITIVES, TypeGrammar
from javacheck.syntax.lexer import lex


class Grammar(TypeGrammar):
    """The types grammar with the one expression it needs: a token."""

    def parse_conditional(self):
        """Read one token as an expression.

        Returns:
            An empty statement that stands for the expression.

        Raises:
            RefusalError: When the token is not a name, a number, a
                string or a keyword.
        """
        index = self.pos
        if self.peek().kind not in ("ident", "int", "string", "keyword"):
            raise _refusal(self)
        self.advance()
        return tree_stmts.EmptyStatement(index, index)


PRODUCTIONS = {
    "parse_annotation": Grammar.parse_annotation,
    "parse_annotations": Grammar.parse_annotations,
    "parse_class_type": Grammar.parse_class_type,
    "parse_class_type_list": Grammar.parse_class_type_list,
    "parse_dimensions": Grammar.parse_dimensions,
    "parse_element_value": Grammar.parse_element_value,
    "parse_qualified_name": Grammar.parse_qualified_name,
    "parse_reference_type": Grammar.parse_reference_type,
    "parse_result_type": Grammar.parse_result_type,
    "parse_type": Grammar.parse_type,
    "parse_type_arguments": Grammar.parse_type_arguments,
    "parse_type_parameters": Grammar.parse_type_parameters,
}


def _refusal(parser):
    # The refusal that a parser makes at its place, ready to raise.
    return parser.fail()


def _grammar(text):
    # Lex a valid text and give a grammar for it; a text that does not
    # lex is a mistake in the test, so it raises AssertionError.
    lexed = lex(text)
    if lexed.error is not None:
        raise AssertionError(text)
    return Grammar(lexed.tokens)


def _read(method, text, *args, **options):
    # Parse the whole text with the production `method` and give the
    # node; text left over is a mistake in the test, so it raises
    # AssertionError.
    parser = _grammar(text)
    found = PRODUCTIONS[method](parser, *args, **options)
    if parser.pos != len(parser.tokens):
        raise AssertionError((text, parser.pos))
    return found


def _refused(test, method, text, *args, kind="syntax", **options):
    # Check that the production `method` refuses the text with a refusal
    # of this `kind`; `test` is the test case that reports a difference.
    parser = _grammar(text)
    with test.assertRaises(RefusalError) as caught:
        PRODUCTIONS[method](parser, *args, **options)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    test.assertEqual(caught.exception.kind, kind)


def shape(found):
    """A short text for a type, to compare with.

    Args:
        found: The type node.

    Returns:
        A text such as `Pint[1]` or `NA<NB>` that tells the type apart.
    """
    if isinstance(found, tree_types.PrimitiveType):
        return f"P{found.name}"
    if isinstance(found, tree_types.ArrayType):
        return f"{shape(found.element)}[{found.dimensions}]"
    if isinstance(found, tree_types.Wildcard):
        return _wildcard_shape(found)
    return ".".join(_segment_shape(segment) for segment in found.segments)


def _wildcard_shape(found):
    # The short text of a wildcard: its kind of bound and the bound.
    bound = shape(found.bound) if found.bound else ""
    return f"?{found.bound_kind or ''}{bound}"


def _segment_shape(segment):
    # The short text of one name of a type, with its arguments if any.
    if segment.arguments is None:
        return f"N{segment.name}"
    arguments = ",".join(shape(argument) for argument in segment.arguments)
    return f"N{segment.name}<{arguments}>"


class Names(unittest.TestCase):
    def test_one_name(self):
        found = _read("parse_qualified_name", "a")
        self.assertEqual((found.parts, found.first, found.last), ((0,), 0, 0))

    def test_a_dotted_name(self):
        found = _read("parse_qualified_name", "java.util.List")
        self.assertEqual(found.parts, (0, 2, 4))
        self.assertEqual((found.first, found.last), (0, 4))

    def test_a_dot_before_a_keyword_is_left(self):
        parser = _grammar("a.b.class")
        self.assertEqual(parser.parse_qualified_name().parts, (0, 2))
        self.assertEqual(parser.pos, 3)

    def test_refusals(self):
        for text in ("", "1", "class", "_", ".a"):
            with self.subTest(text=text):
                _refused(self, "parse_qualified_name", text)

    def test_a_trailing_dot_is_left_unread(self):
        _refused(self, "parse_qualified_name", "a.")


class Types(unittest.TestCase):
    def test_every_primitive(self):
        self.assertEqual(len(PRIMITIVES), 8)
        for word in sorted(PRIMITIVES):
            with self.subTest(word=word):
                found = _read("parse_type", word)
                self.assertIsInstance(found, tree_types.PrimitiveType)
                self.assertEqual(
                    (found.first, found.last, found.name), (0, 0, 0)
                )

    def test_a_class_type(self):
        found = _read("parse_type", "String")
        self.assertIsInstance(found, tree_types.ClassType)
        self.assertEqual(shape(found), "N0")
        self.assertIsNone(found.segments[0].arguments)

    def test_a_qualified_class_type(self):
        found = _read("parse_type", "java.util.Map")
        self.assertEqual(shape(found), "N0.N2.N4")
        self.assertEqual((found.first, found.last), (0, 4))

    def test_var_and_record_are_names_here(self):
        for word in ("var", "record", "sealed", "yield"):
            self.assertIsInstance(
                _read("parse_type", word), tree_types.ClassType
            )

    def test_arrays(self):
        found = _read("parse_type", "int[][]")
        self.assertIsInstance(found, tree_types.ArrayType)
        self.assertEqual(
            (found.dimensions, found.first, found.last), (2, 0, 4)
        )
        self.assertEqual(shape(_read("parse_type", "String[]")), "N0[1]")

    def test_an_array_of_generics(self):
        self.assertEqual(shape(_read("parse_type", "List<A>[]")), "N0<N2>[1]")

    def test_generic_arguments(self):
        found = _read("parse_type", "Map<String, List<Integer>>")
        self.assertEqual(shape(found), "N0<N2,N4<N6>>")
        self.assertEqual(found.last, 8)

    def test_a_generic_inside_a_qualified_type(self):
        self.assertEqual(
            shape(_read("parse_type", "A<B>.C<D>")), "N0<N2>.N5<N7>"
        )

    def test_wildcards(self):
        self.assertEqual(shape(_read("parse_type", "A<?>")), "N0<?>")
        self.assertEqual(
            shape(_read("parse_type", "A<? extends B>")), "N0<?extendsN4>"
        )
        self.assertEqual(
            shape(_read("parse_type", "A<? super B[]>")), "N0<?superN4[1]>"
        )

    def test_a_wildcard_has_its_span_and_annotations(self):
        found = (
            _read("parse_type", "A<@X ? extends B>").segments[0].arguments[0]
        )
        self.assertEqual((found.first, found.last), (2, 6))
        self.assertEqual(len(found.annotations), 1)
        self.assertEqual(found.bound_kind, "extends")


class ClosingBrackets(unittest.TestCase):
    def test_an_array_of_primitives_may_be_an_argument(self):
        self.assertEqual(shape(_read("parse_type", "A<int[]>")), "N0<P2[1]>")

    def test_two_closing_brackets_close_two_lists(self):
        parser = _grammar("A<B<C>>")
        self.assertTrue(parser.peek(5).adjacent)
        self.assertEqual(shape(parser.parse_type()), "N0<N2<N4>>")
        self.assertEqual(parser.pos, 7)

    def test_three_closing_brackets_close_three_lists(self):
        parser = _grammar("A<B<C<D>>> x")
        self.assertEqual(shape(parser.parse_type()), "N0<N2<N4<N6>>>")
        self.assertEqual(parser.pos, 10)

    def test_spaced_closing_brackets_close_the_same_lists(self):
        self.assertEqual(shape(_read("parse_type", "A<B<C> >")), "N0<N2<N4>>")

    def test_a_type_stops_before_a_greater_than_that_is_not_its_own(self):
        parser = _grammar("A<B> > c")
        parser.parse_type()
        self.assertEqual(parser.pos, 4)

    def test_a_shift_assignment_is_not_a_closing_bracket(self):
        _refused(self, "parse_type", "A<B<C>>= x")
        _refused(self, "parse_type", "A<B>=")

    def test_a_type_before_a_comparison_stops_at_the_name(self):
        parser = _grammar("a < b")
        self.assertIsNone(parser.speculate("t", parser.parse_type))
        self.assertEqual(parser.pos, 0)
