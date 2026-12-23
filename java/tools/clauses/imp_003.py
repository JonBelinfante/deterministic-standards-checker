# python-kind: library
"""The clauses of IMP-003, one for each statement.

A single-type import of a top-level type of java.lang, and an import of
a type of the file's own package, are findings, at the `import`
keyword, once for each such import. A subpackage, a nested type, a
wildcard and a static import of java.lang are not judged, and neither
is a subpackage or the parent of the file's package. Which copy of a
repeated import is reported, and whether a nested type, a static import
or a wildcard of the file's own package is judged, are open readings:
no sample depends on them, and the clause on a repeated import waits
for them.
"""

__all__ = ["CLAUSES"]

IMP_003 = "IMP-003"
NEEDED_IMPORT = "needed_import"
JAVA_LANG_STRING = "java_lang_string"
OWN_PACKAGE_TYPE = "own_package_type"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMP_003,
        0,
        (
            "A needed import passes; a single-type import of a "
            "top-level type of java.lang fails, at the `import` keyword."
        ),
        NEEDED_IMPORT,
        JAVA_LANG_STRING,
    ),
    (
        IMP_003,
        0,
        "A type of a subpackage of java.lang is not of java.lang.",
        "java_lang_subpackage",
        JAVA_LANG_STRING,
    ),
    (
        IMP_003,
        0,
        "A nested type of a java.lang type is not a top-level type.",
        "java_lang_nested_type",
        JAVA_LANG_STRING,
    ),
    (
        IMP_003,
        0,
        (
            "A wildcard import of java.lang is not a single-type import "
            "(IMP-001 judges it)."
        ),
        "java_lang_wildcard",
        JAVA_LANG_STRING,
    ),
    (
        IMP_003,
        0,
        (
            "A static import of a member of a java.lang type is not a "
            "single-type import."
        ),
        "java_lang_static_member",
        JAVA_LANG_STRING,
    ),
    (
        IMP_003,
        0,
        "An import of a type of the file's own package fails.",
        NEEDED_IMPORT,
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        "A type of a subpackage is not of the file's own package.",
        "subpackage_type",
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        "A type of the parent package is not of the file's own package.",
        "parent_package_type",
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        (
            "Packages are compared as whole names: com.examples is not "
            "com.example."
        ),
        "similar_package_name",
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        "Once per fault: two redundant imports are two findings.",
        NEEDED_IMPORT,
        "two_redundant_imports",
    ),
    (
        IMP_003,
        0,
        "The rule applies to a test file.",
        NEEDED_IMPORT,
        "test_kind",
    ),
    (
        IMP_003,
        0,
        "A file with no valid kind line is judged too.",
        NEEDED_IMPORT,
        "no_kind_line",
    ),
    (
        IMP_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        JAVA_LANG_STRING,
    ),
]
