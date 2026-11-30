# python-kind: library
"""The clauses of IDIOM-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-008",
        0,
        "`get` with a default is allowed.",
        "get_with_a_default",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "An `if` with no `else` is allowed.",
        "an_if_with_no_else",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "A read of another key is allowed.",
        "another_key",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "A read of another table is allowed.",
        "another_table",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "A test with `not in` is allowed.",
        "a_test_that_is_not_in",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "An `if` and `else` that read `table[key]` fail.",
        "get_with_a_default",
        "an_if_and_else",
    ),
    (
        "IDIOM-008",
        0,
        "An `if` expression that reads `table[key]` fails.",
        "get_with_a_default",
        "an_if_expression",
    ),
    (
        "IDIOM-008",
        0,
        "A `return` in each branch fails.",
        "get_with_a_default",
        "a_return_in_each_branch",
    ),
    (
        "IDIOM-008",
        0,
        "A read inside a call fails.",
        "get_with_a_default",
        "a_read_inside_a_call",
    ),
    (
        "IDIOM-008",
        0,
        "A table that is an attribute is judged.",
        "get_with_a_default",
        "an_attribute_table",
    ),
]
