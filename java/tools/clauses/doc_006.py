# python-kind: library
"""The clauses of DOC-006, one for each statement.

No Javadoc comment (`/** ... */`) contains an `@author` tag. Every
Javadoc comment is judged: one that belongs to a declaration, one on a
private member, one on a method annotated `@Override` (the text has no
exemption) and a dangling one (DOC-005). The finding is at the `/**`
that starts the comment (the standard's position row for DOC-002 to
DOC-007), once for each Javadoc comment, whatever the number of
`@author` tags in it (the standard's count table). A tag with no name
after it is still the tag. A tag is a block tag, as in DOC-002:
`@author` written inside a sentence, or inside `{@code ...}` on one
line, is not a tag, and `@authority` and `@authors` are other names. A
`/* ... */` comment, a `//` comment, a `///` comment and the text of a
string literal are not Javadoc comments. The rule applies to every kind
of file, so a file of kind application, a file of kind test and a file
with no valid kind line are all judged; a file that does not parse is
judged by STRUCT-001 only.

Open points, not sampled: `@author` at the start of a line inside a
multi-line `{@code ...}` (a tag or literal text), and the case of the
tag name (`@Author`).
"""

__all__ = ["CLAUSES"]

DOC_006 = "DOC-006"
CLEAN = "no_author_tag"
ON_TYPE = "author_on_type"

CLAUSES = [
    (
        DOC_006,
        0,
        (
            "A Javadoc comment of a type that contains an `@author` tag "
            "fails, at the `/**`."
        ),
        CLEAN,
        ON_TYPE,
    ),
    (
        DOC_006,
        0,
        (
            "A Javadoc comment of a method that contains an `@author` "
            "tag among other tags fails."
        ),
        CLEAN,
        "author_on_method",
    ),
    (
        DOC_006,
        0,
        "A Javadoc comment of a field that contains `@author` fails.",
        CLEAN,
        "author_on_field",
    ),
    (
        DOC_006,
        0,
        (
            "The comment of a private member is judged: the rule has no "
            "exemption for it."
        ),
        CLEAN,
        "private_member",
    ),
    (
        DOC_006,
        0,
        (
            "The comment of a method annotated `@Override` is judged: "
            "the rule has no exemption for it."
        ),
        CLEAN,
        "override_method",
    ),
    (
        DOC_006,
        0,
        (
            "A dangling Javadoc comment (DOC-005) that contains "
            "`@author` fails here too."
        ),
        CLEAN,
        "dangling_comment",
    ),
    (
        DOC_006,
        0,
        "An `@author` tag with no name after it is still the tag.",
        CLEAN,
        "tag_without_name",
    ),
    (
        DOC_006,
        0,
        (
            "An `@author` tag on the first line of a one-line comment, "
            "`/** @author Jane */`, is a tag."
        ),
        CLEAN,
        "one_line_comment",
    ),
    (
        DOC_006,
        0,
        "A `/*** ... */` comment is a Javadoc comment and is judged.",
        CLEAN,
        "banner_comment",
    ),
    (
        DOC_006,
        0,
        (
            "Once for each Javadoc comment: two `@author` tags in one "
            "comment are one finding."
        ),
        CLEAN,
        "two_tags_in_one_comment",
    ),
    (
        DOC_006,
        0,
        "Two comments with an `@author` tag are two findings.",
        CLEAN,
        "two_comments",
    ),
    (
        DOC_006,
        0,
        (
            "Comments with other tags (`@since`, `@see`, `@param`, "
            "`@return`, `@deprecated`) and no `@author` pass."
        ),
        CLEAN,
        ON_TYPE,
    ),
    (
        DOC_006,
        0,
        (
            "`@author` written inside a sentence, `{@code @author}` or "
            "after other words on a line, is not a tag."
        ),
        "tag_text_in_sentence",
        ON_TYPE,
    ),
    (
        DOC_006,
        0,
        "`@authority` and `@authors` are other tags, not `@author`.",
        "longer_tag_name",
        ON_TYPE,
    ),
    (
        DOC_006,
        0,
        (
            "A `//` comment, a `/* */` comment, a `///` comment and "
            "`/** @author Jane */` inside a string literal are not "
            "Javadoc comments: not judged."
        ),
        "not_javadoc_comments",
        ON_TYPE,
    ),
    (
        DOC_006,
        0,
        "A file of kind application is judged.",
        CLEAN,
        "application_kind",
    ),
    (
        DOC_006,
        0,
        "A file of kind test is judged.",
        CLEAN,
        "test_kind",
    ),
    (
        DOC_006,
        0,
        "A file with no valid kind line is judged too.",
        CLEAN,
        "no_kind_line",
    ),
    (
        DOC_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        ON_TYPE,
    ),
]
