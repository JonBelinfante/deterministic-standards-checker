# python-kind: library
"""The list of rules: every rule class of every family, in one place.

A family module ends with `RULES`, a tuple of its rule classes. A new
family is one import and one name in `FAMILIES`, which `rule_skeleton`
adds.
"""

__all__ = ["FAMILIES", "all_rules"]

import itertools

from javacheck import config
from javacheck.rules import (
    annotations,
    api_output,
    api_text,
    api,
    base,
    classes,
    classes_extra,
    comments,
    concurrency,
    documentation,
    errors,
    errors_flow,
    errors_resources,
    filename,
    flow,
    flow_extra,
    idioms_data,
    idioms_forms,
    idioms_strings,
    idioms_switch,
    immutability,
    immutability_types,
    imports,
    lambdas,
    lambdas_streams,
    layout_bytes,
    layout_lines,
    layout_style,
    magic_numbers,
    methods,
    naming,
    naming_members,
    optional,
    security,
    structure,
    testfiles,
    toplevel,
    typeuse,
)

# The rule families, as modules that each end with `RULES`.
FAMILIES: tuple[object, ...] = (
    annotations,
    api_output,
    api_text,
    api,
    classes,
    classes_extra,
    comments,
    concurrency,
    documentation,
    errors,
    errors_flow,
    errors_resources,
    filename,
    flow,
    flow_extra,
    idioms_data,
    idioms_forms,
    idioms_strings,
    idioms_switch,
    immutability,
    immutability_types,
    imports,
    lambdas,
    lambdas_streams,
    layout_bytes,
    layout_lines,
    layout_style,
    magic_numbers,
    methods,
    naming,
    naming_members,
    optional,
    security,
    structure,
    testfiles,
    toplevel,
    typeuse,
)


def all_rules(
    limits: config.Thresholds | None = None,
) -> tuple[base.Rule, ...]:
    """Make every rule, with the limits in force (Java decision 010).

    Args:
        limits: The three tunable limits; the defaults when None.

    Returns:
        One instance of each rule class, sorted by identifier.

    Raises:
        ValueError: Two rules have the same identifier.
    """
    classes = itertools.chain.from_iterable(
        family.RULES for family in FAMILIES
    )
    rules = [cls(limits) for cls in classes]
    rules.sort(key=lambda rule: rule.rule_id)
    for first, second in itertools.pairwise(rules):
        if first.rule_id == second.rule_id:
            raise ValueError(f"rule {first.rule_id} appears twice")
    return tuple(rules)
