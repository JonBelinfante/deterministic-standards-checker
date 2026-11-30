# python-kind: library
"""The clauses of DATA-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DATA-003",
        0,
        "A returned tuple of 3 is allowed.",
        "three_elements",
        "four_elements",
    ),
    (
        "DATA-003",
        0,
        "A returned tuple of 4 fails.",
        "three_elements",
        "four_elements",
    ),
    (
        "DATA-003",
        0,
        "A tuple in brackets is judged too.",
        "three_elements",
        "brackets_and_five_elements",
    ),
    (
        "DATA-003",
        0,
        "A method is judged.",
        "three_elements",
        "a_method",
    ),
    (
        "DATA-003",
        0,
        "A return in a branch is judged.",
        "three_elements",
        "in_a_branch",
    ),
    (
        "DATA-003",
        0,
        "An async function is judged.",
        "three_elements",
        "an_async_function",
    ),
    (
        "DATA-003",
        0,
        "A list is not a tuple.",
        "a_list_of_many",
        "four_elements",
    ),
    (
        "DATA-003",
        0,
        "A returned name is not judged.",
        "a_name",
        "four_elements",
    ),
    (
        "DATA-003",
        0,
        "A tuple that is not returned is not judged.",
        "a_tuple_that_is_not_returned",
        "four_elements",
    ),
    (
        "DATA-003",
        0,
        "A tuple of 2 is allowed.",
        "two_elements",
        "four_elements",
    ),
]
