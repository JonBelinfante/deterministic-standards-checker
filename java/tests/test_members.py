# python-kind: test
"""What a type holds: methods, overload runs, fields, accessors, constants."""

import unittest

from javacheck import members
from javacheck.syntax import tree

from tests.declarations import Builder


def text(b, node):
    return b.tokens[node.name].text


def method_names(b, found):
    return [text(b, method) for method in found]


class Methods(unittest.TestCase):
    def test_only_direct_methods_are_listed(self):
        b = Builder()
        inner = b.cls("Inner", members=[b.method("deep")])
        decl = b.cls("T", members=[b.method("a"), b.constructor("T"), b.field("f"), inner,
                                   b.method("b")])
        self.assertEqual(method_names(b, members.methods(decl)), ["a", "b"])

    def test_an_enum_constant_body_is_not_a_member_of_the_enum(self):
        b = Builder()
        constant = b.constant("ONE", members=(b.method("body"),))
        decl = b.enum("E", constants=[constant], members=[b.method("a")])
        self.assertEqual(method_names(b, members.methods(decl)), ["a"])

    def test_every_kind_of_type_is_read(self):
        for make, extra in (("cls", {}), ("interface", {}), ("annotation_type", {}),
                            ("enum", {}), ("record", {})):
            with self.subTest(kind=make):
                b = Builder()
                decl = getattr(b, make)("T", members=[b.method("a"), b.method("a", params=1)],
                                        **extra)
                self.assertEqual(len(members.methods(decl)), 2)

    def test_a_type_with_no_members_has_no_methods(self):
        b = Builder()
        self.assertEqual(members.methods(b.cls("T")), ())
        self.assertEqual(members.methods_by_name(b.cls("T"), b.tokens), {})
        self.assertEqual(members.overload_runs(b.cls("T"), b.tokens), {})


class ByName(unittest.TestCase):
    def test_overloads_share_a_name_and_the_names_keep_first_order(self):
        b = Builder()
        decl = b.cls("T", members=[
            b.method("b"), b.method("a"), b.method("b", params=1), b.method("c"),
            b.method("a", params=2),
        ])
        found = members.methods_by_name(decl, b.tokens)
        self.assertEqual(list(found), ["b", "a", "c"])
        self.assertEqual([len(group) for group in found.values()], [2, 2, 1])
        self.assertEqual(found["b"][1].parameters[0:0], ())
        self.assertEqual(len(found["b"][1].parameters), 1)

    def test_the_number_of_distinct_names_at_the_boundary(self):
        # CLS-001 allows 15: the fact gives the count, the rule judges it.
        for count in (14, 15, 16):
            with self.subTest(count=count):
                b = Builder()
                decl = b.cls("T", members=[b.method(f"m{n}") for n in range(count)]
                             + [b.method("m0", params=1)])
                self.assertEqual(len(members.methods_by_name(decl, b.tokens)), count)

    def test_a_name_is_compared_exactly(self):
        b = Builder()
        decl = b.cls("T", members=[b.method("get"), b.method("Get"), b.method("get2")])
        self.assertEqual(list(members.methods_by_name(decl, b.tokens)), ["get", "Get", "get2"])


class OverloadRuns(unittest.TestCase):
    # members of a class as method names (None is another member), the runs
    # expected as sizes per name
    TABLE = [
        (["a", "a"], {"a": [2]}),
        (["a", "b", "a"], {"a": [1, 1], "b": [1]}),
        (["a", None, "a"], {"a": [1, 1]}),
        (["a", "a", None, "a"], {"a": [2, 1]}),
        (["a", "b", "b", "a", "a"], {"a": [1, 2], "b": [2]}),
        (["a"], {"a": [1]}),
        ([None, "a", "a", None], {"a": [2]}),
        (["a", "a", "a"], {"a": [3]}),
    ]

    def test_a_run_is_methods_of_one_name_with_no_other_member_between(self):
        for layout, expected in self.TABLE:
            with self.subTest(layout=layout):
                b = Builder()
                items = [b.field("f") if name is None else b.method(name) for name in layout]
                found = members.overload_runs(b.cls("T", members=items), b.tokens)
                self.assertEqual({k: [len(r) for r in runs] for k, runs in found.items()},
                                 expected)

    def test_the_first_method_of_the_second_run_is_the_separated_one(self):
        b = Builder()
        first, middle, second = b.method("a"), b.method("b"), b.method("a", params=1)
        found = members.overload_runs(b.cls("T", members=[first, middle, second]), b.tokens)
        self.assertIs(found["a"][0][0], first)
        self.assertIs(found["a"][1][0], second)

    def test_a_constructor_between_two_methods_separates_them(self):
        b = Builder()
        decl = b.cls("T", members=[b.method("a"), b.constructor("T"), b.method("a")])
        self.assertEqual(len(members.overload_runs(decl, b.tokens)["a"]), 2)


