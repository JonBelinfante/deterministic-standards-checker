# python-kind: test
"""What a type holds: methods, runs, fields, accessors, constants."""

import unittest

from javacheck import members
from javacheck.syntax import tree_decls
from tests.test_declarations import Builder


def text(builder, node):
    """Read the text of a node.

    Args:
        builder: The builder that made the tokens.
        node: The node to look at.

    Returns:
        The text of the first token of the node.
    """
    return builder.tokens[node.name].text


def method_names(builder, found):
    """Name the methods found.

    Args:
        builder: The builder that made the tokens.
        found: The nodes found.

    Returns:
        The method names.
    """
    return [text(builder, method) for method in found]


class Methods(unittest.TestCase):
    def test_only_direct_methods_are_listed(self):
        builder = Builder()
        inner = builder.cls("Inner", members=[builder.method("deep")])
        decl = builder.cls(
            "T",
            members=[
                builder.method("a"),
                builder.constructor("T"),
                builder.field("f"),
                inner,
                builder.method("b"),
            ],
        )
        self.assertEqual(
            method_names(builder, members.methods(decl)), ["a", "b"]
        )

    def test_an_enum_constant_body_is_not_a_member_of_the_enum(self):
        builder = Builder()
        constant = builder.constant("ONE", members=(builder.method("body"),))
        decl = builder.enum(
            "E", constants=[constant], members=[builder.method("a")]
        )
        self.assertEqual(method_names(builder, members.methods(decl)), ["a"])

    def test_every_kind_of_type_is_read(self):
        for make, extra in (
            (Builder.cls, {}),
            (Builder.interface, {}),
            (Builder.annotation_type, {}),
            (Builder.enum, {}),
            (Builder.record, {}),
        ):
            with self.subTest(kind=make.__name__):
                builder = Builder()
                decl = make(
                    builder,
                    "T",
                    members=[
                        builder.method("a"),
                        builder.method("a", params=1),
                    ],
                    **extra,
                )
                self.assertEqual(len(members.methods(decl)), 2)

    def test_a_type_with_no_members_has_no_methods(self):
        builder = Builder()
        self.assertEqual(members.methods(builder.cls("T")), ())
        self.assertEqual(
            members.methods_by_name(builder.cls("T"), builder.tokens), {}
        )
        self.assertEqual(
            members.overload_runs(builder.cls("T"), builder.tokens), {}
        )


class ByName(unittest.TestCase):
    def test_overloads_share_a_name_and_the_names_keep_first_order(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.method("b"),
                builder.method("a"),
                builder.method("b", params=1),
                builder.method("c"),
                builder.method("a", params=2),
            ],
        )
        found = members.methods_by_name(decl, builder.tokens)
        self.assertEqual(list(found), ["b", "a", "c"])
        self.assertEqual([len(group) for group in found.values()], [2, 2, 1])
        self.assertEqual(found["b"][1].parameters[0:0], ())
        self.assertEqual(len(found["b"][1].parameters), 1)

    def test_the_number_of_distinct_names_at_the_boundary(self):
        # CLS-001 allows 15: the fact gives the count, the rule judges
        # it.
        for count in (14, 15, 16):
            with self.subTest(count=count):
                builder = Builder()
                decl = builder.cls(
                    "T",
                    members=[
                        builder.method(f"m{index}") for index in range(count)
                    ]
                    + [builder.method("m0", params=1)],
                )
                self.assertEqual(
                    len(members.methods_by_name(decl, builder.tokens)), count
                )

    def test_a_name_is_compared_exactly(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.method("get"),
                builder.method("Get"),
                builder.method("get2"),
            ],
        )
        self.assertEqual(
            list(members.methods_by_name(decl, builder.tokens)),
            ["get", "Get", "get2"],
        )


# members of a class as method names (None is another member), the
# runs expected as sizes per name
OVERLOAD_RUNS = [
    (["a", "a"], {"a": [2]}),
    (["a", "b", "a"], {"a": [1, 1], "b": [1]}),
    (["a", None, "a"], {"a": [1, 1]}),
    (["a", "a", None, "a"], {"a": [2, 1]}),
    (["a", "b", "b", "a", "a"], {"a": [1, 2], "b": [2]}),
    (["a"], {"a": [1]}),
    ([None, "a", "a", None], {"a": [2]}),
    (["a", "a", "a"], {"a": [3]}),
]


