# python-kind: test
"""The grammar of types: dimensions, annotations and entry points."""

import unittest

from javacheck.syntax import tree_types
from tests.test_syntax_grammar_types import _grammar, _read, _refused, shape


class Dimensions(unittest.TestCase):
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
        self.assertIsInstance(found, tree_types.PrimitiveType)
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


class EntryPoints(unittest.TestCase):
    def test_reference_type_refuses_a_bare_primitive(self):
        _refused(self, "parse_reference_type", "int")
        self.assertIsInstance(
            _read("parse_reference_type", "int[]"), tree_types.ArrayType
        )
        self.assertIsInstance(
            _read("parse_reference_type", "A"), tree_types.ClassType
        )

    def test_result_type(self):
        found = _read("parse_result_type", "void")
        self.assertIsInstance(found, tree_types.PrimitiveType)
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
