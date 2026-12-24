# python-kind: library
"""The clauses of IDIOM-006, one for each statement.

A `switch` whose case labels name every constant of an enum declared
in the same file, or every permitted subtype of a sealed type declared
in the same file, and that has a `default`, is a finding. The
standard's table has no row for IDIOM-006, so the default position
applies: the first token of the statement or expression, the `switch`
keyword, once for each `switch` (reading: the recommendation is the
`switch` keyword, not the `default` token, as for IDIOM-001). Jon's
readings (Q152, Q155, Q156): a sealed type with no `permits` clause
counts, with its permitted subtypes those declared in the same file;
`case null, default` is a `default`; and a qualified label
(`case Color.RED`) names the constant. A `case null ->` with no
`default` is not a `default`.
"""

__all__ = ["CLAUSES"]

IDIOM_006 = "IDIOM-006"
ALL_CONSTANTS = "enum_all_constants_default"
NO_DEFAULT = "no_default_all_constants"

CLAUSES = [
    (
        IDIOM_006,
        0,
        (
            "A `switch` whose labels name every constant of an enum "
            "declared in the file passes with no `default`; with a "
            "`default` it fails, at the `switch` keyword."
        ),
        NO_DEFAULT,
        ALL_CONSTANTS,
    ),
    (
        IDIOM_006,
        0,
        (
            "A `switch` that leaves one constant out passes, with its "
            "`default`."
        ),
        "enum_missing_constant",
        ALL_CONSTANTS,
    ),
    (
        IDIOM_006,
        0,
        (
            "Constants listed together in one label, `case RED, GREEN "
            "->`, are all named."
        ),
        NO_DEFAULT,
        "grouped_labels",
    ),
    (
        IDIOM_006,
        0,
        (
            "A `switch` expression is judged as a statement is, at "
            "its `switch` keyword."
        ),
        NO_DEFAULT,
        "switch_expression_enum",
    ),
    (
        IDIOM_006,
        0,
        "A `switch` with colon labels is judged too.",
        NO_DEFAULT,
        "colon_form",
    ),
    (
        IDIOM_006,
        0,
        "An enum that is the top-level type of the file counts.",
        NO_DEFAULT,
        "top_level_enum",
    ),
    (
        IDIOM_006,
        0,
        (
            "A `switch` whose labels name every permitted subtype of "
            "a sealed type declared in the file passes with no "
            "`default`; with a `default` it fails."
        ),
        "sealed_no_default",
        "sealed_all_subtypes",
    ),
    (
        IDIOM_006,
        0,
        (
            "A `switch` that leaves one permitted subtype out passes, "
            "with its `default`."
        ),
        "sealed_missing_subtype",
        "sealed_all_subtypes",
    ),
    (
        IDIOM_006,
        0,
        (
            "An enum that is not declared in the file is not seen: "
            "a `switch` over all its constants with a `default` "
            "passes."
        ),
        "enum_not_in_file",
        ALL_CONSTANTS,
    ),
    (
        IDIOM_006,
        0,
        (
            "A `switch` over `int` with a `default` passes, even "
            "where the file declares an enum."
        ),
        "int_switch_with_default",
        ALL_CONSTANTS,
    ),
    (
        IDIOM_006,
        0,
        "Once per fault: two such `switch` statements are two findings.",
        NO_DEFAULT,
        "two_switches",
    ),
    (
        IDIOM_006,
        0,
        (
            "A sealed type with no `permits` clause counts, with the "
            "subtypes declared in the file: naming all of them and a "
            "`default` fails."
        ),
        "sealed_no_permits_no_default",
        "sealed_no_permits",
    ),
    (
        IDIOM_006,
        0,
        (
            "A sealed type with no `permits` clause and a subtype "
            "left out passes, with its `default`."
        ),
        "sealed_no_permits_missing_subtype",
        "sealed_no_permits",
    ),
    (
        IDIOM_006,
        0,
        (
            "`case null, default` is a `default`: with every constant "
            "named it fails, at the `switch` keyword."
        ),
        NO_DEFAULT,
        "null_default",
    ),
    (
        IDIOM_006,
        0,
        "`case null ->` alone is not a `default`, and passes.",
        "null_without_default",
        "null_default",
    ),
    (
        IDIOM_006,
        0,
        (
            "A qualified label, `case Color.RED ->`, names the "
            "constant."
        ),
        NO_DEFAULT,
        "qualified_constants",
    ),
    (
        IDIOM_006,
        0,
        "A file of kind application is judged.",
        NO_DEFAULT,
        "application_kind",
    ),
    (
        IDIOM_006,
        0,
        "A file of kind test is judged.",
        NO_DEFAULT,
        "test_kind",
    ),
    (
        IDIOM_006,
        0,
        "A file with no valid kind line is judged too.",
        NO_DEFAULT,
        "no_kind_line",
    ),
    (
        IDIOM_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        ALL_CONSTANTS,
    ),
]
