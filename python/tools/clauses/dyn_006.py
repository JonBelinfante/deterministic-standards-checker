# python-kind: library
"""The clauses of DYN-006, one for each statement."""

__all__ = ["CLAUSES"]

DYN_006 = "DYN-006"
A_PLAIN_CLASS = "a_plain_class"
A_NAMED_METACLASS = "a_named_metaclass"

CLAUSES = [
    (
        DYN_006,
        0,
        "A plain class is allowed.",
        A_PLAIN_CLASS,
        A_NAMED_METACLASS,
    ),
    (
        DYN_006,
        0,
        "`ABC` is allowed.",
        "an_abc",
        A_NAMED_METACLASS,
    ),
    (
        DYN_006,
        0,
        "`ABCMeta` is allowed.",
        "abc_meta",
        A_NAMED_METACLASS,
    ),
    (
        DYN_006,
        0,
        "`abc.ABCMeta` is allowed.",
        "qualified_abc_meta",
        A_NAMED_METACLASS,
    ),
    (
        DYN_006,
        0,
        "Another method is allowed.",
        "a_method_of_another_name",
        "an_init_subclass_hook",
    ),
    (
        DYN_006,
        0,
        "A named metaclass fails.",
        A_PLAIN_CLASS,
        A_NAMED_METACLASS,
    ),
    (
        DYN_006,
        0,
        "A metaclass with a base fails.",
        A_PLAIN_CLASS,
        "a_metaclass_with_a_base",
    ),
    (
        DYN_006,
        0,
        "A class that derives from `type` fails.",
        A_PLAIN_CLASS,
        "a_class_that_derives_from_type",
    ),
    (
        DYN_006,
        0,
        "An `__init_subclass__` hook fails.",
        A_PLAIN_CLASS,
        "an_init_subclass_hook",
    ),
    (
        DYN_006,
        0,
        "A metaclass and a hook each have a finding.",
        A_PLAIN_CLASS,
        "a_metaclass_and_a_hook",
    ),
]
