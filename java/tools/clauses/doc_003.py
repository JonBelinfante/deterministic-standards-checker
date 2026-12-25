# python-kind: library
"""The clauses of DOC-003, one for each statement.

The Javadoc of a method or constructor that DOC-001 covers has one `@param`
for each parameter, in order, with the name of the parameter, and no other
`@param` for a value. A tag for a type parameter, written `@param <T>`, is
not counted: it is allowed, before or after the value tags, and it is not
required (Jon's readings Q95 and Q96). A method annotated `@Override`, and
a comment that contains `{@inheritDoc}` anywhere, are exempt. The finding
is at the `/**` that starts the comment (the standard's position row for
DOC-002 to DOC-005), once for each Javadoc comment, whatever is wrong in
it (the standard's count table). A method with no Javadoc has no comment to judge:
DOC-001 reports it and this rule does not. A `@param` with no description
is still a tag: DOC-002 judges the description. The comment of a type
(`@param <T>` on a class, the component tags on a record) is not judged.
The rule applies to the kinds application and library only: a file of kind
test, and a file with no valid kind line, are not judged.

Jon's readings (Q185, Q186): `@java.lang.Override` is `@Override`; the
parameters of a compact constructor of a record are the record components;
a receiver parameter (`Foo this`) is not a value parameter.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

DOC_003 = "DOC-003"
MATCHING = "matching_params"
MISSING = "missing_param"

CLAUSES = [
    (
        DOC_003,
        0,
        (
            "A method with a parameter and no `@param` tag for it "
            "fails, at the `/**`."
        ),
        MATCHING,
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A method with a parameter and a comment with no `@param` "
            "tag at all fails."
        ),
        MATCHING,
        "no_param_tags",
    ),
    (
        DOC_003,
        0,
        "A `@param` tag for a name that is not a parameter fails.",
        MATCHING,
        "extra_param",
    ),
    (
        DOC_003,
        0,
        (
            "A `@param` tag on a method with no parameters fails; a "
            "method with no parameters and no tag passes."
        ),
        MATCHING,
        "stale_param",
    ),
    (
        DOC_003,
        0,
        "Two `@param` tags for one parameter fail.",
        MATCHING,
        "duplicate_param",
    ),
    (
        DOC_003,
        0,
        (
            "A `@param` tag whose name is not the name of the "
            "parameter fails."
        ),
        MATCHING,
        "misnamed_param",
    ),
    (
        DOC_003,
        0,
        "The tags are in the order of the parameters: a swap fails.",
        MATCHING,
        "out_of_order",
    ),
    (
        DOC_003,
        0,
        "The Javadoc of a constructor is judged too.",
        MATCHING,
        "constructor",
    ),
    (
        DOC_003,
        0,
        (
            "The Javadoc of an interface method with no modifier is "
            "judged: the method is public API."
        ),
        MATCHING,
        "interface_method",
    ),
    (
        DOC_003,
        0,
        "The Javadoc of a protected method is judged.",
        MATCHING,
        "protected_method",
    ),
    (
        DOC_003,
        0,
        (
            "Once for each Javadoc comment: an extra tag and tags out "
            "of order in one comment are one finding."
        ),
        MATCHING,
        "several_faults",
    ),
    (
        DOC_003,
        0,
        "Two faulty comments are two findings, each at its own `/**`.",
        MATCHING,
        "two_comments",
    ),
    (
        DOC_003,
        0,
        (
            "A `@param <T>` tag is not counted and is allowed, before "
            "or after the value tags, and on a method with no value "
            "parameters."
        ),
        "type_parameter_tag",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A generic method needs no `@param <T>` tag: the value "
            "tags alone are enough."
        ),
        "type_parameter_absent",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "The Javadoc of a type is not judged: `@param <T>` on a "
            "class and the component tags of a record are not "
            "findings."
        ),
        "type_javadoc_params",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A varargs parameter is one parameter, named by its name "
            "alone."
        ),
        "varargs_param",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A method annotated `@Override` is exempt, whatever its "
            "comment says."
        ),
        "override_exempt",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A comment that contains `{@inheritDoc}`, alone or inside "
            "a longer comment, is exempt."
        ),
        "inherit_doc_exempt",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A method with parameters and no Javadoc is not judged "
            "here: DOC-001 reports it."
        ),
        "no_javadoc",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A `@param` tag with no description is still a tag: not a "
            "finding here (DOC-002 judges the description)."
        ),
        "description_missing",
        MISSING,
    ),
    (
        DOC_003,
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
        DOC_003,
        0,
        "`@java.lang.Override` exempts a method like `@Override`.",
        "qualified_override",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "The parameters of a compact constructor are the record "
            "components: a tag for each passes, and a missing tag fails."
        ),
        "compact_constructor",
        "compact_constructor_missing",
    ),
    (
        DOC_003,
        0,
        (
            "A receiver parameter, `Foo this`, is not a value "
            "parameter: it needs no tag."
        ),
        "receiver_parameter",
        MISSING,
    ),
    (
        DOC_003,
        0,
        "A file of kind application is judged.",
        MATCHING,
        "application_kind",
    ),
    (
        DOC_003,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MISSING,
    ),
    (
        DOC_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        MISSING,
    ),
]
