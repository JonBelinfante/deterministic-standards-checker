# python-kind: test
"""Branches of the core, the rules and the validator (PRD AC6).

They are the ones that the other tests do not reach.
"""

from __future__ import annotations

import hashlib
import io
from pathlib import Path
import re
import runpy
import sys
import tempfile
from unittest import mock
import unittest

from composecheck import cli, sources, values
from composecheck.catalogue import Catalogue, CatalogueError
from composecheck.deadline import Deadline
from composecheck.definitions import defined, references
from composecheck.exits import DidNotRunError, InputError
from composecheck.interpolation import whole_reference
from composecheck.orchestrator import Orchestrator
from composecheck.rules.base import Outcome, Rule, ServiceRule, TreeRule
from composecheck.rules.declared import Config003, Secret003
from composecheck.rules.environment import Secret005
from composecheck.rules.layout import Layout001
from composecheck.rules.names import Naming001
from composecheck.rules.ports import Env005, split_outside_braces
from composecheck.rules.registry import RULES
from composecheck.rules.service import Service005, Service006
from composecheck.rules.structure import Struct006
from composecheck.schema import pin
from composecheck.schema import values as schema_values
from composecheck.schema.keywords import base
from composecheck.schema.keywords.arrays import UniqueItemsKeyword
from composecheck.schema.keywords.base import Keyword
from composecheck.schema.keywords.objects import RequiredKeyword
from composecheck.schema.registry import KeywordRegistry, default_registry
from composecheck.schema.validator import Validator
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.version import __version__
from composecheck.yaml.marks import Mark
from composecheck.yaml.parser import parse
from composecheck.yaml.tree import Alias, Scalar
from tests.fakes import entry


def _source_of(text, kind="complete"):
    raw = text.encode("utf-8")
    document = parse(raw)
    return SourceFile("a.yaml", raw, kind, document.tree, None, document.marks)


def _run_rule(rule, text, kind="complete"):
    return rule.check(_source_of(text, kind))


class _Bare(ServiceRule):
    def check_service(self, name, service, source):
        return Outcome()


class TheEntryPoint(unittest.TestCase):
    def test_python_m_composecheck_runs_the_cli(self):
        out = io.StringIO()
        argv = sys.argv
        sys.argv = ["composecheck", "version"]
        try:
            with (
                mock.patch("sys.stdout", out),
                self.assertRaises(SystemExit) as caught,
            ):
                runpy.run_module("composecheck", run_name="__main__")
        finally:
            sys.argv = argv
        self.assertEqual(caught.exception.code, 0)
        self.assertEqual(out.getvalue(), f"composecheck {__version__}\n")

    def test_a_root_that_is_not_a_directory_is_exit_two(self):
        err = io.StringIO()
        code = cli.main(
            [
                "check",
                "--root",
                "/no/such/root",
                "--env-file",
                ".env",
                "a.yaml",
            ],
            out=io.StringIO(),
            err=err,
        )
        self.assertEqual(code, 2)
        self.assertIn("is not a directory", err.getvalue())

    def test_the_packaged_catalogue_is_used_when_none_is_given(self):
        out = io.StringIO()
        self.assertEqual(cli.main(["rules"], out=out, err=io.StringIO()), 0)
        self.assertEqual(len(out.getvalue().splitlines()), len(RULES))


class TheCatalogueChecks(unittest.TestCase):
    def data(self, **rule_changes):
        base = entry("CMP-TEST-001")
        base.update(rule_changes)
        return {
            "standard": {"name": "Test", "version": 1},
            "constitutionVersion": 1,
            "principles": [{"id": "P1", "name": "One"}],
            "rules": [base],
        }

    def test_a_malformed_document_is_refused(self):
        with self.assertRaises(CatalogueError):
            Catalogue({"standard": {"name": "x", "version": 1}})

    def test_a_rule_id_must_match_its_family(self):
        with self.assertRaises(CatalogueError):
            Catalogue(self.data(family="OTHER"))

    def test_a_rule_repeated_is_refused(self):
        twice = self.data()
        twice["rules"] = twice["rules"] * 2
        with self.assertRaises(CatalogueError) as caught:
            Catalogue(twice)
        self.assertIn("appears twice", str(caught.exception))

    def test_a_bad_stage_tier_or_profile_is_refused(self):
        for change in ({"stage": 9}, {"tiers": "some"}, {"profile": "X"}):
            with (
                self.subTest(change=change),
                self.assertRaises(CatalogueError),
            ):
                Catalogue(self.data(**change))

    def test_an_unknown_principle_is_refused(self):
        with self.assertRaises(CatalogueError):
            Catalogue(self.data(principles=["P9"]))

    def test_an_empty_text_reason_or_fix_is_refused(self):
        for field in ("text", "why", "fix"):
            with self.subTest(field=field), self.assertRaises(CatalogueError):
                Catalogue(self.data(**{field: "  "}))


