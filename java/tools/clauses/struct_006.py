# python-kind: library
"""The clauses of STRUCT-006, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_006 = "STRUCT-006"
PACKAGE_DECLARED = "package_declared"
NO_PACKAGE = "no_package"

CLAUSES = [
    (
        STRUCT_006,
        0,
        "A file declares a package.",
        PACKAGE_DECLARED,
        NO_PACKAGE,
    ),
    (
        STRUCT_006,
        0,
        "A file in the unnamed package fails, at line 1 column 1.",
        PACKAGE_DECLARED,
        NO_PACKAGE,
    ),
    (
        STRUCT_006,
        0,
        "A package of one part is a package.",
        "package_with_one_part",
        NO_PACKAGE,
    ),
    (
        STRUCT_006,
        0,
        "The declaration may come after the kind line and a licence.",
        "package_after_a_licence_comment",
        NO_PACKAGE,
    ),
    (
        STRUCT_006,
        0,
        "An application without a package fails.",
        PACKAGE_DECLARED,
        "no_package_in_an_application",
    ),
    (
        STRUCT_006,
        0,
        "A test without a package fails.",
        PACKAGE_DECLARED,
        "no_package_in_a_test",
    ),
    (
        STRUCT_006,
        0,
        "A file with no valid kind line is judged too.",
        PACKAGE_DECLARED,
        "no_package_no_kind_line",
    ),
    (
        STRUCT_006,
        0,
        "A `package` line inside a comment is no declaration.",
        PACKAGE_DECLARED,
        "package_in_a_comment",
    ),
    (
        STRUCT_006,
        0,
        "The word `package` inside a string is no declaration.",
        PACKAGE_DECLARED,
        "package_in_a_string",
    ),
    (
        STRUCT_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        NO_PACKAGE,
    ),
]
