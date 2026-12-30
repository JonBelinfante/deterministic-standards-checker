# python-kind: library
"""The clauses of DOC-007, one for each statement.

The Javadoc of a method or constructor that DOC-001 covers has a
`@throws` (or `@exception`) tag for each type named in its `throws`
clause, by simple name or qualified. A method annotated `@Override` or
`@java.lang.Override`, and a comment that contains `{@inheritDoc}`
anywhere, are exempt. A type named twice in the clause needs one tag.
The finding is at the `/**` that starts the comment (the standard's
position row for DOC-002 to DOC-007), once for each Javadoc comment,
however many types lack a tag (the standard's count table). A method
with no Javadoc has no comment to judge: DOC-001 reports it and this
rule does not. A tag with no description is still the tag: DOC-002
judges the description. The text does not ban a tag for a type that is
not in the clause, and does not ask for the tags in the order of the
clause. A tag is a block tag, as in DOC-002: a type named in a sentence
or in `{@link ...}` or `{@code @throws ...}` is not a tag. A type
variable named in the clause (`throws E`) is a name like any other. The
rule applies to the kinds application and library only: a file of kind
test, and a file with no valid kind line, are not judged; a file that
does not parse is judged by STRUCT-001 only.

The standard's rule text gives the tag a simple or a qualified name. A
simple name in the clause with a qualified name in the tag, and the
reverse (`throws IOException` with `@throws java.io.IOException`), are
sampled as passing.

Approved reading 12: when both names are qualified they are compared as
written, so `java.io.IOException` in the clause and
`com.other.IOException` in the tag are different types (sampled as
failing).

Open points, not sampled: two clause types that share a simple name, and
a tag at the start of a line inside a multi-line `{@code ...}` (a tag or
literal text).
"""

__all__ = ["CLAUSES"]

DOC_007 = "DOC-007"
DOCUMENTED = "throws_documented"
MISSING = "missing_tag"

CLAUSES = [
    (
        DOC_007,
        0,
        (
            "A method with a `throws` clause and a comment with no "
            "`@throws` tag fails, at the `/**`."
        ),
        DOCUMENTED,
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A tag for another type, `Exception` or "
            "`IllegalStateException`, does not stand in for the type in "
            "the clause."
        ),
        DOCUMENTED,
        "other_type_tagged",
    ),
    (
        DOC_007,
        0,
        (
            "A type named in the comment's text, `{@link ...}` or "
            "`{@code @throws ...}`, is not a tag."
        ),
        DOCUMENTED,
        "named_in_text",
    ),
    (
        DOC_007,
        0,
        (
            "Each type needs its tag: one tag for a clause of two types "
            "fails."
        ),
        DOCUMENTED,
        "one_of_two",
    ),
    (
        DOC_007,
        0,
        (
            "Once for each Javadoc comment: two types with no tag in one "
            "comment are one finding."
        ),
        DOCUMENTED,
        "several_missing",
    ),
    (
        DOC_007,
        0,
        "Two comments with a missing tag are two findings.",
        DOCUMENTED,
        "two_comments",
    ),
    (
        DOC_007,
        0,
        "The Javadoc of a constructor is judged too.",
        DOCUMENTED,
        "constructor",
    ),
    (
        DOC_007,
        0,
        (
            "The Javadoc of an interface method with no modifier is "
            "judged: the method is public API."
        ),
        DOCUMENTED,
        "interface_method",
    ),
    (
        DOC_007,
        0,
        "The Javadoc of a protected method is judged.",
        DOCUMENTED,
        "protected_method",
    ),
    (
        DOC_007,
        0,
        (
            "A type named qualified in the clause needs its tag: a "
            "qualified name with no tag fails."
        ),
        "qualified_names",
        "qualified_missing",
    ),
    (
        DOC_007,
        0,
        (
            "Two qualified names are compared as written: `throws "
            "java.io.IOException` with `@throws com.other.IOException` "
            "has no tag for the clause type, and the equal qualified "
            "pair passes."
        ),
        "qualified_names",
        "qualified_differ",
    ),
    (
        DOC_007,
        0,
        (
            "A type variable named in the clause needs its tag: "
            "`throws E` with `@throws E` passes and with no tag fails."
        ),
        "type_variable",
        "type_variable_missing",
    ),
    (
        DOC_007,
        0,
        (
            "A type named twice in the clause needs one tag: with one "
            "tag it passes, and with none it is one finding."
        ),
        "named_twice",
        "named_twice_missing",
    ),
    (
        DOC_007,
        0,
        "An `@exception` tag counts like a `@throws` tag.",
        "exception_tag",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A simple name in the clause with a qualified name in the "
            "tag, and the reverse, are the same type."
        ),
        "mixed_names",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "The tags need not be in the order of the clause: the "
            "tags are matched by type."
        ),
        "tag_order",
        "one_of_two",
    ),
    (
        DOC_007,
        0,
        (
            "A tag for a type that is not in the clause is not a "
            "finding, and a method with no `throws` clause needs no "
            "tag."
        ),
        "extra_tag",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A `@throws` tag with no description is still the tag: not "
            "a finding here (DOC-002 judges the description)."
        ),
        "description_missing",
        MISSING,
    ),
    (
        DOC_007,
        0,
        "A method annotated `@Override` is exempt.",
        "override_exempt",
        MISSING,
    ),
    (
        DOC_007,
        0,
        "`@java.lang.Override` exempts a method like `@Override`.",
        "qualified_override",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A comment that contains `{@inheritDoc}`, alone or inside a "
            "longer comment, is exempt."
        ),
        "inherit_doc_exempt",
        MISSING,
    ),
    (
        DOC_007,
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
        DOC_007,
        0,
        (
            "A method with a `throws` clause and no Javadoc is not "
            "judged here: DOC-001 reports it."
        ),
        "no_javadoc",
        MISSING,
    ),
    (
        DOC_007,
        0,
        "A file of kind application is judged.",
        DOCUMENTED,
        "application_kind",
    ),
    (
        DOC_007,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MISSING,
    ),
    (
        DOC_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        MISSING,
    ),
]
