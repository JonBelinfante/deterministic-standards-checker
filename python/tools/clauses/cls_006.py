# python-kind: library
"""The clauses of CLS-006, one for each statement."""

__all__ = ["CLAUSES"]

CLS_006 = "CLS-006"
A_GETTER_WITH_LOGIC = "a_getter_with_logic"
A_PLAIN_GETTER = "a_plain_getter"

CLAUSES = [
    (
        CLS_006,
        0,
        "A getter that only returns `self._x` fails.",
        A_GETTER_WITH_LOGIC,
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "A setter that only assigns `self._x` fails.",
        "a_setter_with_checks",
        "a_plain_setter",
    ),
    (
        CLS_006,
        0,
        "A getter with a docstring fails.",
        A_GETTER_WITH_LOGIC,
        "a_getter_with_a_docstring",
    ),
    (
        CLS_006,
        0,
        "A setter with a docstring fails.",
        "a_setter_with_checks",
        "a_setter_with_a_docstring",
    ),
    (
        CLS_006,
        0,
        "An async getter fails.",
        A_GETTER_WITH_LOGIC,
        "an_async_getter",
    ),
    (
        CLS_006,
        0,
        "A longer name is matched with its attribute.",
        A_GETTER_WITH_LOGIC,
        "a_longer_name",
    ),
    (
        CLS_006,
        0,
        "A getter with logic is allowed.",
        A_GETTER_WITH_LOGIC,
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "A property is allowed.",
        "a_property",
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "A getter of another attribute is allowed.",
        "a_getter_of_another_attribute",
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "A method named `get` is not a getter.",
        "a_method_named_get",
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "A function outside a class is not judged.",
        "a_function_outside_a_class",
        A_PLAIN_GETTER,
    ),
    (
        CLS_006,
        0,
        "Another prefix is not an accessor.",
        "another_prefix",
        A_PLAIN_GETTER,
    ),
]
