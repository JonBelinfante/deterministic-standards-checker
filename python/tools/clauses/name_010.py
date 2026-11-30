# python-kind: library
"""The clauses of NAME-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-010",
        0,
        "A dunder that Python defines is allowed.",
        "dunders_that_python_defines",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "A function with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_function",
    ),
    (
        "NAME-010",
        0,
        "A method with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_method",
    ),
    (
        "NAME-010",
        0,
        "A variable with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "A class attribute with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_class_attribute",
    ),
    (
        "NAME-010",
        0,
        "An attribute with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_attribute",
    ),
    (
        "NAME-010",
        0,
        "A parameter with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_parameter",
    ),
    (
        "NAME-010",
        0,
        "A class with an invented dunder name fails.",
        "dunders_that_python_defines",
        "an_invented_class",
    ),
    (
        "NAME-010",
        0,
        (
            "A dunder of an older Python that is not defined now "
            "fails."
        ),
        "dunders_that_python_defines",
        "an_old_dunder",
    ),
    (
        "NAME-010",
        0,
        "A convention that Python does not define fails.",
        "dunders_that_python_defines",
        "a_convention_that_is_not_listed",
    ),
    (
        "NAME-010",
        0,
        "An invented attribute on a module fails.",
        "dunders_that_python_defines",
        "an_invented_attribute_on_a_module",
    ),
    (
        "NAME-010",
        0,
        "An invented attribute that is changed fails.",
        "dunders_that_python_defines",
        "an_invented_augmented_attribute",
    ),
    (
        "NAME-010",
        0,
        "A use of an invented dunder is not a definition.",
        "a_use_is_not_a_definition",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "A name with one underscore is not a dunder.",
        "names_with_one_underscore",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "A dunder in a string is not a name.",
        "a_dunder_in_a_string",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "`__name__` is a name that Python defines.",
        "the_main_name",
        "an_invented_variable",
    ),
    (
        "NAME-010",
        0,
        "Every invention is reported.",
        "dunders_that_python_defines",
        "every_invention_is_reported",
    ),
]
