# python-kind: library
"""The clauses of FLOW-005, one for each statement.

`==` and `!=` never have a string literal or a text block as an
operand. A finding is at the first token of the literal or text block
that is the operand, once for each such literal, so a comparison of
two string literals is two findings. Parentheses are transparent, and
a concatenation is not a string literal (Jon's reading, Q146). `null`,
a `char` literal and a number are not string literals.
"""

__all__ = ["CLAUSES"]

FLOW_005 = "FLOW-005"
EQUALS_METHOD = "equals_method"
LITERAL_ON_RIGHT = "literal_on_right"

CLAUSES = [
    (
        FLOW_005,
        0,
        (
            "`\"admin\".equals(name)` passes; `name == \"admin\"` "
            "fails, at the opening quote of the literal."
        ),
        EQUALS_METHOD,
        LITERAL_ON_RIGHT,
    ),
    (
        FLOW_005,
        0,
        "A string literal on the left of `==` fails, at the literal.",
        EQUALS_METHOD,
        "literal_on_left",
    ),
    (
        FLOW_005,
        0,
        "`!=` with a string literal operand fails, at the literal.",
        EQUALS_METHOD,
        "not_equals",
    ),
    (
        FLOW_005,
        0,
        (
            "A text block as an operand of `==` fails, at its opening "
            "`\"\"\"`."
        ),
        EQUALS_METHOD,
        "text_block",
    ),
    (
        FLOW_005,
        0,
        "Once per fault: two such comparisons are two findings.",
        EQUALS_METHOD,
        "two_comparisons",
    ),
    (
        FLOW_005,
        0,
        (
            "Two string literals compared by `==` are two findings, "
            "one at each literal."
        ),
        EQUALS_METHOD,
        "two_literals",
    ),
    (
        FLOW_005,
        0,
        (
            "A parenthesised string literal is still the operand: it "
            "fails, at the literal, not at the parenthesis."
        ),
        EQUALS_METHOD,
        "parenthesised_literal",
    ),
    (
        FLOW_005,
        0,
        (
            "A parenthesised string literal on the left, `(\"admin\") "
            "== name`, fails, at the literal."
        ),
        EQUALS_METHOD,
        "parenthesised_literal_on_left",
    ),
    (
        FLOW_005,
        0,
        (
            "A parenthesised string literal after `!=` fails, at the "
            "literal."
        ),
        EQUALS_METHOD,
        "parenthesised_not_equals",
    ),
    (
        FLOW_005,
        0,
        (
            "A concatenation is not a string literal: `name == \"admin\" "
            "+ suffix` passes."
        ),
        "concatenation",
        LITERAL_ON_RIGHT,
    ),
    (
        FLOW_005,
        0,
        (
            "`null`, a `char` literal and a number are not string "
            "literals: `==` and `!=` with them pass."
        ),
        "other_operands",
        LITERAL_ON_RIGHT,
    ),
    (
        FLOW_005,
        0,
        "A file of kind application is judged.",
        EQUALS_METHOD,
        "application_kind",
    ),
    (
        FLOW_005,
        0,
        "A file of kind test is judged.",
        EQUALS_METHOD,
        "test_kind",
    ),
    (
        FLOW_005,
        0,
        "A file with no valid kind line is judged too.",
        EQUALS_METHOD,
        "no_kind_line",
    ),
    (
        FLOW_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        LITERAL_ON_RIGHT,
    ),
]
