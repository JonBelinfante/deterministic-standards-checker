# python-kind: library
"""The clauses of IDIOM-004, one for each statement.

A test `x instanceof T` with no binding variable, `x` a simple name, is
a finding when its true branch (the `if` body, or the right operand of
`&&`) casts `x` to the same type `T`. The standard has no row for
IDIOM-004 in "How findings are reported", so the default holds: the
finding is at the first token of the test, which is `x`, once for each
such test. Jon's answer to the reading (Q152): the list of true
branches is complete. The test counts only as the whole condition of
the `if`, or as the direct left operand of the `&&` whose right operand
holds the cast. A `?:`, a `while`, a negated test with the cast in the
`if` body, and `flag && x instanceof T` with the cast in the `if` body
are not judged.
"""

__all__ = ["CLAUSES"]

IDIOM_004 = "IDIOM-004"
BINDING = "instanceof_with_binding"
IF_BODY = "cast_in_if_body"

CAST_IN_AND_OPERAND = "cast_in_and_operand"

CLAUSES = [
    (
        IDIOM_004,
        0,
        (
            "A test with a binding variable, `x instanceof T t`, is "
            "not judged; a test with none whose `if` body casts `x` to "
            "`T` fails, at the first token of the test."
        ),
        BINDING,
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "The true branch is also the right operand of `&&`: the "
            "cast in `x instanceof T && ((T) x).m()` fails, in an `if` "
            "condition."
        ),
        BINDING,
        CAST_IN_AND_OPERAND,
    ),
    (
        IDIOM_004,
        0,
        (
            "The right operand of `&&` is judged wherever the `&&` is, "
            "not only in an `if`: in a `return` the finding is at the "
            "`x` of the test."
        ),
        BINDING,
        "and_operand_in_return",
    ),
    (
        IDIOM_004,
        0,
        "An `if` body with no braces is the `if` body too.",
        BINDING,
        "braceless_if_body",
    ),
    (
        IDIOM_004,
        0,
        (
            "The cast may be anywhere in the `if` body, in a nested "
            "block too."
        ),
        BINDING,
        "cast_in_nested_block",
    ),
    (
        IDIOM_004,
        0,
        "A cast to a type other than `T` is not the pattern.",
        "other_type_cast",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "`x` must be a simple name: `this.field`, `holder.item` "
            "and `holder.get()` are not judged."
        ),
        "not_a_simple_name",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        "A cast in the `else` branch is not in the true branch.",
        "cast_in_else_branch",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        "A cast after the `if` is not in the true branch.",
        "cast_after_the_if",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "A cast in the left operand of `&&` comes before the test "
            "and is not in the true branch."
        ),
        "cast_in_left_operand",
        CAST_IN_AND_OPERAND,
    ),
    (
        IDIOM_004,
        0,
        "A cast in the right operand of `||` is not in the true branch.",
        "cast_in_or_operand",
        CAST_IN_AND_OPERAND,
    ),
    (
        IDIOM_004,
        0,
        "A cast of another name than `x` is not the pattern.",
        "cast_of_another_name",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "The list of true branches is complete: the true arm of a "
            "`?:` is not judged."
        ),
        "ternary_not_judged",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        "The body of a `while` is not judged.",
        "while_not_judged",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "A negated test, `!(x instanceof T)`, with the cast in "
            "the `if` body is not judged."
        ),
        "negated_test",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "The test must be the whole condition: in `flag && x "
            "instanceof T` with the cast in the `if` body it is not "
            "judged."
        ),
        "test_in_longer_condition",
        IF_BODY,
    ),
    (
        IDIOM_004,
        0,
        (
            "Once for each test: two such tests in one method are two "
            "findings, each at its own `x`."
        ),
        BINDING,
        "two_tests",
    ),
    (
        IDIOM_004,
        0,
        (
            "Brackets round the test do not hide it: `if ((x "
            "instanceof T))` fails, at the first token of the test, "
            "the `x`, not at the bracket."
        ),
        BINDING,
        "bracketed_test",
    ),
    (
        IDIOM_004,
        0,
        "A file of kind application is judged.",
        BINDING,
        "application_kind",
    ),
    (
        IDIOM_004,
        0,
        "A file of kind test is judged.",
        BINDING,
        "test_kind",
    ),
    (
        IDIOM_004,
        0,
        "A file with no valid kind line is judged too.",
        BINDING,
        "no_kind_line",
    ),
    (
        IDIOM_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        IF_BODY,
    ),
]
