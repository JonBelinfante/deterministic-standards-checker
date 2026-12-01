# python-kind: test
"""Which definitions are public (F-4, design 4.6)."""

import ast
import unittest

from pythoncheck import publicity


def _found(source: str) -> list[object]:
    tree = ast.parse(source)
    return [
        (entry.name, entry.kind, entry.public)
        for entry in publicity.definitions(tree)
    ]


class TheModuleLevel(unittest.TestCase):
    def test_a_name_without_an_underscore_is_public(self):
        self.assertEqual(
            _found("def f(): pass\nasync def g(): pass\nclass C: pass\n"),
            [("f", "function", True), ("g", "function", True),
             ("C", "class", True)],
        )

    def test_a_name_with_an_underscore_is_private(self):
        self.assertEqual(
            _found("def _f(): pass\nclass _C: pass\ndef __f(): pass\n"),
            [("_f", "function", False), ("_C", "class", False),
             ("__f", "function", False)],
        )

    def test_a_dunder_function_at_module_level_is_private(self):
        self.assertEqual(_found("def __init__(): pass\n"),
                         [("__init__", "function", False)])

    def test_a_definition_under_a_statement_is_still_module_level(self):
        source = (
            "if x:\n    def a(): pass\nelse:\n    def _b(): pass\n"
            "try:\n    class C: pass\nexcept E:\n    def d(): pass\n"
            "finally:\n    def e(): pass\n"
            "with x:\n    def f(): pass\n"
            "for i in x:\n    def g(): pass\n"
            "while x:\n    def h(): pass\n"
            "match x:\n    case 1:\n        def i(): pass\n"
        )
        self.assertEqual(
            [(number, part) for number, _, part in _found(source)],
            [("a", True), ("_b", False), ("C", True), ("d", True),
             ("e", True), ("f", True), ("g", True), ("h", True),
             ("i", True)],
        )


class TheMethods(unittest.TestCase):
    def test_a_method_of_a_public_class(self):
        source = (
            "class C:\n    def run(self): pass\n    def _run(self): pass\n"
            "    def __init__(self): pass\n    def __repr__(self): pass\n"
            "    def __secret(self): pass\n    async def go(self): pass\n"
        )
        self.assertEqual(
            _found(source),
            [("C", "class", True), ("run", "method", True),
             ("_run", "method", False), ("__init__", "method", True),
             ("__repr__", "method", False), ("__secret", "method", False),
             ("go", "method", True)],
        )

    def test_a_method_of_a_private_class_is_private(self):
        source = (
            "class _C:\n    def run(self): pass\n"
            "    def __init__(self): pass\n"
        )
        self.assertEqual(
            _found(source),
            [("_C", "class", False), ("run", "method", False),
             ("__init__", "method", False)],
        )

    def test_a_decorated_method_is_a_method(self):
        source = "class C:\n    @property\n    def size(self): pass\n"
        self.assertEqual(_found(source),
                         [("C", "class", True), ("size", "method", True)])

    def test_a_class_nested_in_a_public_class(self):
        source = (
            "class A:\n    class B:\n        def m(self): pass\n"
            "    class _C:\n        def m(self): pass\n"
        )
        self.assertEqual(
            _found(source),
            [("A", "class", True), ("B", "class", True),
             ("m", "method", True), ("_C", "class", False),
             ("m", "method", False)],
        )

    def test_a_class_nested_in_a_private_class_is_private(self):
        source = "class _A:\n    class B:\n        def m(self): pass\n"
        self.assertEqual(
            _found(source),
            [("_A", "class", False), ("B", "class", False),
             ("m", "method", False)],
        )

    def test_a_function_under_a_statement_in_a_class_is_a_method(self):
        source = "class C:\n    if x:\n        def m(self): pass\n"
        self.assertEqual(_found(source),
                         [("C", "class", True), ("m", "method", True)])


class TheNestedDefinitions(unittest.TestCase):
    def test_nothing_inside_a_function_is_public(self):
        source = (
            "def f():\n    def inner(): pass\n    class K:\n"
            "        def m(self): pass\n"
            "        def __init__(self): pass\n"
        )
        self.assertEqual(
            _found(source),
            [("f", "function", True), ("inner", "function", False),
             ("K", "class", False), ("m", "method", False),
             ("__init__", "method", False)],
        )

    def test_nothing_inside_a_method_is_public(self):
        source = "class C:\n    def m(self):\n        def inner(): pass\n"
        self.assertEqual(
            _found(source),
            [("C", "class", True), ("m", "method", True),
             ("inner", "function", False)],
        )

    def test_a_function_inside_an_async_function(self):
        source = "async def f():\n    def g(): pass\n"
        self.assertEqual(_found(source),
                         [("f", "function", True), ("g", "function", False)])

    def test_an_empty_module_has_none(self):
        self.assertEqual(_found(""), [])
        self.assertEqual(_found("x = lambda: 1\n"), [])

    def test_a_definition_inside_an_except_handler_in_a_function(self):
        source = (
            "def f():\n    try:\n        pass\n"
            "    except E:\n        def g(): pass\n"
        )
        self.assertEqual(_found(source),
                         [("f", "function", True), ("g", "function", False)])


class TheDefinition(unittest.TestCase):
    def test_it_carries_its_node(self):
        tree = ast.parse("def f(): pass\n")
        (only,) = publicity.definitions(tree)
        self.assertIs(only.node, tree.body[0])