class Fields(unittest.TestCase):
    def test_one_pair_for_each_name_declared(self):
        b = Builder()
        decl = b.cls("T", members=[b.field("a", "b"), b.method("m"), b.field("c")])
        pairs = members.declared_fields(decl)
        self.assertEqual([b.tokens[d.name].text for _, d in pairs], ["a", "b", "c"])
        self.assertIs(pairs[0][0], pairs[1][0])
        self.assertIsNot(pairs[1][0], pairs[2][0])

    def test_instance_fields_leave_out_static(self):
        b = Builder()
        decl = b.cls("T", members=[
            b.field("a", words=("private", "final")),
            b.field("B", words=("static",)),
            b.field("c", "d", words=("static", "final")),
            b.field("e"),
        ])
        found = members.instance_fields(decl, b.tokens)
        self.assertEqual([b.tokens[d.name].text for _, d in found], ["a", "e"])

    def test_the_count_of_instance_fields_at_the_boundary(self):
        # CLS-002 allows 10: the fact gives the count, the rule judges it.
        for count in (9, 10, 11):
            with self.subTest(count=count):
                b = Builder()
                decl = b.cls("T", members=[b.field(f"f{n}") for n in range(count)]
                             + [b.field("S", words=("static",))])
                self.assertEqual(len(members.instance_fields(decl, b.tokens)), count)

    def test_a_field_of_an_interface_or_annotation_type_is_a_constant(self):
        for make in ("interface", "annotation_type"):
            with self.subTest(kind=make):
                b = Builder()
                decl = getattr(b, make)("T", members=[b.field("A"), b.field("B", words=("final",))])
                self.assertEqual(len(members.declared_fields(decl)), 2)
                self.assertEqual(members.instance_fields(decl, b.tokens), ())

    def test_the_fields_of_an_enum_and_a_record_are_read(self):
        b = Builder()
        enum = b.enum("E", constants=[b.constant("ONE")], members=[b.field("x")])
        record = b.record("R", components=["c"], members=[b.field("S", words=("static",))])
        self.assertEqual(len(members.instance_fields(enum, b.tokens)), 1)
        self.assertEqual(members.instance_fields(record, b.tokens), ())
        self.assertEqual(len(members.declared_fields(record)), 1)

    def test_a_record_component_is_not_a_field(self):
        b = Builder()
        self.assertEqual(members.declared_fields(b.record("R", components=["a", "b"])), ())


class Constants(unittest.TestCase):
    def test_an_enum_has_constants_and_nothing_else_has(self):
        b = Builder()
        enum = b.enum("E", constants=[b.constant("ONE"), b.constant("TWO")])
        self.assertEqual([text(b, c) for c in members.enum_constants(enum)], ["ONE", "TWO"])
        for make in ("cls", "interface", "annotation_type", "record"):
            with self.subTest(kind=make):
                self.assertEqual(members.enum_constants(getattr(b, make)("T")), ())

    def test_an_enum_with_no_constants(self):
        b = Builder()
        self.assertEqual(members.enum_constants(b.enum("E")), ())

    def test_a_record_has_components_and_nothing_else_has(self):
        b = Builder()
        record = b.record("R", components=["a", "b"])
        self.assertEqual([text(b, c) for c in members.record_components(record)], ["a", "b"])
        for make in ("cls", "interface", "annotation_type", "enum"):
            with self.subTest(kind=make):
                self.assertEqual(members.record_components(getattr(b, make)("T")), ())
        self.assertEqual(members.record_components(b.record("Empty")), ())


class Accessors(unittest.TestCase):
    def test_a_method_with_no_parameters_named_like_a_field(self):
        b = Builder()
        decl = b.cls("T", members=[
            b.field("name", words=("private",)), b.field("size", "count"),
            b.method("name"), b.method("size", params=1), b.method("count"),
            b.method("other"), b.method("Name"),
        ])
        self.assertEqual(method_names(b, members.accessors(decl, b.tokens)),
                         ["name", "count"])

    def test_a_record_accessor_is_named_like_a_component(self):
        b = Builder()
        record = b.record("R", components=["x", "y"], members=[
            b.method("x", "public"), b.method("y", params=1), b.method("z"),
        ])
        self.assertEqual(method_names(b, members.accessors(record, b.tokens)), ["x"])

    def test_a_static_field_name_counts_as_a_field(self):
        b = Builder()
        decl = b.cls("T", members=[b.field("LIMIT", words=("static",)), b.method("LIMIT")])
        self.assertEqual(len(members.accessors(decl, b.tokens)), 1)

    def test_a_type_with_nothing_has_no_accessors(self):
        b = Builder()
        self.assertEqual(members.accessors(b.cls("T"), b.tokens), ())


class BeanAccessors(unittest.TestCase):
    # name, statements, has a body, expected
    TABLE = [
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

    def test_a_table_of_names_and_bodies(self):
        for name, statements, body, expected in self.TABLE:
            with self.subTest(name=name, statements=statements, body=body):
                b = Builder()
                method = b.method(name, statements=statements, body=body)
                self.assertEqual(members.is_bean_accessor(method, b.tokens), expected)

    def test_a_method_of_an_interface_with_no_body_is_not_one(self):
        b = Builder()
        method = b.method("getX", body=False)
        self.assertIsNone(method.body)
        self.assertFalse(members.is_bean_accessor(method, b.tokens))


class Nesting(unittest.TestCase):
    def test_a_type_nested_in_a_type_is_read_on_its_own(self):
        b = Builder()
        inner = b.cls("Inner", members=[b.method("x"), b.field("g")])
        outer = b.cls("Outer", members=[b.method("y"), inner])
        self.assertEqual(method_names(b, members.methods(outer)), ["y"])
        self.assertEqual(method_names(b, members.methods(inner)), ["x"])
        self.assertEqual(members.declared_fields(outer), ())
        self.assertIsInstance(outer.members[1], tree.ClassDecl)


if __name__ == "__main__":
    unittest.main()
