# python-kind: library
"""The clauses of SEC-003, one for each statement.

A `new ObjectInputStream(...)` is a finding, at the type name token
after `new` (the standard's position row for SEC-003), whatever its
argument is and whatever is done with the stream afterwards (a filter
set on it does not help). The count is the default, once for each fault:
each `new` is a finding. The rule applies to the kinds application and
library, as the Profiles column says (A, L): a file of kind test, and a
file with no valid kind line, are not judged. `ObjectInputStream` must
be a JDK name (Definitions): a single-type import of
`java.io.ObjectInputStream`.

Not judged are a class that extends `ObjectInputStream` (its
declaration, its `super(in)` call, and a `new` of it), the name used
only as a type (a field, a parameter, `ObjectInputStream.class`), the
creation of an array (`new ObjectInputStream[3]`), and other classes
(`ObjectOutputStream`, `DataInputStream`, and a class whose name only
starts with `ObjectInputStream`).

Approved readings (Jon, 28 December 2026): a `new` written with a
qualified name is reported at its first token (reading 18): `new
java.io.ObjectInputStream(in)` is at `java`, and the qualified name is
the JDK name without an import; a name written with the package of
another type (`com.example.io.ObjectInputStream`) is not the JDK name
(Definitions). An anonymous class, `new ObjectInputStream(in) { ... }`,
is a finding, at `ObjectInputStream` (reading 19): only a named class
that extends `ObjectInputStream` is not judged.

Open points, not sampled: the constructor reference
`ObjectInputStream::new`.
"""

__all__ = ["CLAUSES"]

SEC_003 = "SEC-003"
SAFE = "no_deserialisation"
PLAIN = "plain_new"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        SEC_003,
        0,
        (
            "`new ObjectInputStream(in)` fails, at the type name token "
            "after `new`, `ObjectInputStream`."
        ),
        SAFE,
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "The argument does not matter: `new ObjectInputStream(new "
            "BufferedInputStream(in))` is one finding, at the "
            "`ObjectInputStream`."
        ),
        SAFE,
        "nested_argument",
    ),
    (
        SEC_003,
        0,
        (
            "A `new ObjectInputStream(in)` in the resource list of a "
            "`try` fails."
        ),
        SAFE,
        "try_with_resources",
    ),
    (
        SEC_003,
        0,
        (
            "A filter set on the stream afterwards does not make the "
            "`new` pass: it still fails."
        ),
        SAFE,
        "filter_set_afterwards",
    ),
    (
        SEC_003,
        0,
        (
            "Once for each fault: two `new ObjectInputStream(...)` are "
            "two findings."
        ),
        SAFE,
        "two_findings",
    ),
    (
        SEC_003,
        0,
        (
            "A `new` written with a qualified name, `new "
            "java.io.ObjectInputStream(in)`, fails (approved reading 18), "
            "at the first token after `new`, `java`."
        ),
        SAFE,
        "qualified_new",
    ),
    (
        SEC_003,
        0,
        (
            "An anonymous class, `new ObjectInputStream(in) { ... }`, is "
            "a finding (approved reading 19), at the type name token "
            "after `new`: it is a `new` of the class itself, not a named "
            "class that extends it."
        ),
        "named_subclass",
        "anonymous_subclass",
    ),
    (
        SEC_003,
        0,
        (
            "A qualified name of a package other than `java.io`, `new "
            "com.example.io.ObjectInputStream(in)`, is not the JDK name: "
            "not judged."
        ),
        "qualified_other_package",
        "qualified_new",
    ),
    (
        SEC_003,
        0,
        "A file of kind application is judged.",
        SAFE,
        "application_kind",
    ),
    (
        SEC_003,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "A class that extends `ObjectInputStream` is not judged: "
            "its declaration, its `super(in)` call and a `new` of that "
            "class pass."
        ),
        "named_subclass",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "The name used as a type, in a field, a parameter and "
            "`ObjectInputStream.class`, is not a `new`."
        ),
        "type_use_only",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "The creation of an array, `new ObjectInputStream[3]`, is "
            "not a `new` of the class: not judged."
        ),
        "array_creation",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "Other classes are not judged: `new ObjectOutputStream(out)` "
            "and `new ObjectInputStreamFactory(out)`, a name that only "
            "starts with `ObjectInputStream`."
        ),
        "other_streams",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "An `ObjectInputStream` that is not imported by name is not "
            "a JDK name: `new ObjectInputStream(in)` is not judged."
        ),
        "not_imported",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "An `ObjectInputStream` imported by name from another "
            "package is not the JDK type: not judged."
        ),
        "imported_other_package",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "An `ObjectInputStream` that the file declares is not the "
            "JDK type: not judged."
        ),
        "declared_in_file",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "The text of a `new` in a comment or in a string literal is "
            "not a `new` expression."
        ),
        "comment_and_string",
        PLAIN,
    ),
    (
        SEC_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PLAIN,
    ),
]
