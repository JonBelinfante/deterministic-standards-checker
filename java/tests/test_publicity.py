# python-kind: test
"""Public API: which declarations are, by the standard's Definitions."""

import unittest

from javacheck import nodes, publicity
from javacheck.syntax import tree
from tests.declarations import Builder


def names(builder, found):
    """Give the names.

    Args:
        builder: The builder.
        found: The found.

    Returns:
        The result.
    """
    out = []
    for item in found:
        index = getattr(item, "name", None)
        if index is None:
            index = item.declarators[0].name
        out.append(builder.tokens[index].text)
    return out


def api(builder, *types):
    """Give the api.

    Args:
        builder: The builder.
        *types: The types.

    Returns:
        The result.
    """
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
                builder = Builder()
                self.assertEqual(
                    api(builder, builder.cls("T", *words)),
                    ["T"] if expected else [],
                )

    def test_a_type_of_each_kind(self):
        for make in ("cls", "interface", "annotation_type", "enum", "record"):
            with self.subTest(kind=make):
                builder = Builder()
                self.assertEqual(
                    api(builder, getattr(builder, make)("T", "public")), ["T"]
                )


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
                    builder = Builder()
                    member = {
                        "method": lambda: builder.method("m", *words),
                        "field": lambda: builder.field("m", words=words),
                        "constructor": lambda: builder.constructor(
                            "m", *words
                        ),
                        "compact": lambda: builder.compact("m", *words),
                    }[make]()
                    self.assertEqual(
                        api(
                            builder,
                            builder.cls("T", "public", members=[member]),
                        ),
                        ["T", "m"] if expected else ["T"],
                    )

    def test_a_member_of_a_class_that_is_not_public_is_not_public_api(self):
        for words in ((), ("protected",), ("private",)):
            with self.subTest(words=words):
                builder = Builder()
                member = builder.method("m", "public")
                self.assertEqual(
                    api(builder, builder.cls("T", *words, members=[member])),
                    [],
                )

    def test_a_field_with_several_names_is_one_declaration(self):
        builder = Builder()
        field = builder.field("a", "b", words=("public",))
        unit = builder.unit(builder.cls("T", "public", members=[field]))
        self.assertEqual(publicity.public_api(unit, builder.tokens)[1], field)

    def test_an_initialiser_is_never_public_api(self):
        builder = Builder()
        init = tree.Initializer(
            *builder.span(), True, tree.Block(*builder.span(), ())
        )
        self.assertEqual(
            api(builder, builder.cls("T", "public", members=[init])), ["T"]
        )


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
                builder = Builder()
                mid = builder.cls(
                    "Mid", *middle, members=[builder.method("m", "public")]
                )
                self.assertEqual(
                    api(builder, builder.cls("Outer", *outer, members=[mid])),
                    expected,
                )

    def test_a_deep_chain_is_judged_at_each_level(self):
        builder = Builder()
        inner = builder.cls(
            "C", "public", members=[builder.field("f", words=("public",))]
        )
        mid = builder.cls("B", "protected", members=[inner])
        self.assertEqual(
            api(builder, builder.cls("A", "public", members=[mid])),
            ["A", "B", "C", "f"],
        )
        builder = Builder()
        inner = builder.cls(
            "C", "public", members=[builder.field("f", words=("public",))]
        )
        mid = builder.cls("B", members=[inner])
        self.assertEqual(
            api(builder, builder.cls("A", "public", members=[mid])), ["A"]
        )

    def test_a_type_in_a_method_body_or_an_anonymous_class_is_never_public_api(
        self,
    ):
        builder = Builder()
        local = tree.LocalClassStatement(
            *builder.span(),
            builder.cls(
                "L", "public", members=[builder.method("m", "public")]
            ),
        )
        method = builder.method("run", "public")
        method = tree.MethodDecl(
            method.first,
            method.last,
            method.modifiers,
            (),
            method.return_type,
            method.name,
            (),
            0,
            (),
            tree.Block(*builder.span(), (local,)),
            None,
        )
        self.assertEqual(
            api(builder, builder.cls("T", "public", members=[method])),
            ["T", "run"],
        )

    def test_the_body_of_an_enum_constant_is_never_public_api(self):
        builder = Builder()
        constant = builder.constant(
            "ONE", members=(builder.method("m", "public"),)
        )
        self.assertEqual(
            api(builder, builder.enum("E", "public", constants=[constant])),
            ["E"],
        )


