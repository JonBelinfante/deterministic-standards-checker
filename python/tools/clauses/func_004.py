# python-kind: library
"""The clauses of FUNC-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-004",
        0,
        "A nesting of 3 is allowed.",
        "depth_3",
        "depth_4",
    ),
    (
        "FUNC-004",
        0,
        "A nesting of 4 fails.",
        "depth_3",
        "depth_4",
    ),
    (
        "FUNC-004",
        0,
        "`try`, `for` and `match` count as blocks.",
        "depth_3",
        "depth_4_with_try",
    ),
    (
        "FUNC-004",
        0,
        "A method is judged.",
        "depth_3",
        "a_method",
    ),
    (
        "FUNC-004",
        0,
        "An `if` in an `else` is one level deeper.",
        "depth_3",
        "depth_4_in_an_else",
    ),
    (
        "FUNC-004",
        0,
        "An `elif` is on the level of its `if`.",
        "elif_is_one_level",
        "depth_4",
    ),
    (
        "FUNC-004",
        0,
        "A function inside a function starts again at 0.",
        "the_inner_function_starts_again",
        "depth_4",
    ),
    (
        "FUNC-004",
        0,
        "A function with no block is allowed.",
        "no_blocks",
        "depth_4",
    ),
]
