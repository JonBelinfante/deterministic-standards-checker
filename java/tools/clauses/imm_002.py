# python-kind: library
"""The clauses of IMM-002, one for each statement.

A `public` field that is not `final` and has no annotation is a finding,
at the name token of the field (the standard's table has the row for
IMM-001 to IMM-004), once for each fault. The rule is judged in files of
kind application and library only.

Assumed, not in the text: an enum constant and a plain interface field
(`int MAX = 5;`) are final, so they pass whichever reading of the
implicit modifiers is taken.

Decided by Jon (Q178): implicit modifiers count, so an interface field
written `public int X = 1;` is `final` by the language and is not a
finding.
"""

__all__ = ["CLAUSES"]

IMM_002 = "IMM-002"
PUBLIC_FIELD = "public_field"
PUBLIC_FINAL = "public_final"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMM_002,
        0,
        (
            "A `public` field that is not `final` fails, at the name "
            "token of the field."
        ),
        PUBLIC_FINAL,
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        (
            "A `public static` field that is not `final` fails too, "
            "at its name token."
        ),
        PUBLIC_FINAL,
        "public_static_field",
    ),
    (
        IMM_002,
        0,
        (
            "A `public final` field passes, whether it is an instance "
            "field or a static one and whatever the order of the "
            "modifiers."
        ),
        PUBLIC_FINAL,
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        "A `public` field with an annotation is exempt.",
        "annotated",
        "annotated_neighbour",
    ),
    (
        IMM_002,
        0,
        (
            "A field that is private, protected or package-private is "
            "not judged."
        ),
        "not_public",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        "An enum constant is not a non-final `public` field.",
        "enum_constants",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        "A plain interface field, which is final, is not judged.",
        "interface_constant",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        (
            "An interface field written `public int X = 1;` is final "
            "by the language (implicit modifiers count) and is not a "
            "finding."
        ),
        "interface_public_field",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        (
            "A `public` method, constructor or nested class is not a "
            "field."
        ),
        "public_not_a_field",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        "The field of a nested class is judged, at its own name token.",
        PUBLIC_FINAL,
        "nested_class",
    ),
    (
        IMM_002,
        0,
        (
            "The finding is at the name token, which follows a generic "
            "type, and not at the modifier or the type."
        ),
        PUBLIC_FINAL,
        "generic_type",
    ),
    (
        IMM_002,
        0,
        "Once for each fault: two such fields are two findings.",
        PUBLIC_FINAL,
        "two_faults",
    ),
    (
        IMM_002,
        0,
        (
            "Once for each fault, even when two fields share one "
            "declaration: each name token is a finding."
        ),
        PUBLIC_FINAL,
        "two_declarators",
    ),
    (
        IMM_002,
        0,
        "A file of kind application is judged.",
        PUBLIC_FINAL,
        "application_kind",
    ),
    (
        IMM_002,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PUBLIC_FIELD,
    ),
    (
        IMM_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PUBLIC_FIELD,
    ),
]
