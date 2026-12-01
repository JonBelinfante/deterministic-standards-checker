# python-kind: test
"""The scope queries (F-6): the seven that the SCOPE rules use."""

import unittest

from pythoncheck import scopes
from tests.scope_helpers import facts, names


class TheUnusedImports(unittest.TestCase):
    def names(self, source: str) -> list[object]:
        return names(scopes.unused_imports(facts(source)))

    def test_an_import_that_is_never_read_is_found(self):
        self.assertEqual(self.names("import a\nfrom b import c\n"),
                         ["a", "c"])

    def test_an_import_that_is_read_is_not_found(self):
        self.assertEqual(self.names("import a\nprint(a)\n"), [])

    def test_a_read_in_a_function_counts(self):
        self.assertEqual(self.names("import a\ndef f(): return a\n"), [])

    def test_a_read_through_a_dotted_name_counts(self):
        self.assertEqual(self.names("import a.b\nprint(a.b.c)\n"), [])

    def test_a_name_in_all_counts_as_read(self):
        source = "import a\nimport b\n__all__ = ['a']\n"
        self.assertEqual(self.names(source), ["b"])
        for form in ("__all__ += ['a']", "__all__: list = ['a']",
                     "__all__ = ('a',)"):
            with self.subTest(form=form):
                self.assertEqual(self.names(f"import a\n{form}\n"), [])

    def test_all_that_is_not_a_literal_list_names_nothing(self):
        self.assertEqual(self.names("import a\n__all__ = f()\n"), ["a"])
        self.assertEqual(self.names("import a\n__all__ = [a]\n"), [])
        self.assertEqual(self.names("import a\n__all__ = [1]\n"), ["a"])
        self.assertEqual(self.names("import a\nother = ['a']\n"), ["a"])

    def test_a_future_import_is_never_found(self):
        self.assertEqual(self.names("from __future__ import annotations\n"),
                         [])

    def test_an_import_in_a_function_is_found_when_unused(self):
        self.assertEqual(self.names("def f():\n    import a\n"), ["a"])

    def test_an_import_in_a_type_checking_block(self):
        source = (
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n"
            "    import a\ndef f(x: 'a') -> None: pass\n"
        )
        self.assertEqual(self.names(source), [])

    def test_a_name_in_all_of_a_function_is_not_exported(self):
        source = "def f():\n    import a\n    __all__ = ['a']\n"
        self.assertEqual(self.names(source), ["a"])


class TheUnusedLocals(unittest.TestCase):
    def names(self, source: str) -> list[object]:
        return names(scopes.unused_locals(facts(source)))

    def test_each_kind_of_local_is_found_when_unused(self):
        source = (
            "def f(z):\n    a = 1\n    b, c = z\n    d: int = 1\n"
            "    with z as e: pass\n    try: pass\n    except E as g: pass\n"
            "    (h := 1)\n    match z:\n        case 1 as i: pass\n"
        )
        self.assertEqual(self.names(source),
                         ["a", "b", "c", "d", "e", "g", "h", "i"])

    def test_a_local_that_is_read_is_not_found(self):
        self.assertEqual(self.names("def f():\n    a = 1\n    return a\n"),
                         [])

    def test_a_read_in_a_nested_function_counts(self):
        source = "def f():\n    a = 1\n    return lambda: a\n"
        self.assertEqual(self.names(source), [])

    def test_names_with_an_underscore_are_left_out(self):
        self.assertEqual(self.names("def f():\n    _ = 1\n    _x = 2\n"), [])

    def test_parameters_loops_and_imports_are_not_locals(self):
        source = "def f(a):\n    import b\n    for i in a: pass\n"
        self.assertEqual(self.names(source), [])

    def test_module_and_class_variables_are_not_locals(self):
        self.assertEqual(self.names("a = 1\nclass C:\n    b = 1\n"), [])

    def test_an_augmented_assignment_reads_its_target(self):
        self.assertEqual(self.names("def f():\n    a = 1\n    a += 1\n"), [])

    def test_a_global_assignment_is_not_a_local(self):
        self.assertEqual(self.names("def f():\n    global a\n    a = 1\n"),
                         [])


