# python-kind: library
"""Keywords for mappings: properties, patternProperties, additionalProperties, required and unevaluatedProperties."""

from __future__ import annotations

import re

from composecheck.schema.keywords.base import Keyword, at
from composecheck.schema.problems import Problem, child
from composecheck.yaml.tree import Mapping


def _matches_pattern(schema: dict, key: str) -> bool:
    return any(
        re.search(pattern, key) for pattern
        in schema.get("patternProperties", {})
    )


class PropertiesKeyword(Keyword):
    name = "properties"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Mapping):
            return []
        problems = []
        for key, value in node.entries:
            if key.value in schema["properties"]:
                problems += ctx.validate(
                    value,
                    schema["properties"][key.value],
                    child(path, key.value)
                )
        return problems


class PatternPropertiesKeyword(Keyword):
    name = "patternProperties"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Mapping):
            return []
        problems = []
        for key, value in node.entries:
            for pattern, sub in schema["patternProperties"].items():
                if re.search(pattern, key.value):
                    problems += ctx.validate(
                        value, sub, child(path, key.value)
                    )
        return problems


class AdditionalPropertiesKeyword(Keyword):
    name = "additionalProperties"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Mapping):
            return []
        argument = schema["additionalProperties"]
        problems = []
        for key, value in node.entries:
            if key.value in schema.get("properties", {}) or _matches_pattern(
                schema, key.value
            ):
                continue
            if argument is False:
                problems.append(
                    at(key, child(path, key.value), "is not allowed here")
                )
            elif isinstance(argument, dict):
                problems += ctx.validate(
                    value, argument, child(path, key.value)
                )
        return problems


class RequiredKeyword(Keyword):
    name = "required"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Mapping):
            return []
        present = set(node.keys())
        return [at(node, path, f"is missing the required key {key}")
                for key in schema["required"] if key not in present]


class UnevaluatedPropertiesKeyword(Keyword):
    name = "unevaluatedProperties"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Mapping):
            return []
        evaluated = ctx.evaluated(node, schema)
        argument = schema["unevaluatedProperties"]
        problems = []
        for key, value in node.entries:
            if key.value in evaluated:
                continue
            if argument is False:
                problems.append(
                    at(key, child(path, key.value), "is not allowed here")
                )
            elif isinstance(argument, dict):
                problems += ctx.validate(
                    value, argument, child(path, key.value)
                )
        return problems
