# python-kind: library
"""The clauses of FLOW-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-010",
        0,
        "A statement that does something is allowed.",
        "statements_that_do_something",
        "a_bare_name",
    ),
    (
        "FLOW-010",
        0,
        "A bare name fails.",
        "statements_that_do_something",
        "a_bare_name",
    ),
    (
        "FLOW-010",
        0,
        "A bare attribute fails.",
        "statements_that_do_something",
        "a_bare_attribute",
    ),
    (
        "FLOW-010",
        0,
        "A bare number fails.",
        "statements_that_do_something",
        "a_bare_number",
    ),
    (
        "FLOW-010",
        0,
        "A string after the docstring fails.",
        "docstrings",
        "a_bare_string_after_the_docstring",
    ),
    (
        "FLOW-010",
        0,
        "A comparison fails.",
        "statements_that_do_something",
        "a_comparison",
    ),
    (
        "FLOW-010",
        0,
        "A sum fails.",
        "statements_that_do_something",
        "a_sum",
    ),
    (
        "FLOW-010",
        0,
        "A boolean operation fails.",
        "statements_that_do_something",
        "a_boolean_operation",
    ),
    (
        "FLOW-010",
        0,
        "A tuple fails.",
        "statements_that_do_something",
        "a_tuple",
    ),
    (
        "FLOW-010",
        0,
        "A list fails.",
        "statements_that_do_something",
        "a_list",
    ),
    (
        "FLOW-010",
        0,
        "A bare name in a function fails.",
        "statements_that_do_something",
        "in_a_function",
    ),
    (
        "FLOW-010",
        0,
        "A string in a function after the docstring fails.",
        "docstrings",
        "a_string_in_a_function_after_the_docstring",
    ),
    (
        "FLOW-010",
        0,
        "A docstring is allowed.",
        "docstrings",
        "a_bare_string_after_the_docstring",
    ),
    (
        "FLOW-010",
        0,
        "An ellipsis is allowed.",
        "an_ellipsis",
        "a_bare_name",
    ),
    (
        "FLOW-010",
        0,
        "A call is allowed.",
        "a_call",
        "a_bare_name",
    ),
]
