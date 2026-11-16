"""Keywords for sequences: items and uniqueItems."""
import json
from typing import List

from ..keywords.base import Keyword, at
from ..problems import Problem, child
from ..values import to_python
from ...yaml.tree import Alias, Sequence


class ItemsKeyword(Keyword):
    name = "items"

    def check(self, node, schema, path, ctx) -> List[Problem]:
        if not isinstance(node, Sequence):
            return []
        problems = []
        for index, item in enumerate(node.items):
            problems += ctx.validate(item, schema["items"], child(path, str(index)))
        return problems


class UniqueItemsKeyword(Keyword):
    name = "uniqueItems"

    def check(self, node, schema, path, ctx) -> List[Problem]:
        if not isinstance(node, Sequence) or schema["uniqueItems"] is not True:
            return []
        seen = set()
        problems = []
        for index, item in enumerate(node.items):
            if isinstance(item, Alias):
                continue
            key = json.dumps(to_python(item), sort_keys=True, default=str)  # keeps 1, 1.0 and "1" apart
            if key in seen:
                problems.append(at(item, child(path, str(index)), "duplicates an earlier item"))
            seen.add(key)
        return problems
