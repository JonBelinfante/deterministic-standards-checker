# python-kind: test
"""Public API: which declarations are, by the standard's Definitions."""

import unittest

from javacheck import nodes, publicity
from javacheck.syntax import tree

from tests.declarations import Builder


def names(builder, found):
    out = []
    for item in found:
        index = getattr(item, "name", None)
        if index is None:
            index = item.declarators[0].name
        out.append(builder.tokens[index].text)
    return out


def api(builder, *types):
    unit = builder.unit(*types)
    return names(builder, publicity.public_api(unit, builder.tokens))


class TopLevel(unittest.TestCase):
    # words of the type, expected to be public API
    TABLE = [
        (("public",), True),
        ((), False),
        (("protected",), False),
        (("private",), False),
        (("public", "final"), True),
        (("abstract",), False),
    ]

    def test_a_top_level_type_must_be_public(self):
        for words, expected in self.TABLE:
            with self.subTest(words=words):
                b = Builder()
                self.assertEqual(api(b, b.cls("T", *words)), ["T"] if expected else [])

    def test_a_type_of_each_kind(self):
        for make in ("cls", "interface", "annotation_type", "enum", "record"):
            with self.subTest(kind=make):
                b = Builder()
                self.assertEqual(api(b, getattr(b, make)("T", "public")), ["T"])


class Members(unittest.TestCase):
    # words of a class member, expected to be public API
    TABLE = [
        (("public",), True),
        (("protected",), True),
        ((), False),
        (("private",), False),
        (("public", "static"), True),
        (("protected", "final"), True),
    ]

    def test_each_kind_of_member_of_a_public_class(self):
        for words, expected in self.TABLE:
            for make in ("method", "field", "constructor", "compact"):
                with self.subTest(words=words, kind=make):
                    b = Builder()
                    member = {
                        "method": lambda: b.method("m", *words),
                        "field": lambda: b.field("m", words=words),
                        "constructor": lambda: b.constructor("m", *words),
                        "compact": lambda: b.compact("m", *words),
                    }[make]()
                    self.assertEqual(api(b, b.cls("T", "public", members=[member])),
                                     ["T", "m"] if expected else ["T"])

    def test_a_member_of_a_class_that_is_not_public_is_not_public_api(self):
        for words in ((), ("protected",), ("private",)):
            with self.subTest(words=words):
                b = Builder()
                member = b.method("m", "public")
                self.assertEqual(api(b, b.cls("T", *words, members=[member])), [])

    def test_a_field_with_several_names_is_one_declaration(self):
        b = Builder()
        field = b.field("a", "b", words=("public",))
        unit = b.unit(b.cls("T", "public", members=[field]))
        self.assertEqual(publicity.public_api(unit, b.tokens)[1], field)

    def test_an_initialiser_is_never_public_api(self):
        b = Builder()
        init = tree.Initializer(*b.span(), True, tree.Block(*b.span(), ()))
        self.assertEqual(api(b, b.cls("T", "public", members=[init])), ["T"])


class Nested(unittest.TestCase):
    def test_every_type_around_must_be_public_or_protected(self):
        # outer words, middle words, expected names
        table = [
            (("public",), ("public",), ["Outer", "Mid", "m"]),
            (("public",), ("protected",), ["Outer", "Mid", "m"]),
            (("public",), (), ["Outer"]),
            (("public",), ("private",), ["Outer"]),
            ((), ("public",), []),
        ]
        for outer, middle, expected in table:
            with self.subTest(outer=outer, middle=middle):
                b = Builder()
                mid = b.cls("Mid", *middle, members=[b.method("m", "public")])
                self.assertEqual(api(b, b.cls("Outer", *outer, members=[mid])), expected)

    def test_a_deep_chain_is_judged_at_each_level(self):
        b = Builder()
        inner = b.cls("C", "public", members=[b.field("f", words=("public",))])
        mid = b.cls("B", "protected", members=[inner])
        self.assertEqual(api(b, b.cls("A", "public", members=[mid])), ["A", "B", "C", "f"])
        b = Builder()
        inner = b.cls("C", "public", members=[b.field("f", words=("public",))])
        mid = b.cls("B", members=[inner])
        self.assertEqual(api(b, b.cls("A", "public", members=[mid])), ["A"])

    def test_a_type_in_a_method_body_or_an_anonymous_class_is_never_public_api(self):
        b = Builder()
        local = tree.LocalClassStatement(
            *b.span(), b.cls("L", "public", members=[b.method("m", "public")]),
        )
        method = b.method("run", "public")
        method = tree.MethodDecl(
            method.first, method.last, method.modifiers, (), method.return_type,
            method.name, (), 0, (), tree.Block(*b.span(), (local,)), None,
        )
        self.assertEqual(api(b, b.cls("T", "public", members=[method])), ["T", "run"])

    def test_the_body_of_an_enum_constant_is_never_public_api(self):
        b = Builder()
        constant = b.constant("ONE", members=(b.method("m", "public"),))
        self.assertEqual(api(b, b.enum("E", "public", constants=[constant])), ["E"])


