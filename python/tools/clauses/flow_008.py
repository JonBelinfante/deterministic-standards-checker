# python-kind: library
"""The clauses of FLOW-008, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_008 = "FLOW-008"
WHILE_TRUE_WITH_BREAK = "while_true_with_break"
WHILE_TRUE_WITH_NO_BREAK = "while_true_with_no_break"

CLAUSES = [
    (
        FLOW_008,
        0,
        "A `while True` with a `break` is allowed.",
        WHILE_TRUE_WITH_BREAK,
        WHILE_TRUE_WITH_NO_BREAK,
    ),
    (
        FLOW_008,
        0,
        "A `while True` with no `break` fails.",
        WHILE_TRUE_WITH_BREAK,
        WHILE_TRUE_WITH_NO_BREAK,
    ),
    (
        FLOW_008,
        0,
        "A `return` is not a `break`.",
        WHILE_TRUE_WITH_BREAK,
        "a_return_is_not_a_break",
    ),
    (
        FLOW_008,
        0,
        "A `break` of an inner loop does not count.",
        WHILE_TRUE_WITH_BREAK,
        "a_break_of_an_inner_loop_only",
    ),
    (
        FLOW_008,
        0,
        "A `while 1` is judged like `while True`.",
        WHILE_TRUE_WITH_BREAK,
        "while_one",
    ),
    (
        FLOW_008,
        0,
        "A `break` in a function inside does not count.",
        WHILE_TRUE_WITH_BREAK,
        "a_break_in_a_function_inside",
    ),
    (
        FLOW_008,
        0,
        "A `break` in a branch counts.",
        "a_break_in_a_branch",
        WHILE_TRUE_WITH_NO_BREAK,
    ),
    (
        FLOW_008,
        0,
        "A conditional loop is not judged.",
        "a_conditional_loop",
        WHILE_TRUE_WITH_NO_BREAK,
    ),
    (
        FLOW_008,
        0,
        "A `break` after an inner loop counts.",
        "a_break_that_belongs_to_the_loop_after_an_inner_loop",
        "a_break_of_an_inner_loop_only",
    ),
]
