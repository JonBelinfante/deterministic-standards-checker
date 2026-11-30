# python-kind: library
"""The clauses of LAY-013, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-013",
        0,
        "A `return` has no brackets around its value.",
        "no_brackets",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "A `return` of a sum has no brackets around it.",
        "no_brackets",
        "a_return_of_a_sum",
    ),
    (
        "LAY-013",
        0,
        "Two pairs of brackets are reported once.",
        "no_brackets",
        "a_return_with_two_pairs",
    ),
    (
        "LAY-013",
        0,
        "An `if` has no brackets around its test.",
        "no_brackets",
        "an_if_on_a_name",
    ),
    (
        "LAY-013",
        0,
        "An `if` on an expression has no brackets around it.",
        "no_brackets",
        "an_if_on_an_expression",
    ),
    (
        "LAY-013",
        0,
        "An `elif` has no brackets around its test.",
        "no_brackets",
        "an_elif_on_a_name",
    ),
    (
        "LAY-013",
        0,
        "A `while` has no brackets around its test.",
        "no_brackets",
        "a_while_on_a_name",
    ),
    (
        "LAY-013",
        0,
        "A `while` on an expression has no brackets around it.",
        "no_brackets",
        "a_while_on_an_expression",
    ),
    (
        "LAY-013",
        0,
        "A walrus in an `if` has no brackets around it.",
        "no_brackets",
        "a_walrus_in_an_if",
    ),
    (
        "LAY-013",
        0,
        "A `not` has no brackets around a name.",
        "no_brackets",
        "not_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "A `not` has no brackets around a name, with a space.",
        "no_brackets",
        "not_with_a_space",
    ),
    (
        "LAY-013",
        0,
        "A `not` has no brackets around an attribute.",
        "no_brackets",
        "not_of_an_attribute",
    ),
    (
        "LAY-013",
        0,
        "A `not` has no brackets around a call.",
        "no_brackets",
        "not_of_a_call",
    ),
    (
        "LAY-013",
        0,
        "A `not` has no brackets around an item.",
        "no_brackets",
        "not_of_an_item",
    ),
    (
        "LAY-013",
        0,
        "Brackets around a tuple are the tuple.",
        "a_tuple_in_brackets",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "Brackets around a generator are the generator.",
        "a_generator_in_brackets",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "Brackets that continue the line are allowed.",
        "brackets_that_continue_the_line",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "A walrus in a `return` needs its brackets.",
        "a_walrus_in_return",
        "a_walrus_in_an_if",
    ),
    (
        "LAY-013",
        0,
        "A `yield` in a `return` needs its brackets.",
        "a_yield_in_return",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "Brackets around a part of the value are allowed.",
        "brackets_around_a_part",
        "a_return_of_a_name",
    ),
    (
        "LAY-013",
        0,
        (
            "A `not` before an expression with an operator keeps its "
            "brackets."
        ),
        "not_with_an_operator_inside",
        "not_of_a_name",
    ),
    (
        "LAY-013",
        0,
        "Every use is reported.",
        "no_brackets",
        "every_use_is_reported",
    ),
]
