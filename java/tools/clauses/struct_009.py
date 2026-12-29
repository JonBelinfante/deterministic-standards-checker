# python-kind: library
"""The clauses of STRUCT-009.

Every sample is a flat file. The path it is judged under, relative to
the root the caller names, is its entry in `paths.json`; a sample that
has no entry is judged under its own file name (Java decision 011).
"""

__all__ = ["CLAUSES"]

STRUCT_009 = "STRUCT-009"
PACKAGE_MATCHES = "package_matches"
PACKAGE_DIFFERS = "package_differs"
FILE_AT_THE_ROOT = "file_at_the_root"
UNDER_A_SOURCE_ROOT = "under_a_source_root"

CLAUSES = [
    (
        STRUCT_009,
        0,
        (
            "The directories of the path end with the directories of the "
            "package; a different directory fails, at line 1 column 1."
        ),
        PACKAGE_MATCHES,
        PACKAGE_DIFFERS,
    ),
    (
        STRUCT_009,
        0,
        "Package `a.b` in a file under `a/b/` conforms.",
        "text_example",
        PACKAGE_DIFFERS,
    ),
    (
        STRUCT_009,
        0,
        "A package of one name needs one directory of that name.",
        "single_segment",
        "single_segment_differs",
    ),
    (
        STRUCT_009,
        0,
        "The directories only end with the package: more above it are fine.",
        UNDER_A_SOURCE_ROOT,
        PACKAGE_DIFFERS,
    ),
    (
        STRUCT_009,
        0,
        "A directory below the package directories fails.",
        PACKAGE_MATCHES,
        "directory_beyond_the_package",
    ),
    (
        STRUCT_009,
        0,
        "A directory name must equal the package part, not end with it.",
        PACKAGE_MATCHES,
        "segment_look_alike",
    ),
    (
        STRUCT_009,
        0,
        "A package that is declared and a file at the root fails.",
        PACKAGE_MATCHES,
        FILE_AT_THE_ROOT,
    ),
    (
        STRUCT_009,
        0,
        "The directories are in the order of the package parts.",
        PACKAGE_MATCHES,
        "order_reversed",
    ),
    (
        STRUCT_009,
        0,
        "A directory name differs from the package part by case: it fails.",
        PACKAGE_MATCHES,
        "case_differs",
    ),
    (
        STRUCT_009,
        0,
        "Every part of the package needs its directory.",
        UNDER_A_SOURCE_ROOT,
        "missing_leading_directory",
    ),
    (
        STRUCT_009,
        0,
        "A `package-info.java` file is judged like any other file.",
        "package_info",
        "package_info_wrong_folder",
    ),
    (
        STRUCT_009,
        0,
        (
            "The finding is at line 1 column 1, wherever the package "
            "declaration is in the file."
        ),
        PACKAGE_MATCHES,
        "package_on_a_late_line",
    ),
    (
        STRUCT_009,
        0,
        "A file with no package declaration has nothing to compare.",
        "no_package_declaration",
        FILE_AT_THE_ROOT,
    ),
    (
        STRUCT_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        PACKAGE_DIFFERS,
    ),
]
