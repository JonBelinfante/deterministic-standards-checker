# python-kind: test
"""The schema validator (P3-1 to P3-6; decision 002; section 4).

Each keyword has a pass and a fail case on a small schema of its own;
the pin refuses a changed file and an unsupported keyword.
"""

from __future__ import annotations

from decimal import Decimal
import hashlib
import json
import pkgutil
import re
import unittest
from unittest import mock

from composecheck.exits import DidNotRunError
from composecheck.schema import pin
from composecheck.schema.keywords import base
from composecheck.schema.registry import default_registry
from composecheck.schema.validator import Validator
from composecheck.schema.values import type_of
from composecheck.yaml.parser import parse


def _check(text, schema):
    validator = Validator(schema, default_registry())
    return [
        (problem.path, problem.message)
        for problem in validator.validate(
            parse(text.encode("utf-8")).tree, schema
        )
    ]


class TheKeywords(unittest.TestCase):
    def test_type(self):
        self.assertEqual(
            _check("a: 1\n", {"properties": {"a": {"type": "integer"}}}), []
        )
        self.assertEqual(
            _check("a: x\n", {"properties": {"a": {"type": "integer"}}}),
            [("/a", "expected an integer, found string")],
        )

    def test_type_lists_and_null(self):
        schema = {"properties": {"a": {"type": ["string", "null"]}}}
        self.assertEqual(_check("a:\n", schema), [])
        self.assertEqual(
            _check("a: [1]\n", schema),
            [("/a", "expected a string or a null, found array")],
        )

    def test_enum(self):
        schema = {"properties": {"a": {"enum": ["host", "private"]}}}
        self.assertEqual(_check("a: host\n", schema), [])
        self.assertEqual(len(_check("a: other\n", schema)), 1)

    def test_pattern(self):
        schema = {"properties": {"a": {"pattern": "^[a-z]+$"}}}
        self.assertEqual(_check("a: abc\n", schema), [])
        self.assertEqual(len(_check("a: ABC\n", schema)), 1)

    def test_minimum_and_maximum(self):
        schema = {
            "properties": {
                "a": {"type": "integer", "minimum": 1, "maximum": 10}
            }
        }
        self.assertEqual(_check("a: 5\n", schema), [])
        self.assertEqual(len(_check("a: 11\n", schema)), 1)

    def test_required_and_additional_properties(self):
        schema = {
            "type": "object",
            "required": ["a"],
            "properties": {"a": {}},
            "additionalProperties": False,
        }
        self.assertEqual(_check("a: 1\n", schema), [])
        self.assertEqual(
            _check("b: 1\n", schema),
            [
                ("", "is missing the required key a"),
                ("/b", "is not allowed here"),
            ],
        )

    def test_pattern_properties(self):
        schema = {
            "patternProperties": {"^x-": {"type": "integer"}},
            "additionalProperties": False,
        }
        self.assertEqual(_check("x-a: 1\n", schema), [])
        self.assertEqual(len(_check("x-a: y\n", schema)), 1)

    def test_unevaluated_properties_counts_what_allof_evaluated(self):
        schema = {
            "allOf": [{"properties": {"a": {}}}],
            "unevaluatedProperties": False,
        }
        self.assertEqual(_check("a: 1\n", schema), [])
        self.assertEqual(
            _check("b: 1\n", schema), [("/b", "is not allowed here")]
        )

    def test_items_and_unique_items(self):
        schema = {
            "properties": {
                "a": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "uniqueItems": True,
                }
            }
        }
        self.assertEqual(_check("a: [1, 2]\n", schema), [])
        self.assertEqual(
            _check("a: [1, 1]\n", schema),
            [("/a/1", "duplicates an earlier item")],
        )
        self.assertEqual(len(_check("a: [1, x]\n", schema)), 1)

    def test_unique_items_keeps_one_and_true_apart(self):
        schema = {"uniqueItems": True}
        self.assertEqual(_check("- 1\n- true\n", schema), [])


class TheCombiningKeywords(unittest.TestCase):
    def test_all_of(self):
        schema = {"allOf": [{"type": "string"}, {"pattern": "^a"}]}
        with mock.patch.dict(base.PINNED_PATTERNS, {"^a": re.compile(r"^a")}):
            self.assertEqual(_check("abc\n", schema), [])
            self.assertEqual(len(_check("bcd\n", schema)), 1)

    def test_any_of(self):
        schema = {"anyOf": [{"type": "string"}, {"type": "integer"}]}
        self.assertEqual(_check("1\n", schema), [])
        self.assertEqual(
            _check("[]\n", schema), [("", "matches none of the allowed forms")]
        )

    def test_one_of_refuses_two_matches(self):
        schema = {"oneOf": [{"type": "integer"}, {"type": "number"}]}
        self.assertEqual(
            _check("1\n", schema),
            [("", "matches more than one of the allowed forms")],
        )
        self.assertEqual(_check("1.5\n", schema), [])

    def test_ref_into_defs(self):
        schema = {
            "$defs": {"port": {"type": "integer"}},
            "properties": {"a": {"$ref": "#/$defs/port"}},
        }
        self.assertEqual(_check("a: 80\n", schema), [])
        self.assertEqual(len(_check("a: x\n", schema)), 1)

    def test_a_remote_reference_is_refused(self):
        with self.assertRaises(DidNotRunError):
            Validator({}, default_registry()).resolve(
                "https://example.com/schema.json"
            )

    def test_an_unknown_keyword_is_refused_by_the_registry(self):
        with self.assertRaises(KeyError):
            default_registry().get("if")

    def test_a_bare_reference_is_accepted_where_a_number_is_expected(self):
        schema = {"properties": {"a": {"type": "integer", "minimum": 1}}}
        self.assertEqual(_check("a: ${PORT}\n", schema), [])
        self.assertEqual(len(_check("a: x${PORT}\n", schema)), 1)

    def test_an_alias_is_not_judged(self):
        self.assertEqual(
            _check(
                "a: &x 1\nb: *x\n", {"properties": {"b": {"type": "object"}}}
            ),
            [],
        )


