# python-kind: library
"""The clauses of ERR-004, one for each statement."""

__all__ = ["CLAUSES"]

ERR_004 = "ERR-004"
RAISE_WITH_NO_FROM = "raise_with_no_from"
RAISE_FROM_THE_NAME = "raise_from_the_name"

CLAUSES = [
    (
        ERR_004,
        0,
        "A bare `raise` is allowed.",
        "a_bare_raise",
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "`raise X from exc` is allowed.",
        RAISE_FROM_THE_NAME,
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "`raise X from None` is allowed.",
        "raise_from_none",
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "A raise of the caught name is allowed.",
        "raise_the_caught_name",
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "A raise outside a handler is allowed.",
        "a_raise_outside_a_handler",
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "A raise in an inner function is allowed.",
        "a_raise_in_an_inner_function",
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "An inner handler is judged with its own name.",
        "an_inner_handler_with_its_own_name",
        "an_inner_handler_with_the_outer_name",
    ),
    (
        ERR_004,
        0,
        "A raise with no `from` fails.",
        RAISE_FROM_THE_NAME,
        RAISE_WITH_NO_FROM,
    ),
    (
        ERR_004,
        0,
        "A raise with no `from` after `as` fails.",
        RAISE_FROM_THE_NAME,
        "raise_with_no_from_and_a_name",
    ),
    (
        ERR_004,
        0,
        "A raise from another name fails.",
        RAISE_FROM_THE_NAME,
        "raise_from_another_name",
    ),
    (
        ERR_004,
        0,
        "A raise from a name the handler lacks fails.",
        RAISE_FROM_THE_NAME,
        "raise_from_a_name_the_handler_lacks",
    ),
    (
        ERR_004,
        0,
        "A raise in a nested block fails.",
        RAISE_FROM_THE_NAME,
        "a_raise_in_a_nested_block",
    ),
    (
        ERR_004,
        0,
        "A raise of a class with no call fails.",
        RAISE_FROM_THE_NAME,
        "an_exception_class_with_no_call",
    ),
]
