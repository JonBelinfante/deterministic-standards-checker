# python-kind: test
"""What the labels of a switch name: a default or enum constants."""

import unittest

from javacheck import nodes, switch_labels
from javacheck.syntax import parse, tree_decls, tree_stmts

ENUM = "enum Color { RED, GREEN, BLUE }\n"


def read(body):
    """Parse a method body after an enum and give the file's parts.

    Args:
        body: The statements of the method.

    Returns:
        The enum, the first switch and the spelling function.
    """
    text = f"{ENUM}class A {{ void m(Color c, String s) {{\n{body}\n}} }}\n"
    parsed = parse.parse(f"// java-kind: library\n\n{text}".encode())
    below = list(nodes.below(parsed.unit))
    enum = next(
        item for item in below if isinstance(item, tree_decls.EnumDecl)
    )
    switch = next(
        item
        for item in below
        if isinstance(
            item, (tree_stmts.SwitchStatement, tree_stmts.SwitchExpression)
        )
    )
    return enum, switch, spelling_of(parsed)


def spelling_of(parsed):
    """Make a function that spells a token of a parsed file.

    Args:
        parsed: The parsed file.

    Returns:
        The function.
    """
    return lambda index: parsed.tokens[index].text


def first_label(switch):
    """Take the first label of a switch.

    Args:
        switch: The switch node.

    Returns:
        The first label of the first case.
    """
    return switch.cases[0].labels[0]


class TheDefault(unittest.TestCase):
    def test_a_default_case_is_a_default(self):
        switch = read("switch (c) { case RED -> {} default -> {} }")[1]
        self.assertTrue(switch_labels.has_default(switch))

    def test_a_default_beside_null_is_a_default(self):
        switch = read("switch (c) { case null, default -> {} }")[1]
        self.assertTrue(switch_labels.has_default(switch))

    def test_a_colon_default_is_a_default(self):
        switch = read("switch (c) { case RED: break; default: break; }")[1]
        self.assertTrue(switch_labels.has_default(switch))

    def test_no_default_is_no_default(self):
        switch = read("switch (c) { case RED -> {} }")[1]
        self.assertFalse(switch_labels.has_default(switch))

    def test_a_switch_expression_is_read_too(self):
        switch = read("int x = switch (c) { case RED -> 1; default -> 2; };")[
            1
        ]
        self.assertTrue(switch_labels.has_default(switch))


class TheLabels(unittest.TestCase):
    def test_the_labels_of_every_case_are_given_in_order(self):
        switch = read("switch (c) { case RED, GREEN -> {} case BLUE -> {} }")[
            1
        ]
        self.assertEqual(len(list(switch_labels.labels(switch))), 3)

    def test_the_labels_of_a_guarded_case_are_left_out(self):
        switch = read(
            "switch (s) { case String t when t.isEmpty() -> {} "
            "case String u -> {} }"
        )[1]
        self.assertEqual(len(list(switch_labels.labels(switch))), 1)


class TheConstantName(unittest.TestCase):
    def name(self, body):
        _, switch, spelling = read(body)
        return switch_labels.constant_name(first_label(switch), spelling)

    def test_a_plain_name_has_no_qualifier(self):
        self.assertEqual(
            self.name("switch (c) { case RED -> {} }"), (None, "RED")
        )

    def test_a_qualified_name_gives_the_last_two_names(self):
        self.assertEqual(
            self.name("switch (c) { case Color.RED -> {} }"), ("Color", "RED")
        )

    def test_a_longer_path_gives_the_last_two_names(self):
        self.assertEqual(
            self.name("switch (c) { case p.Color.RED -> {} }"),
            ("Color", "RED"),
        )

    def test_a_literal_is_no_constant(self):
        self.assertIsNone(self.name('switch (s) { case "a" -> {} }'))

    def test_a_pattern_is_no_constant(self):
        self.assertIsNone(self.name("switch (s) { case String t -> {} }"))

    def test_a_call_is_no_constant(self):
        self.assertIsNone(self.name("switch (c) { case Color.f() -> {} }"))

    def test_an_indexed_name_is_no_constant(self):
        self.assertIsNone(self.name("switch (c) { case Color.RED[0] -> {} }"))

    def test_an_expression_is_no_constant(self):
        self.assertIsNone(self.name("switch (c) { case 1 + 2 -> {} }"))


class TheCoverage(unittest.TestCase):
    def covers(self, body):
        enum, switch, spelling = read(body)
        return switch_labels.covers(switch, enum, spelling)

    def test_every_constant_named_covers(self):
        body = "switch (c) { case RED -> {} case GREEN -> {} case BLUE -> {} }"
        self.assertTrue(self.covers(body))

    def test_grouped_and_qualified_labels_count(self):
        body = "switch (c) { case Color.RED, GREEN -> {} case BLUE -> {} }"
        self.assertTrue(self.covers(body))

    def test_a_missing_constant_does_not_cover(self):
        self.assertFalse(self.covers("switch (c) { case RED, GREEN -> {} }"))

    def test_a_label_qualified_by_another_type_does_not_count(self):
        body = "switch (c) { case Other.RED, GREEN, BLUE -> {} }"
        self.assertFalse(self.covers(body))

    def test_a_default_does_not_name_a_constant(self):
        body = "switch (c) { case RED -> {} default -> {} }"
        self.assertFalse(self.covers(body))

    def test_an_enum_with_no_constant_is_not_covered(self):
        parsed = parse.parse(
            b"// java-kind: library\n\nenum E { ; }\nclass A { void m(E e) {"
            b" switch (e) { default -> {} } } }\n"
        )
        below = list(nodes.below(parsed.unit))
        enum = next(
            item for item in below if isinstance(item, tree_decls.EnumDecl)
        )
        switch = next(
            item
            for item in below
            if isinstance(item, tree_stmts.SwitchStatement)
        )
        self.assertFalse(
            switch_labels.covers(switch, enum, spelling_of(parsed))
        )


class TheOnlyConstants(unittest.TestCase):
    def only(self, body):
        enum, switch, spelling = read(body)
        return switch_labels.all_constants_of(switch, enum, spelling)

    def test_labels_that_are_all_constants_of_the_enum(self):
        self.assertTrue(
            self.only("switch (c) { case RED, Color.GREEN -> {} }")
        )

    def test_a_constant_of_another_name_is_not_one(self):
        self.assertFalse(self.only("switch (c) { case RED, PURPLE -> {} }"))

    def test_a_qualifier_of_another_type_is_not_one(self):
        self.assertFalse(self.only("switch (c) { case Other.RED -> {} }"))

    def test_a_default_label_is_not_one(self):
        self.assertFalse(self.only("switch (c) { case null, default -> {} }"))

    def test_a_literal_is_not_one(self):
        self.assertFalse(
            self.only("switch (c) { case RED -> {} case 1 -> {} }")
        )

    def test_case_null_is_not_counted(self):
        self.assertTrue(
            self.only("switch (c) { case null -> {} case RED -> {} }")
        )
        self.assertFalse(self.only("switch (c) { case null -> {} }"))

    def test_a_switch_with_no_label_has_none(self):
        self.assertFalse(self.only("switch (c) { }"))

    def test_the_labels_of_a_guarded_case_count_too(self):
        body = "switch (c) { case Color d when d == null -> {} }"
        self.assertFalse(self.only(body))