class TheOrchestratorAndRules(unittest.TestCase):
    def test_a_rule_that_raises_did_not_run_is_passed_through(self):
        class Stops(Rule):
            rule_id = "CMP-TEST-001"

            def check_source(self, source):
                raise DidNotRunError("the rule stopped")

        cat = Catalogue(
            {
                "standard": {"name": "T", "version": 1},
                "constitutionVersion": 1,
                "principles": [{"id": "P1", "name": "One"}],
                "rules": [entry("CMP-TEST-001")],
            }
        )
        orchestrator = Orchestrator(
            cat, [Stops()], lambda: Deadline(lambda: 0)
        )
        with self.assertRaises(DidNotRunError) as caught:
            orchestrator.check([SourceFile("a.yaml", b"", None)])
        self.assertEqual(caught.exception.reason, "the rule stopped")

    def test_the_base_hooks_must_be_written_by_each_rule(self):
        for base in (Rule, TreeRule, ServiceRule):
            first_context = self.subTest(base=base.__name__)
            with first_context, self.assertRaises(TypeError):
                base()
        self.assertEqual(repr(_Bare()), "<_Bare >")
        self.assertEqual(_Bare().short_id, "")

    def test_an_abstract_hook_itself_gives_nothing(self):
        self.assertIsNone(Rule.check_source(_Bare(), None))
        self.assertIsNone(TreeRule.check_tree(_Bare(), {}, None))
        self.assertIsNone(ServiceRule.check_service(_Bare(), "x", None, None))
        self.assertIsNone(Keyword.check(None, None, {}, "", None))

    def test_a_service_rule_on_a_file_with_no_services_is_not_applicable(self):
        self.assertFalse(Service005().check(_source_of("a: 1\n")).applicable)

    def test_an_outcome_defaults_to_not_applicable(self):
        self.assertFalse(Outcome().applicable)


class TheStructuralRules(unittest.TestCase):
    def test_a_scalar_root_gives_no_findings_to_the_structure_rules(self):
        self.assertEqual(_run_rule(Struct006(), "just text\n").findings, [])
        self.assertEqual(_run_rule(Layout001(), "just text\n").findings, [])
        self.assertEqual(_run_rule(Naming001(), "just text\n").findings, [])

    def test_a_dependency_written_as_a_string_is_not_judged(self):
        text = "services:\n  web:\n    image: x\n    depends_on: db\n"
        self.assertEqual(_run_rule(Service006(), text).findings, [])

    def test_a_dockerfile_and_an_inline_dockerfile_together_are_reported(self):
        text = (
            "services:\n  web:\n    build:\n      dockerfile: a\n      "
            "dockerfile_inline: FROM x\n"
        )
        [finding] = _run_rule(Service005(), text).findings
        self.assertIn("cannot both", finding.detail)


class TheDefinitions(unittest.TestCase):
    def test_a_section_on_a_scalar_root_is_empty(self):
        self.assertEqual(defined(parse(b"just text\n").tree, "networks"), {})

    def test_a_section_that_is_not_a_mapping_is_empty(self):
        self.assertEqual(defined(parse(b"networks: x\n").tree, "networks"), {})

    def test_a_long_volume_that_is_not_a_volume_names_nothing(self):
        text = (
            "services:\n  web:\n    volumes:\n      - type: bind\n        "
            "source: ./data\n        target: /x\n"
        )
        self.assertEqual(references(parse(text.encode()).tree, "volumes"), [])

    def test_a_long_secret_with_a_source_is_a_reference(self):
        text = (
            "services:\n  web:\n    secrets:\n      - source: api\n        "
            "target: k\n"
        )
        self.assertEqual(
            [
                name
                for name, _ in references(parse(text.encode()).tree, "secrets")
            ],
            ["api"],
        )


