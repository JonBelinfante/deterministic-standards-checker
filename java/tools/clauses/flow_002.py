# python-kind: library
"""The clauses of FLOW-002, one for each statement.

A conditional expression (`?:`) has no other conditional expression as
an operand. A finding is at the first token of the conditional that
has the nested operand, once for each conditional that has one or more
conditional operands (Jon's readings, Q145 and Q146). A parenthesised
conditional is still an operand. A conditional inside a call argument,
a lambda body or an array index within an operand is not an operand.
"""

__all__ = ["CLAUSES"]

FLOW_002 = "FLOW-002"
SINGLE = "single_conditional"
THIRD = "nested_in_third_operand"
PARENTHESISED = "parenthesised_operand"

CLAUSES = [
    (
        FLOW_002,
        0,
        (
            "A conditional with no conditional operand passes; one "
            "whose third operand is a conditional fails, at the first "
            "token of the outer conditional."
        ),
        SINGLE,
        THIRD,
    ),
    (
        FLOW_002,
        0,
        (
            "A conditional whose second operand is a conditional "
            "fails, at the first token of the outer conditional."
        ),
        SINGLE,
        "nested_in_second_operand",
    ),
    (
        FLOW_002,
        0,
        (
            "Two conditionals in separate statements are not nested, "
            "and pass."
        ),
        "two_conditionals_not_nested",
        THIRD,
    ),
    (
        FLOW_002,
        0,
        (
            "Two conditionals that are the operands of `+` are not "
            "operands of each other, and pass."
        ),
        "conditionals_added",
        THIRD,
    ),
    (
        FLOW_002,
        0,
        "Once per fault: two nested conditionals are two findings.",
        SINGLE,
        "two_nested_conditionals",
    ),
    (
        FLOW_002,
        0,
        (
            "A parenthesised conditional is still an operand: as the "
            "second operand it fails, at the outer conditional."
        ),
        SINGLE,
        PARENTHESISED,
    ),
    (
        FLOW_002,
        0,
        (
            "A parenthesised conditional as the condition fails, at "
            "the first token of the outer conditional, its `(`."
        ),
        SINGLE,
        "parenthesised_condition",
    ),
    (
        FLOW_002,
        0,
        (
            "A parenthesised condition that starts with a call, "
            "`(isOk(n) ? late : true) ? 1 : 0`, fails, at its `(`."
        ),
        SINGLE,
        "call_in_parenthesised_condition",
    ),
    (
        FLOW_002,
        0,
        (
            "A nested conditional inside a call argument is judged on "
            "its own: `count(ready ? 1 : late ? 2 : 0)` fails, at "
            "`ready`."
        ),
        SINGLE,
        "nested_inside_call_argument",
    ),
    (
        FLOW_002,
        0,
        (
            "A chain three deep is two findings: at the outer "
            "conditional and at the middle one."
        ),
        SINGLE,
        "three_deep_chain",
    ),
    (
        FLOW_002,
        0,
        (
            "A conditional with two conditional operands is one "
            "finding, at its first token."
        ),
        SINGLE,
        "two_nested_operands",
    ),
    (
        FLOW_002,
        0,
        (
            "A conditional inside a call argument within an operand is "
            "not an operand, and passes."
        ),
        "conditional_in_call_argument",
        PARENTHESISED,
    ),
    (
        FLOW_002,
        0,
        (
            "A conditional inside a lambda body within an operand is "
            "not an operand, and passes."
        ),
        "conditional_in_lambda_body",
        PARENTHESISED,
    ),
    (
        FLOW_002,
        0,
        (
            "A conditional inside an array index within an operand is "
            "not an operand, and passes."
        ),
        "conditional_in_index",
        PARENTHESISED,
    ),
    (
        FLOW_002,
        0,
        "A file of kind application is judged.",
        SINGLE,
        "application_kind",
    ),
    (
        FLOW_002,
        0,
        "A file of kind test is judged.",
        SINGLE,
        "test_kind",
    ),
    (
        FLOW_002,
        0,
        "A file with no valid kind line is judged too.",
        SINGLE,
        "no_kind_line",
    ),
    (
        FLOW_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        THIRD,
    ),
]