class TheRedefinitions(unittest.TestCase):
    def pairs(self, source: str) -> list[object]:
        return [
            (raw.first.name, raw.first.position[0], raw.second.position[0])
            for raw in scopes.redefined(facts(source))
        ]

    def test_a_name_bound_twice_with_no_read_between_is_found(self):
        self.assertEqual(self.pairs("a = 1\na = 2\n"), [("a", 1, 2)])
        self.assertEqual(self.pairs("def f(): pass\ndef f(): pass\n"),
                         [("f", 1, 2)])
        self.assertEqual(self.pairs("import a\nimport a\n"), [("a", 1, 2)])
        self.assertEqual(self.pairs("class C: pass\nC = 1\n"), [("C", 1, 2)])

    def test_a_read_between_clears_it(self):
        self.assertEqual(self.pairs("a = 1\nprint(a)\na = 2\n"), [])

    def test_a_read_on_the_right_of_the_second_clears_it(self):
        self.assertEqual(self.pairs("a = 1\na = a + 1\n"), [])
        self.assertEqual(self.pairs("a = 1\na += 1\n"), [])

    def test_a_decorator_that_reads_the_name_clears_it(self):
        source = (
            "class C:\n    @property\n    def x(self): pass\n"
            "    @x.setter\n    def x(self, v): pass\n"
        )
        self.assertEqual(self.pairs(source), [])

    def test_a_read_in_a_function_between_clears_it(self):
        source = "a = 1\ndef f(): return a\na = 2\n"
        self.assertEqual(self.pairs(source), [])

    def test_a_read_inside_the_first_definition_does_not_clear_it(self):
        source = "def f(): return f\ndef f(): pass\n"
        self.assertEqual(self.pairs(source), [("f", 1, 2)])

    def test_bindings_in_other_blocks_are_not_compared(self):
        self.assertEqual(self.pairs("if x:\n    a = 1\nelse:\n    a = 2\n"),
                         [])
        source = "try:\n    import j\nexcept E:\n    j = None\n"
        self.assertEqual(self.pairs(source), [])
        self.assertEqual(self.pairs("a = 1\nif x:\n    a = 2\n"), [])

    def test_other_kinds_are_not_compared(self):
        self.assertEqual(self.pairs("for a in x: pass\nfor a in y: pass\n"),
                         [])
        self.assertEqual(self.pairs("a = 1\nfor a in x: pass\n"), [])
        self.assertEqual(self.pairs("def f(a):\n    a = 1\n"), [])

    def test_names_in_different_scopes_are_not_compared(self):
        self.assertEqual(self.pairs("a = 1\ndef f():\n    a = 2\n"), [])

    def test_the_pairs_are_in_order(self):
        source = "a = 1\nb = 1\nb = 2\na = 2\n"
        self.assertEqual(self.pairs(source), [("b", 2, 3), ("a", 1, 4)])


class TheLoopClosures(unittest.TestCase):
    def found(self, source: str) -> list[object]:
        return [
            (char.loop.name, char.function.lineno, char.read.name)
            for char in scopes.loop_closures(facts(source))
        ]

    def test_a_function_in_a_for_loop_that_reads_the_variable(self):
        source = "for i in x:\n    def f(): return i\n"
        self.assertEqual(self.found(source), [("i", 2, "i")])
        source = "for i in x:\n    fs.append(lambda: i)\n"
        self.assertEqual(self.found(source), [("i", 2, "i")])

    def test_a_comprehension_variable_is_found_too(self):
        source = "fs = [lambda: i for i in x]\n"
        self.assertEqual(self.found(source), [("i", 1, "i")])

    def test_a_default_argument_binds_the_value(self):
        self.assertEqual(
            self.found("for i in x:\n    fs.append(lambda i=i: i)\n"), []
        )

    def test_a_function_outside_the_loop_is_not_found(self):
        self.assertEqual(
            self.found("def f(): return i\nfor i in x: pass\n"), []
        )
        self.assertEqual(
            self.found("for i in x: pass\nf = lambda: i\n"), []
        )

    def test_a_function_in_the_iterable_is_not_found(self):
        source = "for i in (lambda: i)():\n    pass\n"
        self.assertEqual(self.found(source), [])

    def test_a_read_that_is_not_in_a_function_is_not_found(self):
        self.assertEqual(self.found("for i in x:\n    print(i)\n"), [])

    def test_a_variable_that_is_not_a_loop_variable_is_not_found(self):
        source = "a = 1\nfor i in x:\n    f = lambda: a\n"
        self.assertEqual(self.found(source), [])

    def test_a_nested_function_reports_the_outer_one(self):
        source = (
            "for i in x:\n    def f():\n        def g(): return i\n"
        )
        self.assertEqual(self.found(source), [("i", 2, "i")])

    def test_each_function_and_name_is_reported_once(self):
        source = "for i in x:\n    f = lambda: (i, i)\n"
        self.assertEqual(self.found(source), [("i", 2, "i")])

    def test_a_while_loop_has_no_loop_variable(self):
        self.assertEqual(
            self.found("while x:\n    f = lambda: i\n"), []
        )


