# python-kind: library
"""The clauses of FLOW-010, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_010 = "FLOW-010"
STATEMENTS_THAT_DO_SOMETHING = "statements_that_do_something"
A_BARE_NAME = "a_bare_name"
DOCSTRINGS = "docstrings"

CLAUSES = [
    (
        FLOW_010,
        0,
        "A statement that does something is allowed.",
        STATEMENTS_THAT_DO_SOMETHING,
        A_BARE_NAME,
    ),
    (
        FLOW_010,
        0,
        "A bare name fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        A_BARE_NAME,
    ),
    (
        FLOW_010,
        0,
        "A bare attribute fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_bare_attribute",
    ),
    (
        FLOW_010,
        0,
        "A bare number fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_bare_number",
    ),
    (
        FLOW_010,
        0,
        "A string after the docstring fails.",
        DOCSTRINGS,
        "a_bare_string_after_the_docstring",
    ),
    (
        FLOW_010,
        0,
        "A comparison fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_comparison",
    ),
    (
        FLOW_010,
        0,
        "A sum fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_sum",
    ),
    (
        FLOW_010,
        0,
        "A boolean operation fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_boolean_operation",
    ),
    (
        FLOW_010,
        0,
        "A tuple fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_tuple",
    ),
    (
        FLOW_010,
        0,
        "A list fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "a_list",
    ),
    (
        FLOW_010,
        0,
        "A bare name in a function fails.",
        STATEMENTS_THAT_DO_SOMETHING,
        "in_a_function",
    ),
    (
        FLOW_010,
        0,
        "A string in a function after the docstring fails.",
        DOCSTRINGS,
        "a_string_in_a_function_after_the_docstring",
    ),
    (
        FLOW_010,
        0,
        "A docstring is allowed.",
        DOCSTRINGS,
        "a_bare_string_after_the_docstring",
    ),
    (
        FLOW_010,
        0,
        "An ellipsis is allowed.",
        "an_ellipsis",
        A_BARE_NAME,
    ),
    (
        FLOW_010,
        0,
        "A call is allowed.",
        "a_call",
        A_BARE_NAME,
    ),
]