class Interfaces(unittest.TestCase):
    def test_a_member_of_an_interface_is_public_without_the_modifier(self):
        for make in ("interface", "annotation_type"):
            with self.subTest(kind=make):
                builder = Builder()
                members = [
                    builder.method("plain"),
                    builder.method("shown", "public"),
                    builder.method("hidden", "private"),
                    builder.field("LIMIT"),
                    builder.field("HIDDEN", words=("private",)),
                    builder.cls("Inner"),
                    builder.cls("Closed", "private"),
                ]
                found = api(
                    builder,
                    getattr(builder, make)("T", "public", members=members),
                )
                self.assertEqual(
                    found, ["T", "plain", "shown", "LIMIT", "Inner"]
                )

    def test_type_inside_interface_makes_its_own_members_judged_by_their_words(
        self,
    ):
        builder = Builder()
        inner = builder.cls(
            "Inner",
            members=[builder.method("a"), builder.method("b", "public")],
        )
        self.assertEqual(
            api(builder, builder.interface("T", "public", members=[inner])),
            ["T", "Inner", "b"],
        )

    def test_an_interface_that_is_not_public_has_no_public_api(self):
        builder = Builder()
        self.assertEqual(
            api(
                builder, builder.interface("T", members=[builder.method("m")])
            ),
            [],
        )

    def test_an_interface_nested_in_a_class_needs_its_own_modifier(self):
        builder = Builder()
        inner = builder.interface("I", members=[builder.method("m")])
        self.assertEqual(
            api(builder, builder.cls("T", "public", members=[inner])), ["T"]
        )
        builder = Builder()
        inner = builder.interface(
            "I", "protected", members=[builder.method("m")]
        )
        self.assertEqual(
            api(builder, builder.cls("T", "public", members=[inner])),
            ["T", "I", "m"],
        )


class EnumsAndRecords(unittest.TestCase):
    def test_enum_constant_is_not_listed_and_its_methods_are_judged_by_words(
        self,
    ):
        builder = Builder()
        enum = builder.enum(
            "E",
            "public",
            constants=[builder.constant("ONE")],
            members=[
                builder.method("a", "public"),
                builder.method("b"),
                builder.constructor("E"),
            ],
        )
        self.assertEqual(api(builder, enum), ["E", "a"])

    def test_a_record_and_its_members(self):
        builder = Builder()
        record = builder.record(
            "R",
            "public",
            components=["x"],
            members=[
                builder.method("x", "public"),
                builder.compact("R", "public"),
                builder.method("h"),
                builder.field("K", words=("public", "static")),
            ],
        )
        self.assertEqual(api(builder, record), ["R", "x", "R", "K"])

    def test_a_private_nested_record_hides_its_members(self):
        builder = Builder()
        record = builder.record(
            "R", "private", members=[builder.method("x", "public")]
        )
        self.assertEqual(
            api(builder, builder.cls("T", "public", members=[record])), ["T"]
        )


class OneNode(unittest.TestCase):
    def test_is_public_api_takes_the_parents_of_the_walk(self):
        builder = Builder()
        method = builder.method("m", "public")
        unit = builder.unit(builder.cls("T", "public", members=[method]))
        for found, parents in nodes.walk(unit):
            if found is method:
                self.assertTrue(
                    publicity.is_public_api(found, parents, builder.tokens)
                )

    def test_a_node_that_is_not_a_declaration_is_not_public_api(self):
        builder = Builder()
        unit = builder.unit(
            builder.cls("T", "public", members=[builder.method("m", "public")])
        )
        for found, parents in nodes.walk(unit):
            if isinstance(found, tree.Modifiers):
                self.assertFalse(
                    publicity.is_public_api(found, parents, builder.tokens)
                )

    def test_the_unit_itself_and_a_node_with_no_parents_are_not_public_api(
        self,
    ):
        builder = Builder()
        cls = builder.cls("T", "public")
        self.assertFalse(publicity.is_public_api(cls, (), builder.tokens))
        self.assertFalse(
            publicity.is_public_api(builder.unit(cls), (), builder.tokens)
        )

    def test_parents_that_do_not_start_at_the_unit_give_false(self):
        builder = Builder()
        method = builder.method("m", "public")
        outer = builder.cls("T", "public", members=[method])
        self.assertFalse(
            publicity.is_public_api(method, (outer,), builder.tokens)
        )


class Words(unittest.TestCase):
    def test_modifier_words_leave_out_annotations(self):
        builder = Builder()
        mods = builder.modifiers("public", "static", annotations=("Override",))
        self.assertEqual(
            publicity.modifier_words(mods, builder.tokens),
            frozenset(("public", "static")),
        )
        self.assertEqual(
            publicity.modifier_words(None, builder.tokens), frozenset()
        )

    def test_has_annotation_compares_the_name_as_written(self):
        builder = Builder()
        mods = builder.modifiers(
            "public", annotations=("Override", "java.lang.Deprecated")
        )
        table = [
            ("Override", True),
            ("java.lang.Deprecated", True),
            ("Deprecated", False),
            ("override", False),
            ("Nope", False),
        ]
        for name, expected in table:
            with self.subTest(name=name):
                self.assertEqual(
                    publicity.has_annotation(mods, builder.tokens, name),
                    expected,
                )
        self.assertFalse(
            publicity.has_annotation(None, builder.tokens, "Override")
        )


class Deep(unittest.TestCase):
    def test_a_deep_chain_of_nested_types_is_walked_without_recursion(self):
        builder = Builder()
        inner = builder.cls("N0", "public")
        for depth in range(1, 300):
            inner = builder.cls(f"N{depth}", "public", members=[inner])
        found = api(builder, inner)
        self.assertEqual(len(found), 300)
