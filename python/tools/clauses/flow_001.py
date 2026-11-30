# python-kind: library
"""The clauses of FLOW-001, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_001 = "FLOW-001"
SIMPLE_COMPREHENSIONS = "simple_comprehensions"

CLAUSES = [
    (
        FLOW_001,
        0,
        "A comprehension with one `for` and one `if` is allowed.",
        SIMPLE_COMPREHENSIONS,
        "two_for_clauses",
    ),
    (
        FLOW_001,
        0,
        "Two `for` clauses fail.",
        SIMPLE_COMPREHENSIONS,
        "two_for_clauses",
    ),
    (
        FLOW_001,
        0,
        "Two `if` clauses fail.",
        SIMPLE_COMPREHENSIONS,
        "two_if_clauses",
    ),
    (
        FLOW_001,
        0,
        "A set comprehension is judged.",
        SIMPLE_COMPREHENSIONS,
        "a_set_with_two_for",
    ),
    (
        FLOW_001,
        0,
        "A dict comprehension is judged.",
        SIMPLE_COMPREHENSIONS,
        "a_dict_with_two_for",
    ),
    (
        FLOW_001,
        0,
        "A generator expression is judged.",
        SIMPLE_COMPREHENSIONS,
        "a_generator_with_two_if",
    ),
    (
        FLOW_001,
        0,
        "A comprehension inside another is judged on its own.",
        SIMPLE_COMPREHENSIONS,
        "a_nested_comprehension_inside_one",
    ),
]
