# python-kind: library
"""The clauses of CONC-002, one for each statement.

A method that has both the `public` and the `synchronized` modifier is a
finding, at the name token of the method (the standard has no row for
CONC-002, so the default of the name token of a declaration applies), once
for each fault: every such method is a finding. The order of the modifiers
does not matter, and `static`, `final`, a generic type parameter list and
an annotation such as `@Override` change nothing: the text states no
exemption. A method that is `private`, `protected` or package-private is not
judged, and a `synchronized` block inside a method is not a declaration of
the method as `synchronized`. A `public` method of a public nested class, of
a public enum and of a public record is judged. The rule applies to the
kinds application and library: a file of kind test, and a file with no
valid kind line, are not judged.

Jon's readings (Q188, Q189): the modifier decides. Any method written
`public synchronized` is a finding, whatever the accessibility of its
enclosing types, and in a local class and in an anonymous class too (the
text says a `public` method and not public API, as DOC-001 does).

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

CONC_002 = "CONC-002"
PLAIN = "plain_public"
PUBLIC_SYNC = "public_synchronized"
NON_PUBLIC = "non_public_synchronized"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CONC_002,
        0,
        (
            "A method declared `public synchronized` fails, at the name "
            "token of the method."
        ),
        PLAIN,
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        "`synchronized public`, in the other order, fails.",
        PLAIN,
        "synchronized_first",
    ),
    (
        CONC_002,
        0,
        (
            "A `public static synchronized` method fails: the text has no "
            "exemption for `static`."
        ),
        PLAIN,
        "static_synchronized",
    ),
    (
        CONC_002,
        0,
        "A `public final synchronized` method fails.",
        PLAIN,
        "final_synchronized",
    ),
    (
        CONC_002,
        0,
        (
            "A `public synchronized` method annotated `@Override` fails, "
            "at its name token, not at the annotation."
        ),
        PLAIN,
        "override_synchronized",
    ),
    (
        CONC_002,
        0,
        (
            "A generic `public synchronized <T> T first(...)` fails, at "
            "the name token, not at the type parameter list."
        ),
        PLAIN,
        "generic_method",
    ),
    (
        CONC_002,
        0,
        (
            "Modifiers on lines of their own: the finding is at the name "
            "token, on the line of the name."
        ),
        PLAIN,
        "modifiers_on_own_lines",
    ),
    (
        CONC_002,
        0,
        "A `public synchronized` method of a public nested class fails.",
        PLAIN,
        "nested_class",
    ),
    (
        CONC_002,
        0,
        "A `public synchronized` method of a public enum fails.",
        PLAIN,
        "enum_method",
    ),
    (
        CONC_002,
        0,
        "A `public synchronized` method of a public record fails.",
        PLAIN,
        "record_method",
    ),
    (
        CONC_002,
        0,
        (
            "The modifier decides: a `public synchronized` method of a "
            "package-private class fails."
        ),
        PLAIN,
        "package_private_class",
    ),
    (
        CONC_002,
        0,
        (
            "A `public synchronized` method of a private nested class "
            "fails."
        ),
        PLAIN,
        "private_nested_class",
    ),
    (
        CONC_002,
        0,
        (
            "A `public synchronized` method of a local class fails, at "
            "its name token."
        ),
        PLAIN,
        "local_class",
    ),
    (
        CONC_002,
        0,
        (
            "A `public synchronized` method of an anonymous class fails, "
            "at its name token."
        ),
        PLAIN,
        "anonymous_class",
    ),
    (
        CONC_002,
        0,
        (
            "A package-private method with no modifier at all, "
            "`void run() { }`, is not judged."
        ),
        "package_private_method",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "Once for each fault: two `public synchronized` methods are "
            "two findings."
        ),
        PLAIN,
        "two_findings",
    ),
    (
        CONC_002,
        0,
        (
            "Only the public method is a finding: a `private`, a "
            "`protected` and a package-private `synchronized` method "
            "beside it are not."
        ),
        NON_PUBLIC,
        "public_among_others",
    ),
    (
        CONC_002,
        0,
        "A `private synchronized` method is not judged.",
        NON_PUBLIC,
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        "A `protected synchronized` method is not judged.",
        NON_PUBLIC,
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        "A package-private `synchronized` method is not judged.",
        NON_PUBLIC,
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "A `public` method with a `synchronized (lock)` block in its "
            "body is not judged."
        ),
        "lock_block",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "A `public` method with a `synchronized (this)` block in its "
            "body is not judged."
        ),
        "this_block",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "`Collections.synchronizedList` and a public method named "
            "`synchronizedCopy` are not a `synchronized` modifier: not "
            "judged."
        ),
        "look_alikes",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "The text of a `public synchronized` method in a comment or "
            "in a string literal is not a declaration."
        ),
        "comment_and_string",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        "A file of kind application is judged.",
        PLAIN,
        "application_kind",
    ),
    (
        CONC_002,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PUBLIC_SYNC,
    ),
    (
        CONC_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PUBLIC_SYNC,
    ),
]
