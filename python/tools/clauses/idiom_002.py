# python-kind: library
"""The clauses of IDIOM-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-002",
        0,
        "An f-string is allowed.",
        "an_f_string",
        "percent_formatting",
    ),
    (
        "IDIOM-002",
        0,
        "A `%` between numbers is allowed.",
        "a_modulo_of_numbers",
        "percent_formatting",
    ),
    (
        "IDIOM-002",
        0,
        "A `.format()` on a name is allowed.",
        "format_of_a_name",
        "a_format_call",
    ),
    (
        "IDIOM-002",
        0,
        "The `format` function is allowed.",
        "a_format_function",
        "a_format_call",
    ),
    (
        "IDIOM-002",
        0,
        "A string formatted with `%` fails.",
        "an_f_string",
        "percent_formatting",
    ),
    (
        "IDIOM-002",
        0,
        "A string formatted with `%` and a tuple fails.",
        "an_f_string",
        "percent_with_a_tuple",
    ),
    (
        "IDIOM-002",
        0,
        "A string literal with `.format()` fails.",
        "an_f_string",
        "a_format_call",
    ),
    (
        "IDIOM-002",
        0,
        "A `.format()` with keywords fails.",
        "an_f_string",
        "a_format_call_with_names",
    ),
]
