# python-kind: library
"""The clauses of DOC-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-004",
        0,
        (
            "The sections are `Args:`, `Returns:` and `Raises:`, in "
            "order."
        ),
        "sections_in_order",
        "returns_before_args",
    ),
    (
        "DOC-004",
        0,
        "`Yields:` is a section too.",
        "a_generator_with_yields",
        "yields_before_args",
    ),
    (
        "DOC-004",
        0,
        "`Raises:` comes after `Returns:`.",
        "sections_in_order",
        "raises_before_returns",
    ),
    (
        "DOC-004",
        0,
        "The title `Arguments:` fails.",
        "sections_in_order",
        "the_title_arguments",
    ),
    (
        "DOC-004",
        0,
        "The title `Parameters:` fails.",
        "sections_in_order",
        "the_title_parameters",
    ),
    (
        "DOC-004",
        0,
        "The title `Params:` fails.",
        "sections_in_order",
        "the_title_params",
    ),
    (
        "DOC-004",
        0,
        "The title `Return:` fails.",
        "sections_in_order",
        "the_title_return",
    ),
    (
        "DOC-004",
        0,
        "The title `Yield:` fails.",
        "sections_in_order",
        "the_title_yield",
    ),
    (
        "DOC-004",
        0,
        "The title `Raise:` fails.",
        "sections_in_order",
        "the_title_raise",
    ),
    (
        "DOC-004",
        0,
        "A section has indented entries.",
        "sections_in_order",
        "a_section_with_no_entries",
    ),
    (
        "DOC-004",
        0,
        "An entry is indented below its title.",
        "sections_in_order",
        "a_section_followed_by_text_that_is_not_indented",
    ),
    (
        "DOC-004",
        0,
        "An `Attributes:` section is allowed.",
        "an_attributes_section",
        "returns_before_args",
    ),
    (
        "DOC-004",
        0,
        "A docstring with no sections is allowed.",
        "no_sections",
        "returns_before_args",
    ),
    (
        "DOC-004",
        0,
        "A title inside a sentence is not a section.",
        "a_section_title_in_a_sentence",
        "returns_before_args",
    ),
]
