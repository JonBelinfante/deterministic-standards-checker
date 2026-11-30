# python-kind: library
"""The clauses of TYPE-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-003",
        0,
        "A parameter has no `Any`.",
        "no_any",
        "any_in_a_parameter",
    ),
    (
        "TYPE-003",
        0,
        "A return has no `Any`.",
        "no_any",
        "any_in_the_return",
    ),
    (
        "TYPE-003",
        0,
        "`typing.Any` is `Any`.",
        "no_any",
        "typing_any",
    ),
    (
        "TYPE-003",
        0,
        "`Any` inside a generic fails.",
        "no_any",
        "any_inside_a_generic",
    ),
    (
        "TYPE-003",
        0,
        "`Any` in a method fails.",
        "no_any",
        "any_in_a_method",
    ),
    (
        "TYPE-003",
        0,
        "`Any` in a `*args` fails.",
        "no_any",
        "any_in_a_vararg",
    ),
    (
        "TYPE-003",
        0,
        "`Any` in a union fails.",
        "no_any",
        "any_in_a_union",
    ),
    (
        "TYPE-003",
        0,
        "A private function is not judged.",
        "any_in_a_private_function",
        "any_in_a_parameter",
    ),
    (
        "TYPE-003",
        0,
        "`Any` in the body is not in the signature.",
        "any_in_the_body",
        "any_in_a_parameter",
    ),
    (
        "TYPE-003",
        0,
        "`Any` in a variable annotation is not in a signature.",
        "any_in_a_variable",
        "any_in_a_parameter",
    ),
]
