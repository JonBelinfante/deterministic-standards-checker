# python-kind: library
"""The clauses of NAME-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-008",
        0,
        "The first parameter of a method is `self`.",
        "self_and_cls",
        "the_first_parameter_is_not_self",
    ),
    (
        "NAME-008",
        0,
        "An instance method does not use `cls`.",
        "self_and_cls",
        "the_first_parameter_is_cls_on_an_instance_method",
    ),
    (
        "NAME-008",
        0,
        "The first parameter of a class method is `cls`.",
        "self_and_cls",
        "a_class_method_with_self",
    ),
    (
        "NAME-008",
        0,
        "A method with no parameters has no `self`.",
        "self_and_cls",
        "a_method_with_no_parameters",
    ),
    (
        "NAME-008",
        0,
        "A method with only `*args` has no `self`.",
        "self_and_cls",
        "a_method_with_only_star_args",
    ),
    (
        "NAME-008",
        0,
        "`__new__` takes `cls`.",
        "implicit_class_methods",
        "a_new_without_cls",
    ),
    (
        "NAME-008",
        0,
        "`__init_subclass__` takes `cls`.",
        "implicit_class_methods",
        "an_init_subclass_without_cls",
    ),
    (
        "NAME-008",
        0,
        "`__class_getitem__` takes `cls`.",
        "implicit_class_methods",
        "a_class_getitem_without_cls",
    ),
    (
        "NAME-008",
        0,
        "An async method takes `self`.",
        "self_and_cls",
        "an_async_method_without_self",
    ),
    (
        "NAME-008",
        0,
        "A method of a nested class takes `self`.",
        "a_nested_class",
        "a_method_of_a_nested_class",
    ),
    (
        "NAME-008",
        0,
        "A property takes `self`.",
        "self_and_cls",
        "a_property_without_self",
    ),
    (
        "NAME-008",
        0,
        (
            "A method with only a keyword-only parameter has no "
            "`self`."
        ),
        "self_and_cls",
        "a_keyword_only_first_parameter",
    ),
    (
        "NAME-008",
        0,
        "A positional-only `self` is allowed.",
        "positional_only_self",
        "the_first_parameter_is_not_self",
    ),
    (
        "NAME-008",
        0,
        "A function outside a class is free.",
        "functions_outside_classes_are_free",
        "the_first_parameter_is_not_self",
    ),
    (
        "NAME-008",
        0,
        "A decorator with a dotted name is read by its last name.",
        "a_decorator_with_a_call_and_a_dotted_name",
        "a_class_method_with_self",
    ),
    (
        "NAME-008",
        0,
        "A function inside a method is free.",
        "a_function_in_a_method_is_free",
        "the_first_parameter_is_not_self",
    ),
    (
        "NAME-008",
        0,
        "A static method has no first parameter to name.",
        "a_static_method_with_no_parameters",
        "the_first_parameter_is_not_self",
    ),
]
