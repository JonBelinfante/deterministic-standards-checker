# python-kind: library
"""The clauses of TYPE-003, one for each statement.

A `new` expression that initialises a variable or a field declared with
type arguments, and writes explicit type arguments of its own whatever
they are, is a finding, at the `new` keyword, once for each fault. The
rule does not name JDK types, so any class counts. A new of an anonymous
class and a new in a plain assignment are not judged. A resource of a
try-with-resources that declares a variable is judged like a field.
"""

__all__ = ["CLAUSES"]

TYPE_003 = "TYPE-003"
DIAMOND = "diamond"
FIELD_REPEATED = "field_repeated"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        TYPE_003,
        0,
        (
            "A field initialised with a new that repeats the type "
            "arguments fails, at the `new`."
        ),
        DIAMOND,
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        "A local variable initialised with a repeated new fails too.",
        "local_diamond",
        "local_repeated",
    ),
    (
        TYPE_003,
        0,
        "Nested type arguments that are repeated fail.",
        DIAMOND,
        "nested_arguments",
    ),
    (
        TYPE_003,
        0,
        "The rule is not limited to JDK types.",
        DIAMOND,
        "any_class",
    ),
    (
        TYPE_003,
        0,
        "A qualified new is judged too, and is reported at the `new`.",
        DIAMOND,
        "qualified_new",
    ),
    (
        TYPE_003,
        0,
        (
            "Any explicit type arguments on the new fail, whether or "
            "not they equal the declared ones."
        ),
        DIAMOND,
        "different_arguments",
    ),
    (
        TYPE_003,
        0,
        "A new of an anonymous class is not judged.",
        "anonymous_class",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        "A new in a plain assignment is not an initialiser, so it passes.",
        "plain_assignment",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        "The diamond is the form the rule asks for, so it passes.",
        DIAMOND,
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        (
            "A variable declared with var has no declared type "
            "arguments, so the new is not judged."
        ),
        "var_declaration",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        (
            "A variable declared without type arguments is not "
            "judged, whatever the new says."
        ),
        "declared_without_arguments",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        "A raw new repeats no type arguments, so it gives no finding here.",
        "raw_new",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        (
            "A new that is a return value or an argument initialises no "
            "variable, so it is not judged."
        ),
        "argument_and_return",
        FIELD_REPEATED,
    ),
    (
        TYPE_003,
        0,
        "Once per fault: each repeating new is a finding.",
        DIAMOND,
        "two_repeats",
    ),
    (
        TYPE_003,
        0,
        (
            "Two declarators of one declaration, each repeating, give "
            "two findings."
        ),
        DIAMOND,
        "two_declarators",
    ),
    (
        TYPE_003,
        0,
        (
            "A resource declared with type arguments and a new that "
            "repeats them fails, at the new; the diamond passes."
        ),
        "resource_diamond",
        "resource_repeated",
    ),
    (
        TYPE_003,
        0,
        (
            "A resource that names an existing variable, as try (r), "
            "has no new to judge."
        ),
        "resource_existing_variable",
        "resource_repeated",
    ),
    (
        TYPE_003,
        0,
        "The rule applies to a test file.",
        DIAMOND,
        "test_kind",
    ),
    (
        TYPE_003,
        0,
        "A file with no valid kind line is judged too.",
        DIAMOND,
        "no_kind_line",
    ),
    (
        TYPE_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_REPEATED,
    ),
]
