# python-kind: library
"""The clauses of NAME-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-011",
        0,
        "A member with one underscore is allowed.",
        "one_underscore_members",
        "a_mangled_method",
    ),
    (
        "NAME-011",
        0,
        "A method with a leading double underscore fails.",
        "one_underscore_members",
        "a_mangled_method",
    ),
    (
        "NAME-011",
        0,
        "An async method with a leading double underscore fails.",
        "one_underscore_members",
        "a_mangled_async_method",
    ),
    (
        "NAME-011",
        0,
        (
            "A class attribute with a leading double underscore "
            "fails."
        ),
        "one_underscore_members",
        "a_mangled_class_attribute",
    ),
    (
        "NAME-011",
        0,
        "An annotated class attribute with it fails.",
        "one_underscore_members",
        "a_mangled_annotated_class_attribute",
    ),
    (
        "NAME-011",
        0,
        "An attribute that is assigned and mangled fails.",
        "one_underscore_members",
        "a_mangled_attribute",
    ),
    (
        "NAME-011",
        0,
        "An annotated attribute that is mangled fails.",
        "one_underscore_members",
        "a_mangled_annotated_attribute",
    ),
    (
        "NAME-011",
        0,
        "An attribute that is changed and mangled fails.",
        "one_underscore_members",
        "a_mangled_changed_attribute",
    ),
    (
        "NAME-011",
        0,
        "An attribute of another object that is mangled fails.",
        "one_underscore_members",
        "a_mangled_attribute_on_another_object",
    ),
    (
        "NAME-011",
        0,
        "A member of a nested class that is mangled fails.",
        "one_underscore_members",
        "a_mangled_member_of_a_nested_class",
    ),
    (
        "NAME-011",
        0,
        "A dunder member is allowed.",
        "dunder_members",
        "a_mangled_method",
    ),
    (
        "NAME-011",
        0,
        "A module-level name is not a member.",
        "a_module_level_name_is_not_a_member",
        "a_mangled_method",
    ),
    (
        "NAME-011",
        0,
        "A use of a mangled attribute is not a definition.",
        "a_use_is_not_a_definition",
        "a_mangled_attribute",
    ),
    (
        "NAME-011",
        0,
        "A local variable in a method is not a member.",
        "a_local_variable_in_a_method",
        "a_mangled_method",
    ),
]
