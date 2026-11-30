# python-kind: library
"""The clauses of DATA-002, one for each statement."""

__all__ = ["CLAUSES"]

DATA_002 = "DATA-002"
A_DATA_CLASS = "a_data_class"
AN_INIT_THAT_STORES = "an_init_that_stores"

CLAUSES = [
    (
        DATA_002,
        0,
        "A data class is allowed.",
        A_DATA_CLASS,
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        (
            "A class whose `__init__` only stores its parameters "
            "fails."
        ),
        A_DATA_CLASS,
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "A class with one parameter fails.",
        A_DATA_CLASS,
        "one_parameter",
    ),
    (
        DATA_002,
        0,
        "A class with docstrings fails.",
        A_DATA_CLASS,
        "with_docstrings",
    ),
    (
        DATA_002,
        0,
        "A class with a default parameter fails.",
        A_DATA_CLASS,
        "a_default_parameter",
    ),
    (
        DATA_002,
        0,
        "A class with a base fails.",
        A_DATA_CLASS,
        "with_a_base",
    ),
    (
        DATA_002,
        0,
        "A nested class is judged.",
        A_DATA_CLASS,
        "a_nested_class",
    ),
    (
        DATA_002,
        0,
        "An `__init__` with logic is allowed.",
        "an_init_with_logic",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "A class with another method is allowed.",
        "an_init_and_another_method",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "A class with no `__init__` is allowed.",
        "no_init",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "A value that is not a parameter is allowed.",
        "a_value_that_is_not_a_parameter",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "An extra statement is allowed.",
        "an_extra_statement",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "An empty `__init__` is allowed.",
        "an_empty_init",
        AN_INIT_THAT_STORES,
    ),
    (
        DATA_002,
        0,
        "A method that is not `__init__` is not judged.",
        "another_only_method",
        AN_INIT_THAT_STORES,
    ),
]
