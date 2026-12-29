# python-kind: test
"""The types a file gives to a simple name, in each declaration."""

import unittest

from javacheck import declared_types
from javacheck.syntax import parse


def _types_of(text):
    """Read the declared types of a snippet.

    Args:
        text: The snippet to wrap.

    Returns:
        The types declared for each name.
    """
    parsed = parse.parse(f"// java-kind: library\n\n{text}\n".encode())
    unit = parsed.unit
    assert unit is not None, parsed.state
    return declared_types.declared_types(
        unit, lambda index: parsed.tokens[index].text
    )


class TheDeclarations(unittest.TestCase):
    def test_a_field_gives_its_type(self):
        self.assertEqual(
            _types_of("class A { Integer a, b; }"),
            {"a": ("Integer",), "b": ("Integer",)},
        )

    def test_a_local_variable_gives_its_type(self):
        found = _types_of("class A { void m() { Long a = 1L; } }")
        self.assertEqual(found, {"a": ("Long",)})

    def test_the_brackets_after_a_name_count(self):
        found = _types_of("class A { Integer a[], b; }")
        self.assertEqual(found, {"a": ("Integer[]",), "b": ("Integer",)})

    def test_a_parameter_gives_its_type(self):
        found = _types_of("class A { void m(java.lang.Integer a) { } }")
        self.assertEqual(found, {"a": ("java.lang.Integer",)})

    def test_varargs_and_brackets_make_an_array(self):
        found = _types_of("class A { void m(Integer b[], Integer... a) { } }")
        self.assertEqual(found, {"a": ("Integer[]",), "b": ("Integer[]",)})

    def test_a_generic_type_keeps_its_arguments(self):
        found = _types_of("class A { java.util.List<Integer> a; }")
        self.assertEqual(found, {"a": ("java.util.List<Integer>",)})

    def test_a_for_variable_is_a_local_declaration(self):
        found = _types_of(
            "class A { void m() { for (Integer i = 0; ; ) { } } }"
        )
        self.assertEqual(found, {"i": ("Integer",)})

    def test_an_enhanced_for_variable_gives_its_type(self):
        found = _types_of(
            "class A { void m(int[] xs) { for (Long a : xs) { } } }"
        )
        self.assertEqual(found["a"], ("Long",))



class TheOtherDeclarations(unittest.TestCase):
    def test_a_catch_parameter_joins_its_types(self):
        found = _types_of(
            "class A { void m() { try { } catch (E | F e) { } } }"
        )
        self.assertEqual(found, {"e": ("E|F",)})

    def test_a_resource_gives_its_type(self):
        found = _types_of(
            "class A { void m() { try (Res r = open(); x) { } } }"
        )
        self.assertEqual(found, {"r": ("Res",)})

    def test_a_type_pattern_gives_its_type(self):
        found = _types_of(
            "class A { boolean m(Object o) { return o instanceof "
            "Integer i; } }"
        )
        self.assertEqual(found["i"], ("Integer",))

    def test_a_record_component_is_a_declaration(self):
        self.assertEqual(
            _types_of("record R(Integer a) { }"), {"a": ("Integer",)}
        )

    def test_a_lambda_parameter_with_no_type_has_no_text(self):
        found = _types_of("class A { Object f = (a, b) -> null; }")
        self.assertEqual((found["a"], found["b"]), (("",), ("",)))

    def test_a_lambda_parameter_with_a_type_gives_it(self):
        found = _types_of(
            "class A { Object f = (Integer a, Integer b) -> null; }"
        )
        self.assertEqual(
            (found["a"], found["b"]), (("Integer",), ("Integer",))
        )

    def test_var_has_no_text(self):
        found = _types_of("class A { void m() { var a = 1; } }")
        self.assertEqual(found, {"a": ("",)})

    def test_an_enum_constant_has_no_text(self):
        self.assertEqual(
            _types_of("enum E { A, B }"), {"A": ("",), "B": ("",)}
        )

    def test_each_declaration_of_a_name_is_kept_in_order(self):
        found = _types_of(
            "class A { Integer a; void m(int a) { } void n(Long a) { } }"
        )
        self.assertEqual(found, {"a": ("Integer", "int", "Long")})

    def test_a_file_with_no_declaration_has_none(self):
        self.assertEqual(_types_of("class A { }"), {})


TYPES = {
    "same": ("Integer", "Integer"),
    "differ": ("Integer", "Long"),
    "unwritten": ("Integer", ""),
    "only_unwritten": ("",),
}


class TheOneType(unittest.TestCase):
    def test_equal_declarations_give_their_type(self):
        self.assertEqual(
            declared_types.one_type(TYPES, "same"), "Integer"
        )

    def test_different_declarations_give_none(self):
        self.assertIsNone(declared_types.one_type(TYPES, "differ"))

    def test_a_declaration_with_no_text_gives_none(self):
        self.assertIsNone(declared_types.one_type(TYPES, "unwritten"))
        self.assertIsNone(
            declared_types.one_type(TYPES, "only_unwritten")
        )

    def test_an_undeclared_name_gives_none(self):
        self.assertIsNone(declared_types.one_type(TYPES, "missing"))
