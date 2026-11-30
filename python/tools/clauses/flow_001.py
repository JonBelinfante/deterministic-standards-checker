# python-kind: library
"""The clauses of FLOW-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-001",
        0,
        "A comprehension with one `for` and one `if` is allowed.",
        "simple_comprehensions",
        "two_for_clauses",
    ),
    (
        "FLOW-001",
        0,
        "Two `for` clauses fail.",
        "simple_comprehensions",
        "two_for_clauses",
    ),
    (
        "FLOW-001",
        0,
        "Two `if` clauses fail.",
        "simple_comprehensions",
        "two_if_clauses",
    ),
    (
        "FLOW-001",
        0,
        "A set comprehension is judged.",
        "simple_comprehensions",
        "a_set_with_two_for",
    ),
    (
        "FLOW-001",
        0,
        "A dict comprehension is judged.",
        "simple_comprehensions",
        "a_dict_with_two_for",
    ),
    (
        "FLOW-001",
        0,
        "A generator expression is judged.",
        "simple_comprehensions",
        "a_generator_with_two_if",
    ),
    (
        "FLOW-001",
        0,
        "A comprehension inside another is judged on its own.",
        "simple_comprehensions",
        "a_nested_comprehension_inside_one",
    ),
]
