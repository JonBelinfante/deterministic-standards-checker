# python-kind: test
"""The grammar of names, annotations and types."""

import random
import unittest

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.errors import KINDS
from javacheck.syntax.grammar_types import PRIMITIVES, TypeGrammar
from javacheck.syntax.lexer import lex


class Grammar(TypeGrammar):
    """The types grammar with the one expression it needs: a token."""

    def parse_conditional(self):
        """Parse conditional.

        Returns:
            The result.
        """
        index = self.pos
        if self.peek().kind not in ("ident", "int", "string", "keyword"):
            raise self.fail()
        self.advance()
        return tree.EmptyStatement(index, index)


def _grammar(text):
    """Give the grammar.

    Args:
        text: The text.

    Returns:
        The result.
    """
    lexed = lex(text)
    assert lexed.error is None, text
    return Grammar(lexed.tokens)


def _read(method, text, *args, **options):
    """Parse the whole text with one production, and give the node.

    Args:
        method: The method.
        text: The text.
        *args: The args.
        **options: The keywords.

    Returns:
        The result.
    """
    parser = _grammar(text)
    found = getattr(parser, method)(*args, **options)
    assert parser.pos == len(parser.tokens), (text, parser.pos)
    return found


def _refused(test, method, text, *args, kind="syntax", **options):
    """Give the refused.

    Args:
        test: The test.
        method: The method.
        text: The text.
        *args: The args.
        **options: The keywords.
        kind: The kind.
    """
    parser = _grammar(text)
    with test.assertRaises(RefusalError) as caught:
        getattr(parser, method)(*args, **options)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    test.assertEqual(caught.exception.kind, kind)


def shape(found):
    """A short text for a type, to compare with.

    Args:
        found: The found.

    Returns:
        The result.
    """
    if isinstance(found, tree.PrimitiveType):
        return f"P{found.name}"
    if isinstance(found, tree.ArrayType):
        return f"{shape(found.element)}[{found.dimensions}]"
    if isinstance(found, tree.Wildcard):
        bound = shape(found.bound) if found.bound else ""
        return f"?{found.bound_kind or ''}{bound}"
    segments = []
    for segment in found.segments:
        text = f"N{segment.name}"
        if segment.arguments is not None:
            text += (
                "<"
                + ",".join(shape(argument) for argument in segment.arguments)
                + ">"
            )
        segments.append(text)
    return ".".join(segments)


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


class Annotations(unittest.TestCase):
    def test_a_marker(self):
        found = _read("parse_annotation", "@Override")
        self.assertEqual((found.first, found.last), (0, 1))
        self.assertFalse(found.has_brackets)
        self.assertEqual(found.arguments, ())
        self.assertEqual(found.name.parts, (1,))

    def test_a_qualified_marker(self):
        found = _read("parse_annotation", "@a.b.C")
        self.assertEqual(found.name.parts, (1, 3, 5))

    def test_empty_brackets(self):
        found = _read("parse_annotation", "@A()")
        self.assertTrue(found.has_brackets)
        self.assertEqual((found.arguments, found.last), ((), 3))

    def test_a_single_value(self):
        found = _read("parse_annotation", '@A("x")')
        (argument,) = found.arguments
        self.assertIsNone(argument.name)
        self.assertEqual((argument.first, argument.last), (3, 3))

    def test_named_pairs(self):
        found = _read("parse_annotation", "@A(x = 1, y = b)")
        self.assertEqual(
            [argument.name for argument in found.arguments], [3, 7]
        )
        self.assertEqual(
            (found.arguments[0].first, found.arguments[0].last), (3, 5)
        )

    def test_a_pair_is_not_mistaken_for_a_comparison(self):
        found = _read("parse_annotation", "@A(x = 1)")
        self.assertEqual(found.arguments[0].name, 3)

    def test_an_annotation_as_a_value(self):
        found = _read("parse_annotation", "@A(@B(1))")
        self.assertIsInstance(found.arguments[0].value, tree.Annotation)

    def test_an_array_value(self):
        found = _read("parse_annotation", "@A({1, 2})")
        value = found.arguments[0].value
        self.assertIsInstance(value, tree.ElementArray)
        self.assertEqual(len(value.values), 2)

    def test_an_array_with_a_trailing_comma_and_an_empty_one(self):
        self.assertEqual(
            len(_read("parse_element_value", "{1, 2,}").values), 2
        )
        self.assertEqual(_read("parse_element_value", "{}").values, ())
        self.assertEqual(_read("parse_element_value", "{,}").values, ())

    def test_nested_arrays_and_annotations_in_an_array(self):
        found = _read("parse_element_value", "{{1}, @B}")
        self.assertIsInstance(found.values[0], tree.ElementArray)
        self.assertIsInstance(found.values[1], tree.Annotation)

    def test_the_list_stops_at_a_keyword_name_and_at_interface(self):
        parser = _grammar("@A @B(1) @interface")
        found = parser.parse_annotations()
        self.assertEqual(len(found), 2)
        self.assertEqual(parser.pos, 7)

    def test_no_annotations(self):
        self.assertEqual(_read("parse_annotations", ""), ())

    def test_refusals(self):
        for text in (
            "@",
            "@1",
            "@interface",
            "@A(",
            "@A(1",
            "@A(1,)",
            "@A(,)",
            "@A(x =)",
            "@A(x = = 1)",
            "@A({1)",
            "@A(;)",
            "A",
        ):
            with self.subTest(text=text):
                _refused(self, "parse_annotation", text)

    def test_the_element_value_refuses_a_missing_value(self):
        _refused(self, "parse_element_value", "")

    def test_sixty_four_levels_of_annotation_are_read(self):
        text = "@A(" * 64 + "1" + ")" * 64
        self.assertEqual(_read("parse_annotation", text).first, 0)

    def test_sixty_five_levels_of_annotation_are_refused(self):
        text = "@A(" * 65 + "1" + ")" * 65
        _refused(self, "parse_annotation", text, kind="nesting")

    def test_array_braces_count_as_levels(self):
        for levels, ok in ((64, True), (65, False)):
            text = "{" * levels + "}" * levels
            with self.subTest(levels=levels):
                if ok:
                    self.assertIsNotNone(_read("parse_element_value", text))
                else:
                    _refused(self, "parse_element_value", text, kind="nesting")


