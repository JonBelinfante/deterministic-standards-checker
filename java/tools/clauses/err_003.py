# python-kind: library
"""The clauses of ERR-003, one for each statement.

A call of `printStackTrace()` with no arguments is a finding, whatever
its receiver (or none), in a `catch` clause or anywhere else. The
standard's table has no row for ERR-003, so the default position
applies: the first token of the expression, which for a call is the
first token of the receiver (`e` of `e.getCause().printStackTrace()`,
the `new` of `new X().printStackTrace()`, the `(` of a cast receiver,
the `printStackTrace` of an unqualified call). The count is the default,
once for each fault: each call is a finding. The rule is judged in files
of every kind.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

ERR_003 = "ERR-003"
WITH_ARGUMENT = "print_with_argument"
PRINT = "print_stack_trace"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        ERR_003,
        0,
        (
            "`e.printStackTrace()` with no arguments fails, at the "
            "first token of the receiver."
        ),
        WITH_ARGUMENT,
        PRINT,
    ),
    (
        ERR_003,
        0,
        "The call is judged inside a `catch` clause too.",
        WITH_ARGUMENT,
        "in_catch",
    ),
    (
        ERR_003,
        0,
        (
            "A call that passes an argument, `printStackTrace(out)`, "
            "is not judged."
        ),
        WITH_ARGUMENT,
        PRINT,
    ),
    (
        ERR_003,
        0,
        (
            "A chained receiver, `e.getCause().printStackTrace()`, is "
            "reported at the first token of the receiver, `e`."
        ),
        WITH_ARGUMENT,
        "chained_receiver",
    ),
    (
        ERR_003,
        0,
        (
            "A receiver that is a creation, `new X(...)`, is reported "
            "at the `new`."
        ),
        WITH_ARGUMENT,
        "new_receiver",
    ),
    (
        ERR_003,
        0,
        (
            "A receiver that is a cast in parentheses is reported at "
            "the opening parenthesis."
        ),
        WITH_ARGUMENT,
        "cast_receiver",
    ),
    (
        ERR_003,
        0,
        (
            "A receiver that continues over several lines is reported "
            "at its first token, on the first line."
        ),
        WITH_ARGUMENT,
        "multi_line_receiver",
    ),
    (
        ERR_003,
        0,
        (
            "A call with no receiver is judged too, at the name of "
            "the method."
        ),
        WITH_ARGUMENT,
        "unqualified_call",
    ),
    (
        ERR_003,
        0,
        "A call through `super` is judged, at the `super`.",
        WITH_ARGUMENT,
        "super_call",
    ),
    (
        ERR_003,
        0,
        "Once for each fault: two calls on one line are two findings.",
        WITH_ARGUMENT,
        "two_calls_one_line",
    ),
    (
        ERR_003,
        0,
        (
            "A method reference, `Throwable::printStackTrace`, is not "
            "a call."
        ),
        "method_reference",
        PRINT,
    ),
    (
        ERR_003,
        0,
        (
            "The declaration of a method called `printStackTrace` is "
            "not a call."
        ),
        "declaration_not_call",
        PRINT,
    ),
    (
        ERR_003,
        0,
        (
            "The text of a call in a comment or in a string literal "
            "is not a call."
        ),
        "comment_and_string",
        PRINT,
    ),
    (
        ERR_003,
        0,
        (
            "Methods with a similar name, `printStackTraceLater()` "
            "and `printStack()`, are not judged."
        ),
        "similar_names",
        PRINT,
    ),
    (
        ERR_003,
        0,
        "A file of kind application is judged.",
        WITH_ARGUMENT,
        "application_kind",
    ),
    (
        ERR_003,
        0,
        "A file of kind test is judged.",
        WITH_ARGUMENT,
        "test_kind",
    ),
    (
        ERR_003,
        0,
        "A file with no valid kind line is judged too.",
        WITH_ARGUMENT,
        "no_kind_line",
    ),
    (
        ERR_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PRINT,
    ),
    (
        ERR_003,
        0,
        (
            "A call that is the argument of another call, "
            "`consume(e.printStackTrace())`, is reported at its own "
            "receiver, `e`, not at `consume`."
        ),
        WITH_ARGUMENT,
        "argument_of_call",
    ),
    (
        ERR_003,
        0,
        (
            "A receiver in parentheses, `consume((e).printStackTrace())`, "
            "is reported at the opening parenthesis."
        ),
        WITH_ARGUMENT,
        "parenthesised_argument",
    ),
    (
        ERR_003,
        0,
        (
            "A receiver in two pairs of parentheses, `((e))."
            "printStackTrace()`, is reported at the first parenthesis."
        ),
        WITH_ARGUMENT,
        "double_parentheses",
    ),
]
