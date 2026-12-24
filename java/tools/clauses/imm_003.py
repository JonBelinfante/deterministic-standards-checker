# python-kind: library
"""The clauses of IMM-003, one for each statement.

A `static` field that is not `final` is a finding, at the name token of
the field (the standard's table has the row for IMM-001 to IMM-004),
once for each fault. Unlike IMM-002, the text gives no exemption for an
annotation. The rule is judged in files of kind application and library
only.

Assumed, not in the text: an enum constant and a plain interface field
are final, so they pass whichever reading of the implicit modifiers is
taken. A field of a class, an enum, a record or a nested class is judged
alike.

Decided by Jon (Q178): implicit modifiers count, so an interface field
written `static int X = 1;` is `final` by the language and is not a
finding.
"""

__all__ = ["CLAUSES"]

IMM_003 = "IMM-003"
PRIVATE_STATIC = "private_static"
STATIC_FINAL = "static_final"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMM_003,
        0,
        (
            "A private `static` field that is not `final` fails, at "
            "the name token of the field."
        ),
        STATIC_FINAL,
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        "A public `static` field that is not `final` fails.",
        STATIC_FINAL,
        "public_static",
    ),
    (
        IMM_003,
        0,
        (
            "A package-private `static` field that is not `final` "
            "fails."
        ),
        STATIC_FINAL,
        "package_static",
    ),
    (
        IMM_003,
        0,
        "A protected `static` field that is not `final` fails.",
        STATIC_FINAL,
        "protected_static",
    ),
    (
        IMM_003,
        0,
        "A `static` field with no initialiser fails too.",
        STATIC_FINAL,
        "no_initialiser",
    ),
    (
        IMM_003,
        0,
        "A `static volatile` field is still not `final` and fails.",
        STATIC_FINAL,
        "static_volatile",
    ),
    (
        IMM_003,
        0,
        (
            "An annotation does not exempt a `static` field that is "
            "not `final`."
        ),
        STATIC_FINAL,
        "annotated_static",
    ),
    (
        IMM_003,
        0,
        (
            "A `static final` field passes, whatever its visibility "
            "and the order of its modifiers."
        ),
        STATIC_FINAL,
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        "A field that is not `static` is not judged.",
        "instance_field",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        (
            "A `static` method, nested class or initialiser block, "
            "and a local variable in them, is not a field."
        ),
        "static_not_a_field",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        (
            "An interface field written `static int X = 1;` is final "
            "by the language (implicit modifiers count) and is not a "
            "finding."
        ),
        "interface_static_field",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        "An enum constant is not a non-final `static` field.",
        "enum_constants",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        "A plain interface field, which is final, is not judged.",
        "interface_constant",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        "A `static` field of an enum is judged.",
        STATIC_FINAL,
        "enum_static",
    ),
    (
        IMM_003,
        0,
        "A `static` field of a record is judged.",
        STATIC_FINAL,
        "record_static",
    ),
    (
        IMM_003,
        0,
        "The field of a nested class is judged, at its own name token.",
        STATIC_FINAL,
        "nested_class",
    ),
    (
        IMM_003,
        0,
        (
            "The finding is at the name token, which follows a generic "
            "type, and not at the modifier or the type."
        ),
        STATIC_FINAL,
        "generic_type",
    ),
    (
        IMM_003,
        0,
        "Once for each fault: two such fields are two findings.",
        STATIC_FINAL,
        "two_faults",
    ),
    (
        IMM_003,
        0,
        (
            "Once for each fault, even when two fields share one "
            "declaration: each name token is a finding."
        ),
        STATIC_FINAL,
        "two_declarators",
    ),
    (
        IMM_003,
        0,
        "A file of kind application is judged.",
        STATIC_FINAL,
        "application_kind",
    ),
    (
        IMM_003,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PRIVATE_STATIC,
    ),
    (
        IMM_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PRIVATE_STATIC,
    ),
]
