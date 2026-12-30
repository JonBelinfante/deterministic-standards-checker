# python-kind: library
"""The clauses of FUNC-004, one for each statement.

No more than 3 control statements are nested one inside another in a
method. A finding is at the name token of the method, once for each
method over the limit, however deep or however many deep places it has.
The boundary samples are at exactly 3 (a pass) and exactly 4 (a fail),
and each counted statement has its own pair.

Jon's answers to the readings (Q148, Q149): every `switch`, statement
or expression, is a level; a statement in a `catch` or `finally` block
is nested in its `try`; and an `if` alone inside the braces of an
`else` block is a new level.
"""

__all__ = ["CLAUSES"]

FUNC_004 = "FUNC-004"
AT_3 = "nesting_3"
AT_4 = "nesting_4"

CLAUSES = [
    (
        FUNC_004,
        0,
        (
            "Three nested `if` statements pass; four fail, at the name "
            "token of the method."
        ),
        AT_3,
        AT_4,
    ),
    (
        FUNC_004,
        0,
        "A plain `for` counts as a level.",
        "for_at_3",
        "for_at_4",
    ),
    (
        FUNC_004,
        0,
        "An enhanced `for` counts as a level.",
        "enhanced_for_at_3",
        "enhanced_for_at_4",
    ),
    (
        FUNC_004,
        0,
        "A `while` counts as a level.",
        "while_at_3",
        "while_at_4",
    ),
    (
        FUNC_004,
        0,
        "A `do` counts as a level.",
        "do_at_3",
        "do_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "A `switch` statement counts as a level, and a statement in "
            "the body of a `case` is nested in it."
        ),
        "switch_at_3",
        "switch_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "A `switch` expression counts as a level, like a `switch` "
            "statement, and a statement in a block arm is nested in it."
        ),
        "switch_expression_at_3",
        "switch_expression_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "A `try` counts as a level, and a statement in its block is "
            "nested in it."
        ),
        "try_at_3",
        "try_at_4",
    ),
    (
        FUNC_004,
        0,
        "A statement in a `catch` block is nested in its `try`.",
        "catch_body_at_3",
        "catch_body_at_4",
    ),
    (
        FUNC_004,
        0,
        "A statement in a `finally` block is nested in its `try`.",
        "finally_body_at_3",
        "finally_body_at_4",
    ),
    (
        FUNC_004,
        0,
        "A `synchronized` statement counts as a level.",
        "synchronized_at_3",
        "synchronized_at_4",
    ),
    (
        FUNC_004,
        0,
        "A statement in the block of an `else` is nested in its `if`.",
        "else_body_at_3",
        "else_body_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "An `else if` is not a new level: a statement nested in the "
            "last branch of a chain is one level below the first `if`."
        ),
        "else_if_chain_at_3",
        "else_if_chain_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "Only `else if` is exempt: an `if` inside the braces of an "
            "`else` block is a new level, even as its only statement."
        ),
        "else_if_chain_at_3",
        "else_block_with_only_if",
    ),
    (
        FUNC_004,
        0,
        (
            "Statements that follow one another are not nested: two "
            "chains of 3 in one method pass."
        ),
        "sibling_nests",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        (
            "Only the listed statements count: a plain block, a label "
            "and a `?:` add no level."
        ),
        "other_constructs_not_levels",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        (
            "A lambda body continues the count of its method, and the "
            "lambda is not a level itself."
        ),
        "lambda_continues_at_3",
        "lambda_continues_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "A method of a local class starts again at 0, and is "
            "counted on its own: the finding is at the name of the "
            "inner method."
        ),
        "local_class_starts_again",
        "local_class_counted_alone",
    ),
    (
        FUNC_004,
        0,
        (
            "A method of an anonymous class starts again at 0, and is "
            "counted on its own: the finding is at the name of the "
            "inner method."
        ),
        "anonymous_class_starts_again",
        "anonymous_class_counted_alone",
    ),
    (
        FUNC_004,
        0,
        (
            "A method of a local record starts again at 0, and is "
            "counted on its own."
        ),
        "local_record_starts_again",
        "local_record_counted_alone",
    ),
    (
        FUNC_004,
        0,
        (
            "A method of a local enum starts again at 0, and is counted "
            "on its own."
        ),
        "local_enum_starts_again",
        "local_enum_counted_alone",
    ),
    (
        FUNC_004,
        0,
        (
            "A method of a local interface starts again at 0, and is "
            "counted on its own."
        ),
        "local_interface_starts_again",
        "local_interface_counted_alone",
    ),
    (
        FUNC_004,
        0,
        "A constructor is not judged.",
        "constructor_not_judged",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        "A compact constructor of a record is not judged.",
        "compact_constructor_not_judged",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        "A static initialiser block is not judged.",
        "static_initialiser_not_judged",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        "An instance initialiser block is not judged.",
        "instance_initialiser_not_judged",
        AT_4,
    ),
    (
        FUNC_004,
        0,
        "A default method of an interface is a method, and is judged.",
        AT_3,
        "interface_default_method_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "Once for each method: a method nested 6 deep gives one "
            "finding."
        ),
        AT_3,
        "far_over_the_limit",
    ),
    (
        FUNC_004,
        0,
        (
            "Once for each method: a method with two chains over the "
            "limit gives one finding."
        ),
        "sibling_nests",
        "two_deep_chains",
    ),
    (
        FUNC_004,
        0,
        "Each method over the limit gives its own finding.",
        AT_3,
        "two_methods_at_4",
    ),
    (
        FUNC_004,
        0,
        "A file of kind application is judged.",
        AT_3,
        "application_kind_at_4",
    ),
    (
        FUNC_004,
        0,
        "A file of kind test is judged.",
        AT_3,
        "test_kind_at_4",
    ),
    (
        FUNC_004,
        0,
        "A file with no valid kind line is judged too.",
        AT_3,
        "no_kind_line_at_4",
    ),
    (
        FUNC_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        AT_4,
    ),
]
