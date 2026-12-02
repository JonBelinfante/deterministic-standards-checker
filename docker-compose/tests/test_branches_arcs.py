# python-kind: test
"""The branch arcs that the other tests do not take (PRD AC6).

Each test drives one arc named in the comment; the arc is `file:from ->
to`, with the line numbers of the code as it stood (tools/branch.py).
"""

from __future__ import annotations

import json
import unittest

from composecheck import verdict
from composecheck.definitions import key_node, references
from composecheck.rules.environment import Secret005
from composecheck.rules.ports import Env005
from composecheck.rules.layout import Layout001
from composecheck.rules.resources import Volume005
from composecheck.schema.registry import default_registry
from composecheck.schema.validator import Validator
from composecheck.sources import SourceFile
from composecheck.yaml.parser import parse
from tests.fakes import catalogue, entry
from tests.test_branches_yaml import fails


def source_of(text, kind="complete"):
    raw = text.encode("utf-8")
    document = parse(raw)
    return SourceFile("a.yaml", raw, kind, document.tree, None, document.marks)


class TheArcs(unittest.TestCase):
    def test_definitions_18_to_22_a_node_that_is_not_a_mapping_has_no_key(self):
        self.assertIsNone(key_node(parse(b"x\n").tree, "a"))

    def test_definitions_63_to_65_a_mapping_volume_names_nothing(self):
        text = "services:\n  web:\n    volumes:\n      a: b\n"
        self.assertEqual(references(parse(text.encode()).tree, "volumes"), [])

    def test_environment_47_to_46_a_list_item_that_is_not_a_scalar_names_no_variable(self):
        text = "services:\n  web:\n    environment:\n      - {a: 1}\n"
        self.assertEqual(Secret005().check(source_of(text)).findings, [])

    def test_environment_199_to_196_a_port_item_that_is_neither_text_nor_a_mapping(self):
        text = "services:\n  web:\n    ports:\n      - - 80\n"
        self.assertEqual(Env005().check(source_of(text)).findings, [])

    def test_environment_202_to_200_a_long_port_field_that_is_not_text(self):
        text = (
            "services:\n  web:\n    ports:\n      - published:\n          a: "
            "1\n        target: 80\n"
        )
        self.assertEqual(
            [f.detail for f in Env005().check(source_of(text)).findings],
            ["the target must be a bare ${VAR} reference, not a literal"])

    def test_environment_206_to_205_an_expose_item_that_is_not_text(self):
        text = "services:\n  web:\n    expose:\n      - a: 1\n"
        self.assertEqual(Env005().check(source_of(text)).findings, [])

    def test_layout_21_to_15_two_keys_with_the_same_rank_are_in_order(self):
        text = "x-a: 1\nx-b: 2\nservices:\n  web:\n    image: x\n"
        self.assertEqual(Layout001().check(source_of(text)).findings, [])

    def test_resources_86_to_90_a_volume_item_that_is_a_sequence_is_not_a_bind_mount(self):
        text = "services:\n  web:\n    volumes:\n      - - ./data:/x\n"
        self.assertEqual(Volume005().check(source_of(text)).findings, [])

    def test_resources_88_to_90_a_long_volume_that_is_not_a_bind_mount(self):
        text = (
            "services:\n  web:\n    volumes:\n      - type: volume\n        "
            "source: /abs\n        target: /x\n"
        )
        self.assertEqual(Volume005().check(source_of(text)).findings, [])

    def test_objects_54_to_49_additional_properties_true_judges_nothing(self):
        validator = Validator({}, default_registry())
        schema = {"properties": {}, "additionalProperties": True}
        self.assertEqual(validator.validate(parse(b"x: 1\n").tree, schema), [])

    def test_objects_84_to_79_unevaluated_properties_true_judges_nothing(self):
        validator = Validator({}, default_registry())
        schema = {"properties": {}, "unevaluatedProperties": True}
        self.assertEqual(validator.validate(parse(b"x: 1\n").tree, schema), [])

    def test_validator_62_to_61_an_invalid_alternative_adds_no_evaluated_keys(self):
        validator = Validator({}, default_registry())
        schema = {"anyOf": [{"required": ["zz"]}, {"properties": {"a": {}}}]}
        self.assertEqual(
            validator.evaluated(parse(b"a: 1\n").tree, schema), {"a"}
        )

    def test_verdict_71_to_91_a_run_with_no_files_renders(self):
        cat = catalogue(entry("CMP-TEST-001"))
        built = verdict.build(
            cat,
            [],
            rules_checked=1,
            checker_version="x",
            inputs=[],
            env_files=[]
        )
        self.assertEqual(json.loads(verdict.render_json(built))["files"], [])

    def test_scalars_107_to_116_a_flow_plain_that_runs_to_the_end_of_the_file(self):
        fails("a: [xyz", "never closed")

    def test_scalars_175_to_178_a_block_scalar_at_the_end_of_the_file(self):
        self.assertEqual(parse(b"a: |").tree.get("a").value, "")
