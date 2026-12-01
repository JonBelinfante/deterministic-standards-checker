# python-kind: test
"""The naming rules R6-1: NAME-001 to NAME-005."""

import ast
import unittest

from pythoncheck import nodes, scope_model, scopes
from pythoncheck.rules import naming
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
TEST = "# python-kind: test\n"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


def _binding_of(text: str, name: str) -> scope_model.Binding:
    facts = scopes.analyse(ast.parse(text))
    return next(item for item in facts.bindings if item.name == name)


class EveryNamingRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in naming.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_no_name_to_judge_has_no_finding(self):
        for cls in naming.RULES:
            outcome = cls().check(_source_of(LIB))
            self.assertEqual((outcome.applicable, outcome.findings),
                             (True, ()), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in naming.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in naming.RULES],
                         ["001", "002", "003", "004", "005"])


class TheHelpers(unittest.TestCase):
    def test_call_name_reads_a_call_a_name_and_an_attribute(self):
        def name_of(text: str) -> str:
            return nodes.call_name(ast.parse(text).body[0].value)

        self.assertEqual(name_of("TypeVar('T')"), "TypeVar")
        self.assertEqual(name_of("typing.TypeVar('T')"), "TypeVar")
        self.assertEqual(name_of("Base"), "Base")
        self.assertEqual(name_of("a.Base"), "Base")
        self.assertEqual(name_of("Generic[T]"), "")
        self.assertEqual(name_of("1"), "")

    def test_a_type_binding_is_found_by_its_call_or_its_annotation(self):
        self.assertTrue(naming.is_type_binding(
            _binding_of("T = TypeVar('T')\n", "T")))
        self.assertTrue(naming.is_type_binding(
            _binding_of("T: TypeAlias = int\n", "T")))
        self.assertTrue(naming.is_type_binding(
            _binding_of("T: TypeVar = TypeVar('T')\n", "T")))
        self.assertFalse(naming.is_type_binding(
            _binding_of("T: int = 1\n", "T")))
        self.assertFalse(naming.is_type_binding(_binding_of("T = 1\n", "T")))
        self.assertFalse(naming.is_type_binding(
            _binding_of("for T in x:\n    pass\n", "T")))

    def test_the_exception_names_are_found_through_the_file(self):
        tree = ast.parse(
            "class A(Exception):\n    pass\n\n\nclass B(A):\n    pass\n\n\n"
            "class C(B):\n    pass\n\n\nclass D:\n    pass\n"
        )
        self.assertEqual(naming.exception_names(tree), {"A", "B", "C"})


class TheSnakeRule(unittest.TestCase):
    rule = naming.SnakeCase()

    def test_the_words_say_what_is_wrong(self):
        (found,) = self.rule.check(_source_of(LIB + "myVar = 1\n")).findings
        self.assertEqual(found.detail, "a name that is not snake case")

    def test_a_hook_is_allowed_only_in_a_test(self):
        text = "class A:\n    def setUp(self):\n        pass\n"
        self.assertEqual(_positions(self.rule, TEST + text), [])
        self.assertEqual(_positions(self.rule, LIB + text), [(3, 5)])

    def test_the_column_counts_characters(self):
        text = LIB + 'text = "\u00e9"; myVar = 1\n'
        self.assertEqual(_positions(self.rule, text), [(2, 13)])


class TheClassRule(unittest.TestCase):
    rule = naming.ClassNames()

    def test_the_words_say_which_fault(self):
        text = (LIB + "class bad:\n    pass\n\n\n"
                "class Worse(Exception):\n    pass\n")
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, [
            "a type name that is not Pascal case",
            "the name of an exception class does not end in `Error`"])

    def test_a_warning_wants_warning(self):
        text = LIB + "class Alert(Warning):\n    pass\n"
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertIn("`Warning`", found.detail)

    def test_a_base_with_brackets_is_read_by_its_name(self):
        text = LIB + "class Box(Generic[T]):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_class_with_no_base_is_not_an_exception(self):
        text = LIB + "class Alert:\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheConstantRule(unittest.TestCase):
    rule = naming.ConstantNames()

    def test_a_name_assigned_a_literal_in_two_places_is_not_a_constant(self):
        text = LIB + "limit = 5\nif limit:\n    limit = 6\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_name_that_is_also_a_function_is_not_a_constant(self):
        text = LIB + "limit = 5\n\n\ndef limit():\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_position_is_the_name(self):
        text = LIB + "x = 1\nlimit: int = 5\n"
        self.assertEqual(_positions(self.rule, text), [(2, 1), (3, 1)])

    def test_an_annotation_with_no_value_is_not_a_constant(self):
        self.assertEqual(_positions(self.rule, LIB + "limit: int\n"), [])


class TheBuiltinRule(unittest.TestCase):
    rule = naming.NoShadowedBuiltins()

    def test_the_words_do_not_name_the_builtin(self):
        (found,) = self.rule.check(_source_of(LIB + "input = 1\n")).findings
        self.assertEqual(found.detail, "a name that hides a builtin")

    def test_a_name_in_a_test_is_judged_too(self):
        self.assertEqual(_positions(self.rule, TEST + "id = 1\n"), [(2, 1)])


class TheLetterRule(unittest.TestCase):
    rule = naming.NoSingleLetterNames()

    def test_the_words_say_what_is_wrong(self):
        (found,) = self.rule.check(_source_of(LIB + "n = 1\n")).findings
        self.assertEqual(found.detail, "a name of one letter")

    def test_a_type_variable_made_by_a_call_in_a_class_is_allowed(self):
        text = LIB + "class Holder:\n    T = TypeVar('T')\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_param_spec_and_a_tuple_variable_are_type_variables(self):
        text = (LIB + "P = ParamSpec('P')\nV = TypeVarTuple('V')\n"
                "def func[*S, **R](x: S) -> R:\n    pass\n")
        self.assertEqual(_positions(self.rule, text), [(4, 19)])
