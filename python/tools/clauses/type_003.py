# python-kind: library
"""The clauses of TYPE-003, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_003 = "TYPE-003"
NO_ANY = "no_any"
ANY_IN_A_PARAMETER = "any_in_a_parameter"

CLAUSES = [
    (
        TYPE_003,
        0,
        "A parameter has no `Any`.",
        NO_ANY,
        ANY_IN_A_PARAMETER,
    ),
    (
        TYPE_003,
        0,
        "A return has no `Any`.",
        NO_ANY,
        "any_in_the_return",
    ),
    (
        TYPE_003,
        0,
        "`typing.Any` is `Any`.",
        NO_ANY,
        "typing_any",
    ),
    (
        TYPE_003,
        0,
        "`Any` inside a generic fails.",
        NO_ANY,
        "any_inside_a_generic",
    ),
    (
        TYPE_003,
        0,
        "`Any` in a method fails.",
        NO_ANY,
        "any_in_a_method",
    ),
    (
        TYPE_003,
        0,
        "`Any` in a `*args` fails.",
        NO_ANY,
        "any_in_a_vararg",
    ),
    (
        TYPE_003,
        0,
        "`Any` in a union fails.",
        NO_ANY,
        "any_in_a_union",
    ),
    (
        TYPE_003,
        0,
        "A private function is not judged.",
        "any_in_a_private_function",
        ANY_IN_A_PARAMETER,
    ),
    (
        TYPE_003,
        0,
        "`Any` in the body is not in the signature.",
        "any_in_the_body",
        ANY_IN_A_PARAMETER,
    ),
    (
        TYPE_003,
        0,
        "`Any` in a variable annotation is not in a signature.",
        "any_in_a_variable",
        ANY_IN_A_PARAMETER,
    ),
]
