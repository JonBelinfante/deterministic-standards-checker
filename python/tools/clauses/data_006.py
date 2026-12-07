# python-kind: library
"""The clauses of DATA-006, one for each statement."""

__all__ = ["CLAUSES"]

DATA_006 = "DATA-006"
A_FIELD_WITH_A_FACTORY = "a_field_with_a_factory"
A_LIST = "a_list"

CLAUSES = [
    (
        DATA_006,
        0,
        "A field with a factory is allowed.",
        A_FIELD_WITH_A_FACTORY,
        A_LIST,
    ),
    (
        DATA_006,
        0,
        "A list default fails.",
        A_FIELD_WITH_A_FACTORY,
        A_LIST,
    ),
    (
        DATA_006,
        0,
        "A dict default fails.",
        A_FIELD_WITH_A_FACTORY,
        "a_dict",
    ),
    (
        DATA_006,
        0,
        "A `set()` default fails.",
        A_FIELD_WITH_A_FACTORY,
        "a_set_call",
    ),
    (
        DATA_006,
        0,
        "A default in a decorator with a call is judged.",
        A_FIELD_WITH_A_FACTORY,
        "a_decorator_with_a_call",
    ),
    (
        DATA_006,
        0,
        "A default in a dotted decorator is judged.",
        A_FIELD_WITH_A_FACTORY,
        "a_dotted_decorator",
    ),
    (
        DATA_006,
        0,
        "An unannotated default is judged.",
        A_FIELD_WITH_A_FACTORY,
        "an_unannotated_default",
    ),
    (
        DATA_006,
        0,
        "Immutable defaults are allowed.",
        "immutable_defaults",
        A_LIST,
    ),
    (
        DATA_006,
        0,
        "A class that is not a data class is judged by CLS-003.",
        "a_class_that_is_not_a_data_class",
        A_LIST,
    ),
]
