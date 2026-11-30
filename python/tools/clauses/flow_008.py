# python-kind: library
"""The clauses of FLOW-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-008",
        0,
        "A `while True` with a `break` is allowed.",
        "while_true_with_break",
        "while_true_with_no_break",
    ),
    (
        "FLOW-008",
        0,
        "A `while True` with no `break` fails.",
        "while_true_with_break",
        "while_true_with_no_break",
    ),
    (
        "FLOW-008",
        0,
        "A `return` is not a `break`.",
        "while_true_with_break",
        "a_return_is_not_a_break",
    ),
    (
        "FLOW-008",
        0,
        "A `break` of an inner loop does not count.",
        "while_true_with_break",
        "a_break_of_an_inner_loop_only",
    ),
    (
        "FLOW-008",
        0,
        "A `while 1` is judged like `while True`.",
        "while_true_with_break",
        "while_one",
    ),
    (
        "FLOW-008",
        0,
        "A `break` in a function inside does not count.",
        "while_true_with_break",
        "a_break_in_a_function_inside",
    ),
    (
        "FLOW-008",
        0,
        "A `break` in a branch counts.",
        "a_break_in_a_branch",
        "while_true_with_no_break",
    ),
    (
        "FLOW-008",
        0,
        "A conditional loop is not judged.",
        "a_conditional_loop",
        "while_true_with_no_break",
    ),
    (
        "FLOW-008",
        0,
        "A `break` after an inner loop counts.",
        "a_break_that_belongs_to_the_loop_after_an_inner_loop",
        "a_break_of_an_inner_loop_only",
    ),
]
