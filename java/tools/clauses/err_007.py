# python-kind: library
"""The clauses of ERR-007, one for each statement.

A `return`, `break`, `continue` or `throw` that sits in a `finally`
block and leaves it is a finding. The standard's table has no row for
ERR-007, so the default position applies: the first token of the
statement, which is its keyword (`return`, `break`, `continue`,
`throw`). The count is the default, once for each fault: each such
statement is a finding. A jump that stays inside the `finally` does not
leave it: a `break` or `continue` of a loop that is itself inside the
`finally`, a `break` of a `switch` inside it, a labelled `break` whose
label is inside it. A `return` or `throw` in a lambda or in a method of
an anonymous class inside the `finally` leaves that lambda or method,
not the `finally`. A jump in the `try` body, in a `catch` or after the
`try` statement is not in a `finally`. The rule is judged in files of
every kind.

Jon's readings (Q173, Q174): a `throw` inside a `try` that has a
`catch` clause, within the `finally`, is not judged; every other `throw`
is (a `throw` in a `try` that has only a `finally` is); a jump in a
`finally` nested in another `finally` is one finding for each statement.
Q176: only the try block of an inner `try` that has a `catch` is
protected; a `throw` in that inner `try`'s `catch` clause or its
`finally` is judged like any other.
"""

__all__ = ["CLAUSES"]

ERR_007 = "ERR-007"
CLEAN = "clean_finally"
RETURN = "return_in_finally"
NOT_PARSED = "not_parsed"

THROW_IN_FINALLY = "throw_in_finally"
LABEL_INSIDE_FINALLY = "label_inside_finally"
THROW_CAUGHT_INSIDE_FINALLY = "throw_caught_inside_finally"

CLAUSES = [
    (
        ERR_007,
        0,
        (
            "A `return` in a `finally` block fails, at the `return` "
            "keyword."
        ),
        CLEAN,
        RETURN,
    ),
    (
        ERR_007,
        0,
        "A `throw` in a `finally` block fails, at the `throw` keyword.",
        CLEAN,
        THROW_IN_FINALLY,
    ),
    (
        ERR_007,
        0,
        (
            "A `break` in a `finally` that leaves the loop around the "
            "`try` fails, at the `break` keyword."
        ),
        CLEAN,
        "break_in_finally",
    ),
    (
        ERR_007,
        0,
        (
            "A `continue` in a `finally` that continues the loop "
            "around the `try` fails, at the `continue` keyword."
        ),
        CLEAN,
        "continue_in_finally",
    ),
    (
        ERR_007,
        0,
        (
            "A labelled `break` whose label is outside the `finally` "
            "leaves it and fails."
        ),
        LABEL_INSIDE_FINALLY,
        "labelled_break",
    ),
    (
        ERR_007,
        0,
        (
            "A labelled `break` in a loop inside the `finally`, whose "
            "label is outside the `finally`, leaves it and fails."
        ),
        LABEL_INSIDE_FINALLY,
        "labelled_break_from_inner_loop",
    ),
    (
        ERR_007,
        0,
        (
            "A labelled `break` of a block with no loop, whose label "
            "is inside the `finally`, does not leave it."
        ),
        "labelled_block_inside_finally",
        "labelled_break",
    ),
    (
        ERR_007,
        0,
        (
            "A loop inside the `finally` is no barrier for `return`: "
            "a `return` in its body leaves the `finally` and fails."
        ),
        "loop_inside_finally",
        "return_in_loop",
    ),
    (
        ERR_007,
        0,
        (
            "A `continue` in a `switch` inside the `finally`, with "
            "the loop outside, leaves the `finally` and fails; the "
            "`break` of the `switch` in the same place is not a "
            "finding."
        ),
        "switch_inside_finally",
        "continue_in_switch_in_finally",
    ),
    (
        ERR_007,
        0,
        "A jump nested in an `if` in the `finally` is judged too.",
        CLEAN,
        "return_in_if",
    ),
    (
        ERR_007,
        0,
        "Once for each fault: two jumps are two findings.",
        CLEAN,
        "two_jumps",
    ),
    (
        ERR_007,
        0,
        (
            "A `break` or `continue` of a loop that is inside the "
            "`finally` does not leave it."
        ),
        "loop_inside_finally",
        "break_in_finally",
    ),
    (
        ERR_007,
        0,
        (
            "A `break` of a `switch` inside the `finally` does not "
            "leave it."
        ),
        "switch_inside_finally",
        RETURN,
    ),
    (
        ERR_007,
        0,
        (
            "A labelled `break` whose label is inside the `finally` "
            "does not leave it."
        ),
        LABEL_INSIDE_FINALLY,
        RETURN,
    ),
    (
        ERR_007,
        0,
        (
            "A `return` in a lambda inside the `finally` leaves the "
            "lambda, not the `finally`."
        ),
        "return_in_lambda",
        RETURN,
    ),
    (
        ERR_007,
        0,
        (
            "A `throw` in a lambda inside the `finally` leaves the "
            "lambda, not the `finally`."
        ),
        "throw_in_lambda",
        THROW_IN_FINALLY,
    ),
    (
        ERR_007,
        0,
        (
            "A `return` in a method of an anonymous class inside the "
            "`finally` leaves that method, not the `finally`."
        ),
        "return_in_anonymous_class",
        RETURN,
    ),
    (
        ERR_007,
        0,
        (
            "A `return`, `throw`, `break` or `continue` in the `try` "
            "body or in a `catch` is not in a `finally`."
        ),
        "jumps_in_try_and_catch",
        RETURN,
    ),
    (
        ERR_007,
        0,
        "A `return` after the `try` statement is not in a `finally`.",
        "jump_after_finally",
        RETURN,
    ),
    (
        ERR_007,
        0,
        "A file of kind library is judged.",
        CLEAN,
        RETURN,
    ),
    (
        ERR_007,
        0,
        "A file of kind application is judged.",
        CLEAN,
        "application_kind",
    ),
    (
        ERR_007,
        0,
        "A file of kind test is judged.",
        CLEAN,
        "test_kind",
    ),
    (
        ERR_007,
        0,
        "A file with no valid kind line is judged too.",
        CLEAN,
        "no_kind_line",
    ),
    (
        ERR_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        RETURN,
    ),
    (
        ERR_007,
        0,
        (
            "A `throw` in a `try` that has a `catch` clause, inside the "
            "`finally`, is not judged."
        ),
        THROW_CAUGHT_INSIDE_FINALLY,
        THROW_IN_FINALLY,
    ),
    (
        ERR_007,
        0,
        (
            "A `throw` in a `try` that has only a `finally`, inside "
            "the `finally`, is judged."
        ),
        THROW_CAUGHT_INSIDE_FINALLY,
        "throw_in_try_finally_in_finally",
    ),
    (
        ERR_007,
        0,
        (
            "A jump in a `finally` nested in another `finally` is one "
            "finding, at its own keyword."
        ),
        CLEAN,
        "nested_finally_jump",
    ),
    (
        ERR_007,
        0,
        (
            "A `throw` in the `catch` clause of an inner `try` inside "
            "the `finally` is not protected by that `catch`: judged."
        ),
        THROW_CAUGHT_INSIDE_FINALLY,
        "throw_in_inner_catch_in_finally",
    ),
    (
        ERR_007,
        0,
        (
            "A `throw` in the `finally` of an inner `try` that has a "
            "`catch`, inside the outer `finally`, is judged."
        ),
        THROW_CAUGHT_INSIDE_FINALLY,
        "throw_in_inner_finally_in_finally",
    ),
]