class ThePin(unittest.TestCase):
    def test_every_pattern_of_the_pinned_schema_is_compiled(self):
        self.assertEqual(_patterns_in(pin.load()), set(base.PINNED_PATTERNS))
        for text, compiled in base.PINNED_PATTERNS.items():
            if compiled.flags & re.VERBOSE:
                continue  # the pull policy, judged below
            with self.subTest(pattern=text):
                self.assertEqual(compiled.pattern, text)

    def test_the_pull_policy_pattern_takes_whole_periods_only(self):
        (policy,) = [text for text in base.PINNED_PATTERNS if "every_" in text]
        for value, taken in (
            ("always", True),
            ("every_1w", True),
            ("every_12h30m5s", True),
            ("every_", False),
            ("every_1", False),
            ("every_d", False),
            ("every_1dh", False),
            ("every_1d2", False),
            ("sometimes", False),
        ):
            with self.subTest(value=value):
                self.assertEqual(base.matches(policy, value), taken)

    def test_a_pattern_with_no_compiled_form_is_an_error(self):
        with self.assertRaises(KeyError):
            base.matches("^not pinned$", "x")

    def test_the_packaged_schema_is_the_pinned_one(self):
        self.assertEqual(
            hashlib.sha256(_open_packaged()).hexdigest(), pin.SHA256
        )
        self.assertIn("services", pin.load()["properties"])

    def test_a_changed_file_is_refused(self):
        changed = _open_packaged() + b" "
        with self.assertRaises(DidNotRunError):
            pin.check_bytes(changed)

    def test_an_unsupported_keyword_is_refused_even_with_a_matching_hash(self):
        schema = {"properties": {"a": {"if": {"type": "string"}}}}
        data = json.dumps(schema).encode()
        with self.assertRaises(DidNotRunError) as caught:
            pin.check_bytes(data, hashlib.sha256(data).hexdigest())
        self.assertIn("'if'", caught.exception.reason)

    def test_a_tuple_form_of_items_is_refused(self):
        data = json.dumps({"items": [{"type": "string"}]}).encode()
        with self.assertRaises(DidNotRunError):
            pin.check_bytes(data, hashlib.sha256(data).hexdigest())


class TheScalarDecisions(unittest.TestCase):
    """Decision 011: how scalars are typed.

    Plain scalars are typed as YAML core values; quoted and block
    scalars are strings; a quoted bare reference is accepted like a
    plain one; numbers are exact decimals.
    """

    def test_plain_scalars_are_typed_as_yaml_core_values(self):
        types = {
            key: type_of(node)[0]
            for key, node in parse(
                b'a: true\nb: 1\nc: 1.5\nd: ~\ne:\nf: "8080"\ng: x\nh: 1e3\n'
            ).tree.items()
        }
        self.assertEqual(
            types,
            {
                "a": "boolean",
                "b": "integer",
                "c": "number",
                "d": "null",
                "e": "null",
                "f": "string",
                "g": "string",
                "h": "number",
            },
        )

    def test_a_quoted_number_is_a_string(self):
        schema = {"properties": {"a": {"type": "integer"}}}
        self.assertEqual(len(_problems('a: "8080"\n', schema)), 1)

    def test_a_quoted_reference_is_accepted_for_an_integer(self):
        schema = {"properties": {"a": {"type": "integer"}}}
        self.assertEqual(_problems('a: "${PORT}"\n', schema), [])

    def test_a_number_is_an_exact_decimal(self):
        self.assertEqual(
            type_of(parse(b"a: 1.5\n").tree.get("a")),
            ("number", Decimal("1.5")),
        )


def _patterns_in(schema):
    """Find every pattern that a schema holds.

    Args:
        schema: A schema, or a part of one.

    Returns:
        The texts of the patterns.
    """
    found = set()
    if isinstance(schema, dict):
        if isinstance(schema.get("pattern"), str):
            found.add(schema["pattern"])
        found.update(schema.get("patternProperties", {}))
        schema = list(schema.values())
    if isinstance(schema, list):
        for part in schema:
            found |= _patterns_in(part)
    return found


def _open_packaged():
    return pkgutil.get_data("composecheck", pin.PACKAGED)


def _problems(text, schema):
    return [
        problem.message
        for problem in Validator(schema, default_registry()).validate(
            parse(text.encode()).tree, schema
        )
    ]
