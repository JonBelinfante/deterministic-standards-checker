# python-kind: library
"""The clauses of NAME-010, one for each statement.

In a file of kind test, the top-level type's name ends in `Test`,
`Tests` or `IT`, compared with letter case. Any other name is a
finding, at the name token of the top-level type. The position table
names no row for NAME-010, so the default for a declaration applies.
The rule is of kind T only: an application, a library and a file with
no valid kind line are not judged.

A test file with no top-level type has nothing for this rule to check
(STRUCT-007 fails it), so it gets no finding here.

Open point, not sampled: in a test file with several top-level types
(which STRUCT-007 fails), whether each one or only the first is
judged.
"""

__all__ = ["CLAUSES"]

NAME_010 = "NAME-010"
SUFFIX_TEST = "suffix_test"
NO_TEST_SUFFIX = "no_test_suffix"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_010,
        0,
        (
            "The top-level type of a test ending in `Test` passes; one "
            "with another ending fails, at its name token."
        ),
        SUFFIX_TEST,
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        "A name ending in `Tests` passes.",
        "suffix_tests",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        "A name ending in `IT` passes.",
        "suffix_it",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        "`Test` must end the name: a name that starts with it fails.",
        SUFFIX_TEST,
        "test_prefix",
    ),
    (
        NAME_010,
        0,
        "`Test` followed by another word does not end the name, and fails.",
        SUFFIX_TEST,
        "test_case_suffix",
    ),
    (
        NAME_010,
        0,
        "The ending is compared with letter case: a lower-case `test` fails.",
        SUFFIX_TEST,
        "lower_case_ending",
    ),
    (
        NAME_010,
        0,
        "`It` is not `IT`, and fails.",
        "suffix_it",
        "it_lower_case",
    ),
    (
        NAME_010,
        0,
        "Only the top-level type is judged: a nested type may have any name.",
        "nested_types_not_judged",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        (
            "A nested type whose name ends in `Test` does not make up for "
            "a top-level type whose name does not."
        ),
        SUFFIX_TEST,
        "nested_test_does_not_help",
    ),
    (
        NAME_010,
        0,
        "A top-level interface is judged like a class.",
        SUFFIX_TEST,
        "interface_top_level",
    ),
    (
        NAME_010,
        0,
        (
            "A test file with no top-level type has nothing to check "
            "and gets no finding here."
        ),
        "no_top_level_type",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        "A library is not judged, even one with `@Test` methods.",
        "library_not_judged",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        "An application is not judged.",
        "application_not_judged",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        NO_TEST_SUFFIX,
    ),
    (
        NAME_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NO_TEST_SUFFIX,
    ),
]
