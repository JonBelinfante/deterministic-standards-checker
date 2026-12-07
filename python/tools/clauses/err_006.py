# python-kind: library
"""The clauses of ERR-006, one for each statement."""

__all__ = ["CLAUSES"]

ERR_006 = "ERR-006"
FIVE_STATEMENTS = "five_statements"
SIX_STATEMENTS = "six_statements"

CLAUSES = [
    (
        ERR_006,
        0,
        "A body of five statements is allowed.",
        FIVE_STATEMENTS,
        SIX_STATEMENTS,
    ),
    (
        ERR_006,
        0,
        "A body of one statement is allowed.",
        "one_statement",
        SIX_STATEMENTS,
    ),
    (
        ERR_006,
        0,
        "A long block inside one statement is allowed.",
        "a_long_block_in_one_statement",
        SIX_STATEMENTS,
    ),
    (
        ERR_006,
        0,
        "A body of six statements fails.",
        FIVE_STATEMENTS,
        SIX_STATEMENTS,
    ),
    (
        ERR_006,
        0,
        "A body of six statements before `finally` fails.",
        FIVE_STATEMENTS,
        "six_with_a_finally",
    ),
    (
        ERR_006,
        0,
        "A body of six statements before `except*` fails.",
        FIVE_STATEMENTS,
        "six_in_try_star",
    ),
    (
        ERR_006,
        0,
        "An inner `try` is judged on its own.",
        FIVE_STATEMENTS,
        "an_inner_try_is_judged_on_its_own",
    ),
]
