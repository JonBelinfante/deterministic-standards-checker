# python-kind: library
"""The clauses of IMP-001, one for each statement.

A wildcard import, static or not, is a finding, at the `import` keyword,
once for each such import. An import by name passes, and an asterisk
that is not part of an import is not judged.
"""

__all__ = ["CLAUSES"]

IMP_001 = "IMP-001"
IMPORT_BY_NAME = "import_by_name"
WILDCARD_IMPORT = "wildcard_import"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMP_001,
        0,
        (
            "An import by name passes; a wildcard import fails, at the "
            "`import` keyword."
        ),
        IMPORT_BY_NAME,
        WILDCARD_IMPORT,
    ),
    (
        IMP_001,
        0,
        (
            "A static import of one member passes; a static wildcard "
            "import fails."
        ),
        "static_import_by_name",
        "static_wildcard_import",
    ),
    (
        IMP_001,
        0,
        "A wildcard import of the members of a type fails.",
        IMPORT_BY_NAME,
        "wildcard_of_type_members",
    ),
    (
        IMP_001,
        0,
        (
            "An asterisk in a comment, a string or a multiplication is "
            "not a wildcard import."
        ),
        "star_look_alikes",
        WILDCARD_IMPORT,
    ),
    (
        IMP_001,
        0,
        (
            "Once per fault: a wildcard import and a static wildcard "
            "import are two findings."
        ),
        IMPORT_BY_NAME,
        "two_wildcard_imports",
    ),
    (
        IMP_001,
        0,
        "The rule applies to a test file.",
        IMPORT_BY_NAME,
        "test_kind",
    ),
    (
        IMP_001,
        0,
        "A file with no valid kind line is judged too.",
        IMPORT_BY_NAME,
        "no_kind_line",
    ),
    (
        IMP_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        WILDCARD_IMPORT,
    ),
]
