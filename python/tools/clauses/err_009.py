# python-kind: library
"""The clauses of ERR-009, one for each statement."""

__all__ = ["CLAUSES"]

ERR_009 = "ERR-009"
A_RAISE = "a_raise"
AN_ASSERT = "an_assert"

CLAUSES = [
    (
        ERR_009,
        0,
        "A raise is allowed.",
        A_RAISE,
        AN_ASSERT,
    ),
    (
        ERR_009,
        0,
        "A file with no `assert` is allowed.",
        "no_assert",
        AN_ASSERT,
    ),
    (
        ERR_009,
        0,
        "An `assert` in a test is allowed.",
        "an_assert_in_a_test",
        AN_ASSERT,
    ),
    (
        ERR_009,
        0,
        "An `assert` in a library fails.",
        A_RAISE,
        AN_ASSERT,
    ),
    (
        ERR_009,
        0,
        "An `assert` with a message fails.",
        A_RAISE,
        "an_assert_with_a_message",
    ),
    (
        ERR_009,
        0,
        "An `assert` at module level fails.",
        A_RAISE,
        "an_assert_at_module_level",
    ),
    (
        ERR_009,
        0,
        "An `assert` in a method fails.",
        A_RAISE,
        "an_assert_in_a_method",
    ),
    (
        ERR_009,
        0,
        "An `assert` in a script fails.",
        A_RAISE,
        "an_assert_in_a_script",
    ),
]
