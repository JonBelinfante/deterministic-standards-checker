# python-kind: library
"""The clauses of DATA-003, one for each statement."""

__all__ = ["CLAUSES"]

DATA_003 = "DATA-003"
THREE_ELEMENTS = "three_elements"
FOUR_ELEMENTS = "four_elements"

CLAUSES = [
    (
        DATA_003,
        0,
        "A returned tuple of 3 is allowed.",
        THREE_ELEMENTS,
        FOUR_ELEMENTS,
    ),
    (
        DATA_003,
        0,
        "A returned tuple of 4 fails.",
        THREE_ELEMENTS,
        FOUR_ELEMENTS,
    ),
    (
        DATA_003,
        0,
        "A tuple in brackets is judged too.",
        THREE_ELEMENTS,
        "brackets_and_five_elements",
    ),
    (
        DATA_003,
        0,
        "A method is judged.",
        THREE_ELEMENTS,
        "a_method",
    ),
    (
        DATA_003,
        0,
        "A return in a branch is judged.",
        THREE_ELEMENTS,
        "in_a_branch",
    ),
    (
        DATA_003,
        0,
        "An async function is judged.",
        THREE_ELEMENTS,
        "an_async_function",
    ),
    (
        DATA_003,
        0,
        "A list is not a tuple.",
        "a_list_of_many",
        FOUR_ELEMENTS,
    ),
    (
        DATA_003,
        0,
        "A returned name is not judged.",
        "a_name",
        FOUR_ELEMENTS,
    ),
    (
        DATA_003,
        0,
        "A tuple that is not returned is not judged.",
        "a_tuple_that_is_not_returned",
        FOUR_ELEMENTS,
    ),
    (
        DATA_003,
        0,
        "A tuple of 2 is allowed.",
        "two_elements",
        FOUR_ELEMENTS,
    ),
]
