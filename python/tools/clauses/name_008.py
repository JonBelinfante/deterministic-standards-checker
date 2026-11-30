# python-kind: library
"""The clauses of NAME-008, one for each statement."""

__all__ = ["CLAUSES"]

NAME_008 = "NAME-008"
SELF_AND_CLS = "self_and_cls"
THE_FIRST_PARAMETER_IS_NOT_SELF = "the_first_parameter_is_not_self"
IMPLICIT_CLASS_METHODS = "implicit_class_methods"

CLAUSES = [
    (
        NAME_008,
        0,
        "The first parameter of a method is `self`.",
        SELF_AND_CLS,
        THE_FIRST_PARAMETER_IS_NOT_SELF,
    ),
    (
        NAME_008,
        0,
        "An instance method does not use `cls`.",
        SELF_AND_CLS,
        "the_first_parameter_is_cls_on_an_instance_method",
    ),
    (
        NAME_008,
        0,
        "The first parameter of a class method is `cls`.",
        SELF_AND_CLS,
        "a_class_method_with_self",
    ),
    (
        NAME_008,
        0,
        "A method with no parameters has no `self`.",
        SELF_AND_CLS,
        "a_method_with_no_parameters",
    ),
    (
        NAME_008,
        0,
        "A method with only `*args` has no `self`.",
        SELF_AND_CLS,
        "a_method_with_only_star_args",
    ),
    (
        NAME_008,
        0,
        "`__new__` takes `cls`.",
        IMPLICIT_CLASS_METHODS,
        "a_new_without_cls",
    ),
    (
        NAME_008,
        0,
        "`__init_subclass__` takes `cls`.",
        IMPLICIT_CLASS_METHODS,
        "an_init_subclass_without_cls",
    ),
    (
        NAME_008,
        0,
        "`__class_getitem__` takes `cls`.",
        IMPLICIT_CLASS_METHODS,
        "a_class_getitem_without_cls",
    ),
    (
        NAME_008,
        0,
        "An async method takes `self`.",
        SELF_AND_CLS,
        "an_async_method_without_self",
    ),
    (
        NAME_008,
        0,
        "A method of a nested class takes `self`.",
        "a_nested_class",
        "a_method_of_a_nested_class",
    ),
    (
        NAME_008,
        0,
        "A property takes `self`.",
        SELF_AND_CLS,
        "a_property_without_self",
    ),
    (
        NAME_008,
        0,
        (
            "A method with only a keyword-only parameter has no "
            "`self`."
        ),
        SELF_AND_CLS,
        "a_keyword_only_first_parameter",
    ),
    (
        NAME_008,
        0,
        "A positional-only `self` is allowed.",
        "positional_only_self",
        THE_FIRST_PARAMETER_IS_NOT_SELF,
    ),
    (
        NAME_008,
        0,
        "A function outside a class is free.",
        "functions_outside_classes_are_free",
        THE_FIRST_PARAMETER_IS_NOT_SELF,
    ),
    (
        NAME_008,
        0,
        "A decorator with a dotted name is read by its last name.",
        "a_decorator_with_a_call_and_a_dotted_name",
        "a_class_method_with_self",
    ),
    (
        NAME_008,
        0,
        "A function inside a method is free.",
        "a_function_in_a_method_is_free",
        THE_FIRST_PARAMETER_IS_NOT_SELF,
    ),
    (
        NAME_008,
        0,
        "A static method has no first parameter to name.",
        "a_static_method_with_no_parameters",
        THE_FIRST_PARAMETER_IS_NOT_SELF,
    ),
]
