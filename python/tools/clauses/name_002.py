# python-kind: library
"""The clauses of NAME-002, one for each statement."""

__all__ = ["CLAUSES"]

NAME_002 = "NAME-002"
PASCAL_CASE_CLASSES = "pascal_case_classes"
EXCEPTIONS_ENDING_IN_ERROR = "exceptions_ending_in_error"

CLAUSES = [
    (
        NAME_002,
        0,
        "A class is in Pascal case.",
        PASCAL_CASE_CLASSES,
        "a_snake_case_class",
    ),
    (
        NAME_002,
        0,
        "A class is not in camel case.",
        PASCAL_CASE_CLASSES,
        "a_camel_case_class",
    ),
    (
        NAME_002,
        0,
        "A class is not in capitals with underscores.",
        PASCAL_CASE_CLASSES,
        "an_upper_case_class",
    ),
    (
        NAME_002,
        0,
        "An exception class ends in `Error`.",
        EXCEPTIONS_ENDING_IN_ERROR,
        "an_exception_without_error",
    ),
    (
        NAME_002,
        0,
        "An exception from a built-in exception ends in `Error`.",
        EXCEPTIONS_ENDING_IN_ERROR,
        "an_exception_from_value_error",
    ),
    (
        NAME_002,
        0,
        "An exception class does not end in `Exception`.",
        EXCEPTIONS_ENDING_IN_ERROR,
        "an_exception_ending_in_exception",
    ),
    (
        NAME_002,
        0,
        "An exception from `BaseException` ends in `Error`.",
        EXCEPTIONS_ENDING_IN_ERROR,
        "an_exception_from_base_exception",
    ),
    (
        NAME_002,
        0,
        (
            "A class that derives from a local exception ends in "
            "`Error`."
        ),
        "a_local_chain_of_exceptions",
        "an_exception_from_a_local_exception",
    ),
    (
        NAME_002,
        0,
        "A base named with a dot is read by its last name.",
        "a_dotted_base",
        "an_exception_from_a_dotted_base",
    ),
    (
        NAME_002,
        0,
        "A warning class ends in `Warning`.",
        "warnings_ending_in_warning",
        "a_warning_ending_in_error",
    ),
    (
        NAME_002,
        0,
        "A class that derives from a warning ends in `Warning`.",
        "warnings_ending_in_warning",
        "a_warning_ending_in_warning_wrongly",
    ),
    (
        NAME_002,
        0,
        (
            "A class that is not an exception is not judged by its "
            "ending."
        ),
        "a_class_that_is_not_an_exception",
        "an_exception_without_error",
    ),
    (
        NAME_002,
        0,
        "A type alias statement is in Pascal case.",
        "a_type_alias_statement",
        "a_lower_case_type_alias",
    ),
    (
        NAME_002,
        0,
        "A type variable is in Pascal case.",
        "type_variables_in_pascal_case",
        "a_lower_case_type_variable",
    ),
    (
        NAME_002,
        0,
        "A type parameter of a function is in Pascal case.",
        "type_parameters_in_pascal_case",
        "a_lower_case_type_parameter",
    ),
    (
        NAME_002,
        0,
        "A type parameter of a class is in Pascal case.",
        "type_parameters_in_pascal_case",
        "a_lower_case_class_type_parameter",
    ),
    (
        NAME_002,
        0,
        "A name made by `NewType` is in Pascal case.",
        "a_new_type",
        "a_lower_case_new_type",
    ),
    (
        NAME_002,
        0,
        "A name annotated `TypeAlias` is in Pascal case.",
        "a_type_alias_annotation",
        "a_lower_case_type_alias_annotation",
    ),
]
