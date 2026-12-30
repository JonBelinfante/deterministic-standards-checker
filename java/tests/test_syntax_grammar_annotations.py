# python-kind: test
"""The grammar of annotations: values, lists, refusals and limits."""

import unittest

from javacheck.syntax import tree_types
from tests.test_syntax_grammar_types import _grammar, _read, _refused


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
        self.assertIsInstance(found.arguments[0].value, tree_types.Annotation)

    def test_an_array_value(self):
        found = _read("parse_annotation", "@A({1, 2})")
        value = found.arguments[0].value
        self.assertIsInstance(value, tree_types.ElementArray)
        self.assertEqual(len(value.values), 2)

    def test_an_array_with_a_trailing_comma_and_an_empty_one(self):
        self.assertEqual(
            len(_read("parse_element_value", "{1, 2,}").values), 2
        )
        self.assertEqual(_read("parse_element_value", "{}").values, ())
        self.assertEqual(_read("parse_element_value", "{,}").values, ())

    def test_nested_arrays_and_annotations_in_an_array(self):
        found = _read("parse_element_value", "{{1}, @B}")
        self.assertIsInstance(found.values[0], tree_types.ElementArray)
        self.assertIsInstance(found.values[1], tree_types.Annotation)


class AnnotationLimits(unittest.TestCase):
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