class OverloadRuns(unittest.TestCase):
    def test_a_run_is_methods_of_one_name_with_no_other_member_between(self):
        for layout, expected in OVERLOAD_RUNS:
            with self.subTest(layout=layout):
                builder = Builder()
                items = [
                    (
                        builder.field("f")
                        if name is None
                        else builder.method(name)
                    )
                    for name in layout
                ]
                found = members.overload_runs(
                    builder.cls("T", members=items), builder.tokens
                )
                self.assertEqual(
                    {
                        key: [len(run) for run in runs]
                        for key, runs in found.items()
                    },
                    expected,
                )

    def test_the_first_method_of_the_second_run_is_the_separated_one(self):
        builder = Builder()
        first, middle, second = (
            builder.method("a"),
            builder.method("b"),
            builder.method("a", params=1),
        )
        found = members.overload_runs(
            builder.cls("T", members=[first, middle, second]), builder.tokens
        )
        self.assertIs(found["a"][0][0], first)
        self.assertIs(found["a"][1][0], second)

    def test_a_constructor_between_two_methods_separates_them(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.method("a"),
                builder.constructor("T"),
                builder.method("a"),
            ],
        )
        self.assertEqual(
            len(members.overload_runs(decl, builder.tokens)["a"]), 2
        )


class Fields(unittest.TestCase):
    def test_one_pair_for_each_name_declared(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.field("a", "b"),
                builder.method("m"),
                builder.field("c"),
            ],
        )
        pairs = members.declared_fields(decl)
        self.assertEqual(
            [builder.tokens[declarator.name].text for _, declarator in pairs],
            ["a", "b", "c"],
        )
        self.assertIs(pairs[0][0], pairs[1][0])
        self.assertIsNot(pairs[1][0], pairs[2][0])

    def test_instance_fields_leave_out_static(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.field("a", words=("private", "final")),
                builder.field("B", words=("static",)),
                builder.field("c", "d", words=("static", "final")),
                builder.field("e"),
            ],
        )
        found = members.instance_fields(decl, builder.tokens)
        self.assertEqual(
            [builder.tokens[declarator.name].text for _, declarator in found],
            ["a", "e"],
        )

    def test_the_count_of_instance_fields_at_the_boundary(self):
        # CLS-002 allows 10: the fact gives the count, the rule judges
        # it.
        for count in (9, 10, 11):
            with self.subTest(count=count):
                builder = Builder()
                decl = builder.cls(
                    "T",
                    members=[
                        builder.field(f"f{index}") for index in range(count)
                    ]
                    + [builder.field("S", words=("static",))],
                )
                self.assertEqual(
                    len(members.instance_fields(decl, builder.tokens)), count
                )

    def test_a_field_of_an_interface_or_annotation_type_is_a_constant(self):
        for make in (Builder.interface, Builder.annotation_type):
            with self.subTest(kind=make.__name__):
                builder = Builder()
                decl = make(
                    builder,
                    "T",
                    members=[
                        builder.field("A"),
                        builder.field("B", words=("final",)),
                    ],
                )
                self.assertEqual(len(members.declared_fields(decl)), 2)
                self.assertEqual(
                    members.instance_fields(decl, builder.tokens), ()
                )

    def test_the_fields_of_an_enum_and_a_record_are_read(self):
        builder = Builder()
        enum = builder.enum(
            "E",
            constants=[builder.constant("ONE")],
            members=[builder.field("x")],
        )
        record = builder.record(
            "R",
            components=["c"],
            members=[builder.field("S", words=("static",))],
        )
        self.assertEqual(len(members.instance_fields(enum, builder.tokens)), 1)
        self.assertEqual(members.instance_fields(record, builder.tokens), ())
        self.assertEqual(len(members.declared_fields(record)), 1)

    def test_a_record_component_is_not_a_field(self):
        builder = Builder()
        self.assertEqual(
            members.declared_fields(
                builder.record("R", components=["a", "b"])
            ),
            (),
        )


