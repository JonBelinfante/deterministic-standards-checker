# python-kind: library
"""The clauses of FUNC-006, one for each statement.

A `boolean` parameter of a method or constructor is not the condition,
on its own or negated with `!`, of an `if`, `?:`, `while`, `for` or
`do` in that method's body. A finding is at the name token of the
parameter in the declaration, once for each parameter, however many
times the body uses it as a condition. The rule is judged in files of
kind application and library only.

Jon's answers to the readings (Q148, Q149): parentheses around the
parameter are transparent; a use inside a lambda, a local class or an
anonymous class in the body counts; a compact constructor is not
judged; and only the primitive `boolean` is judged, not `Boolean`.
"""

__all__ = ["CLAUSES"]

FUNC_006 = "FUNC-006"
FLAG_AS_IF = "flag_as_if"
FLAG_USED_OTHERWISE = "flag_used_otherwise"

CLAUSES = [
    (
        FUNC_006,
        0,
        (
            "A `boolean` parameter that is the condition of an `if` "
            "fails, at the name token of the parameter; one used in "
            "other ways (stored, passed on, returned, asserted) passes."
        ),
        FLAG_USED_OTHERWISE,
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        "The parameter negated with `!` as the condition fails.",
        FLAG_USED_OTHERWISE,
        "flag_negated",
    ),
    (
        FUNC_006,
        0,
        "The parameter as the condition of a `?:` fails.",
        FLAG_USED_OTHERWISE,
        "flag_as_conditional",
    ),
    (
        FUNC_006,
        0,
        "The parameter as the condition of a `while` fails.",
        FLAG_USED_OTHERWISE,
        "flag_as_while",
    ),
    (
        FUNC_006,
        0,
        "The parameter as the condition of a `for` fails.",
        FLAG_USED_OTHERWISE,
        "flag_as_for",
    ),
    (
        FUNC_006,
        0,
        "The parameter as the condition of a `do` fails.",
        FLAG_USED_OTHERWISE,
        "flag_as_do",
    ),
    (
        FUNC_006,
        0,
        "A constructor is judged, at the name token of the parameter.",
        FLAG_USED_OTHERWISE,
        "constructor_flag",
    ),
    (
        FUNC_006,
        0,
        (
            "A compact constructor is not judged: the components of a "
            "record are not its parameters."
        ),
        "compact_constructor_not_judged",
        "constructor_flag",
    ),
    (
        FUNC_006,
        0,
        (
            "Parentheses are transparent: the parameter in redundant "
            "parentheses as the condition fails."
        ),
        FLAG_USED_OTHERWISE,
        "flag_in_parentheses",
    ),
    (
        FUNC_006,
        0,
        (
            "Parentheses are transparent after `!` too: `!(compact)` "
            "as the condition fails."
        ),
        FLAG_USED_OTHERWISE,
        "negated_in_parentheses",
    ),
    (
        FUNC_006,
        0,
        (
            "A use inside a lambda in the body counts, at the name "
            "token of the method's parameter."
        ),
        FLAG_USED_OTHERWISE,
        "flag_in_lambda",
    ),
    (
        FUNC_006,
        0,
        (
            "A use inside a method of an anonymous class in the body "
            "counts, at the name token of the outer parameter."
        ),
        FLAG_USED_OTHERWISE,
        "flag_in_anonymous_class",
    ),
    (
        FUNC_006,
        0,
        (
            "A use inside a method of a local class in the body counts, "
            "at the name token of the outer parameter."
        ),
        FLAG_USED_OTHERWISE,
        "flag_in_local_class",
    ),
    (
        FUNC_006,
        0,
        (
            "Only the primitive `boolean` is judged: a `Boolean` "
            "parameter as the condition passes."
        ),
        "boxed_boolean_not_judged",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        (
            "Only the parameter on its own or negated is judged: a "
            "condition that combines it (`compact && ready`, "
            "`compact == true`) or passes it to a call passes."
        ),
        "flag_in_compound_condition",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        (
            "The parameter as an operand of a `?:`, not its condition, "
            "passes."
        ),
        "flag_as_conditional_operand",
        "flag_as_conditional",
    ),
    (
        FUNC_006,
        0,
        "A `boolean` local variable is not a parameter, and passes.",
        "local_boolean_not_parameter",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        "A `boolean` field is not a parameter, and passes.",
        "field_not_parameter",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        (
            "A method annotated `@Override` is not judged; the same "
            "method without it is."
        ),
        "override_not_judged",
        "override_missing",
    ),
    (
        FUNC_006,
        0,
        "Another annotation does not exempt the method.",
        "override_not_judged",
        "other_annotation_judged",
    ),
    (
        FUNC_006,
        0,
        (
            "Once for each parameter: a parameter used as a condition "
            "twice gives one finding."
        ),
        FLAG_USED_OTHERWISE,
        "flag_used_twice",
    ),
    (
        FUNC_006,
        0,
        (
            "Each `boolean` parameter used as a condition gives its own "
            "finding; a parameter of another type gives none."
        ),
        FLAG_USED_OTHERWISE,
        "two_flags",
    ),
    (
        FUNC_006,
        0,
        "A file of kind application is judged.",
        FLAG_USED_OTHERWISE,
        "application_kind_flag",
    ),
    (
        FUNC_006,
        0,
        "A test is not judged.",
        "test_not_judged",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        FLAG_AS_IF,
    ),
    (
        FUNC_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        FLAG_AS_IF,
    ),
]
