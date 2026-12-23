# python-kind: library
"""The clauses of STRUCT-008, one for each statement.

The sample `package_info` is judged under the path in `paths.json`, which
ends in `package-info.java` (Java decision 011).
"""

__all__ = ["CLAUSES"]

STRUCT_008 = "STRUCT-008"
NAME_MATCHES = "name_matches"
NAME_DIFFERS = "name_differs"

CLAUSES = [
    (
        STRUCT_008,
        0,
        (
            "A file named `Name.java` whose top-level type is `Name` "
            "conforms; a different type name fails, at line 1 column 1."
        ),
        NAME_MATCHES,
        NAME_DIFFERS,
    ),
    (
        STRUCT_008,
        0,
        "The top-level type may be an interface.",
        "interface_matches",
        "interface_name_differs",
    ),
    (
        STRUCT_008,
        0,
        "The top-level type may be an enum.",
        "enum_matches",
        "enum_name_differs",
    ),
    (
        STRUCT_008,
        0,
        "The top-level type may be a record.",
        "record_matches",
        "record_name_differs",
    ),
    (
        STRUCT_008,
        0,
        "The top-level type may be an annotation type.",
        "annotation_matches",
        "annotation_name_differs",
    ),
    (
        STRUCT_008,
        0,
        "A type that is not public is compared as well.",
        "package_private_matches",
        "package_private_differs",
    ),
    (
        STRUCT_008,
        0,
        "The names are equal letter for letter: a different case fails.",
        NAME_MATCHES,
        "case_differs",
    ),
    (
        STRUCT_008,
        0,
        (
            "The names are equal as written: a file in snake case with "
            "a type in camel case fails."
        ),
        NAME_MATCHES,
        "underscores_differ",
    ),
    (
        STRUCT_008,
        0,
        "Only the top-level type is compared, not a nested type.",
        "top_level_matches_nested_differs",
        "nested_matches_top_level_differs",
    ),
    (
        STRUCT_008,
        0,
        "A file named `package-info.java` is exempt.",
        "package_info",
        "package_info_look_alike",
    ),
    (
        STRUCT_008,
        0,
        "A file with no top-level type is not applicable: no finding.",
        "no_top_level_type",
        NAME_DIFFERS,
    ),
    (
        STRUCT_008,
        0,
        "With two top-level types only the first is compared.",
        "first_type_matches",
        "first_type_differs",
    ),
    (
        STRUCT_008,
        0,
        "The name of the file written in a comment is not a type.",
        NAME_MATCHES,
        "name_in_a_comment_only",
    ),
    (
        STRUCT_008,
        0,
        (
            "The finding is at line 1 column 1, wherever the type is "
            "in the file."
        ),
        NAME_MATCHES,
        "type_on_a_late_line",
    ),
    (
        STRUCT_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        NAME_DIFFERS,
    ),
]
