# python-kind: library
"""The clauses of DOC-002, one for each statement.

The first sentence of a Javadoc comment (`/** ... */`) must not be empty,
and every `@param`, `@return` and `@throws` tag must have a description,
which may continue on the next line. A first sentence that consists only of
an inline tag such as `{@inheritDoc}` is not empty (Jon's reading Q98 and
Q100). A finding is at the `/**` that starts the comment (the standard's
position row for DOC-002 to DOC-005), once for each Javadoc comment,
whatever is wrong in it (the standard's count table): a comment with an
empty summary and three empty tags is one finding. The comment of a private
member and the comment of a method annotated `@Override` are judged like any
other: the text exempts neither. A block tag other than the three, such as
`@deprecated`, is not judged. A tag written in the middle of a sentence
(`{@code @param}`) is not a tag. A `/* ... */` comment, a `//` comment and
the text of a string literal are not Javadoc comments. The rule applies to
every kind of file, so a file of kind test and a file with no valid kind
line are judged.

Jon's readings (Q185, Q186): every `/** ... */` comment is judged, a
dangling one (DOC-005) too, so an empty dangling comment is a finding of
both rules; `/**/` is an empty ordinary comment and `/*** ... */` is a
Javadoc comment; `@exception` is not one of the three tags; a first
sentence of only HTML such as `<p>` is not empty.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

DOC_002 = "DOC-002"
WELL_FORMED = "well_formed"
EMPTY_COMMENT = "empty_comment"
EMPTY_PARAM = "empty_param"
EMPTY_RETURN = "empty_return"

CLAUSES = [
    (
        DOC_002,
        0,
        (
            "A comment with no first sentence, `/** */`, fails, at the "
            "`/**`."
        ),
        WELL_FORMED,
        EMPTY_COMMENT,
    ),
    (
        DOC_002,
        0,
        (
            "A comment of only blank comment lines has an empty first "
            "sentence and fails."
        ),
        WELL_FORMED,
        "blank_lines_comment",
    ),
    (
        DOC_002,
        0,
        (
            "A comment that begins with a block tag has an empty first "
            "sentence and fails."
        ),
        WELL_FORMED,
        "only_tags",
    ),
    (
        DOC_002,
        0,
        "A `@param` tag with no description fails.",
        WELL_FORMED,
        EMPTY_PARAM,
    ),
    (
        DOC_002,
        0,
        "A `@param <T>` tag with no description fails.",
        WELL_FORMED,
        "empty_type_parameter",
    ),
    (
        DOC_002,
        0,
        "A `@return` tag with no description fails.",
        WELL_FORMED,
        EMPTY_RETURN,
    ),
    (
        DOC_002,
        0,
        (
            "A `@throws` tag that names an exception and has no "
            "description fails."
        ),
        WELL_FORMED,
        "empty_throws",
    ),
    (
        DOC_002,
        0,
        (
            "Once for each Javadoc comment: an empty summary and three "
            "empty tags in one comment are one finding."
        ),
        WELL_FORMED,
        "several_faults",
    ),
    (
        DOC_002,
        0,
        "Two faulty comments are two findings, each at its own `/**`.",
        WELL_FORMED,
        "two_comments",
    ),
    (
        DOC_002,
        0,
        (
            "The comment of a private member is judged: the rule has no "
            "exemption for it."
        ),
        WELL_FORMED,
        "private_member",
    ),
    (
        DOC_002,
        0,
        (
            "The comment of a method annotated `@Override` is judged: "
            "the rule has no exemption for it."
        ),
        WELL_FORMED,
        "override_method",
    ),
    (
        DOC_002,
        0,
        (
            "A first sentence that is only `{@inheritDoc}` is not "
            "empty."
        ),
        "inherit_doc_only",
        "only_tags",
    ),
    (
        DOC_002,
        0,
        (
            "A description that is on the line after its tag is a "
            "description."
        ),
        "continuation_line",
        EMPTY_PARAM,
    ),
    (
        DOC_002,
        0,
        (
            "A block tag other than `@param`, `@return` and `@throws` "
            "with no description, `@deprecated`, is not judged."
        ),
        "other_tags_empty",
        EMPTY_RETURN,
    ),
    (
        DOC_002,
        0,
        (
            "Tag names written inside a sentence, `{@code @param}`, are "
            "not tags."
        ),
        "tag_text_in_sentence",
        EMPTY_PARAM,
    ),
    (
        DOC_002,
        0,
        (
            "An empty `/* */` comment, a `//` comment with a tag name "
            "and `/** */` inside a string literal are not Javadoc "
            "comments: not judged."
        ),
        "not_javadoc_comments",
        EMPTY_COMMENT,
    ),
    (
        DOC_002,
        0,
        (
            "A `/*** ... */` comment is a Javadoc comment and is "
            "judged: its empty `@return` fails."
        ),
        WELL_FORMED,
        "banner_comment",
    ),
    (
        DOC_002,
        0,
        "`/**/` is an empty ordinary comment, not Javadoc: not judged.",
        "empty_ordinary_comment",
        EMPTY_COMMENT,
    ),
    (
        DOC_002,
        0,
        "A first sentence of only HTML, `<p>`, is not empty.",
        "html_summary",
        EMPTY_COMMENT,
    ),
    (
        DOC_002,
        0,
        "A `@exception` tag with no description is not judged.",
        "exception_tag_empty",
        EMPTY_PARAM,
    ),
    (
        DOC_002,
        0,
        (
            "An empty dangling comment is judged here too, as well as "
            "by DOC-005."
        ),
        WELL_FORMED,
        "dangling_empty",
    ),
    (
        DOC_002,
        0,
        "A file of kind application is judged.",
        WELL_FORMED,
        "application_kind",
    ),
    (
        DOC_002,
        0,
        "A file of kind test is judged.",
        WELL_FORMED,
        "test_kind",
    ),
    (
        DOC_002,
        0,
        "A file with no valid kind line is judged too.",
        WELL_FORMED,
        "no_kind_line",
    ),
    (
        DOC_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        EMPTY_COMMENT,
    ),
]
