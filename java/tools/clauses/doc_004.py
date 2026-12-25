# python-kind: library
"""The clauses of DOC-004, one for each statement.

The Javadoc of a method that DOC-001 covers and that returns a value (any
return type other than `void`) has a `@return` tag. A constructor returns
no value. A method annotated `@Override`, and a comment that contains
`{@inheritDoc}` anywhere, are exempt. The finding is at the `/**` that
starts the comment (the standard's position row for DOC-002 to DOC-005),
once for each Javadoc comment. A method with no Javadoc has no comment to
judge: DOC-001 reports it and this rule does not. A `@return` with no
description is still the tag: DOC-002 judges the description. The text does
not ban a `@return` on a `void` method. The rule applies to the kinds
application and library only: a file of kind test, and a file with no valid
kind line, are not judged.

Jon's readings (Q185, Q186): `@java.lang.Override` is `@Override`; any
return type other than `void` is a value, `Void` and the elements of an
annotation type included; the inline `{@return ...}` counts as the tag.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

DOC_004 = "DOC-004"
DOCUMENTED = "return_documented"
MISSING = "missing_primitive"

CLAUSES = [
    (
        DOC_004,
        0,
        (
            "A method that returns a primitive and has no `@return` "
            "tag fails, at the `/**`."
        ),
        DOCUMENTED,
        MISSING,
    ),
    (
        DOC_004,
        0,
        "A method that returns an object and has no `@return` fails.",
        DOCUMENTED,
        "missing_object",
    ),
    (
        DOC_004,
        0,
        (
            "A method that returns a generic type and has no `@return` "
            "fails."
        ),
        DOCUMENTED,
        "missing_generic",
    ),
    (
        DOC_004,
        0,
        "A method that returns an array and has no `@return` fails.",
        DOCUMENTED,
        "missing_array",
    ),
    (
        DOC_004,
        0,
        (
            "An interface method with no modifier that returns a value "
            "and has no `@return` fails."
        ),
        DOCUMENTED,
        "interface_method",
    ),
    (
        DOC_004,
        0,
        "A protected method that returns a value is judged.",
        DOCUMENTED,
        "protected_method",
    ),
    (
        DOC_004,
        0,
        (
            "Other tags do not stand in for `@return`: a comment with "
            "`@param` and `@throws` and no `@return` fails."
        ),
        DOCUMENTED,
        "tags_but_no_return",
    ),
    (
        DOC_004,
        0,
        "Two comments with no `@return` are two findings.",
        DOCUMENTED,
        "two_comments",
    ),
    (
        DOC_004,
        0,
        "A `void` method needs no `@return`.",
        "void_method",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A `@return` on a `void` method is not a finding: the "
            "text does not ban it."
        ),
        "void_with_return_tag",
        MISSING,
    ),
    (
        DOC_004,
        0,
        "A constructor returns no value and needs no `@return`.",
        "constructor",
        MISSING,
    ),
    (
        DOC_004,
        0,
        "A method annotated `@Override` is exempt.",
        "override_exempt",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A comment that contains `{@inheritDoc}`, alone or inside a "
            "longer comment, is exempt."
        ),
        "inherit_doc_exempt",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A private method, a package-private method and a public "
            "method of a private nested type are not covered by "
            "DOC-001, so not judged."
        ),
        "not_covered_member",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A method that returns a value and has no Javadoc is not "
            "judged here: DOC-001 reports it."
        ),
        "no_javadoc",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A `@return` tag with no description is still the tag: not "
            "a finding here (DOC-002 judges the description)."
        ),
        "empty_return_description",
        MISSING,
    ),
    (
        DOC_004,
        0,
        "A method that returns `Void` is a method that returns a value.",
        DOCUMENTED,
        "void_object",
    ),
    (
        DOC_004,
        0,
        (
            "An element of an annotation type returns a value and needs "
            "a `@return`."
        ),
        DOCUMENTED,
        "annotation_element",
    ),
    (
        DOC_004,
        0,
        "The inline `{@return ...}` counts as the `@return` tag.",
        "inline_return",
        MISSING,
    ),
    (
        DOC_004,
        0,
        "`@java.lang.Override` exempts a method like `@Override`.",
        "qualified_override",
        MISSING,
    ),
    (
        DOC_004,
        0,
        "A file of kind application is judged.",
        DOCUMENTED,
        "application_kind",
    ),
    (
        DOC_004,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MISSING,
    ),
    (
        DOC_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        MISSING,
    ),
]
