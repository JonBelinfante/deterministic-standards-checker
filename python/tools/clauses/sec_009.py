# python-kind: library
"""The clauses of SEC-009, one for each statement."""

__all__ = ["CLAUSES"]

SEC_009 = "SEC-009"
A_CONSTANT_QUERY = "a_constant_query"
AN_F_STRING = "an_f_string"

CLAUSES = [
    (
        SEC_009,
        0,
        "A constant query with parameters is allowed.",
        A_CONSTANT_QUERY,
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "A name is allowed.",
        "a_name",
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "An f-string that starts with a value is allowed.",
        "an_f_string_that_starts_with_a_value",
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "A sum that does not start with SQL is allowed.",
        "a_sum_that_does_not_start_with_sql",
        "a_sum",
    ),
    (
        SEC_009,
        0,
        "A call of another method is allowed.",
        "another_method",
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "A word that only starts with `WITH` is allowed.",
        "a_word_that_starts_with_with",
        "with",
    ),
    (
        SEC_009,
        0,
        "A call with no argument is allowed.",
        "no_argument",
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "An f-string query fails.",
        A_CONSTANT_QUERY,
        AN_F_STRING,
    ),
    (
        SEC_009,
        0,
        "A query with `%` fails.",
        A_CONSTANT_QUERY,
        "percent",
    ),
    (
        SEC_009,
        0,
        "A query with `.format()` fails.",
        A_CONSTANT_QUERY,
        "format",
    ),
    (
        SEC_009,
        0,
        "A query with `+` fails.",
        A_CONSTANT_QUERY,
        "a_sum",
    ),
    (
        SEC_009,
        0,
        "A lower-case query fails.",
        A_CONSTANT_QUERY,
        "lower_case",
    ),
    (
        SEC_009,
        0,
        "`INSERT` fails.",
        A_CONSTANT_QUERY,
        "insert",
    ),
    (
        SEC_009,
        0,
        "`UPDATE` fails.",
        A_CONSTANT_QUERY,
        "update",
    ),
    (
        SEC_009,
        0,
        "`DELETE` fails.",
        A_CONSTANT_QUERY,
        "delete",
    ),
    (
        SEC_009,
        0,
        "`WITH` fails.",
        A_CONSTANT_QUERY,
        "with",
    ),
    (
        SEC_009,
        0,
        "A query with a leading space fails.",
        A_CONSTANT_QUERY,
        "leading_space",
    ),
    (
        SEC_009,
        0,
        "A long sum fails.",
        A_CONSTANT_QUERY,
        "a_long_sum",
    ),
]
