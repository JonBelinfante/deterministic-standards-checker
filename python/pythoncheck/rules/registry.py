# python-kind: library
"""The list of rules: every rule class of every family, in one place.

A family module ends with `RULES`, a tuple of its rule classes. A new
family is one import and one name in `FAMILIES`. The rules are made once
and sorted by identifier, so the order never depends on the order of the
imports.
"""

__all__ = ["FAMILIES", "all_rules"]

import itertools

from pythoncheck.rules import (
    annotation_forms,
    annotations,
    base,
    classes,
    comments,
    constants,
    data,
    docstrings,
    dynamism,
    exceptions,
    flow,
    functions,
    header,
    idioms,
    importing,
    io_calls,
    layout_bytes,
    layout_lines,
    layout_style,
    logs,
    naming,
    naming_files,
    naming_members,
    patterns,
    performance,
    scoping,
    security,
    structure,
    testing,
    toplevel,
)

# The rule families, as modules that each end with `RULES`.
FAMILIES: tuple[object, ...] = (
    annotation_forms,
    annotations,
    classes,
    comments,
    constants,
    data,
    docstrings,
    dynamism,
    exceptions,
    flow,
    functions,
    header,
    idioms,
    importing,
    io_calls,
    layout_bytes,
    layout_lines,
    layout_style,
    logs,
    naming,
    naming_files,
    naming_members,
    patterns,
    performance,
    scoping,
    security,
    structure,
    testing,
    toplevel,
)


def all_rules() -> tuple[base.Rule, ...]:
    """Make every rule.

    Returns:
        One instance of each rule class, sorted by identifier.

    Raises:
        ValueError: Two rules have the same identifier.
    """
    classes = itertools.chain.from_iterable(
        family.RULES for family in FAMILIES
    )
    rules = [cls() for cls in classes]
    rules.sort(key=lambda rule: rule.rule_id)
    for first, second in zip(rules, rules[1:], strict=False):
        if first.rule_id == second.rule_id:
            raise ValueError(f"rule {first.rule_id} appears twice")
    return tuple(rules)
