# python-kind: library
"""The clauses of IDIOM-002, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_002 = "IDIOM-002"
AN_F_STRING = "an_f_string"
PERCENT_FORMATTING = "percent_formatting"
A_FORMAT_CALL = "a_format_call"

CLAUSES = [
    (
        IDIOM_002,
        0,
        "An f-string is allowed.",
        AN_F_STRING,
        PERCENT_FORMATTING,
    ),
    (
        IDIOM_002,
        0,
        "A `%` between numbers is allowed.",
        "a_modulo_of_numbers",
        PERCENT_FORMATTING,
    ),
    (
        IDIOM_002,
        0,
        "A `.format()` on a name is allowed.",
        "format_of_a_name",
        A_FORMAT_CALL,
    ),
    (
        IDIOM_002,
        0,
        "The `format` function is allowed.",
        "a_format_function",
        A_FORMAT_CALL,
    ),
    (
        IDIOM_002,
        0,
        "A string formatted with `%` fails.",
        AN_F_STRING,
        PERCENT_FORMATTING,
    ),
    (
        IDIOM_002,
        0,
        "A string formatted with `%` and a tuple fails.",
        AN_F_STRING,
        "percent_with_a_tuple",
    ),
    (
        IDIOM_002,
        0,
        "A string literal with `.format()` fails.",
        AN_F_STRING,
        A_FORMAT_CALL,
    ),
    (
        IDIOM_002,
        0,
        "A `.format()` with keywords fails.",
        AN_F_STRING,
        "a_format_call_with_names",
    ),
]
