# python-kind: library
"""The clauses of NAME-010, one for each statement."""

__all__ = ["CLAUSES"]

NAME_010 = "NAME-010"
DUNDERS_THAT_PYTHON_DEFINES = "dunders_that_python_defines"
AN_INVENTED_VARIABLE = "an_invented_variable"

CLAUSES = [
    (
        NAME_010,
        0,
        "A dunder that Python defines is allowed.",
        DUNDERS_THAT_PYTHON_DEFINES,
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "A function with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_function",
    ),
    (
        NAME_010,
        0,
        "A method with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_method",
    ),
    (
        NAME_010,
        0,
        "A variable with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "A class attribute with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_class_attribute",
    ),
    (
        NAME_010,
        0,
        "An attribute with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_attribute",
    ),
    (
        NAME_010,
        0,
        "A parameter with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_parameter",
    ),
    (
        NAME_010,
        0,
        "A class with an invented dunder name fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_class",
    ),
    (
        NAME_010,
        0,
        (
            "A dunder of an older Python that is not defined now "
            "fails."
        ),
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_old_dunder",
    ),
    (
        NAME_010,
        0,
        "A convention that Python does not define fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "a_convention_that_is_not_listed",
    ),
    (
        NAME_010,
        0,
        "An invented attribute on a module fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_attribute_on_a_module",
    ),
    (
        NAME_010,
        0,
        "An invented attribute that is changed fails.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "an_invented_augmented_attribute",
    ),
    (
        NAME_010,
        0,
        "A use of an invented dunder is not a definition.",
        "a_use_is_not_a_definition",
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "A name with one underscore is not a dunder.",
        "names_with_one_underscore",
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "A dunder in a string is not a name.",
        "a_dunder_in_a_string",
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "`__name__` is a name that Python defines.",
        "the_main_name",
        AN_INVENTED_VARIABLE,
    ),
    (
        NAME_010,
        0,
        "Every invention is reported.",
        DUNDERS_THAT_PYTHON_DEFINES,
        "every_invention_is_reported",
    ),
]
