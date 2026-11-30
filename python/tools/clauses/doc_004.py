# python-kind: library
"""The clauses of DOC-004, one for each statement."""

__all__ = ["CLAUSES"]

DOC_004 = "DOC-004"
SECTIONS_IN_ORDER = "sections_in_order"
RETURNS_BEFORE_ARGS = "returns_before_args"

CLAUSES = [
    (
        DOC_004,
        0,
        (
            "The sections are `Args:`, `Returns:` and `Raises:`, in "
            "order."
        ),
        SECTIONS_IN_ORDER,
        RETURNS_BEFORE_ARGS,
    ),
    (
        DOC_004,
        0,
        "`Yields:` is a section too.",
        "a_generator_with_yields",
        "yields_before_args",
    ),
    (
        DOC_004,
        0,
        "`Raises:` comes after `Returns:`.",
        SECTIONS_IN_ORDER,
        "raises_before_returns",
    ),
    (
        DOC_004,
        0,
        "The title `Arguments:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_arguments",
    ),
    (
        DOC_004,
        0,
        "The title `Parameters:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_parameters",
    ),
    (
        DOC_004,
        0,
        "The title `Params:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_params",
    ),
    (
        DOC_004,
        0,
        "The title `Return:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_return",
    ),
    (
        DOC_004,
        0,
        "The title `Yield:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_yield",
    ),
    (
        DOC_004,
        0,
        "The title `Raise:` fails.",
        SECTIONS_IN_ORDER,
        "the_title_raise",
    ),
    (
        DOC_004,
        0,
        "A section has indented entries.",
        SECTIONS_IN_ORDER,
        "a_section_with_no_entries",
    ),
    (
        DOC_004,
        0,
        "An entry is indented below its title.",
        SECTIONS_IN_ORDER,
        "a_section_followed_by_text_that_is_not_indented",
    ),
    (
        DOC_004,
        0,
        "An `Attributes:` section is allowed.",
        "an_attributes_section",
        RETURNS_BEFORE_ARGS,
    ),
    (
        DOC_004,
        0,
        "A docstring with no sections is allowed.",
        "no_sections",
        RETURNS_BEFORE_ARGS,
    ),
    (
        DOC_004,
        0,
        "A title inside a sentence is not a section.",
        "a_section_title_in_a_sentence",
        RETURNS_BEFORE_ARGS,
    ),
]
