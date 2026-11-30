# python-kind: library
"""The clauses of NAME-009, one for each statement."""

__all__ = ["CLAUSES"]

NAME_009 = "NAME-009"
LOWER_WITH_UNDER = "lower_with_under"
MY_SCRIPT = "my-script"

CLAUSES = [
    (
        NAME_009,
        0,
        "A file name is lower case with underscores.",
        LOWER_WITH_UNDER,
        "MyModule",
    ),
    (
        NAME_009,
        0,
        "A file name has no dash.",
        LOWER_WITH_UNDER,
        MY_SCRIPT,
    ),
    (
        NAME_009,
        0,
        "A file name is not in camel case.",
        LOWER_WITH_UNDER,
        "camelCase",
    ),
    (
        NAME_009,
        0,
        "A file name is not in capitals.",
        LOWER_WITH_UNDER,
        "UPPER",
    ),
    (
        NAME_009,
        0,
        "A file name does not start with a digit.",
        "a1_b2",
        "1abc",
    ),
    (
        NAME_009,
        0,
        "A file name has no dot but the one of the extension.",
        LOWER_WITH_UNDER,
        "a.b",
    ),
    (
        NAME_009,
        0,
        "A file name has no space.",
        LOWER_WITH_UNDER,
        "with space",
    ),
    (
        NAME_009,
        0,
        "A dash and an underscore together fail.",
        LOWER_WITH_UNDER,
        "dash-and_under",
    ),
    (
        NAME_009,
        0,
        "A file name has only ASCII letters.",
        LOWER_WITH_UNDER,
        "café",
    ),
    (
        NAME_009,
        0,
        "Digits are allowed after the first character.",
        "a1_b2",
        "1abc",
    ),
    (
        NAME_009,
        0,
        "A leading underscore is allowed.",
        "_private",
        "MyModule",
    ),
    (
        NAME_009,
        0,
        "The names of `__init__` and `__main__` are allowed.",
        "__init__",
        MY_SCRIPT,
    ),
    (
        NAME_009,
        0,
        "A name that ends in an underscore is allowed.",
        "trailing_",
        MY_SCRIPT,
    ),
    (
        NAME_009,
        0,
        "A name of one letter is allowed here.",
        "x",
        MY_SCRIPT,
    ),
    (
        NAME_009,
        0,
        "`__main__` is allowed.",
        "__main__",
        "UPPER",
    ),
]