class TheServices(unittest.TestCase):
    def test_services_on_a_scalar_root_or_a_scalar_services_are_empty(self):
        self.assertEqual(service_entries(parse(b"x\n").tree), [])
        self.assertEqual(service_entries(parse(b"services: x\n").tree), [])


class TheResourceBranches(unittest.TestCase):
    def test_an_external_secret_is_not_judged_for_its_source(self):
        self.assertEqual(
            _run_rule(
                Secret003(), "secrets:\n  db:\n    external: true\n"
            ).findings,
            [],
        )

    def test_a_secret_that_is_only_a_scalar_names_no_source(self):
        [finding] = _run_rule(Secret003(), "secrets:\n  db: x\n").findings
        self.assertIn("names no source", finding.detail)

    def test_a_config_with_content_may_not_also_have_a_file(self):
        text = "configs:\n  app:\n    content: a\n    file: ./a\n"
        [finding] = _run_rule(Config003(), text).findings
        self.assertIn("exactly one", finding.detail)

    def test_no_secrets_section_is_not_applicable(self):
        self.assertFalse(_run_rule(Secret003(), "services: {}\n").applicable)


class TheEnvironmentBranches(unittest.TestCase):
    def test_an_environment_value_with_no_text_is_reported(self):
        text = "services:\n  web:\n    environment:\n      DB_PASSWORD:\n"
        [finding] = _run_rule(Secret005(), text).findings
        self.assertIn("path under /run/secrets/", finding.detail)

    def test_a_non_scalar_environment_value_is_a_literal(self):
        text = (
            "services:\n  web:\n    environment:\n      DB_PASSWORD:\n        "
            "a: 1\n"
        )
        [finding] = _run_rule(Secret005(), text).findings
        self.assertIn("literal", finding.detail)

    def test_a_port_with_an_address_judges_both_ports(self):
        text = (
            "services:\n  web:\n    ports:\n      - "
            '"127.0.0.1:${WEB_PORT}:${WEB_CONTAINER_PORT}"\n'
        )
        source = _source_of(text)
        source.env.update({"WEB_PORT": "8080", "WEB_CONTAINER_PORT": "80"})
        self.assertEqual(Env005().check(source).findings, [])

    def test_a_port_with_too_many_fields_is_not_readable(self):
        [finding] = _run_rule(
            Env005(), 'services:\n  web:\n    ports:\n      - "a:b:c:d"\n'
        ).findings
        self.assertIn("not in a form", finding.detail)

    def test_a_port_variable_with_no_value_is_reported(self):
        [finding] = _run_rule(
            Env005(), "services:\n  web:\n    environment:\n      APP_PORT:\n"
        ).findings
        self.assertIn("has no value", finding.detail)

    def test_a_plain_word_is_not_a_reference(self):
        self.assertIsNone(whole_reference("plain"))

    def test_the_split_keeps_braces_together(self):
        self.assertEqual(
            split_outside_braces("${A:-1:2}:3", ":"), ["${A:-1:2}", "3"]
        )
        self.assertEqual(split_outside_braces("a}b:c", ":"), ["a}b", "c"])


