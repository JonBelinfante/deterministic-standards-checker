# python-kind: library
"""The clauses of LAY-013, one for each statement."""

__all__ = ["CLAUSES"]

LAY_013 = "LAY-013"
NO_BRACKETS = "no_brackets"
A_RETURN_OF_A_NAME = "a_return_of_a_name"

CLAUSES = [
    (
        LAY_013,
        0,
        "A `return` has no brackets around its value.",
        NO_BRACKETS,
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        "A `return` of a sum has no brackets around it.",
        NO_BRACKETS,
        "a_return_of_a_sum",
    ),
    (
        LAY_013,
        0,
        "Two pairs of brackets are reported once.",
        NO_BRACKETS,
        "a_return_with_two_pairs",
    ),
    (
        LAY_013,
        0,
        "An `if` has no brackets around its test.",
        NO_BRACKETS,
        "an_if_on_a_name",
    ),
    (
        LAY_013,
        0,
        "An `if` on an expression has no brackets around it.",
        NO_BRACKETS,
        "an_if_on_an_expression",
    ),
    (
        LAY_013,
        0,
        "An `elif` has no brackets around its test.",
        NO_BRACKETS,
        "an_elif_on_a_name",
    ),
    (
        LAY_013,
        0,
        "A `while` has no brackets around its test.",
        NO_BRACKETS,
        "a_while_on_a_name",
    ),
    (
        LAY_013,
        0,
        "A `while` on an expression has no brackets around it.",
        NO_BRACKETS,
        "a_while_on_an_expression",
    ),
    (
        LAY_013,
        0,
        "A walrus in an `if` has no brackets around it.",
        NO_BRACKETS,
        "a_walrus_in_an_if",
    ),
    (
        LAY_013,
        0,
        "A `not` has no brackets around a name.",
        NO_BRACKETS,
        "not_of_a_name",
    ),
    (
        LAY_013,
        0,
        "A `not` has no brackets around a name, with a space.",
        NO_BRACKETS,
        "not_with_a_space",
    ),
    (
        LAY_013,
        0,
        "A `not` has no brackets around an attribute.",
        NO_BRACKETS,
        "not_of_an_attribute",
    ),
    (
        LAY_013,
        0,
        "A `not` has no brackets around a call.",
        NO_BRACKETS,
        "not_of_a_call",
    ),
    (
        LAY_013,
        0,
        "A `not` has no brackets around an item.",
        NO_BRACKETS,
        "not_of_an_item",
    ),
    (
        LAY_013,
        0,
        "Brackets around a tuple are the tuple.",
        "a_tuple_in_brackets",
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        "Brackets around a generator are the generator.",
        "a_generator_in_brackets",
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        "Brackets that continue the line are allowed.",
        "brackets_that_continue_the_line",
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        "A walrus in a `return` needs its brackets.",
        "a_walrus_in_return",
        "a_walrus_in_an_if",
    ),
    (
        LAY_013,
        0,
        "A `yield` in a `return` needs its brackets.",
        "a_yield_in_return",
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        "Brackets around a part of the value are allowed.",
        "brackets_around_a_part",
        A_RETURN_OF_A_NAME,
    ),
    (
        LAY_013,
        0,
        (
            "A `not` before an expression with an operator keeps its "
            "brackets."
        ),
        "not_with_an_operator_inside",
        "not_of_a_name",
    ),
    (
        LAY_013,
        0,
        "Every use is reported.",
        NO_BRACKETS,
        "every_use_is_reported",
    ),
]
