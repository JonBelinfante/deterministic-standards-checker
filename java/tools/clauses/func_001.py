# python-kind: library
"""The clauses of FUNC-001, one for each statement.

The complexity of a method, constructor or initialiser is 1, plus 1 for
each counted construct, as Checkstyle 14.5.0 counts it. The limit is 8.
A finding is at the name token of the method or constructor, at the
opening brace of an initialiser block, once for each one over the
limit, however far over. The boundary samples are at exactly 8 (a pass)
and at exactly 9 (a fail), so that a construct counted twice or not at
all changes the verdict.
"""

__all__ = ["CLAUSES"]

FUNC_001 = "FUNC-001"
AT_8 = "complexity_8"
AT_9 = "complexity_9"
LOGICAL_AT_9 = "logical_operators_at_9"

CLAUSES = [
    (
        FUNC_001,
        0,
        (
            "A complexity of 8 passes; one of 9 fails, at the name "
            "token of the method."
        ),
        AT_8,
        AT_9,
    ),
    (
        FUNC_001,
        0,
        (
            "Once for each method: a method far over the limit gives "
            "one finding, at its name token."
        ),
        AT_8,
        "far_over_the_limit",
    ),
    (
        FUNC_001,
        0,
        "Each method over the limit gives its own finding.",
        AT_8,
        "two_methods_at_9",
    ),
    (
        FUNC_001,
        0,
        "A plain `for`, an enhanced `for` and a `while` count 1 each.",
        "loops_at_8",
        "loops_at_9",
    ),
    (
        FUNC_001,
        0,
        "A `do` loop counts 1, and its `while` does not count again.",
        "do_while_at_8",
        "do_while_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "A `switch` statement counts 1, and each `case` label "
            "counts 1; a plain `default` counts 0."
        ),
        "switch_statement_at_8",
        "switch_statement_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "A `switch` expression counts 1, and each `case` label "
            "counts 1; a plain `default` counts 0."
        ),
        "switch_expression_at_8",
        "switch_expression_at_9",
    ),
    (
        FUNC_001,
        0,
        "A `case` label that lists several constants counts once.",
        "case_list_at_8",
        "case_list_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "Each colon `case` label counts 1, also when labels are "
            "stacked above one body."
        ),
        "colon_labels_at_8",
        "colon_labels_at_9",
    ),
    (
        FUNC_001,
        0,
        "`case null, default` counts once.",
        "case_null_default_at_8",
        "case_null_default_at_9",
    ),
    (
        FUNC_001,
        0,
        "A `when` guard counts 1, in addition to its `case` label.",
        "when_guard_at_8",
        "when_guard_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "Each `catch` counts 1, a multi-catch once; `try` and "
            "`finally` count 0."
        ),
        "catch_at_8",
        "catch_at_9",
    ),
    (
        FUNC_001,
        0,
        "Each `?:` counts 1.",
        "conditional_at_8",
        "conditional_at_9",
    ),
    (
        FUNC_001,
        0,
        "Each `&&` and each `||` counts 1.",
        "logical_operators_at_8",
        LOGICAL_AT_9,
    ),
    (
        FUNC_001,
        0,
        "The bit operators `&`, `|` and `^` count 0.",
        "bit_operators_not_counted",
        LOGICAL_AT_9,
    ),
    (
        FUNC_001,
        0,
        (
            "`else`, `try`, `finally`, `break`, `continue`, `return`, "
            "`throw`, `yield` and a plain `default` count 0."
        ),
        "zero_counters_at_8",
        "zero_counters_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "The decision points in the bodies of its lambdas count in "
            "the method that holds them."
        ),
        "lambda_at_8",
        "lambda_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "The body of a class declared inside a method is not "
            "counted in that method, and is counted on its own: the "
            "finding is at the name of the inner method."
        ),
        "local_class_not_counted",
        "local_class_counted_alone",
    ),
    (
        FUNC_001,
        0,
        (
            "The body of an anonymous class is not counted in the "
            "method that holds it, and is counted on its own: the "
            "finding is at the name of the inner method."
        ),
        "anonymous_class_not_counted",
        "anonymous_class_counted_alone",
    ),
    (
        FUNC_001,
        0,
        (
            "The body of a local record is not counted in the method "
            "that holds it, and is counted on its own."
        ),
        "local_record_not_counted",
        "local_record_counted_alone",
    ),
    (
        FUNC_001,
        0,
        (
            "The body of a local enum is not counted in the method "
            "that holds it, and is counted on its own."
        ),
        "local_enum_not_counted",
        "local_enum_counted_alone",
    ),
    (
        FUNC_001,
        0,
        (
            "The body of a local interface is not counted in the "
            "method that holds it, and is counted on its own."
        ),
        "local_interface_not_counted",
        "local_interface_counted_alone",
    ),
    (
        FUNC_001,
        0,
        "A constructor is judged, at its name token.",
        "constructor_at_8",
        "constructor_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "A compact constructor of a record is a constructor: it "
            "is judged, at its name."
        ),
        "compact_constructor_at_8",
        "compact_constructor_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "A static initialiser is judged, at its opening brace, "
            "not at `static`."
        ),
        "static_initialiser_at_8",
        "static_initialiser_at_9",
    ),
    (
        FUNC_001,
        0,
        "An instance initialiser is judged, at its opening brace.",
        "instance_initialiser_at_8",
        "instance_initialiser_at_9",
    ),
    (
        FUNC_001,
        0,
        "A file of kind application is judged.",
        AT_8,
        "application_kind_at_9",
    ),
    (
        FUNC_001,
        0,
        "A file of kind test is judged.",
        AT_8,
        "test_kind_at_9",
    ),
    (
        FUNC_001,
        0,
        "A file with no valid kind line is judged too.",
        AT_8,
        "no_kind_line_at_9",
    ),
    (
        FUNC_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        AT_9,
    ),
]
