# python-kind: library
"""The clauses of NAME-005, one for each statement.

An enum constant that is not in UPPER_SNAKE_CASE is a finding, at its
name token, once for each constant. UPPER_SNAKE_CASE is NAME-004's
pattern [A-Z][A-Z0-9]*(_[A-Z0-9]+)* (Jon's reading), so a leading,
trailing or doubled underscore fails.
"""

__all__ = ["CLAUSES"]

NAME_005 = "NAME-005"
UPPER_SNAKE_CONSTANTS = "upper_snake_constants"
CAPITALISED = "capitalised"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_005,
        0,
        (
            "An enum constant written with a capital first letter only "
            "fails, at its name token."
        ),
        UPPER_SNAKE_CONSTANTS,
        CAPITALISED,
    ),
    (
        NAME_005,
        0,
        "An enum constant in lower case fails.",
        UPPER_SNAKE_CONSTANTS,
        "lower_case",
    ),
    (
        NAME_005,
        0,
        "An enum constant in lowerCamelCase fails.",
        UPPER_SNAKE_CONSTANTS,
        "camel_case",
    ),
    (
        NAME_005,
        0,
        "An enum constant in lower case with an underscore fails.",
        UPPER_SNAKE_CONSTANTS,
        "lower_snake",
    ),
    (
        NAME_005,
        0,
        "An enum constant in mixed case with an underscore fails.",
        UPPER_SNAKE_CONSTANTS,
        "mixed_snake",
    ),
    (
        NAME_005,
        0,
        "A leading underscore fails.",
        UPPER_SNAKE_CONSTANTS,
        "leading_underscore",
    ),
    (
        NAME_005,
        0,
        "A trailing underscore fails.",
        UPPER_SNAKE_CONSTANTS,
        "trailing_underscore",
    ),
    (
        NAME_005,
        0,
        "Two underscores in a row fail.",
        UPPER_SNAKE_CONSTANTS,
        "double_underscore",
    ),
    (
        NAME_005,
        0,
        "Once per fault: each badly named constant is a finding.",
        UPPER_SNAKE_CONSTANTS,
        "two_bad_constants",
    ),
    (
        NAME_005,
        0,
        "Two bad constants on one line are two findings.",
        UPPER_SNAKE_CONSTANTS,
        "same_line",
    ),
    (
        NAME_005,
        0,
        "A constant with arguments is judged by its name.",
        UPPER_SNAKE_CONSTANTS,
        "with_arguments",
    ),
    (
        NAME_005,
        0,
        "A constant with a class body is judged by its name.",
        UPPER_SNAKE_CONSTANTS,
        "with_body",
    ),
    (
        NAME_005,
        0,
        "An annotation before the constant does not move the finding.",
        UPPER_SNAKE_CONSTANTS,
        "annotated",
    ),
    (
        NAME_005,
        0,
        "The other members of an enum are not enum constants.",
        "members_not_judged",
        CAPITALISED,
    ),
    (
        NAME_005,
        0,
        "The constants of a nested enum are judged.",
        "nested_and_local_upper",
        "nested_enum",
    ),
    (
        NAME_005,
        0,
        "The constants of a local enum are judged.",
        "nested_and_local_upper",
        "local_enum",
    ),
    (
        NAME_005,
        0,
        "A file with no valid kind line is judged too.",
        UPPER_SNAKE_CONSTANTS,
        "no_kind_line",
    ),
    (
        NAME_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CAPITALISED,
    ),
]
