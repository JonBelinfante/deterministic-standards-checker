# python-kind: library
"""The clauses of DATA-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DATA-002",
        0,
        "A data class is allowed.",
        "a_data_class",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        (
            "A class whose `__init__` only stores its parameters "
            "fails."
        ),
        "a_data_class",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "A class with one parameter fails.",
        "a_data_class",
        "one_parameter",
    ),
    (
        "DATA-002",
        0,
        "A class with docstrings fails.",
        "a_data_class",
        "with_docstrings",
    ),
    (
        "DATA-002",
        0,
        "A class with a default parameter fails.",
        "a_data_class",
        "a_default_parameter",
    ),
    (
        "DATA-002",
        0,
        "A class with a base fails.",
        "a_data_class",
        "with_a_base",
    ),
    (
        "DATA-002",
        0,
        "A nested class is judged.",
        "a_data_class",
        "a_nested_class",
    ),
    (
        "DATA-002",
        0,
        "An `__init__` with logic is allowed.",
        "an_init_with_logic",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "A class with another method is allowed.",
        "an_init_and_another_method",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "A class with no `__init__` is allowed.",
        "no_init",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "A value that is not a parameter is allowed.",
        "a_value_that_is_not_a_parameter",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "An extra statement is allowed.",
        "an_extra_statement",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "An empty `__init__` is allowed.",
        "an_empty_init",
        "an_init_that_stores",
    ),
    (
        "DATA-002",
        0,
        "A method that is not `__init__` is not judged.",
        "another_only_method",
        "an_init_that_stores",
    ),
]
