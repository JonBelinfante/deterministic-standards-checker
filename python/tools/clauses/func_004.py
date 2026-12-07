# python-kind: library
"""The clauses of FUNC-004, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_004 = "FUNC-004"
DEPTH_3 = "depth_3"
DEPTH_4 = "depth_4"

CLAUSES = [
    (
        FUNC_004,
        0,
        "A nesting of 3 is allowed.",
        DEPTH_3,
        DEPTH_4,
    ),
    (
        FUNC_004,
        0,
        "A nesting of 4 fails.",
        DEPTH_3,
        DEPTH_4,
    ),
    (
        FUNC_004,
        0,
        "`try`, `for` and `match` count as blocks.",
        DEPTH_3,
        "depth_4_with_try",
    ),
    (
        FUNC_004,
        0,
        "A method is judged.",
        DEPTH_3,
        "a_method",
    ),
    (
        FUNC_004,
        0,
        "An `if` in an `else` is one level deeper.",
        DEPTH_3,
        "depth_4_in_an_else",
    ),
    (
        FUNC_004,
        0,
        "An `elif` is on the level of its `if`.",
        "elif_is_one_level",
        DEPTH_4,
    ),
    (
        FUNC_004,
        0,
        "A function inside a function starts again at 0.",
        "the_inner_function_starts_again",
        DEPTH_4,
    ),
    (
        FUNC_004,
        0,
        "A function with no block is allowed.",
        "no_blocks",
        DEPTH_4,
    ),
]
