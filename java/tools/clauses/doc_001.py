# python-kind: library
"""The clauses of DOC-001, one for each statement.

A `public` or `protected` type, method, constructor or field that is public
API (the standard's definition: every type that encloses it is `public` or
`protected`, and a top-level type must be `public`) needs a `/** ... */`
comment. A member of an interface or annotation type is public without the
modifier, so an interface method, constant or nested type with no modifier,
and an annotation element, are covered (decision A2). A method annotated
`@Override` and an enum constant are exempt. A `///` comment is an ordinary
comment under Java 21 (decision B7), and so are `/* ... */` and `//`. The
finding is at the name token of the declaration (the standard's position
row for DOC-001, so not at an annotation or a modifier), once for each
fault: every undocumented declaration is a finding. A member of a local or
anonymous class is not a member of a public type. The rule applies to the
kinds application and library only: a file of kind test, and a file with no
valid kind line, are not judged. Every Javadoc comment in the samples is on
the line directly above its declaration (above its annotations). An empty
`/** */` is a Javadoc comment here; DOC-002 judges what is in it.

Jon's readings (Q185): a Javadoc comment attaches to the next declaration
when no other token lies between them, so a blank line, a `//` comment, a
`/* */` comment and annotations before the modifiers do not break it, and
of two Javadoc comments in a row the nearer one is the declaration's;
`public int a, b;` is one finding for each declared name, each at its own
name token; `@java.lang.Override` is `@Override`; `/**/` is an empty
ordinary comment and `/*** x */` is a Javadoc comment. A Javadoc comment
between an annotation and the modifiers still attaches to the declaration
(Jon's reading Q187).

Open points, not sampled: a compact constructor of a record.
"""

__all__ = ["CLAUSES"]

DOC_001 = "DOC-001"
DOCUMENTED = "documented_api"
DOCUMENTED_INTERFACE = "documented_interface"
PUBLIC_METHOD = "public_method"
NESTED_PUBLIC = "nested_public_type"
INTERFACE_METHOD = "interface_method"

