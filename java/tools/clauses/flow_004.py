# python-kind: library
"""The clauses of FLOW-004, one for each statement.

A boolean value compared with the literal `true` or `false` by `==` or
`!=` is a finding, at the first token of the comparison (the default
position for an expression), once for each comparison. The literal may
stand on either side. An assignment of a literal, `.equals(true)` and
a comparison of two boolean values are not judged. A `Boolean` object
compared with the literal is judged, and `Boolean.TRUE` is not the
literal (Jon's reading, Q146).
"""

__all__ = ["CLAUSES"]

FLOW_004 = "FLOW-004"
DIRECT = "value_used_directly"
EQUALS_TRUE = "equals_true"

CLAUSES = [
    (
        FLOW_004,
        0,
        (
            "A boolean used as it is, or with `!`, passes; `done == "
            "true` fails, at the first token of the comparison."
        ),
        DIRECT,
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        "`done == false` fails.",
        DIRECT,
        "equals_false",
    ),
    (
        FLOW_004,
        0,
        "`done != true` fails.",
        DIRECT,
        "not_equals_true",
    ),
    (
        FLOW_004,
        0,
        "`done != false` fails.",
        DIRECT,
        "not_equals_false",
    ),
    (
        FLOW_004,
        0,
        (
            "The literal on the left, `true == done`, fails, at the "
            "literal, which is the first token of the comparison."
        ),
        DIRECT,
        "literal_on_left",
    ),
    (
        FLOW_004,
        0,
        (
            "The value need not be a variable: the result of a call "
            "compared with `true` fails."
        ),
        DIRECT,
        "call_result",
    ),
    (
        FLOW_004,
        0,
        (
            "A comparison outside a condition fails too, at its first "
            "token."
        ),
        DIRECT,
        "comparison_outside_condition",
    ),
    (
        FLOW_004,
        0,
        "Once per fault: two comparisons in one condition are two findings.",
        DIRECT,
        "two_comparisons",
    ),
    (
        FLOW_004,
        0,
        (
            "A parenthesised literal, `done == (true)` and `(false) != "
            "done`, fails, at the first token of each comparison."
        ),
        DIRECT,
        "parenthesised_literal",
    ),
    (
        FLOW_004,
        0,
        (
            "A parenthesised value, `(done) == true` and `(isDone()) "
            "== true`, fails, at the `(` that starts the comparison."
        ),
        DIRECT,
        "parenthesised_value",
    ),
    (
        FLOW_004,
        0,
        "A `Boolean` object compared with `true` fails.",
        DIRECT,
        "boxed_boolean",
    ),
    (
        FLOW_004,
        0,
        (
            "`Boolean.TRUE` is not the literal `true`: a comparison "
            "with it passes."
        ),
        "boolean_constant",
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        (
            "An assignment of `true` or `false` is not a comparison, "
            "and passes."
        ),
        "assignment_of_literal",
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        "`.equals(true)` is not `==` or `!=`, and passes.",
        "equals_method",
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        (
            "Two boolean values compared by `==` or `!=` are not "
            "compared with `true` or `false`, and pass."
        ),
        "compared_with_variable",
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        "A file of kind application is judged.",
        DIRECT,
        "application_kind",
    ),
    (
        FLOW_004,
        0,
        "A file of kind test is judged.",
        DIRECT,
        "test_kind",
    ),
    (
        FLOW_004,
        0,
        "A file with no valid kind line is judged too.",
        DIRECT,
        "no_kind_line",
    ),
    (
        FLOW_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        EQUALS_TRUE,
    ),
    (
        FLOW_004,
        0,
        (
            "The first operand may be a call with an argument, `return "
            "isReady(flag) == true;`: it fails, at the name of the "
            "call, the first token of the comparison."
        ),
        DIRECT,
        "returned_call_comparison",
    ),
    (
        FLOW_004,
        0,
        (
            "A bracketed call with an argument, `return "
            "(isReady(flag)) == true;`, fails, at the `(` that starts "
            "the comparison."
        ),
        DIRECT,
        "returned_bracketed_call",
    ),
]
