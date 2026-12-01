# python-kind: test
"""The scope facts (F-6): bindings, reads and the seven queries."""

import ast
import pathlib
import sys
import unittest

from pythoncheck import scope_model, scopes

PACKAGE = pathlib.Path(__file__).resolve().parent.parent / "pythoncheck"


def _facts(source: str) -> scope_model.Analysis:
    return scopes.analyse(ast.parse(source))


def kinds(source: str) -> list[object]:
    """List the name and kind of every binding.

    Args:
        source: The file being judged.

    Returns:
        A (name, kind) pair for each binding, in tree order.
    """
    return [(item.name, item.kind) for item in _facts(source).bindings]


def names(found) -> list[object]:
    """The names of bindings or reads, in order.

    Args:
        found: The tokens of the file.

    Returns:
        The names, in order.
    """
    return [item.name for item in found]


class TheBindings(unittest.TestCase):
    def test_each_form_binds_its_names(self):
        cases = {
            "import a": [("a", "import")],
            "import a.b.c": [("a", "import")],
            "import a.b as c": [("c", "import")],
            "from m import a, b as c": [("a", "import"), ("c", "import")],
            "from . import a": [("a", "import")],
            "from __future__ import annotations": [("annotations", "future")],
            "a = 1": [("a", "assign")],
            "a = b = 1": [("a", "assign"), ("b", "assign")],
            "a, (b, *c) = x": [("a", "unpack"), ("b", "unpack"),
                               ("c", "unpack")],
            "[a, b] = x": [("a", "unpack"), ("b", "unpack")],
            "a: int = 1": [("a", "annassign")],
            "a: int": [],
            "a += 1": [("a", "augassign")],
            "for a in x: pass": [("a", "for")],
            "for a, b in x: pass": [("a", "for"), ("b", "for")],
            "with x as a: pass": [("a", "with")],
            "with x as (a, b): pass": [("a", "with"), ("b", "with")],
            "try: pass\nexcept E as e: pass": [("e", "except")],
            "try: pass\nexcept E: pass": [],
            "try: pass\nexcept: pass": [],
            "{k: v for k, v in x}": [("k", "comprehension"),
                                     ("v", "comprehension")],
            "{i for i in x}": [("i", "comprehension")],
            "(i for i in x)": [("i", "comprehension")],
            "def f(): pass": [("f", "def")],
            "class C: pass": [("C", "class")],
            "if (a := 1): pass": [("a", "walrus")],
            "type A = int": [("A", "alias")],
            "match x:\n case [1, *r]: pass": [("r", "match")],
            "match x:\n case {1: _, **r}: pass": [("r", "match")],
            "match x:\n case 1 as a: pass": [("a", "match")],
            "match x:\n case 1: pass": [],
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(kinds(source + "\n"), expected)

    def test_a_wildcard_import_binds_nothing_and_is_noted(self):
        found = _facts("from m import *\n")
        self.assertEqual(found.bindings, ())
        self.assertTrue(found.wildcard)
        self.assertFalse(_facts("from m import a\n").wildcard)

    def test_an_attribute_or_subscript_target_binds_nothing(self):
        found = _facts("def f(a, i):\n    a.x = 1\n    a[i] = 2\n")
        self.assertEqual(names(found.bindings), ["f", "a", "i"])
        self.assertEqual(names(found.reads), ["a", "a", "i"])

    def test_a_bare_annotation_of_an_attribute_reads_its_target(self):
        found = _facts("def f(a):\n    a.x: int\n")
        self.assertEqual(names(found.reads), ["int", "a"])

    def test_parameters_are_bound_in_the_function(self):
        source = "def f(a, /, b, *c, d, **e): pass\nlambda x, *y: 1\n"
        self.assertEqual(
            kinds(source),
            [("f", "def"), ("a", "param"), ("b", "param"), ("c", "param"),
             ("d", "param"), ("e", "param"), ("x", "param"),
             ("y", "param")],
        )

    def test_type_parameters_are_bound_in_their_own_scope(self):
        found = _facts("def f[T: int, *U, **V](x: T): pass\n")
        self.assertEqual(
            [
                (item.name, item.kind, item.scope.kind)
                for item in found.bindings
            ],
            [
                ("f", "def", "module"),
                ("T", "typeparam", "type"),
                ("U", "typeparam", "type"),
                ("V", "typeparam", "type"),
                ("x", "param", "function"),
            ],
        )

    def test_a_position_and_an_end_are_kept(self):
        (binding,) = _facts("\nx = (1,\n     2)\n").bindings
        self.assertEqual(binding.position, (2, 0))
        self.assertEqual(binding.after, (3, 7))

    def test_the_blocks_of_statements_are_numbered(self):
        found = _facts("a = 1\nif a:\n    b = 1\nelse:\n    c = 1\n")
        blocks = {item.name: item.block for item in found.bindings}
        self.assertEqual(len({blocks["a"], blocks["b"], blocks["c"]}), 3)


class TheScopes(unittest.TestCase):
    def test_every_construct_opens_the_scope_it_should(self):
        source = (
            "def f(): pass\nclass C: pass\nx = lambda: 1\n"
            "y = [i for i in z]\ntype A[T] = int\n"
        )
        found = [item.kind for item in _facts(source).scopes]
        self.assertEqual(
            found,
            ["module", "function", "class", "lambda", "comprehension",
             "type"],
        )

    def test_a_walrus_in_a_comprehension_binds_in_the_function(self):
        found = _facts("def f(z):\n    [y := i for i in z]\n")
        walrus = [item for item in found.bindings if item.kind == "walrus"]
        self.assertEqual(walrus[0].scope.kind, "function")

    def test_a_global_name_is_bound_in_the_module(self):
        found = _facts("def f():\n    global g\n    g = 1\n")
        (binding,) = [item for item in found.bindings if item.name == "g"]
        self.assertEqual((binding.kind, binding.scope.kind),
                         ("global", "module"))

    def test_a_nonlocal_name_is_not_bound_again(self):
        source = (
            "def f():\n    n = 0\n    def g():\n        nonlocal n\n"
            "        n += 1\n    return g\n"
        )
        found = _facts(source)
        self.assertEqual(
            [item.name for item in found.bindings if item.name == "n"], ["n"]
        )
        self.assertEqual(scopes.unused_locals(found), ())


class TheLookup(unittest.TestCase):
    def status(self, source: str) -> list[object]:
        return [(raw.name, raw.status) for raw in _facts(source).reads]

    def test_a_name_is_defined_wherever_its_scope_binds_it(self):
        source = "def f():\n    return g()\ndef g(): pass\n"
        self.assertEqual(self.status(source), [("g", "scope")])

    def test_a_forward_reference_in_an_annotation_is_defined(self):
        source = "def f(x: Later) -> Later: pass\nclass Later: pass\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_builtins_and_implicit_names_are_not_undefined(self):
        source = "print(len, __name__, __file__, PythonFinalizationError)\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_a_scope_name_hides_a_builtin(self):
        self.assertEqual(self.status("def f(list): return list\n"),
                         [("list", "scope")])

    def test_an_unknown_name_is_undefined(self):
        found = _facts("x = nothing\n")
        self.assertEqual(names(scopes.undefined(found)), ["nothing"])

    def test_a_class_scope_is_seen_only_from_its_own_body(self):
        source = (
            "class C:\n    a = 1\n    b = a\n"
            "    def m(self):\n        return a\n"
            "    c = [a for _ in x]\n    d = [i for i in a]\n"
        )
        found = _facts(source)
        self.assertEqual(names(scopes.undefined(found)), ["a", "x", "a"])
        self.assertEqual(
            [(raw.name, raw.status) for raw in found.reads if raw.name == "a"],
            [("a", "scope"), ("a", "undefined"), ("a", "undefined"),
             ("a", "scope")],
        )

    def test_a_method_signature_sees_the_class(self):
        source = "class C:\n    A = int\n    def m(self, x: A = A): pass\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_type_parameters_are_seen_by_the_signature_and_the_body(self):
        source = "def f[T](x: T) -> T:\n    y: T = x\n    return y\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_a_generic_method_sees_its_type_parameters_and_class_names(self):
        source = (
            "class C[T]:\n    A = int\n    def m[U](self, x: A, y: T) -> U:\n"
            "        return A\n"
        )
        found = _facts(source)
        self.assertEqual(names(scopes.undefined(found)), ["A"])

    def test_a_type_alias_sees_its_type_parameters(self):
        self.assertEqual(
            scopes.undefined(_facts("type A[T] = list[T]\n")), ()
        )

    def test_a_global_read_looks_in_the_module_only(self):
        source = "def f():\n    global g\n    return g\ng = 1\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())
        source = "def f():\n    global g\n    return g\n"
        self.assertEqual(names(scopes.undefined(_facts(source))), ["g"])

    def test_a_nonlocal_read_looks_in_the_scopes_around(self):
        source = (
            "def f():\n    n = 1\n    def g():\n        nonlocal n\n"
            "        return n\n"
        )
        found = _facts(source)
        self.assertEqual(scopes.undefined(found), ())
        self.assertEqual(scopes.unused_locals(found), ())

    def test_a_comprehension_variable_does_not_leak(self):
        found = _facts("x = []\n[i for i in x]\ny = i\n")
        self.assertEqual(names(scopes.undefined(found)), ["i"])

    def test_the_first_iterable_of_a_comprehension_is_read_outside(self):
        source = "def f(z):\n    return [i for i in z for j in i]\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_a_wildcard_import_silences_undefined(self):
        self.assertEqual(
            scopes.undefined(_facts("from m import *\nx = nothing\n")), ()
        )

    def test_a_deleted_name_counts_as_read(self):
        found = _facts("def f():\n    x = 1\n    del x\n")
        self.assertEqual(scopes.unused_locals(found), ())


class TheStringAnnotations(unittest.TestCase):
    def test_a_name_in_a_string_annotation_counts_as_a_use(self):
        source = (
            "import a\nimport b\n"
            "def f(x: 'a', y: list['b']) -> None: pass\n"
        )
        self.assertEqual(scopes.unused_imports(_facts(source)), ())

    def test_an_unknown_name_in_a_string_is_not_undefined(self):
        source = "from typing import Literal\nx: Literal['nothing'] = 1\n"
        self.assertEqual(scopes.undefined(_facts(source)), ())

    def test_a_string_outside_an_annotation_is_not_read(self):
        source = "import a\nx = 'a'\n"
        self.assertEqual(names(scopes.unused_imports(_facts(source))), ["a"])

    def test_a_string_that_is_not_an_expression_gives_no_names(self):
        for text in ("not valid", "", "a b", "\\x00", "1 is 1", "(" * 5):
            with self.subTest(text=text):
                found = _facts(f"x: {text!r} = 1\n")
                self.assertEqual(scopes.undefined(found), ())

    def test_a_string_with_a_null_byte_gives_no_names(self):
        tree = ast.parse("x: 'a' = 1\n")
        tree.body[0].annotation.value = "a\x00b"
        self.assertEqual(scopes.undefined(scopes.analyse(tree)), ())

    def test_a_very_long_integer_in_a_string_gives_no_names(self):
        text = "1" * 5000
        self.assertEqual(scopes.undefined(_facts(f"x: '{text}' = 1\n")), ())


class TheUnusedImports(unittest.TestCase):
    def names(self, source: str) -> list[object]:
        return names(scopes.unused_imports(_facts(source)))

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
        return names(scopes.unused_locals(_facts(source)))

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
            for raw in scopes.redefined(_facts(source))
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
            for char in scopes.loop_closures(_facts(source))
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
            for raw in scopes.reassigned_targets(_facts(source))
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
        return names(scopes.unused_loop_variables(_facts(source)))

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


class TheLimits(unittest.TestCase):
    def test_the_deepest_elif_chain_the_checker_accepts(self):
        lines = ["if a0:\n    pass\n"]
        lines += [f"elif a{number}:\n    pass\n" for number in range(1, 1000)]
        found = _facts("".join(lines))
        self.assertEqual(len(found.reads), 1000)

    def test_the_longest_expression_the_checker_accepts(self):
        found = _facts("x = " + " + ".join(["a"] * 2400) + "\n")
        self.assertEqual(len(found.reads), 2400)

    def test_the_recursion_limit_is_restored(self):
        before = sys.getrecursionlimit()
        _facts("x = 1\n")
        self.assertEqual(sys.getrecursionlimit(), before)

    def test_the_recursion_limit_is_restored_after_a_fault(self):
        before = sys.getrecursionlimit()
        with self.assertRaises(AttributeError):
            scopes.analyse(
                ast.Module(body=[ast.Expr(value=ast.Name())], type_ignores=[])
            )
        self.assertEqual(sys.getrecursionlimit(), before)


class TheCheckerItself(unittest.TestCase):
    def test_every_target_and_read_in_the_package_is_noted(self):
        total = 0
        for path in sorted(PACKAGE.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            found = scopes.analyse(tree)
            targets = {item.position for item in found.bindings}
            reads = {scope_model.place(raw.node) for raw in found.reads}
            bare = {
                id(number.target)
                for number in ast.walk(tree)
                if isinstance(number, ast.AnnAssign) and number.value is None
            }
            for node in ast.walk(tree):
                if not isinstance(node, ast.Name) or id(node) in bare:
                    continue
                noted = reads if isinstance(node.ctx, ast.Load) else targets
                with self.subTest(path=path.name, line=node.lineno):
                    self.assertIn(scope_model.place(node), noted)
                total += 1
            with self.subTest(path=path.name):
                self.assertEqual(scopes.undefined(found), ())
        self.assertGreater(total, 1000)
