# python-kind: library
"""The test rule (TEST): what `pytest.raises` is told to expect."""

__all__ = ["RULES", "SpecificRaises"]

import ast
from typing import override

from pythoncheck import imports
from pythoncheck.rules import base
from pythoncheck.sources import Source

BROAD = frozenset({"Exception", "BaseException"})
RAISES = frozenset({"pytest.raises"})


def _expects_broad(call: ast.Call, known: dict[str, str]) -> bool:
    # Does a call expect `Exception` or `BaseException`, alone or in a
    # tuple?
    if not call.args:
        return False
    first = call.args[0]
    parts = first.elts if isinstance(first, ast.Tuple) else [first]
    return any(imports.dotted(item, known) in BROAD for item in parts)


def _has_match(call: ast.Call) -> bool:
    # Does a call pass `match=`, or hide it in `**`?
    return any(item.arg in ("match", None) for item in call.keywords)


class SpecificRaises(base.TreeRule):
    """TEST-001: `pytest.raises` names a class and passes `match=`."""

    rule_id = "PYT-TEST-001"
    profiles = base.ONLY_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in imports.called(tree, RAISES)
             if _expects_broad(node, known) or not _has_match(node)],
            source, "an expected exception that is not specific")


RULES = (SpecificRaises,)
