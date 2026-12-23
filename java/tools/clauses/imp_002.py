# python-kind: library
"""The clauses of IMP-002, one for each statement.

An import is used when its simple name appears as an identifier token
outside the import lines, or in a Javadoc {@link}, {@linkplain}, @see,
@throws or @exception. An import that is not used is a finding, at the
`import` keyword, once for each such import. A string, an ordinary
comment, Javadoc prose and other Javadoc tags do not count, and only a
/** ... */ comment is Javadoc. A wildcard import is not judged here
(IMP-001 bans it).
"""

__all__ = ["CLAUSES"]

IMP_002 = "IMP-002"
USED_AS_TYPE = "used_as_type"
USED_IN_LINK = "used_in_link"
UNUSED_IMPORT = "unused_import"
ONLY_IN_JAVADOC_PROSE = "only_in_javadoc_prose"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMP_002,
        0,
        (
            "An import whose name is used as a type passes; one whose "
            "name appears nowhere else fails, at the `import` keyword."
        ),
        USED_AS_TYPE,
        UNUSED_IMPORT,
    ),
    (
        IMP_002,
        0,
        "A name used in an expression is used.",
        "used_in_expression",
        UNUSED_IMPORT,
    ),
    (
        IMP_002,
        0,
        "A name used as an annotation is used.",
        "used_in_annotation",
        UNUSED_IMPORT,
    ),
    (
        IMP_002,
        0,
        (
            "A static import is used through the name of its member; "
            "an unused static import fails."
        ),
        "static_member_used",
        "static_member_unused",
    ),
    (
        IMP_002,
        0,
        (
            "A name that appears as an identifier in a qualified name "
            "is used."
        ),
        "used_in_qualified_name",
        UNUSED_IMPORT,
    ),
    (
        IMP_002,
        0,
        (
            "A name in a Javadoc {@link} is used; the same name in "
            "Javadoc prose is not."
        ),
        USED_IN_LINK,
        ONLY_IN_JAVADOC_PROSE,
    ),
    (
        IMP_002,
        0,
        "A name in a Javadoc {@linkplain} is used.",
        "used_in_linkplain",
        ONLY_IN_JAVADOC_PROSE,
    ),
    (
        IMP_002,
        0,
        "A name in a Javadoc @see is used.",
        "used_in_see",
        ONLY_IN_JAVADOC_PROSE,
    ),
    (
        IMP_002,
        0,
        "A name in a Javadoc @throws is used.",
        "used_in_throws",
        ONLY_IN_JAVADOC_PROSE,
    ),
    (
        IMP_002,
        0,
        "A name in a Javadoc @exception is used.",
        "used_in_exception",
        ONLY_IN_JAVADOC_PROSE,
    ),
    (
        IMP_002,
        0,
        "A name in another Javadoc tag, such as {@code}, is not used.",
        USED_IN_LINK,
        "only_in_code_tag",
    ),
    (
        IMP_002,
        0,
        "A name only in a string literal is not used.",
        USED_AS_TYPE,
        "only_in_string",
    ),
    (
        IMP_002,
        0,
        "A name only in a // comment is not used.",
        USED_AS_TYPE,
        "only_in_line_comment",
    ),
    (
        IMP_002,
        0,
        (
            "A {@link} in a /* ... */ comment is not Javadoc, so its "
            "name is not used."
        ),
        USED_IN_LINK,
        "link_in_block_comment",
    ),
    (
        IMP_002,
        0,
        (
            "A {@link} in a /// comment is not Javadoc under Java 21, "
            "so its name is not used."
        ),
        USED_IN_LINK,
        "link_in_markdown_comment",
    ),
    (
        IMP_002,
        0,
        (
            "A name that is only part of a longer identifier is not "
            "used."
        ),
        USED_AS_TYPE,
        "only_in_longer_identifier",
    ),
    (
        IMP_002,
        0,
        "A name that appears only in another import line is not used.",
        USED_AS_TYPE,
        "only_in_other_import",
    ),
    (
        IMP_002,
        0,
        (
            "A wildcard import, static or not, is not judged here, even "
            "when nothing it brings in is used."
        ),
        "wildcard_not_judged",
        UNUSED_IMPORT,
    ),
    (
        IMP_002,
        0,
        "Once per fault: two unused imports are two findings.",
        USED_AS_TYPE,
        "two_unused_imports",
    ),
    (
        IMP_002,
        0,
        "The rule applies to a test file.",
        USED_AS_TYPE,
        "test_kind",
    ),
    (
        IMP_002,
        0,
        "A file with no valid kind line is judged too.",
        USED_AS_TYPE,
        "no_kind_line",
    ),
    (
        IMP_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        UNUSED_IMPORT,
    ),
]
