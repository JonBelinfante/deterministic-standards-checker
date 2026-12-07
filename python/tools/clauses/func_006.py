# python-kind: library
"""The clauses of FUNC-006, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_006 = "FUNC-006"
READS_A_LOCAL = "reads_a_local"
READS_NOTHING = "reads_nothing"

CLAUSES = [
    (
        FUNC_006,
        0,
        (
            "A nested function reads a local of the function around "
            "it."
        ),
        READS_A_LOCAL,
        READS_NOTHING,
    ),
    (
        FUNC_006,
        0,
        "A parameter of the function around is a local.",
        "reads_a_parameter",
        READS_NOTHING,
    ),
    (
        FUNC_006,
        0,
        "A read inside a comprehension counts.",
        "reads_inside_a_comprehension",
        READS_NOTHING,
    ),
    (
        FUNC_006,
        0,
        "A read in a deeper scope counts.",
        "reads_in_a_deeper_scope",
        READS_NOTHING,
    ),
    (
        FUNC_006,
        0,
        "`self` alone is not a local.",
        "reads_a_local_in_a_method",
        "reads_only_self",
    ),
    (
        FUNC_006,
        0,
        "`cls` alone is not a local.",
        "reads_a_local_in_a_method",
        "reads_only_cls",
    ),
    (
        FUNC_006,
        0,
        "A global is not a local.",
        READS_A_LOCAL,
        "reads_a_global",
    ),
    (
        FUNC_006,
        0,
        "A builtin is not a local.",
        READS_A_LOCAL,
        "reads_a_builtin",
    ),
    (
        FUNC_006,
        0,
        "An async nested function is judged.",
        READS_A_LOCAL,
        "an_async_inner_function",
    ),
    (
        FUNC_006,
        0,
        "Each nested function is judged on its own.",
        READS_A_LOCAL,
        "the_second_one_reads_nothing",
    ),
    (
        FUNC_006,
        0,
        "A function at module level is not nested.",
        "a_function_at_module_level",
        READS_NOTHING,
    ),
    (
        FUNC_006,
        0,
        "A method is not nested in a function.",
        "a_method",
        READS_NOTHING,
    ),
]