class Constants(unittest.TestCase):
    def test_an_enum_has_constants_and_nothing_else_has(self):
        builder = Builder()
        enum = builder.enum(
            "E", constants=[builder.constant("ONE"), builder.constant("TWO")]
        )
        self.assertEqual(
            [
                text(builder, constant)
                for constant in members.enum_constants(enum)
            ],
            ["ONE", "TWO"],
        )
        for make in (
            Builder.cls,
            Builder.interface,
            Builder.annotation_type,
            Builder.record,
        ):
            with self.subTest(kind=make.__name__):
                self.assertEqual(
                    members.enum_constants(make(builder, "T")), ()
                )

    def test_an_enum_with_no_constants(self):
        builder = Builder()
        self.assertEqual(members.enum_constants(builder.enum("E")), ())

    def test_a_record_has_components_and_nothing_else_has(self):
        builder = Builder()
        record = builder.record("R", components=["a", "b"])
        self.assertEqual(
            [
                text(builder, component)
                for component in members.record_components(record)
            ],
            ["a", "b"],
        )
        for make in (
            Builder.cls,
            Builder.interface,
            Builder.annotation_type,
            Builder.enum,
        ):
            with self.subTest(kind=make.__name__):
                self.assertEqual(
                    members.record_components(make(builder, "T")), ()
                )
        self.assertEqual(
            members.record_components(builder.record("Empty")), ()
        )


class Accessors(unittest.TestCase):
    def test_a_method_with_no_parameters_named_like_a_field(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.field("name", words=("private",)),
                builder.field("size", "count"),
                builder.method("name"),
                builder.method("size", params=1),
                builder.method("count"),
                builder.method("other"),
                builder.method("Name"),
            ],
        )
        self.assertEqual(
            method_names(builder, members.accessors(decl, builder.tokens)),
            ["name", "count"],
        )

    def test_a_record_accessor_is_named_like_a_component(self):
        builder = Builder()
        record = builder.record(
            "R",
            components=["x", "y"],
            members=[
                builder.method("x", "public"),
                builder.method("y", params=1),
                builder.method("z"),
            ],
        )
        self.assertEqual(
            method_names(builder, members.accessors(record, builder.tokens)),
            ["x"],
        )

    def test_a_static_field_name_counts_as_a_field(self):
        builder = Builder()
        decl = builder.cls(
            "T",
            members=[
                builder.field("LIMIT", words=("static",)),
                builder.method("LIMIT"),
            ],
        )
        self.assertEqual(len(members.accessors(decl, builder.tokens)), 1)

    def test_a_type_with_nothing_has_no_accessors(self):
        builder = Builder()
        self.assertEqual(
            members.accessors(builder.cls("T"), builder.tokens), ()
        )


# name, statements, has a body, expected
BEAN_ACCESSORS = [
    ("getX", 1, True, True),
    ("isX", 1, True, True),
    ("setX", 1, True, True),
    ("getName", 1, True, True),
    ("getName", 2, True, False),
    ("getName", 0, True, False),
    ("getName", 1, False, False),
    ("get", 1, True, False),
    ("is", 1, True, False),
    ("set", 1, True, False),
    ("getaway", 1, True, False),
    ("isbn", 1, True, False),
    ("settle", 1, True, False),
    ("get2", 1, True, True),
    ("get_x", 1, True, False),
    ("name", 1, True, False),
    ("hasX", 1, True, False),
    ("GetX", 1, True, False),
    ("getÉ", 1, True, False),
    ("getX", 2, True, False),
]


class BeanAccessors(unittest.TestCase):
    def test_a_table_of_names_and_bodies(self):
        for name, statements, body, expected in BEAN_ACCESSORS:
            with self.subTest(name=name, statements=statements, body=body):
                builder = Builder()
                method = builder.method(name, statements=statements, body=body)
                self.assertEqual(
                    members.is_bean_accessor(method, builder.tokens), expected
                )

    def test_a_method_of_an_interface_with_no_body_is_not_one(self):
        builder = Builder()
        method = builder.method("getX", body=False)
        self.assertIsNone(method.body)
        self.assertFalse(members.is_bean_accessor(method, builder.tokens))


class Nesting(unittest.TestCase):
    def test_a_type_nested_in_a_type_is_read_on_its_own(self):
        builder = Builder()
        inner = builder.cls(
            "Inner", members=[builder.method("x"), builder.field("g")]
        )
        outer = builder.cls("Outer", members=[builder.method("y"), inner])
        self.assertEqual(method_names(builder, members.methods(outer)), ["y"])
        self.assertEqual(method_names(builder, members.methods(inner)), ["x"])
        self.assertEqual(members.declared_fields(outer), ())
        self.assertIsInstance(outer.members[1], tree_decls.ClassDecl)
