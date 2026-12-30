# python-kind: library
"""The clauses of DOC-005, one for each statement.

A `/** ... */` comment appears only directly before a declaration. A
Javadoc comment anywhere else, for example before a statement, in an
expression, before the closing brace of a body, or after the last type,
is dangling and is a finding, at the `/**` that starts the comment (the
standard's position row for DOC-002 to DOC-005), once for each dangling
comment. A comment before a type, a field, a constructor, a method, a
nested type, an enum constant, an interface member or an annotation
element is attached, whatever its modifier (a private member counts),
and a comment above the annotations of a declaration is attached. A
`package` declaration is a declaration, so a comment directly before it,
as in `package-info.java`, is attached (Jon's readings Q95 and Q96). A
`/* ... */` comment, a `//` comment, a `///` comment and the text `/**
... */` inside a string literal, a text block or another comment are not
Javadoc comments. The rule applies to every kind of file, so a file of
kind test and a file with no valid kind line are judged.

Jon's readings (Q185, Q186): a Javadoc comment attaches to the next
declaration when no other token lies between them, so a blank line, a
`//` comment, a `/* */` comment and annotations before the modifiers do
not break it, and of two Javadoc comments in a row the first dangles;
`/**/` is an empty ordinary comment and `/*** x */` is a Javadoc
comment; an empty dangling comment is a finding here and of DOC-002;
only a package, a type, a field, a constructor, a method, an enum
constant and an annotation element may be preceded by a Javadoc comment:
before an import, a local variable, a local class, a parameter, a record
component or an initialiser block it dangles; a Javadoc comment between
an annotation and the modifiers still attaches to the declaration
(Q187).

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

DOC_005 = "DOC-005"
ATTACHED = "attached_forms"
BEFORE_STATEMENT = "before_statement"

CLAUSES = [
    (
        DOC_005,
        0,
        (
            "A Javadoc comment before the closing brace of a class "
            "dangles, at the `/**`."
        ),
        ATTACHED,
        "before_closing_brace",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a `return` statement dangles.",
        ATTACHED,
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a call statement dangles.",
        ATTACHED,
        "before_call",
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment inside an expression, after `=`, "
            "dangles."
        ),
        ATTACHED,
        "inside_expression",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment after the last type of the file dangles.",
        ATTACHED,
        "after_last_type",
    ),
    (
        DOC_005,
        0,
        "Two dangling comments are two findings, each at its own `/**`.",
        ATTACHED,
        "two_dangling",
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment directly before a field, a constructor, "
            "a method or a nested type is attached, a private or "
            "package-private one too."
        ),
        ATTACHED,
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before an enum constant is attached.",
        "attached_enum_constants",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment before an interface constant, an "
            "interface method, a nested record, a nested annotation "
            "type and an annotation element is attached."
        ),
        "attached_interface_forms",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment directly before a `package` declaration "
            "is attached."
        ),
        "package_declaration",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment above the annotations of a declaration "
            "is attached."
        ),
        "javadoc_before_annotation",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A `/* ... */` comment, a `//` comment and a `///` comment "
            "are not Javadoc comments, wherever they are."
        ),
        "ordinary_comments",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "The text `/** ... */` inside a string literal, a text "
            "block, a `//` comment or a `/* ... */` comment is not a "
            "Javadoc comment."
        ),
        "javadoc_text_in_literals",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A blank line, a `//` comment, a `/* */` comment and an "
            "annotation between a Javadoc comment and the modifiers do "
            "not break its attachment."
        ),
        "separated_javadoc",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment between an annotation and the modifiers "
            "is attached, not dangling."
        ),
        "javadoc_after_annotation",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "Of two Javadoc comments in a row, the first dangles, at "
            "its own `/**`."
        ),
        ATTACHED,
        "two_javadocs_in_a_row",
    ),
    (
        DOC_005,
        0,
        "`/**/` is an empty ordinary comment, not Javadoc: not a finding.",
        "empty_ordinary_comment",
        BEFORE_STATEMENT,
    ),
    (
        DOC_005,
        0,
        (
            "A `/*** ... */` comment is a Javadoc comment: before a "
            "statement it dangles."
        ),
        ATTACHED,
        "banner_before_statement",
    ),
    (
        DOC_005,
        0,
        (
            "An empty dangling comment is a finding here, as well as of "
            "DOC-002."
        ),
        ATTACHED,
        "dangling_empty_comment",
    ),
    (
        DOC_005,
        0,
        (
            "A Javadoc comment before an `import` dangles: an import is "
            "not a declaration here."
        ),
        ATTACHED,
        "before_import",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a local variable dangles.",
        ATTACHED,
        "before_local_variable",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a local class dangles.",
        ATTACHED,
        "before_local_class",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a parameter dangles.",
        ATTACHED,
        "before_parameter",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before a record component dangles.",
        ATTACHED,
        "before_record_component",
    ),
    (
        DOC_005,
        0,
        "A Javadoc comment before an initialiser block dangles.",
        ATTACHED,
        "before_initialiser",
    ),
    (
        DOC_005,
        0,
        "A file of kind application is judged.",
        ATTACHED,
        "application_kind",
    ),
    (
        DOC_005,
        0,
        "A file of kind test is judged.",
        ATTACHED,
        "test_kind",
    ),
    (
        DOC_005,
        0,
        "A file with no valid kind line is judged too.",
        ATTACHED,
        "no_kind_line",
    ),
    (
        DOC_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        BEFORE_STATEMENT,
    ),
]
