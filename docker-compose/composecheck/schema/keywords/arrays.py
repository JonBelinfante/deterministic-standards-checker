# python-kind: library
"""Keywords for sequences: items and uniqueItems."""

from __future__ import annotations

import json

from composecheck.schema.keywords.base import Keyword, at
from composecheck.schema.problems import Problem, child
from composecheck.schema.values import to_python
from composecheck.yaml.tree import Alias, Sequence


class ItemsKeyword(Keyword):
    name = "items"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Sequence):
            return []
        problems = []
        for index, item in enumerate(node.items):
            problems += ctx.validate(
                item, schema["items"], child(path, str(index))
            )
        return problems


class UniqueItemsKeyword(Keyword):
    name = "uniqueItems"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if not isinstance(node, Sequence) or schema["uniqueItems"] is not True:
            return []
        seen = set()
        problems = []
        for index, item in enumerate(node.items):
            if isinstance(item, Alias):
                continue
            # keeps 1, 1.0 and "1" apart
            key = json.dumps(to_python(item), sort_keys=True, default=str)
            if key in seen:
                problems.append(
                    at(
                        item,
                        child(path, str(index)),
                        "duplicates an earlier item"
                    )
                )
            seen.add(key)
        return problems
