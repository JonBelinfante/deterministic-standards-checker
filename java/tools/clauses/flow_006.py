# python-kind: library
"""The clauses of FLOW-006, one for each statement.

A `void` method or a constructor whose body ends with `return;` is a
finding, at the `return` keyword (the first token of the statement),
once for each such method or constructor. A `return;` earlier in the
body, a `return` with a value and a lambda body are not judged. Only
the last statement of the body itself counts: a final `if` or `try`
whose block ends in `return;` passes (Jon's readings, Q145 and Q146).
"""

__all__ = ["CLAUSES"]

FLOW_006 = "FLOW-006"
NO_FINAL_RETURN = "no_final_return"
VOID_ENDS = "void_method_ends_with_return"

CLAUSES = [
    (
        FLOW_006,
        0,
        (
            "A `void` method that ends without `return;` passes; one "
            "that ends with `return;` fails, at the `return` keyword."
        ),
        NO_FINAL_RETURN,
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "A constructor that ends without `return;` passes; one "
            "that ends with `return;` fails."
        ),
        "constructor_without_return",
        "constructor_ends_with_return",
    ),
    (
        FLOW_006,
        0,
        "A `void` method whose only statement is `return;` fails.",
        NO_FINAL_RETURN,
        "only_statement_return",
    ),
    (
        FLOW_006,
        0,
        (
            "A `return;` that is not the last statement of the body, "
            "such as an early `return;` in an `if`, passes."
        ),
        "early_return",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "A final `if` whose block ends with `return;` is not "
            "`return;` as the last statement of the body, and passes."
        ),
        "final_if_with_return",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "A final `try` whose block ends with `return;` is not "
            "`return;` as the last statement of the body, and passes."
        ),
        "final_try_with_return",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "An interface method with no body has nothing to end with, "
            "and passes."
        ),
        "interface_method",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        "An `abstract` method with no body passes.",
        "abstract_method",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        "A method that ends with a `return` of a value is not `void`.",
        "value_return",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "A lambda body that ends with `return;` is not a method or "
            "a constructor, and passes."
        ),
        "lambda_ends_with_return",
        VOID_ENDS,
    ),
    (
        FLOW_006,
        0,
        (
            "A `void` method of an anonymous class is a method: ending "
            "with `return;` fails."
        ),
        NO_FINAL_RETURN,
        "anonymous_class_method",
    ),
    (
        FLOW_006,
        0,
        "A comment after the final `return;` does not change it.",
        NO_FINAL_RETURN,
        "comment_after_return",
    ),
    (
        FLOW_006,
        0,
        "Once per fault: two such methods are two findings.",
        NO_FINAL_RETURN,
        "two_methods",
    ),
    (
        FLOW_006,
        0,
        "A file of kind application is judged.",
        NO_FINAL_RETURN,
        "application_kind",
    ),
    (
        FLOW_006,
        0,
        "A file of kind test is judged.",
        NO_FINAL_RETURN,
        "test_kind",
    ),
    (
        FLOW_006,
        0,
        "A file with no valid kind line is judged too.",
        NO_FINAL_RETURN,
        "no_kind_line",
    ),
    (
        FLOW_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        VOID_ENDS,
    ),
]
