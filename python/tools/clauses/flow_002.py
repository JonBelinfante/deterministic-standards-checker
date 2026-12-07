# python-kind: library
"""The clauses of FLOW-002, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_002 = "FLOW-002"
COMPREHENSIONS_THAT_ARE_USED = "comprehensions_that_are_used"
A_LIST_COMPREHENSION_STATEMENT = "a_list_comprehension_statement"

CLAUSES = [
    (
        FLOW_002,
        0,
        "A comprehension that is used is allowed.",
        COMPREHENSIONS_THAT_ARE_USED,
        A_LIST_COMPREHENSION_STATEMENT,
    ),
    (
        FLOW_002,
        0,
        "A list comprehension statement fails.",
        COMPREHENSIONS_THAT_ARE_USED,
        A_LIST_COMPREHENSION_STATEMENT,
    ),
    (
        FLOW_002,
        0,
        "A set comprehension statement fails.",
        COMPREHENSIONS_THAT_ARE_USED,
        "a_set_comprehension_statement",
    ),
    (
        FLOW_002,
        0,
        "A dict comprehension statement fails.",
        COMPREHENSIONS_THAT_ARE_USED,
        "a_dict_comprehension_statement",
    ),
    (
        FLOW_002,
        0,
        "A generator statement fails.",
        COMPREHENSIONS_THAT_ARE_USED,
        "a_generator_statement",
    ),
    (
        FLOW_002,
        0,
        "A comprehension statement in a function fails.",
        COMPREHENSIONS_THAT_ARE_USED,
        "in_a_function",
    ),
    (
        FLOW_002,
        0,
        "A loop for effects is allowed.",
        "a_loop_for_effects",
        A_LIST_COMPREHENSION_STATEMENT,
    ),
]
