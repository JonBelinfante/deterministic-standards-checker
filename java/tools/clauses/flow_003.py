# python-kind: library
"""The clauses of FLOW-003, one for each statement.

`if (c) { return true; }` followed by `return false;`, its mirror image
with `false` and `true`, and both with an `else`, are findings at the
`if` keyword (the first token of the statement), once for each such
`if`. Both branches returning the same literal, a return that is not a
literal, an extra statement in the block, and a statement between the
`if` and the final `return` are not the pattern. The form without
braces is the same pattern (Jon's reading, Q146); FLOW-001 reports the
missing braces on its own.
"""

__all__ = ["CLAUSES"]

FLOW_003 = "FLOW-003"
RETURN_CONDITION = "return_condition"
TRUE_THEN_FALSE = "return_true_then_false"

CLAUSES = [
    (
        FLOW_003,
        0,
        (
            "`return c;` and `return !c;` pass; `if (c) { return true; "
            "}` followed by `return false;` fails, at the `if` keyword."
        ),
        RETURN_CONDITION,
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_003,
        0,
        (
            "The mirror image, `if (c) { return false; }` followed by "
            "`return true;`, fails."
        ),
        RETURN_CONDITION,
        "return_false_then_true",
    ),
    (
        FLOW_003,
        0,
        (
            "With an `else`: `if (c) { return true; } else { return "
            "false; }` fails."
        ),
        RETURN_CONDITION,
        "else_return_false",
    ),
    (
        FLOW_003,
        0,
        (
            "The mirror image with an `else`: `if (c) { return false; "
            "} else { return true; }` fails."
        ),
        RETURN_CONDITION,
        "else_return_true",
    ),
    (
        FLOW_003,
        0,
        (
            "Without braces, `if (c) return true;` followed by `return "
            "false;` fails, at the `if` keyword."
        ),
        RETURN_CONDITION,
        "braceless_without_else",
    ),
    (
        FLOW_003,
        0,
        (
            "Without braces and with an `else`, `if (c) return false; "
            "else return true;` fails."
        ),
        RETURN_CONDITION,
        "braceless_with_else",
    ),
    (
        FLOW_003,
        0,
        (
            "The pattern in the statements of a colon `case` fails, at "
            "the `if` keyword."
        ),
        RETURN_CONDITION,
        "colon_case",
    ),
    (
        FLOW_003,
        0,
        (
            "The pattern in the block of an arrow `case` fails, at the "
            "`if` keyword."
        ),
        RETURN_CONDITION,
        "arrow_case_block",
    ),
    (
        FLOW_003,
        0,
        (
            "A final return that is not the literal `false` is not the "
            "pattern."
        ),
        "non_literal_return",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_003,
        0,
        "Both branches returning `true` is not the pattern.",
        "same_value_both_branches",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_003,
        0,
        (
            "A block that holds another statement before its `return "
            "true;` is not the pattern."
        ),
        "extra_statement_in_block",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_003,
        0,
        (
            "An `if` that another statement separates from the "
            "`return false;` is not followed by it."
        ),
        "statement_between",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_003,
        0,
        "Once per fault: two such `if` statements are two findings.",
        RETURN_CONDITION,
        "two_methods",
    ),
    (
        FLOW_003,
        0,
        "A file of kind application is judged.",
        RETURN_CONDITION,
        "application_kind",
    ),
    (
        FLOW_003,
        0,
        "A file of kind test is judged.",
        RETURN_CONDITION,
        "test_kind",
    ),
    (
        FLOW_003,
        0,
        "A file with no valid kind line is judged too.",
        RETURN_CONDITION,
        "no_kind_line",
    ),
    (
        FLOW_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TRUE_THEN_FALSE,
    ),
]
