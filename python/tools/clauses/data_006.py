# python-kind: library
"""The clauses of DATA-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DATA-006",
        0,
        "A field with a factory is allowed.",
        "a_field_with_a_factory",
        "a_list",
    ),
    (
        "DATA-006",
        0,
        "A list default fails.",
        "a_field_with_a_factory",
        "a_list",
    ),
    (
        "DATA-006",
        0,
        "A dict default fails.",
        "a_field_with_a_factory",
        "a_dict",
    ),
    (
        "DATA-006",
        0,
        "A `set()` default fails.",
        "a_field_with_a_factory",
        "a_set_call",
    ),
    (
        "DATA-006",
        0,
        "A default in a decorator with a call is judged.",
        "a_field_with_a_factory",
        "a_decorator_with_a_call",
    ),
    (
        "DATA-006",
        0,
        "A default in a dotted decorator is judged.",
        "a_field_with_a_factory",
        "a_dotted_decorator",
    ),
    (
        "DATA-006",
        0,
        "An unannotated default is judged.",
        "a_field_with_a_factory",
        "an_unannotated_default",
    ),
    (
        "DATA-006",
        0,
        "Immutable defaults are allowed.",
        "immutable_defaults",
        "a_list",
    ),
    (
        "DATA-006",
        0,
        "A class that is not a data class is judged by CLS-003.",
        "a_class_that_is_not_a_data_class",
        "a_list",
    ),
]
