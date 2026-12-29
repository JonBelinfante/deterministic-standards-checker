# python-kind: library
"""The clauses of ERR-005, one for each statement.

A `throw new RuntimeException(...)` inside a `catch` clause that does
not pass the caught variable as one of its arguments is a finding, at
the `throw` keyword (the standard's table), once for each such `throw`.
The caught variable must itself be an argument: `e`, as in
`new RuntimeException(e)` or `new RuntimeException("m", e)`, and not
`e.getMessage()`. The name `RuntimeException` must be a JDK name
(Definitions): it is in `java.lang`, so it counts unless the file
declares or imports another type of that name, and `java.lang.
RuntimeException` written fully qualified counts. Only
`RuntimeException` is judged; the rule applies only to a `throw` inside
a `catch` clause. The rule is judged in files of every kind.

Jon's readings (Q173, Q174): `new RuntimeException(...) { }` with a
class body is not judged; only the bare variable of the nearest
enclosing `catch` counts as the cause (`wrap(e)`, a cast `(Throwable)
e` and the variable of an outer clause do not); a `throw` in a lambda or
in an anonymous class inside the `catch` body is not judged.
"""

__all__ = ["CLAUSES"]

ERR_005 = "ERR-005"
CAUSE_ONLY = "cause_only"
MESSAGE_ONLY = "message_only"
NOT_PARSED = "not_parsed"

MESSAGE_AND_CAUSE = "message_and_cause"

CLAUSES = [
    (
        ERR_005,
        0,
        (
            "`throw new RuntimeException(\"m\")` in a `catch` clause "
            "fails, at the `throw` keyword."
        ),
        MESSAGE_AND_CAUSE,
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        "`throw new RuntimeException()` with no arguments fails.",
        CAUSE_ONLY,
        "no_arguments",
    ),
    (
        ERR_005,
        0,
        (
            "Passing the caught variable alone, `new "
            "RuntimeException(e)`, passes."
        ),
        CAUSE_ONLY,
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "Passing the caught variable after a message, whatever its "
            "name, passes."
        ),
        MESSAGE_AND_CAUSE,
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "An argument that only uses the caught variable, "
            "`e.getMessage()`, does not pass it."
        ),
        CAUSE_ONLY,
        "message_of_cause",
    ),
    (
        ERR_005,
        0,
        (
            "Passing another variable, not the caught one, does not "
            "pass the rule."
        ),
        MESSAGE_AND_CAUSE,
        "other_variable",
    ),
    (
        ERR_005,
        0,
        (
            "A `throw` nested in an `if` inside the `catch` is judged "
            "too, at its own `throw`."
        ),
        CAUSE_ONLY,
        "in_if",
    ),
    (
        ERR_005,
        0,
        "A `catch` of several types is judged in the same way.",
        CAUSE_ONLY,
        "multi_catch",
    ),
    (
        ERR_005,
        0,
        "Once for each fault: two `throw` statements are two findings.",
        CAUSE_ONLY,
        "two_findings",
    ),
    (
        ERR_005,
        0,
        (
            "Only `RuntimeException` is judged: another exception "
            "type with no cause passes."
        ),
        "other_exception_type",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        "Throwing the caught variable again, `throw e`, passes.",
        "rethrow_variable",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A `throw new RuntimeException(...)` outside any `catch` "
            "clause (in a `try` body or after it) is not judged."
        ),
        "outside_catch",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A type named `RuntimeException` that the file declares "
            "is not a JDK name: not judged."
        ),
        "declared_runtime_exception",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A `RuntimeException` imported from another package is "
            "not a JDK name: not judged."
        ),
        "other_package_import",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A `RuntimeException` written with the name of another "
            "package is not a JDK name: not judged."
        ),
        "qualified_other_package",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        "`java.lang.RuntimeException` written fully qualified is judged.",
        "qualified_other_package",
        "qualified_name",
    ),
    (
        ERR_005,
        0,
        (
            "`RuntimeException` imported by name from `java.lang` is "
            "the JDK type: judged."
        ),
        "other_package_import",
        "explicit_jdk_import",
    ),
    (
        ERR_005,
        0,
        "A file of kind application is judged.",
        CAUSE_ONLY,
        "application_kind",
    ),
    (
        ERR_005,
        0,
        "A file of kind test is judged.",
        CAUSE_ONLY,
        "test_kind",
    ),
    (
        ERR_005,
        0,
        "A file with no valid kind line is judged too.",
        CAUSE_ONLY,
        "no_kind_line",
    ),
    (
        ERR_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "`new RuntimeException(...) { }` with a class body is not "
            "judged."
        ),
        "anonymous_subclass_body",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "An argument that wraps the variable, `wrap(e)`, is not "
            "the bare variable: judged."
        ),
        MESSAGE_AND_CAUSE,
        "wrapped_cause",
    ),
    (
        ERR_005,
        0,
        (
            "A cast of the variable, `(Throwable) e`, is not the bare "
            "variable: judged."
        ),
        MESSAGE_AND_CAUSE,
        "cast_cause",
    ),
    (
        ERR_005,
        0,
        (
            "The variable of an outer `catch` is not the caught "
            "exception of the clause the `throw` is in: judged."
        ),
        "nearest_variable_passed",
        "outer_variable_passed",
    ),
    (
        ERR_005,
        0,
        (
            "A `throw` in a lambda inside the `catch` body is not "
            "judged."
        ),
        "throw_in_lambda_in_catch",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A `throw` in a method of an anonymous class inside the "
            "`catch` body is not judged."
        ),
        "throw_in_anonymous_class_in_catch",
        MESSAGE_ONLY,
    ),
    (
        ERR_005,
        0,
        (
            "A two-part name whose first part resolves to `java.lang`, "
            "`new String.RuntimeException(...)`, is not "
            "`java.lang.RuntimeException`: not judged."
        ),
        "qualified_first_part",
        "qualified_name",
    ),
]
