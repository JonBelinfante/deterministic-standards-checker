# python-kind: library
"""The clauses of DOC-006, one for each statement."""

__all__ = ["CLAUSES"]

DOC_006 = "DOC-006"
ARGS_MATCH = "args_match"
A_WRONG_NAME = "a_wrong_name"
NO_ARGS_SECTION = "no_args_section"

CLAUSES = [
    (
        DOC_006,
        0,
        "`Args:` names every parameter, in order.",
        ARGS_MATCH,
        "a_parameter_is_missing",
    ),
    (
        DOC_006,
        0,
        "`Args:` has no name that is not a parameter.",
        ARGS_MATCH,
        "an_extra_name",
    ),
    (
        DOC_006,
        0,
        "The order of `Args:` is the order of the parameters.",
        ARGS_MATCH,
        "the_wrong_order",
    ),
    (
        DOC_006,
        0,
        "`*args` is written with its star.",
        ARGS_MATCH,
        "a_star_is_not_written",
    ),
    (
        DOC_006,
        0,
        "`**kwargs` is written with its stars.",
        ARGS_MATCH,
        "two_stars_are_not_written",
    ),
    (
        DOC_006,
        0,
        "A wrong name fails.",
        ARGS_MATCH,
        A_WRONG_NAME,
    ),
    (
        DOC_006,
        0,
        "A function with parameters has an `Args:` section.",
        ARGS_MATCH,
        NO_ARGS_SECTION,
    ),
    (
        DOC_006,
        0,
        "An empty `Args:` fails.",
        ARGS_MATCH,
        "an_empty_args_for_a_parameter",
    ),
    (
        DOC_006,
        0,
        "`self` and `cls` are not listed.",
        "self_and_cls_are_left_out",
        "a_method_that_lists_self",
    ),
    (
        DOC_006,
        0,
        "A function with no parameter has no `Args:`.",
        "no_parameters_and_no_args",
        NO_ARGS_SECTION,
    ),
    (
        DOC_006,
        0,
        "A type in an entry is allowed.",
        "types_in_the_entries",
        A_WRONG_NAME,
    ),
    (
        DOC_006,
        0,
        "An entry may run over lines.",
        "an_entry_over_two_lines",
        A_WRONG_NAME,
    ),
    (
        DOC_006,
        0,
        "A function with no docstring is not judged.",
        "a_function_with_no_docstring",
        NO_ARGS_SECTION,
    ),
    (
        DOC_006,
        0,
        "A private function with a docstring is judged.",
        "a_private_function_with_args",
        NO_ARGS_SECTION,
    ),
]