class TheReassignedTargets(unittest.TestCase):
    def found(self, source: str) -> list[object]:
        return [
            (raw.loop.name, raw.again.position[0])
            for raw in scopes.reassigned_targets(facts(source))
        ]

    def test_each_way_of_binding_it_again_is_found(self):
        cases = (
            "i = 1", "i += 1", "i, j = 1, 2", "for i in y: pass",
            "with y as i: pass", "(i := 1)", "def i(): pass",
        )
        for body in cases:
            with self.subTest(body=body):
                source = f"for i in x:\n    {body}\n"
                self.assertEqual(self.found(source), [("i", 2)])

    def test_the_else_of_the_loop_counts(self):
        source = "for i in x:\n    pass\nelse:\n    i = 1\n"
        self.assertEqual(self.found(source), [("i", 4)])

    def test_a_read_or_a_binding_outside_the_loop_is_not_found(self):
        self.assertEqual(self.found("i = 0\nfor i in x:\n    use(i)\n"), [])
        self.assertEqual(self.found("for i in x:\n    use(i)\ni = 1\n"), [])

    def test_another_name_or_scope_is_not_found(self):
        self.assertEqual(self.found("for i in x:\n    j = 1\n"), [])
        source = "for i in x:\n    def f():\n        i = 1\n"
        self.assertEqual(self.found(source), [])

    def test_a_tuple_target_is_found(self):
        source = "for i, j in x:\n    j = 1\n"
        self.assertEqual(self.found(source), [("j", 2)])


class TheUnusedLoopVariables(unittest.TestCase):
    def names(self, source: str) -> list[object]:
        return names(scopes.unused_loop_variables(facts(source)))

    def test_a_variable_the_body_does_not_read_is_found(self):
        self.assertEqual(self.names("for i in x:\n    pass\n"), ["i"])
        self.assertEqual(self.names("for i, j in x:\n    use(i)\n"), ["j"])

    def test_a_variable_the_body_reads_is_not_found(self):
        self.assertEqual(self.names("for i in x:\n    use(i)\n"), [])

    def test_a_read_after_the_loop_counts(self):
        self.assertEqual(self.names("for i in x:\n    pass\nuse(i)\n"), [])

    def test_a_read_before_the_loop_does_not_count(self):
        self.assertEqual(self.names("use(i)\nfor i in x:\n    pass\n"),
                         ["i"])

    def test_a_comprehension_variable_is_counted_by_any_read(self):
        self.assertEqual(self.names("[0 for i in x]\n"), ["i"])
        self.assertEqual(self.names("[i for i in x]\n"), [])
        self.assertEqual(self.names("[0 for i in x if i]\n"), [])

    def test_an_underscore_is_reported_for_the_rule_to_judge(self):
        self.assertEqual(self.names("for _ in x:\n    pass\n"), ["_"])

    def test_other_bindings_are_not_loop_variables(self):
        self.assertEqual(self.names("a = 1\nwith x as b: pass\n"), [])
