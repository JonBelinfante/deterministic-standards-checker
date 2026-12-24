# python-kind: library
"""The clauses of IDIOM-002, one for each statement.

A `switch` statement that is the last statement of its method, and
whose every arm, `default` included, is one `return` with a value or
one `throw`, is a finding. The standard's table has no row for
IDIOM-002, so the default position applies: the first token of the
statement, the `switch` keyword, once for each `switch`. Jon's
readings (Q152, Q155, Q156): a `default` is not required, so a
`switch` with no `default` whose arms all return or throw is a
finding; the arrow and the colon forms both count, and a group of
stacked colon labels (`case 1: case 2: return x;`) is one arm, so it
must end in one `return` with a value or one `throw` (Q159); at least one arm
must be a `return` with a value, so a `switch` whose arms all `throw`
passes; and only the last statement of the method body counts, so a
`switch` that is last in a trailing `if` or block, in a constructor or
in a lambda body passes. In the arrow form a `return` arm is a block
with one `return`.
"""

__all__ = ["CLAUSES"]

IDIOM_002 = "IDIOM-002"
EXPRESSION = "return_switch_expression"
RETURNS = "return_arms_with_default"

CLAUSES = [
    (
        IDIOM_002,
        0,
        (
            "A `return switch ...;` passes; a `switch` statement that "
            "is the last statement of its method and has one `return` "
            "with a value in every arm, `default` included, fails, at "
            "the `switch` keyword."
        ),
        EXPRESSION,
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "An arm that is one `throw` counts with the arms that "
            "return: `default -> throw ...;` among returning arms fails."
        ),
        EXPRESSION,
        "return_and_throw_arms",
    ),
    (
        IDIOM_002,
        0,
        (
            "A `switch` that is followed by another statement is not "
            "the last statement, and passes."
        ),
        "switch_not_last",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "A `switch` that is last in an `if` block, with a "
            "statement after the `if`, is not the last statement of "
            "its method, and passes."
        ),
        "switch_in_if_block",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "An arm that has two statements is not one `return`, and "
            "the `switch` passes."
        ),
        "arm_with_two_statements",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "A `return;` with no value is not a `return` with a value, "
            "and passes."
        ),
        "bare_return_arms",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "Once per fault: two methods that each end in such a "
            "`switch` are two findings."
        ),
        EXPRESSION,
        "two_methods",
    ),
    (
        IDIOM_002,
        0,
        (
            "A `default` is not required: a `switch` with no `default` "
            "whose arms all return fails."
        ),
        EXPRESSION,
        "no_default_all_return",
    ),
    (
        IDIOM_002,
        0,
        (
            "At least one arm must be a `return` with a value: a "
            "`switch` whose arms all `throw` passes."
        ),
        "all_throw_arms",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        "The colon form counts: `case 1: return 10;` in every arm fails.",
        EXPRESSION,
        "colon_return_arms",
    ),
    (
        IDIOM_002,
        0,
        (
            "Stacked colon labels are one arm: a group such as "
            "`case 1: case 2: return 10;` in a `switch` where every "
            "group ends in one `return` with a value fails."
        ),
        EXPRESSION,
        "grouped_colon_return_arms",
    ),
    (
        IDIOM_002,
        0,
        (
            "A group of stacked colon labels that falls through "
            "without a `return` is not one `return`, and the `switch` "
            "passes."
        ),
        "grouped_colon_fall_through",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "A `switch` that is last in a trailing `if` is not the "
            "last statement of the method body, and passes."
        ),
        "switch_in_trailing_if",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "A `switch` that is last in a trailing block is not the "
            "last statement of the method body, and passes."
        ),
        "switch_in_trailing_block",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        "A `switch` in a constructor is not in a method, and passes.",
        "switch_in_constructor",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        "A `switch` in the block body of a lambda passes.",
        "switch_in_lambda_body",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        (
            "A colon `switch` whose last label has no statement after "
            "it is not all returns: that empty last arm is neither a "
            "`return` nor a `throw`, and the `switch` passes (Q161)."
        ),
        "colon_empty_last_arm",
        RETURNS,
    ),
    (
        IDIOM_002,
        0,
        "A file of kind application is judged.",
        EXPRESSION,
        "application_kind",
    ),
    (
        IDIOM_002,
        0,
        "A file of kind test is judged.",
        EXPRESSION,
        "test_kind",
    ),
    (
        IDIOM_002,
        0,
        "A file with no valid kind line is judged too.",
        EXPRESSION,
        "no_kind_line",
    ),
    (
        IDIOM_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        RETURNS,
    ),
]