class TheSchemaBranches(unittest.TestCase):
    def check(self, text, schema):
        return [
            (problem.path, problem.message)
            for problem in Validator(schema, default_registry()).validate(
                parse(text.encode()).tree, schema
            )
        ]

    def test_additional_properties_with_a_schema_checks_each_extra_key(self):
        schema = {
            "properties": {},
            "additionalProperties": {"type": "integer"},
        }
        self.assertEqual(
            self.check("x: y\n", schema),
            [("/x", "expected an integer, found string")],
        )

    def test_unevaluated_properties_checks_each_other_key(self):
        schema = {
            "properties": {"a": {}},
            "unevaluatedProperties": {"type": "integer"},
        }
        self.assertEqual(
            self.check("a: x\nb: y\n", schema),
            [("/b", "expected an integer, found string")],
        )

    def test_required_on_a_scalar_is_not_judged(self):
        self.assertEqual(self.check("x\n", {"required": ["a"]}), [])

    def test_unique_items_skips_an_alias(self):
        schema = {"type": "array", "uniqueItems": True}
        self.assertEqual(self.check("- *x\n- *y\n", schema), [])

    def test_value_keywords_do_not_judge_references_or_aliases(self):
        self.assertEqual(
            self.check("a: ${X}\n", {"properties": {"a": {"enum": ["p"]}}}), []
        )
        with mock.patch.dict(
            base.PINNED_PATTERNS, {"^p$": re.compile(r"^p$")}
        ):
            self.assertEqual(
                self.check(
                    "a: ${X}\n", {"properties": {"a": {"pattern": "^p$"}}}
                ),
                [],
            )
        self.assertEqual(
            self.check("a: ${X}\n", {"properties": {"a": {"minimum": 3}}}), []
        )
        self.assertEqual(
            self.check("a: 1\n", {"properties": {"a": {"pattern": "^p$"}}}), []
        )
        self.assertEqual(
            self.check(
                "a: &x 1\nb: *x\n", {"properties": {"b": {"enum": ["p"]}}}
            ),
            [],
        )

    def test_a_minimum_is_checked(self):
        self.assertEqual(
            len(self.check("a: 0\n", {"properties": {"a": {"minimum": 1}}})), 1
        )

    def test_type_of_an_alias_and_of_a_null_word(self):
        self.assertEqual(schema_values.type_of(Alias(1, 1, "x"))[0], "alias")
        self.assertEqual(
            schema_values.type_of(Scalar(1, 1, "~", "plain")), ("null", None)
        )

    def test_to_python_of_mappings_and_sequences(self):
        self.assertEqual(
            schema_values.to_python(parse(b"a: [1, b]\n").tree),
            {"a": [1, "b"]},
        )

    def test_the_validator_evaluates_extras_and_combinators(self):
        validator = Validator({}, default_registry())
        mapping = parse(b"a: 1\nb: 2\n").tree
        self.assertEqual(
            validator.evaluated(mapping, {"additionalProperties": True}),
            {"a", "b"},
        )
        self.assertEqual(
            validator.evaluated(
                mapping, {"anyOf": [{"properties": {"a": {}}}]}
            ),
            {"a"},
        )

    def test_a_keyword_name_can_be_registered_once_only(self):
        registry = KeywordRegistry()
        registry.register(RequiredKeyword())
        with self.assertRaises(ValueError):
            registry.register(RequiredKeyword())

    def test_the_keyword_interface_must_be_written(self):
        with self.assertRaises(TypeError):
            Keyword()
        self.assertEqual(
            repr(UniqueItemsKeyword()), "<UniqueItemsKeyword uniqueItems>"
        )


class TheSchemaPin(unittest.TestCase):
    def test_a_schema_that_is_not_an_object_is_refused(self):
        data = b"[1]"
        with self.assertRaises(DidNotRunError):
            pin.check_bytes(data, hashlib.sha256(data).hexdigest())

    def test_a_missing_packaged_schema_is_refused(self):
        pin.load.cache_clear()
        try:
            patched = mock.patch(
                "composecheck.schema.pin.pkgutil.get_data", return_value=None
            )
            refusal = self.assertRaises(DidNotRunError)
            with patched, refusal:
                pin.load()
        finally:
            pin.load.cache_clear()


class TheValuesFile(unittest.TestCase):
    def test_lines_without_a_value_are_skipped_and_quotes_are_removed(self):
        parsed = values.parse(b"# comment\n\nNO_VALUE\nA='x'\nB=\"y\"\nC=z\n")
        self.assertEqual(parsed, {"A": "x", "B": "y", "C": "z"})


class TheSourcesReadErrors(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / "a.yaml").write_bytes(b"x: 1\n")
        (self.root / ".env").write_bytes(b"A=1\n")

    def tearDown(self):
        self._dir.cleanup()

    def test_a_file_that_cannot_be_read_is_an_input_error(self):
        patched = mock.patch(
            "pathlib.Path.read_bytes", side_effect=OSError("denied")
        )
        refusal = self.assertRaises(InputError)
        with patched, refusal as caught:
            sources.load(self.root, ["a.yaml"])
        self.assertIn("cannot be read", str(caught.exception))

    def test_an_env_file_that_cannot_be_opened_is_an_input_error(self):
        patched = mock.patch(
            "pathlib.Path.open", side_effect=OSError("denied")
        )
        refusal = self.assertRaises(InputError)
        with patched, refusal as caught:
            sources.require_env_file(self.root, ".env")
        self.assertIn("cannot be read", str(caught.exception))


class TheMarks(unittest.TestCase):
    def test_a_mark_records_its_kind_and_place(self):
        self.assertEqual(Mark("alias", 1, 2, "x").kind, "alias")
