# python-kind: library
"""The clauses of IMP-003, one for each statement.

Each copy of a repeated import after the first, a single-type import of
a top-level type of java.lang, and an import of a top-level type of the
file's own package are findings, at the `import` keyword, once for each
such import. A subpackage, a nested type, a wildcard and a static import
of java.lang are not judged, and neither is a subpackage or the parent
of the file's package. A nested type, a static member and a wildcard of
the own package are not judged here (Jon's reading, Q139). An import
line is one finding at most, even when it is both a java.lang import
and a repeat. A wildcard import is judged only as a repeat.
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
            "An import that appears once passes; the second copy of a "
            "repeated import fails, at its `import` keyword, and the "
            "first copy does not."
        ),
        NEEDED_IMPORT,
        "repeated_import",
    ),
    (
        IMP_003,
        0,
        "Each copy after the first is a finding of its own.",
        NEEDED_IMPORT,
        "repeated_three_times",
    ),
    (
        IMP_003,
        0,
        "A copy is a repeat even when other imports stand between them.",
        NEEDED_IMPORT,
        "repeated_not_adjacent",
    ),
    (
        IMP_003,
        0,
        "A repeated static import fails.",
        "java_lang_static_member",
        "repeated_static_import",
    ),
    (
        IMP_003,
        0,
        (
            "A type, a nested type of it and a static member of it are "
            "three imports, not a repeat."
        ),
        "similar_imports_not_repeated",
        "repeated_import",
    ),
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
        "An import of a top-level type of the file's own package fails.",
        NEEDED_IMPORT,
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        "An import of a nested type of the own package is not judged.",
        "own_package_nested_type",
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        (
            "A static import of a member of the own package is not "
            "judged."
        ),
        "own_package_static_member",
        OWN_PACKAGE_TYPE,
    ),
    (
        IMP_003,
        0,
        (
            "A wildcard import of the own package is not judged here "
            "(IMP-001 bans it)."
        ),
        "own_package_wildcard",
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
        (
            "A repeated java.lang single-type import is two findings: "
            "the first copy as a java.lang import and the second as a "
            "repeat, each at its own `import` keyword."
        ),
        NEEDED_IMPORT,
        "java_lang_repeated_twice",
    ),
    (
        IMP_003,
        0,
        (
            "An import line is one finding at most: a line that is both "
            "a java.lang import and a repeat is one finding, so three "
            "copies are three findings."
        ),
        NEEDED_IMPORT,
        "java_lang_repeated_three_times",
    ),
    (
        IMP_003,
        0,
        (
            "A wildcard import is judged as a repeat: the later copy of "
            "a repeated wildcard import fails, at its `import` keyword."
        ),
        "wildcard_once",
        "repeated_wildcard",
    ),
    (
        IMP_003,
        0,
        (
            "A wildcard import and a single-type import of the same "
            "package are two imports, not a repeat."
        ),
        "wildcard_and_type_not_repeated",
        "repeated_wildcard",
    ),
    (
        IMP_003,
        0,
        (
            "`import java.lang.*;` is judged only as a repeat: once it "
            "is no finding here, and only a later copy of it fails."
        ),
        "java_lang_wildcard",
        "repeated_java_lang_wildcard",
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
