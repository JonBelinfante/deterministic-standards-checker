# python-kind: library
"""The clauses of FLOW-009, one for each statement.

A `switch` statement whose case labels are all string literals, or all
constants of one enum declared in the same file (as IDIOM-006 reads
them, a qualified label included), has a `default`, unless its labels
name every constant of that enum, where IDIOM-006 says it has none.
`case null, default` counts as a `default`. A `switch` expression, a
`switch` with a pattern label, and a `switch` over any other labels are
not judged. A finding is at the `switch` keyword (the position table of
the standard), once for each `switch` statement (the default of one
finding for each fault). A colon-label `switch` statement is judged as
an arrow one is. The sample of the `switch` expression has no `default`
and does not compile; it parses, which is all the checker needs.

Not sampled / open points, now settled by a reading Jon approved on 28
December 2026: when two enums of the file share constant names and the
labels of a `switch` fit both, the `switch` passes when any one of the
fitting enums has every constant named by the labels, and has no
`default` to demand; it fails only when none of them is fully named.
"""

__all__ = ["CLAUSES"]

FLOW_009 = "FLOW-009"
WITH_DEFAULT = "with_default"
ALL_NAMED = "all_constants_named"
STRING_FAIL = "string_switch_no_default"
ENUM_FAIL = "enum_missing_constant"

CLAUSES = [
    (
        FLOW_009,
        0,
        (
            "A `switch` statement whose labels are all string "
            "literals has a `default`: without one it fails, at the "
            "`switch` keyword; with one it passes."
        ),
        WITH_DEFAULT,
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` statement with colon labels over string "
            "literals is judged too."
        ),
        WITH_DEFAULT,
        "string_switch_colon_no_default",
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` statement whose labels are constants of an "
            "enum declared in the file, and that leaves one out, has "
            "a `default`: without one it fails, at the `switch` "
            "keyword."
        ),
        WITH_DEFAULT,
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` statement over enum constants with colon labels "
            "is judged too."
        ),
        WITH_DEFAULT,
        "enum_colon_no_default",
    ),
    (
        FLOW_009,
        0,
        (
            "A qualified label, `case Color.RED ->`, names a constant "
            "of the enum: a `switch` that leaves one out and has no "
            "`default` fails."
        ),
        WITH_DEFAULT,
        "qualified_labels_no_default",
    ),
    (
        FLOW_009,
        0,
        (
            "Constants grouped in one label, `case RED, GREEN ->`, are "
            "all named: a `switch` that leaves one out and has no "
            "`default` fails."
        ),
        WITH_DEFAULT,
        "grouped_labels_missing_constant",
    ),
    (
        FLOW_009,
        0,
        "An enum that is a top-level type of the file counts.",
        WITH_DEFAULT,
        "top_level_enum",
    ),
    (
        FLOW_009,
        0,
        (
            "The `default` may stand anywhere among the labels: first "
            "or in the middle it counts."
        ),
        "default_not_last",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        "`case null, default` counts as a `default`.",
        "case_null_default",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` whose labels name every constant of the enum "
            "has no `default` and passes: IDIOM-006 says it has none."
        ),
        ALL_NAMED,
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        "Qualified labels that name every constant pass with no `default`.",
        "all_constants_qualified",
        "qualified_labels_no_default",
    ),
    (
        FLOW_009,
        0,
        "Grouped labels that name every constant pass with no `default`.",
        "all_constants_grouped",
        "grouped_labels_missing_constant",
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` that names every constant and has a `default` "
            "is IDIOM-006's finding and not this rule's: it passes "
            "here."
        ),
        "all_constants_with_default",
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "The `default` of a `switch` inside another `switch` is "
            "not the outer one's: the outer fails, at its own "
            "`switch` keyword, and the inner passes."
        ),
        "nested_with_defaults",
        "nested_switch_default_inside",
    ),
    (
        FLOW_009,
        0,
        "Once per fault: two such `switch` statements are two findings.",
        WITH_DEFAULT,
        "two_switches",
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` expression is not judged, whatever its "
            "labels."
        ),
        "switch_expression_unjudged",
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        "A `switch` with a pattern label is not judged.",
        "pattern_label_unjudged",
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        "A `switch` over integer or character labels is not judged.",
        "int_labels_unjudged",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` over named constants that are not enum "
            "constants is not judged."
        ),
        "named_constants_unjudged",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` whose labels are a string literal and a named "
            "constant is not all string literals: it is not judged."
        ),
        "mixed_labels_unjudged",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "A `switch` over the constants of an enum that is not "
            "declared in the file is not judged."
        ),
        "enum_not_in_file",
        ENUM_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "When the labels fit two enums of the file that share "
            "constant names, a `switch` without a `default` passes if "
            "any fitting enum is fully named, and fails, at the "
            "`switch` keyword, if none is."
        ),
        "shared_constants_one_enum_named",
        "shared_constants_neither_named",
    ),
    (
        FLOW_009,
        0,
        "A file of kind application is judged.",
        WITH_DEFAULT,
        "application_kind",
    ),
    (
        FLOW_009,
        0,
        "A file of kind test is judged.",
        WITH_DEFAULT,
        "test_kind",
    ),
    (
        FLOW_009,
        0,
        "A file with no valid kind line is judged too.",
        WITH_DEFAULT,
        "no_kind_line",
    ),
    (
        FLOW_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        STRING_FAIL,
    ),
    (
        FLOW_009,
        0,
        (
            "`case null ->` is ignored when the labels are read, and on "
            "its own it is not a `default`: a `switch` with a string "
            "label and `case null` and no `default` fails, at the "
            "`switch` keyword."
        ),
        WITH_DEFAULT,
        "string_case_null_no_default",
    ),
]
