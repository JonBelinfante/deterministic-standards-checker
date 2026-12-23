# python-kind: library
"""The clauses of NAME-006, one for each statement.

A package name that does not match [a-z][a-z0-9]*(\\.[a-z][a-z0-9]*)*
is a finding. Jon's reading: one finding for each package declaration,
at the first token of the name, however many parts are bad.
"""

__all__ = ["CLAUSES"]

NAME_006 = "NAME-006"
LOWER_CASE_PACKAGE = "lower_case_package"
UPPER_START_SINGLE = "upper_start_single"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_006,
        0,
        "A package name in lower case passes; one in upper case fails.",
        LOWER_CASE_PACKAGE,
        UPPER_START_SINGLE,
    ),
    (
        NAME_006,
        0,
        "A package of one part is judged by the same pattern.",
        "single_part",
        UPPER_START_SINGLE,
    ),
    (
        NAME_006,
        0,
        "Digits are allowed after the first letter of a part.",
        "digits_in_package",
        UPPER_START_SINGLE,
    ),
    (
        NAME_006,
        0,
        "An underscore in a package name fails.",
        LOWER_CASE_PACKAGE,
        "underscore_single",
    ),
    (
        NAME_006,
        0,
        "An upper-case letter inside a part fails.",
        LOWER_CASE_PACKAGE,
        "upper_inside_single",
    ),
    (
        NAME_006,
        0,
        "A letter outside ASCII fails.",
        LOWER_CASE_PACKAGE,
        "non_ascii_single",
    ),
    (
        NAME_006,
        0,
        "A package of several parts fails when its first part is bad.",
        LOWER_CASE_PACKAGE,
        "first_part_upper",
    ),
    (
        NAME_006,
        0,
        (
            "A package of several parts fails when its last part is "
            "bad, at the first token of the name."
        ),
        LOWER_CASE_PACKAGE,
        "last_part_upper",
    ),
    (
        NAME_006,
        0,
        "An underscore in a later part fails, at the first token.",
        LOWER_CASE_PACKAGE,
        "underscore_in_last_part",
    ),
    (
        NAME_006,
        0,
        (
            "Once per package declaration: two bad parts give one "
            "finding, at the first token of the name."
        ),
        LOWER_CASE_PACKAGE,
        "two_bad_parts_one_finding",
    ),
    (
        NAME_006,
        0,
        "A file with no package declaration gets no finding here.",
        "no_package",
        UPPER_START_SINGLE,
    ),
    (
        NAME_006,
        0,
        "The name of an import is not a package declaration.",
        "import_not_judged",
        UPPER_START_SINGLE,
    ),
    (
        NAME_006,
        0,
        "A file with no valid kind line is judged too.",
        LOWER_CASE_PACKAGE,
        "no_kind_line",
    ),
    (
        NAME_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        UPPER_START_SINGLE,
    ),
]
