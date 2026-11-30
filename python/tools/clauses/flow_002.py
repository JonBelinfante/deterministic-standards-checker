# python-kind: library
"""The clauses of FLOW-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-002",
        0,
        "A comprehension that is used is allowed.",
        "comprehensions_that_are_used",
        "a_list_comprehension_statement",
    ),
    (
        "FLOW-002",
        0,
        "A list comprehension statement fails.",
        "comprehensions_that_are_used",
        "a_list_comprehension_statement",
    ),
    (
        "FLOW-002",
        0,
        "A set comprehension statement fails.",
        "comprehensions_that_are_used",
        "a_set_comprehension_statement",
    ),
    (
        "FLOW-002",
        0,
        "A dict comprehension statement fails.",
        "comprehensions_that_are_used",
        "a_dict_comprehension_statement",
    ),
    (
        "FLOW-002",
        0,
        "A generator statement fails.",
        "comprehensions_that_are_used",
        "a_generator_statement",
    ),
    (
        "FLOW-002",
        0,
        "A comprehension statement in a function fails.",
        "comprehensions_that_are_used",
        "in_a_function",
    ),
    (
        "FLOW-002",
        0,
        "A loop for effects is allowed.",
        "a_loop_for_effects",
        "a_list_comprehension_statement",
    ),
]
