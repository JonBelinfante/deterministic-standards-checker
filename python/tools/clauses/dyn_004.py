# python-kind: library
"""The clauses of DYN-004, one for each statement."""

__all__ = ["CLAUSES"]

DYN_004 = "DYN-004"
AN_ATTRIBUTE_OF_SELF = "an_attribute_of_self"
A_MODULE_ATTRIBUTE = "a_module_attribute"

CLAUSES = [
    (
        DYN_004,
        0,
        "An attribute of `self` is allowed.",
        AN_ATTRIBUTE_OF_SELF,
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "An attribute of a local name is allowed.",
        "an_attribute_of_a_local",
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "A read of a module attribute is allowed.",
        "a_read",
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "A name that gets a module attribute is allowed.",
        "a_name_assigned",
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "A subscript of a module attribute is allowed.",
        "a_subscript",
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "A test is not judged.",
        "a_test",
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "An attribute of a module fails.",
        AN_ATTRIBUTE_OF_SELF,
        A_MODULE_ATTRIBUTE,
    ),
    (
        DYN_004,
        0,
        "An attribute of a submodule fails.",
        AN_ATTRIBUTE_OF_SELF,
        "a_submodule_attribute",
    ),
    (
        DYN_004,
        0,
        "An attribute of an imported class fails.",
        AN_ATTRIBUTE_OF_SELF,
        "an_imported_class",
    ),
    (
        DYN_004,
        0,
        "An augmented assignment fails.",
        AN_ATTRIBUTE_OF_SELF,
        "an_augmented_assignment",
    ),
    (
        DYN_004,
        0,
        "An annotated assignment fails.",
        AN_ATTRIBUTE_OF_SELF,
        "an_annotated_assignment",
    ),
    (
        DYN_004,
        0,
        "An attribute of an alias fails.",
        AN_ATTRIBUTE_OF_SELF,
        "an_alias",
    ),
    (
        DYN_004,
        0,
        "An assignment in a function fails.",
        AN_ATTRIBUTE_OF_SELF,
        "in_a_function",
    ),
    (
        DYN_004,
        0,
        "Each target of a tuple is judged.",
        AN_ATTRIBUTE_OF_SELF,
        "a_tuple_of_targets",
    ),
]
