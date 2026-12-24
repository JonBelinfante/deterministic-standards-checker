# python-kind: library
"""The clauses of FUNC-005, one for each statement.

A method has at most 4 `return` statements. A finding is at the name
token of the method, once for each method over the limit, however many
returns it has. The boundary samples are at exactly 4 (a pass) and
exactly 5 (a fail). The exemption of `equals` is by name only, whatever
the parameters (Jon, Q148 and Q149).

Not sampled: a compact constructor and an initialiser block cannot
hold a `return` in valid Java (JLS 8.10.4, 8.6 and 8.7), so the clause
that they are not judged has only the constructor sample.
"""

__all__ = ["CLAUSES"]

FUNC_005 = "FUNC-005"
FOUR = "four_returns"
FIVE = "five_returns"

CLAUSES = [
    (
        FUNC_005,
        0,
        (
            "A method with 4 `return` statements passes; one with 5 "
            "fails, at its name token."
        ),
        FOUR,
        FIVE,
    ),
    (
        FUNC_005,
        0,
        "A `return;` with no value counts like any other `return`.",
        "void_four_returns",
        "void_five_returns",
    ),
    (
        FUNC_005,
        0,
        (
            "A `return` nested in a loop, a `switch`, a `synchronized` "
            "or a `try` counts."
        ),
        FOUR,
        "nested_returns_count",
    ),
    (
        FUNC_005,
        0,
        "The returns of its lambdas are not counted.",
        "lambda_returns_not_counted",
        FIVE,
    ),
    (
        FUNC_005,
        0,
        (
            "The returns of an anonymous class declared inside it are "
            "not counted in it; a method of that class is judged on its "
            "own, at its name token."
        ),
        "anonymous_class_not_counted",
        "anonymous_class_counted_alone",
    ),
    (
        FUNC_005,
        0,
        (
            "The returns of a local class declared inside it are not "
            "counted in it; a method of that class is judged on its "
            "own, at its name token."
        ),
        "local_class_not_counted",
        "local_class_counted_alone",
    ),
    (
        FUNC_005,
        0,
        (
            "The returns of a local record declared inside it are not "
            "counted in it; a method of that record is judged on its "
            "own, at its name token."
        ),
        "local_record_not_counted",
        "local_record_counted_alone",
    ),
    (
        FUNC_005,
        0,
        "A `yield` and a `throw` are not `return` statements.",
        "yield_and_throw_not_returns",
        FIVE,
    ),
    (
        FUNC_005,
        0,
        (
            "A method named `equals` is exempt; a name that only begins "
            "with `equals` is judged."
        ),
        "equals_exempt",
        "equals_prefix_judged",
    ),
    (
        FUNC_005,
        0,
        (
            "The exemption is by name: a method named `equals` with "
            "another parameter type is exempt too."
        ),
        "equals_any_parameters",
        "equals_prefix_judged",
    ),
    (
        FUNC_005,
        0,
        (
            "A method named `compareTo` is exempt; a method named "
            "`compare` is judged."
        ),
        "compare_to_exempt",
        "compare_judged",
    ),
    (
        FUNC_005,
        0,
        (
            "A constructor is not judged (nor are a compact constructor "
            "and an initialiser block, which cannot hold a `return`)."
        ),
        "constructor_not_judged",
        "void_five_returns",
    ),
    (
        FUNC_005,
        0,
        (
            "Once for each method: a method with 8 returns gives one "
            "finding."
        ),
        FOUR,
        "eight_returns",
    ),
    (
        FUNC_005,
        0,
        "Each method over the limit gives its own finding.",
        FOUR,
        "two_methods_five_returns",
    ),
    (
        FUNC_005,
        0,
        "A file of kind application is judged.",
        FOUR,
        "application_kind_five_returns",
    ),
    (
        FUNC_005,
        0,
        "A file of kind test is judged.",
        FOUR,
        "test_kind_five_returns",
    ),
    (
        FUNC_005,
        0,
        "A file with no valid kind line is judged too.",
        FOUR,
        "no_kind_line_five_returns",
    ),
    (
        FUNC_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        FIVE,
    ),
]
