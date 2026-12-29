# python-kind: test
"""The last branches of the error rules (A-5).

No file that parses gives a `throws` or `catch` type that is not a class
type, a `throw` outside every method or a call in the first two levels
of the tree. The helpers are called with what a parsed file gives.
"""

from types import SimpleNamespace
import unittest

from javacheck.rules import errors, errors_flow, errors_resources
from javacheck.syntax import tree_decls, tree_types
from tests.test_branches_support import first_of, source_of

PACKAGE = "java.lang"


def _any_package(name: str) -> str:
    return PACKAGE


class TheTypeThatIsNotAClassType(unittest.TestCase):
    """A primitive type is no JDK class, whatever a rule asks for."""

    def test_each_lookup_says_no(self):
        source = source_of("class A { int x; }")
        primitive = first_of(source, tree_types.PrimitiveType)
        for rule in (
            errors.Err004(),
            errors_flow.Err005(),
            errors_resources.Err006(),
        ):
            with self.subTest(rule=type(rule).__name__):
                self.assertFalse(rule._named(primitive, _any_package, source))

    def test_a_class_type_is_found_by_the_same_call(self):
        source = source_of("class A { Exception x; }")
        declared = first_of(source, tree_types.ClassType)
        for rule in (
            errors.Err004(),
            errors_flow.Err005(),
            errors_resources.Err006(),
        ):
            with self.subTest(rule=type(rule).__name__):
                self.assertTrue(rule._named(declared, _any_package, source))


class TheCatchAroundAThrow(unittest.TestCase):
    def test_a_throw_with_no_boundary_and_no_catch_has_none(self):
        source = source_of("class A { void f() { throw new E(); } }")
        unit = source.parsed.unit
        self.assertIsNone(errors_flow._nearest_catch((unit,)))
        self.assertIsNone(errors_flow._nearest_catch(()))


class TheMainOfTheTopLevelType(unittest.TestCase):
    def test_two_levels_are_not_a_member_of_a_type(self):
        source = source_of("class A { void main() { } }")
        unit = source.parsed.unit
        klass = first_of(source, tree_decls.ClassDecl)
        self.assertFalse(errors._is_main((), source))
        self.assertFalse(errors._is_main((unit,), source))
        self.assertFalse(errors._is_main((unit, klass), source))

    def test_a_second_level_that_is_not_a_type_is_not_main(self):
        source = source_of("@A(x) package p;\nclass B { void main() { } }")
        unit = source.parsed.unit
        package = first_of(source, tree_decls.PackageDecl)
        method = first_of(source, tree_decls.MethodDecl)
        self.assertFalse(errors._is_main((unit, package, method), source))


class TheBracketsRoundTheRootOfAChain(unittest.TestCase):
    def test_a_chain_at_the_start_of_the_tokens_has_no_brackets(self):
        tokens = [
            SimpleNamespace(text=text)
            for text in ("(", "e", ")", ".", "f", "(", ")")
        ]
        chain = SimpleNamespace(root=SimpleNamespace(first=0, last=1))
        source = SimpleNamespace(parsed=SimpleNamespace(tokens=tokens))
        self.assertEqual(errors._bracket_start(chain, source), 0)

    def test_a_chain_at_the_end_of_the_tokens_has_no_brackets(self):
        tokens = [SimpleNamespace(text=text) for text in ("(", "e")]
        chain = SimpleNamespace(root=SimpleNamespace(first=1, last=1))
        source = SimpleNamespace(parsed=SimpleNamespace(tokens=tokens))
        self.assertEqual(errors._bracket_start(chain, source), 1)