class Types(unittest.TestCase):
    def test_every_primitive(self):
        self.assertEqual(len(PRIMITIVES), 8)
        for word in sorted(PRIMITIVES):
            with self.subTest(word=word):
                found = _read("parse_type", word)
                self.assertIsInstance(found, tree.PrimitiveType)
                self.assertEqual(
                    (found.first, found.last, found.name), (0, 0, 0)
                )

    def test_a_class_type(self):
        found = _read("parse_type", "String")
        self.assertIsInstance(found, tree.ClassType)
        self.assertEqual(shape(found), "N0")
        self.assertIsNone(found.segments[0].arguments)

    def test_a_qualified_class_type(self):
        found = _read("parse_type", "java.util.Map")
        self.assertEqual(shape(found), "N0.N2.N4")
        self.assertEqual((found.first, found.last), (0, 4))

    def test_var_and_record_are_names_here(self):
        for word in ("var", "record", "sealed", "yield"):
            self.assertIsInstance(_read("parse_type", word), tree.ClassType)

    def test_arrays(self):
        found = _read("parse_type", "int[][]")
        self.assertIsInstance(found, tree.ArrayType)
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

    def test_annotations_on_types(self):
        found = _read("parse_type", "@A int")
        self.assertEqual((found.first, found.last, found.name), (0, 2, 2))
        self.assertEqual(len(found.annotations), 1)
        found = _read("parse_type", "java.@A Map")
        self.assertEqual(len(found.segments[1].annotations), 1)
        self.assertEqual(found.segments[1].first, 2)
        found = _read("parse_type", "A<@B C>")
        self.assertEqual(
            len(found.segments[0].arguments[0].segments[0].annotations), 1
        )

    def test_annotated_dimensions(self):
        found = _read("parse_type", "String @A [] @B []")
        self.assertEqual((found.dimensions, found.last), (2, 8))

    def test_annotations_not_before_brackets_are_left(self):
        parser = _grammar("String @A ... args")
        found = parser.parse_type()
        self.assertEqual((shape(found), parser.pos), ("N0", 1))
        self.assertEqual(parser.parse_dimensions(), (0, 0))

    def test_dimensions_alone(self):
        parser = _grammar("[][] x")
        self.assertEqual(parser.parse_dimensions(), (2, 3))
        self.assertEqual(parser.pos, 4)
        self.assertEqual(_grammar("x").parse_dimensions(), (0, -1))

    def test_a_filled_dimension_is_left(self):
        parser = _grammar("int[3]")
        found = parser.parse_type()
        self.assertIsInstance(found, tree.PrimitiveType)
        self.assertEqual(parser.pos, 1)

    def test_the_diamond_where_allowed(self):
        found = _read("parse_type", "A<>", allow_diamond=True)
        self.assertEqual(found.segments[0].arguments, ())
        found = _read("parse_reference_type", "a.B<>", allow_diamond=True)
        self.assertEqual(found.segments[1].arguments, ())

    def test_the_diamond_where_not_allowed(self):
        _refused(self, "parse_type", "A<>")
        _refused(self, "parse_type", "A<B<>>", allow_diamond=True)

    def test_refusals(self):
        for text in (
            "",
            "<",
            "A<",
            "A<B",
            "A<B,>",
            "A<,B>",
            "A<int>",
            "A<void>",
            "A<? extends>",
            "A<? extends int>",
            "A<? int>",
            "A<B<C>",
            "A..B",
            "A.",
            "A.1",
            "int.",
            "[]",
            "1",
            "void",
            "A<>>",
            "A<? super ? >",
            "A<?, >",
            "int[",
            "A[",
            "A<B extends C>",
        ):
            with self.subTest(text=text):
                _refused(self, "parse_type", text)

    def test_reference_type_refuses_a_bare_primitive(self):
        _refused(self, "parse_reference_type", "int")
        self.assertIsInstance(
            _read("parse_reference_type", "int[]"), tree.ArrayType
        )
        self.assertIsInstance(
            _read("parse_reference_type", "A"), tree.ClassType
        )

    def test_result_type(self):
        found = _read("parse_result_type", "void")
        self.assertIsInstance(found, tree.PrimitiveType)
        self.assertEqual(found.name, 0)
        self.assertEqual(_read("parse_result_type", "@A void").first, 0)
        self.assertEqual(shape(_read("parse_result_type", "int[]")), "P0[1]")
        self.assertEqual(shape(_read("parse_result_type", "A<B>")), "N0<N2>")
        _refused(self, "parse_result_type", "void[]")
        _refused(self, "parse_result_type", "")

    def test_class_type_has_no_brackets_and_no_primitive(self):
        self.assertEqual(
            shape(_read("parse_class_type", "A.B<C>")), "N0.N2<N4>"
        )
        _refused(self, "parse_class_type", "A[]")
        _refused(self, "parse_class_type", "int")

    def test_class_type_list(self):
        found = _read("parse_class_type_list", "A, b.C<D>, @X E")
        self.assertEqual(len(found), 3)
        _refused(self, "parse_class_type_list", "A,")
        _refused(self, "parse_class_type_list", "")

    def test_type_arguments_for_a_call(self):
        parser = _grammar("<A, B<C>> m")
        found = parser.parse_type_arguments()
        self.assertEqual([shape(item) for item in found], ["N1", "N3<N5>"])
        self.assertEqual(parser.pos, 8)
        _refused(self, "parse_type_arguments", "<>")
        self.assertEqual(
            _read("parse_type_arguments", "<>", allow_diamond=True), ()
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


class Nesting(unittest.TestCase):
    @staticmethod
    def generic(levels):
        return "A<" * levels + "B" + ">" * levels

    def test_sixty_four_levels_of_generics_are_read(self):
        found = _read("parse_type", self.generic(64))
        self.assertEqual(found.last, 64 * 3)

    def test_sixty_five_levels_of_generics_are_refused(self):
        _refused(self, "parse_type", self.generic(65), kind="nesting")

    def test_the_levels_are_the_same_in_type_parameters(self):
        text = "<T extends " + self.generic(62) + ">"
        self.assertEqual(len(_read("parse_type_parameters", text)), 1)
        _refused(
            self,
            "parse_type_parameters",
            "<T extends " + self.generic(64) + ">",
            kind="nesting",
        )

    def test_levels_open_beside_each_other_are_not_added(self):
        text = "A<" + ", ".join(self.generic(63) for _ in range(5)) + ">"
        self.assertEqual(
            len(_read("parse_type", text).segments[0].arguments), 5
        )

    def test_speculation_keeps_the_refusal_of_nesting(self):
        parser = _grammar(self.generic(65))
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
                    getattr(parser, method)()
                except RefusalError as refusal:
                    self.assertIn(refusal.kind, KINDS)
                self.assertLessEqual(parser.pos, len(parser.tokens))
                self.assertEqual(parser.depth, 0)
