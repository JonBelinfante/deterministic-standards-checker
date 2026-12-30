# python-kind: test
"""Text built from a value: constants and concatenations."""

import unittest

from javacheck import built_text, nodes
from javacheck.syntax import parse


def _expression(text):
    """Parse the initialiser of a field and give it with a spelling.

    Args:
        text: The text.

    Returns:
        The result.
    """
    data = f"class A {{ Object x = {text}; }}\n".encode()
    parsed = parse.parse(data)
    assert parsed.unit is not None, parsed.state
    found = [
        node
        for node in nodes.below(parsed.unit)
        if type(node).__name__ == "FieldDecl"
    ]

    def spelling(index):
        return parsed.tokens[index].text

    return found[0].declarators[0].initializer, spelling


def constant(text):
    """Give the constant.

    Args:
        text: The text.

    Returns:
        The result.
    """
    node, spelling = _expression(text)
    return built_text.is_constant(node, spelling)


def concatenation(text):
    """Give the concatenation.

    Args:
        text: The text.

    Returns:
        The result.
    """
    node, spelling = _expression(text)
    return built_text.is_concatenation(node, spelling)


def valued(text):
    """Give the valued.

    Args:
        text: The text.

    Returns:
        The result.
    """
    node, spelling = _expression(text)
    return built_text.has_value_operand(node, spelling)


class TheConstants(unittest.TestCase):
    def test_a_string_literal_is_one(self):
        self.assertTrue(constant('"a"'))

    def test_a_text_block_is_one(self):
        self.assertTrue(constant('"""\n  a\n  """'))

    def test_another_literal_is_not(self):
        self.assertFalse(constant("42"))

    def test_an_upper_snake_name_is_one(self):
        self.assertTrue(constant("MAX_SIZE"))

    def test_a_lower_name_is_not(self):
        self.assertFalse(constant("name"))

    def test_a_qualified_upper_snake_name_is_one(self):
        self.assertTrue(constant("Messages.GREETING"))

    def test_a_qualified_lower_name_is_not(self):
        self.assertFalse(constant("Messages.greeting"))

    def test_a_qualified_name_with_a_call_is_not(self):
        self.assertFalse(constant("Messages.get().GREETING"))

    def test_a_chain_that_ends_in_a_call_is_not(self):
        self.assertFalse(constant("Messages.GREETING.trim()"))

    def test_a_chain_on_a_call_is_not(self):
        self.assertFalse(constant("get().GREETING"))

    def test_another_expression_is_not(self):
        self.assertFalse(constant("A ? B : C"))


class TheConcatenations(unittest.TestCase):
    def test_a_plus_chain_is_one(self):
        self.assertTrue(concatenation('"a" + b'))

    def test_a_minus_chain_is_not(self):
        self.assertFalse(concatenation("a - b"))

    def test_a_name_is_not(self):
        self.assertFalse(concatenation("a"))


class TheValueOperands(unittest.TestCase):
    def test_a_name_in_a_concatenation_is_a_value(self):
        self.assertTrue(valued('"a" + name'))

    def test_a_number_is_a_value(self):
        self.assertTrue(valued('"a" + 1'))

    def test_constants_only_have_no_value(self):
        self.assertFalse(valued('"a" + B + C.D_E'))

    def test_a_difference_is_not_a_concatenation(self):
        self.assertFalse(valued("a - b"))

    def test_a_name_is_not_a_concatenation(self):
        self.assertFalse(valued("name"))
