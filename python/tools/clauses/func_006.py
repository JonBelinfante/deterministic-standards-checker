# python-kind: library
"""The clauses of FUNC-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-006",
        0,
        (
            "A nested function reads a local of the function around "
            "it."
        ),
        "reads_a_local",
        "reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "A parameter of the function around is a local.",
        "reads_a_parameter",
        "reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "A read inside a comprehension counts.",
        "reads_inside_a_comprehension",
        "reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "A read in a deeper scope counts.",
        "reads_in_a_deeper_scope",
        "reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "`self` alone is not a local.",
        "reads_a_local_in_a_method",
        "reads_only_self",
    ),
    (
        "FUNC-006",
        0,
        "`cls` alone is not a local.",
        "reads_a_local_in_a_method",
        "reads_only_cls",
    ),
    (
        "FUNC-006",
        0,
        "A global is not a local.",
        "reads_a_local",
        "reads_a_global",
    ),
    (
        "FUNC-006",
        0,
        "A builtin is not a local.",
        "reads_a_local",
        "reads_a_builtin",
    ),
    (
        "FUNC-006",
        0,
        "An async nested function is judged.",
        "reads_a_local",
        "an_async_inner_function",
    ),
    (
        "FUNC-006",
        0,
        "Each nested function is judged on its own.",
        "reads_a_local",
        "the_second_one_reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "A function at module level is not nested.",
        "a_function_at_module_level",
        "reads_nothing",
    ),
    (
        "FUNC-006",
        0,
        "A method is not nested in a function.",
        "a_method",
        "reads_nothing",
    ),
]