class Interfaces(unittest.TestCase):
    def test_a_member_of_an_interface_is_public_without_the_modifier(self):
        for make in ("interface", "annotation_type"):
            with self.subTest(kind=make):
                b = Builder()
                members = [
                    b.method("plain"),
                    b.method("shown", "public"),
                    b.method("hidden", "private"),
                    b.field("LIMIT"),
                    b.field("HIDDEN", words=("private",)),
                    b.cls("Inner"),
                    b.cls("Closed", "private"),
                ]
                found = api(b, getattr(b, make)("T", "public", members=members))
                self.assertEqual(found, ["T", "plain", "shown", "LIMIT", "Inner"])

    def test_a_type_inside_an_interface_makes_its_own_members_judged_by_their_words(self):
        b = Builder()
        inner = b.cls("Inner", members=[b.method("a"), b.method("b", "public")])
        self.assertEqual(api(b, b.interface("T", "public", members=[inner])),
                         ["T", "Inner", "b"])

    def test_an_interface_that_is_not_public_has_no_public_api(self):
        b = Builder()
        self.assertEqual(api(b, b.interface("T", members=[b.method("m")])), [])

    def test_an_interface_nested_in_a_class_needs_its_own_modifier(self):
        b = Builder()
        inner = b.interface("I", members=[b.method("m")])
        self.assertEqual(api(b, b.cls("T", "public", members=[inner])), ["T"])
        b = Builder()
        inner = b.interface("I", "protected", members=[b.method("m")])
        self.assertEqual(api(b, b.cls("T", "public", members=[inner])), ["T", "I", "m"])


class EnumsAndRecords(unittest.TestCase):
    def test_an_enum_constant_is_not_listed_and_its_methods_are_judged_by_words(self):
        b = Builder()
        enum = b.enum("E", "public", constants=[b.constant("ONE")], members=[
            b.method("a", "public"), b.method("b"), b.constructor("E"),
        ])
        self.assertEqual(api(b, enum), ["E", "a"])

    def test_a_record_and_its_members(self):
        b = Builder()
        record = b.record("R", "public", components=["x"], members=[
            b.method("x", "public"), b.compact("R", "public"), b.method("h"),
            b.field("K", words=("public", "static")),
        ])
        self.assertEqual(api(b, record), ["R", "x", "R", "K"])

    def test_a_private_nested_record_hides_its_members(self):
        b = Builder()
        record = b.record("R", "private", members=[b.method("x", "public")])
        self.assertEqual(api(b, b.cls("T", "public", members=[record])), ["T"])


class OneNode(unittest.TestCase):
    def test_is_public_api_takes_the_parents_of_the_walk(self):
        b = Builder()
        method = b.method("m", "public")
        unit = b.unit(b.cls("T", "public", members=[method]))
        for found, parents in nodes.walk(unit):
            if found is method:
                self.assertTrue(publicity.is_public_api(found, parents, b.tokens))

    def test_a_node_that_is_not_a_declaration_is_not_public_api(self):
        b = Builder()
        unit = b.unit(b.cls("T", "public", members=[b.method("m", "public")]))
        for found, parents in nodes.walk(unit):
            if isinstance(found, tree.Modifiers):
                self.assertFalse(publicity.is_public_api(found, parents, b.tokens))

    def test_the_unit_itself_and_a_node_with_no_parents_are_not_public_api(self):
        b = Builder()
        cls = b.cls("T", "public")
        self.assertFalse(publicity.is_public_api(cls, (), b.tokens))
        self.assertFalse(publicity.is_public_api(b.unit(cls), (), b.tokens))

    def test_parents_that_do_not_start_at_the_unit_give_false(self):
        b = Builder()
        method = b.method("m", "public")
        outer = b.cls("T", "public", members=[method])
        self.assertFalse(publicity.is_public_api(method, (outer,), b.tokens))


class Words(unittest.TestCase):
    def test_modifier_words_leave_out_annotations(self):
        b = Builder()
        mods = b.modifiers("public", "static", annotations=("Override",))
        self.assertEqual(publicity.modifier_words(mods, b.tokens),
                         frozenset(("public", "static")))
        self.assertEqual(publicity.modifier_words(None, b.tokens), frozenset())

    def test_has_annotation_compares_the_name_as_written(self):
        b = Builder()
        mods = b.modifiers("public", annotations=("Override", "java.lang.Deprecated"))
        table = [
            ("Override", True), ("java.lang.Deprecated", True), ("Deprecated", False),
            ("override", False), ("Nope", False),
        ]
        for name, expected in table:
            with self.subTest(name=name):
                self.assertEqual(publicity.has_annotation(mods, b.tokens, name), expected)
        self.assertFalse(publicity.has_annotation(None, b.tokens, "Override"))


class Deep(unittest.TestCase):
    def test_a_deep_chain_of_nested_types_is_walked_without_recursion(self):
        b = Builder()
        inner = b.cls("N0", "public")
        for depth in range(1, 300):
            inner = b.cls(f"N{depth}", "public", members=[inner])
        found = api(b, inner)
        self.assertEqual(len(found), 300)


if __name__ == "__main__":
    unittest.main()
