# python-kind: library
"""The clauses of DOC-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-006",
        0,
        "`Args:` names every parameter, in order.",
        "args_match",
        "a_parameter_is_missing",
    ),
    (
        "DOC-006",
        0,
        "`Args:` has no name that is not a parameter.",
        "args_match",
        "an_extra_name",
    ),
    (
        "DOC-006",
        0,
        "The order of `Args:` is the order of the parameters.",
        "args_match",
        "the_wrong_order",
    ),
    (
        "DOC-006",
        0,
        "`*args` is written with its star.",
        "args_match",
        "a_star_is_not_written",
    ),
    (
        "DOC-006",
        0,
        "`**kwargs` is written with its stars.",
        "args_match",
        "two_stars_are_not_written",
    ),
    (
        "DOC-006",
        0,
        "A wrong name fails.",
        "args_match",
        "a_wrong_name",
    ),
    (
        "DOC-006",
        0,
        "A function with parameters has an `Args:` section.",
        "args_match",
        "no_args_section",
    ),
    (
        "DOC-006",
        0,
        "An empty `Args:` fails.",
        "args_match",
        "an_empty_args_for_a_parameter",
    ),
    (
        "DOC-006",
        0,
        "`self` and `cls` are not listed.",
        "self_and_cls_are_left_out",
        "a_method_that_lists_self",
    ),
    (
        "DOC-006",
        0,
        "A function with no parameter has no `Args:`.",
        "no_parameters_and_no_args",
        "no_args_section",
    ),
    (
        "DOC-006",
        0,
        "A type in an entry is allowed.",
        "types_in_the_entries",
        "a_wrong_name",
    ),
    (
        "DOC-006",
        0,
        "An entry may run over lines.",
        "an_entry_over_two_lines",
        "a_wrong_name",
    ),
    (
        "DOC-006",
        0,
        "A function with no docstring is not judged.",
        "a_function_with_no_docstring",
        "no_args_section",
    ),
    (
        "DOC-006",
        0,
        "A private function with a docstring is judged.",
        "a_private_function_with_args",
        "no_args_section",
    ),
]