CLAUSES = [
    (
        DOC_001,
        0,
        (
            "A public top-level class with no Javadoc fails, at the name "
            "token of the class."
        ),
        DOCUMENTED,
        "public_class",
    ),
    (
        DOC_001,
        0,
        (
            "A public interface, enum, record or annotation type with no "
            "Javadoc fails, each at its own name token."
        ),
        DOCUMENTED,
        "public_type_kinds",
    ),
    (
        DOC_001,
        0,
        "A public method with no Javadoc fails, at its name token.",
        DOCUMENTED,
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        "A protected method with no Javadoc fails.",
        DOCUMENTED,
        "protected_method",
    ),
    (
        DOC_001,
        0,
        "A public constructor with no Javadoc fails, at its name token.",
        DOCUMENTED,
        "public_constructor",
    ),
    (
        DOC_001,
        0,
        "A public field with no Javadoc fails, at its name token.",
        DOCUMENTED,
        "public_field",
    ),
    (
        DOC_001,
        0,
        "A protected field with no Javadoc fails.",
        DOCUMENTED,
        "protected_field",
    ),
    (
        DOC_001,
        0,
        (
            "A protected constructor with no Javadoc fails, at its name "
            "token."
        ),
        DOCUMENTED,
        "protected_constructor",
    ),
    (
        DOC_001,
        0,
        (
            "A protected nested type with no Javadoc fails, at its name "
            "token."
        ),
        DOCUMENTED,
        "protected_type",
    ),
    (
        DOC_001,
        0,
        (
            "A public member of a public nested type with no Javadoc "
            "fails."
        ),
        DOCUMENTED,
        NESTED_PUBLIC,
    ),
    (
        DOC_001,
        0,
        (
            "A public member of a protected nested type with no Javadoc "
            "fails."
        ),
        DOCUMENTED,
        "protected_nested_type",
    ),
    (
        DOC_001,
        0,
        (
            "A method of a public interface with no modifier is public "
            "and fails with no Javadoc."
        ),
        DOCUMENTED_INTERFACE,
        INTERFACE_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A default method of a public interface with no Javadoc "
            "fails."
        ),
        DOCUMENTED_INTERFACE,
        "interface_default_method",
    ),
    (
        DOC_001,
        0,
        (
            "A constant of a public interface, declared with no modifier "
            "and no Javadoc, fails."
        ),
        DOCUMENTED_INTERFACE,
        "interface_constant",
    ),
    (
        DOC_001,
        0,
        (
            "A type nested in a public interface with no modifier and no "
            "Javadoc fails."
        ),
        DOCUMENTED_INTERFACE,
        "interface_nested_type",
    ),
    (
        DOC_001,
        0,
        (
            "An element of a public annotation type, declared with no "
            "modifier and no Javadoc, fails."
        ),
        DOCUMENTED,
        "annotation_element",
    ),
    (
        DOC_001,
        0,
        (
            "An enum constant is exempt; a public method of the enum "
            "with no Javadoc fails."
        ),
        "enum_constant",
        "enum_member",
    ),
    (
        DOC_001,
        0,
        (
            "A method annotated `@Override` is exempt; another public "
            "method of the class with no Javadoc fails."
        ),
        "override_method",
        "override_other_method",
    ),
    (
        DOC_001,
        0,
        "A `///` comment does not count as Javadoc: the method fails.",
        DOCUMENTED,
        "triple_slash_comment",
    ),
    (
        DOC_001,
        0,
        (
            "A `/* ... */` comment and a `//` comment do not count as "
            "Javadoc: each method fails."
        ),
        DOCUMENTED,
        "ordinary_comments",
    ),
    (
        DOC_001,
        0,
        (
            "The Javadoc comment above the annotations counts, and a "
            "finding is at the name token, not at an annotation or a "
            "modifier."
        ),
        "javadoc_before_annotation",
        "annotated_declaration",
    ),
    (
        DOC_001,
        0,
        "An empty `/** */` comment is a Javadoc comment: not a finding.",
        "empty_javadoc",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "Once for each fault: two undocumented declarations are two "
            "findings."
        ),
        DOCUMENTED,
        "two_findings",
    ),
    (
        DOC_001,
        0,
        (
            "A public member of a package-private top-level type is not "
            "public API: not judged."
        ),
        "package_private_type",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        "A public member of a private nested type is not judged.",
        "private_nested_type",
        NESTED_PUBLIC,
    ),
    (
        DOC_001,
        0,
        (
            "A public member of a package-private nested type is not "
            "judged."
        ),
        "package_private_nested_type",
        NESTED_PUBLIC,
    ),
    (
        DOC_001,
        0,
        (
            "A private or package-private field, constructor or method "
            "of a public type is not judged."
        ),
        "non_public_members",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        "A private method of an interface is not public: not judged.",
        "interface_private_method",
        INTERFACE_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "The members of a package-private interface are not public "
            "API: not judged."
        ),
        "package_private_interface",
        INTERFACE_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A public type nested in a package-private type is not "
            "public API, nor are its members: not judged."
        ),
        "public_nested_in_package_private",
        NESTED_PUBLIC,
    ),
    (
        DOC_001,
        0,
        (
            "A public method of a local class or of an anonymous class "
            "is not a member of a public type: not judged."
        ),
        "local_class_member",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A field declaration of several names with no Javadoc is a "
            "finding for each name, each at its own name token."
        ),
        DOCUMENTED,
        "multiple_names",
    ),
    (
        DOC_001,
        0,
        "One Javadoc comment documents every name of a field declaration.",
        "multiple_names_documented",
        "multiple_names",
    ),
    (
        DOC_001,
        0,
        "`@java.lang.Override` exempts a method like `@Override`.",
        "qualified_override",
        "override_other_method",
    ),
    (
        DOC_001,
        0,
        (
            "`/**/` is an empty ordinary comment, not Javadoc: the method "
            "fails."
        ),
        DOCUMENTED,
        "empty_ordinary_comment",
    ),
    (
        DOC_001,
        0,
        "`/*** ... */` is a Javadoc comment: the method passes.",
        "banner_javadoc",
        "empty_ordinary_comment",
    ),
    (
        DOC_001,
        0,
        (
            "A blank line, a `//` comment, a `/* */` comment and an "
            "annotation between the Javadoc comment and the modifiers "
            "do not break it."
        ),
        "separated_javadoc",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A Javadoc comment between an annotation and the modifiers "
            "documents the declaration."
        ),
        "javadoc_after_annotation",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "Of two Javadoc comments in a row, the one nearer the "
            "declaration documents it."
        ),
        "two_javadocs_in_a_row",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        "A file of kind application is judged.",
        DOCUMENTED,
        "application_kind",
    ),
    (
        DOC_001,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PUBLIC_METHOD,
    ),
    (
        DOC_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        PUBLIC_METHOD,
    ),
]
