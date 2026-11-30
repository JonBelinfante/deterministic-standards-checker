# python-kind: library
"""The clauses of CLS-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-003",
        0,
        "An immutable class attribute is allowed.",
        "immutable_attributes",
        "a_list",
    ),
    (
        "CLS-003",
        0,
        "A list class attribute fails.",
        "immutable_attributes",
        "a_list",
    ),
    (
        "CLS-003",
        0,
        "A dict class attribute fails.",
        "immutable_attributes",
        "a_dict",
    ),
    (
        "CLS-003",
        0,
        "A set display fails.",
        "immutable_attributes",
        "a_set_display",
    ),
    (
        "CLS-003",
        0,
        "A `set()` fails.",
        "immutable_attributes",
        "a_set_call",
    ),
    (
        "CLS-003",
        0,
        "A `list()` fails.",
        "immutable_attributes",
        "a_list_call",
    ),
    (
        "CLS-003",
        0,
        "A `dict()` fails.",
        "immutable_attributes",
        "a_dict_call",
    ),
    (
        "CLS-003",
        0,
        "An annotated list fails.",
        "immutable_attributes",
        "an_annotated_list",
    ),
    (
        "CLS-003",
        0,
        "A comprehension fails.",
        "immutable_attributes",
        "a_comprehension",
    ),
    (
        "CLS-003",
        0,
        "A `deque()` fails.",
        "immutable_attributes",
        "a_deque",
    ),
    (
        "CLS-003",
        0,
        "A `defaultdict` fails.",
        "immutable_attributes",
        "a_defaultdict",
    ),
    (
        "CLS-003",
        0,
        "A nested class is judged.",
        "immutable_attributes",
        "a_nested_class",
    ),
    (
        "CLS-003",
        0,
        "A `field(default_factory=...)` is allowed.",
        "a_field_with_a_factory",
        "a_list",
    ),
    (
        "CLS-003",
        0,
        "An instance attribute is not a class attribute.",
        "an_instance_attribute",
        "a_list",
    ),
    (
        "CLS-003",
        0,
        "A local in a method is not a class attribute.",
        "a_local_in_a_method",
        "a_list",
    ),
]
