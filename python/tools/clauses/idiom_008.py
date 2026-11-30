# python-kind: library
"""The clauses of IDIOM-008, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_008 = "IDIOM-008"
GET_WITH_A_DEFAULT = "get_with_a_default"
AN_IF_AND_ELSE = "an_if_and_else"

CLAUSES = [
    (
        IDIOM_008,
        0,
        "`get` with a default is allowed.",
        GET_WITH_A_DEFAULT,
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "An `if` with no `else` is allowed.",
        "an_if_with_no_else",
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "A read of another key is allowed.",
        "another_key",
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "A read of another table is allowed.",
        "another_table",
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "A test with `not in` is allowed.",
        "a_test_that_is_not_in",
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "An `if` and `else` that read `table[key]` fail.",
        GET_WITH_A_DEFAULT,
        AN_IF_AND_ELSE,
    ),
    (
        IDIOM_008,
        0,
        "An `if` expression that reads `table[key]` fails.",
        GET_WITH_A_DEFAULT,
        "an_if_expression",
    ),
    (
        IDIOM_008,
        0,
        "A `return` in each branch fails.",
        GET_WITH_A_DEFAULT,
        "a_return_in_each_branch",
    ),
    (
        IDIOM_008,
        0,
        "A read inside a call fails.",
        GET_WITH_A_DEFAULT,
        "a_read_inside_a_call",
    ),
    (
        IDIOM_008,
        0,
        "A table that is an attribute is judged.",
        GET_WITH_A_DEFAULT,
        "an_attribute_table",
    ),
]
