# python-kind: library
"""The clauses of API-003, one for each statement.

The declaration of a method named `finalize` with no parameters is a
finding, at its name token, and a call of `finalize` with no arguments
is a finding, at the first token of the call (the standard's table has
no row for API-003: the defaults apply, the name token of a declaration
and, for a call, the first token of the receiver, or the name of the
method when
there is no receiver). The count is the default, once for each fault:
each declaration and each call is a finding. `@Override` does not exempt
a declaration. A method named `finalize` that has parameters, declared
or called, is not this method. The rule is judged in files of every
kind.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_003 = "API-003"
CLOSEABLE = "closeable_resource"
DECLARATION = "declaration"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        API_003,
        0,
        (
            "A method `protected void finalize()` with no parameters "
            "fails, at the name token."
        ),
        CLOSEABLE,
        DECLARATION,
    ),
    (
        API_003,
        0,
        "A `public` method `finalize()` fails in the same way.",
        CLOSEABLE,
        "public_declaration",
    ),
    (
        API_003,
        0,
        "`@Override` does not exempt the declaration.",
        CLOSEABLE,
        "override_annotated",
    ),
    (
        API_003,
        0,
        "A method `finalize()` declared in an interface fails.",
        CLOSEABLE,
        "interface_declaration",
    ),
    (
        API_003,
        0,
        "A call `super.finalize()` fails, at the `super`.",
        CLOSEABLE,
        "super_call",
    ),
    (
        API_003,
        0,
        (
            "A call `item.finalize()` fails, at the first token of the "
            "receiver."
        ),
        CLOSEABLE,
        "receiver_call",
    ),
    (
        API_003,
        0,
        "A call `finalize()` with no receiver fails, at the name.",
        CLOSEABLE,
        "unqualified_call",
    ),
    (
        API_003,
        0,
        "A call `this.finalize()` fails, at the `this`.",
        CLOSEABLE,
        "this_call",
    ),
    (
        API_003,
        0,
        (
            "A call on a chained receiver, `getItem().finalize()`, is "
            "reported at the first token of the receiver."
        ),
        CLOSEABLE,
        "chained_receiver",
    ),
    (
        API_003,
        0,
        (
            "Once for each fault: the declaration and the "
            "`super.finalize()` call in its body are two findings."
        ),
        CLOSEABLE,
        "two_findings",
    ),
    (
        API_003,
        0,
        (
            "A method named `finalize` that has parameters, declared or "
            "called, is not judged."
        ),
        "parameter_overload",
        DECLARATION,
    ),
    (
        API_003,
        0,
        "A method reference, `this::finalize`, is not a call.",
        "method_reference",
        DECLARATION,
    ),
    (
        API_003,
        0,
        (
            "Methods with a similar name, `finalizeAll()`, `finalise()`, "
            "`isFinalized()` and `finalizer()`, are not judged."
        ),
        "similar_names",
        DECLARATION,
    ),
    (
        API_003,
        0,
        (
            "The text of a declaration or a call in a comment or in a "
            "string literal is not one."
        ),
        "comment_and_string",
        DECLARATION,
    ),
    (
        API_003,
        0,
        "A file of kind application is judged.",
        CLOSEABLE,
        "application_kind",
    ),
    (
        API_003,
        0,
        "A file of kind test is judged.",
        CLOSEABLE,
        "test_kind",
    ),
    (
        API_003,
        0,
        "A file with no valid kind line is judged too.",
        CLOSEABLE,
        "no_kind_line",
    ),
    (
        API_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        DECLARATION,
    ),
]
