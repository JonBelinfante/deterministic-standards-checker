# python-kind: library
"""The clauses of CLS-003, one for each statement."""

__all__ = ["CLAUSES"]

CLS_003 = "CLS-003"
IMMUTABLE_ATTRIBUTES = "immutable_attributes"
A_LIST = "a_list"

CLAUSES = [
    (
        CLS_003,
        0,
        "An immutable class attribute is allowed.",
        IMMUTABLE_ATTRIBUTES,
        A_LIST,
    ),
    (
        CLS_003,
        0,
        "A list class attribute fails.",
        IMMUTABLE_ATTRIBUTES,
        A_LIST,
    ),
    (
        CLS_003,
        0,
        "A dict class attribute fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_dict",
    ),
    (
        CLS_003,
        0,
        "A set display fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_set_display",
    ),
    (
        CLS_003,
        0,
        "A `set()` fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_set_call",
    ),
    (
        CLS_003,
        0,
        "A `list()` fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_list_call",
    ),
    (
        CLS_003,
        0,
        "A `dict()` fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_dict_call",
    ),
    (
        CLS_003,
        0,
        "An annotated list fails.",
        IMMUTABLE_ATTRIBUTES,
        "an_annotated_list",
    ),
    (
        CLS_003,
        0,
        "A comprehension fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_comprehension",
    ),
    (
        CLS_003,
        0,
        "A `deque()` fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_deque",
    ),
    (
        CLS_003,
        0,
        "A `defaultdict` fails.",
        IMMUTABLE_ATTRIBUTES,
        "a_defaultdict",
    ),
    (
        CLS_003,
        0,
        "A nested class is judged.",
        IMMUTABLE_ATTRIBUTES,
        "a_nested_class",
    ),
    (
        CLS_003,
        0,
        "A `field(default_factory=...)` is allowed.",
        "a_field_with_a_factory",
        A_LIST,
    ),
    (
        CLS_003,
        0,
        "An instance attribute is not a class attribute.",
        "an_instance_attribute",
        A_LIST,
    ),
    (
        CLS_003,
        0,
        "A local in a method is not a class attribute.",
        "a_local_in_a_method",
        A_LIST,
    ),
]
