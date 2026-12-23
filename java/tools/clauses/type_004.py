# python-kind: library
"""The clauses of TYPE-004, one for each statement.

An array's brackets belong to the type. Brackets written after the name
of a variable or parameter are a finding, at the first opening bracket,
once for each declarator, however many pairs it has. A method with
brackets after its parameter list is judged the same way.
"""

__all__ = ["CLAUSES"]

TYPE_004 = "TYPE-004"
ON_TYPE = "brackets_on_type"
FIELD_AFTER_NAME = "field_after_name"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        TYPE_004,
        0,
        "Brackets after the name of a field fail, at the opening bracket.",
        ON_TYPE,
        FIELD_AFTER_NAME,
    ),
    (
        TYPE_004,
        0,
        "Brackets after the name of a parameter fail.",
        "parameter_on_type",
        "parameter_after_name",
    ),
    (
        TYPE_004,
        0,
        "Brackets after the name of a local variable fail.",
        "local_on_type",
        "local_after_name",
    ),
    (
        TYPE_004,
        0,
        "Brackets after the name of the parameter of main fail.",
        "main_on_type",
        "main_after_name",
    ),
    (
        TYPE_004,
        0,
        "Brackets after the name of a for-each variable fail.",
        "foreach_on_type",
        "foreach_after_name",
    ),
    (
        TYPE_004,
        0,
        (
            "Brackets on the type and again after the name fail, at the "
            "bracket after the name."
        ),
        "mixed_on_type",
        "mixed_form",
    ),
    (
        TYPE_004,
        0,
        "The `...` of a varargs parameter has no brackets to judge.",
        "varargs",
        "parameter_after_name",
    ),
    (
        TYPE_004,
        0,
        (
            "The brackets of an array creation and of an element access "
            "are not judged."
        ),
        "creation_and_access",
        "local_after_name",
    ),
    (
        TYPE_004,
        0,
        (
            "Brackets inside a type argument, a class literal or a cast "
            "are on a type and are not judged."
        ),
        "array_inside_type",
        FIELD_AFTER_NAME,
    ),
    (
        TYPE_004,
        0,
        (
            "Each declarator with brackets after its name is a finding, "
            "at its own opening bracket."
        ),
        ON_TYPE,
        "two_declarators",
    ),
    (
        TYPE_004,
        0,
        (
            "Once per fault: two fields with brackets after the name "
            "are two findings."
        ),
        ON_TYPE,
        "two_faults",
    ),
    (
        TYPE_004,
        0,
        (
            "A declarator with several pairs of brackets is one finding, "
            "at its first opening bracket."
        ),
        "grid_on_type",
        "two_pairs",
    ),
    (
        TYPE_004,
        0,
        (
            "A method with brackets after its parameter list is judged, "
            "at the first bracket."
        ),
        "method_on_type",
        "method_after_parameters",
    ),
    (
        TYPE_004,
        0,
        (
            "The brackets of a method that has parameters are found "
            "after the parameter list."
        ),
        "method_on_type",
        "method_with_parameters",
    ),
    (
        TYPE_004,
        0,
        "The rule applies to a test file.",
        ON_TYPE,
        "test_kind",
    ),
    (
        TYPE_004,
        0,
        "A file with no valid kind line is judged too.",
        ON_TYPE,
        "no_kind_line",
    ),
    (
        TYPE_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_AFTER_NAME,
    ),
]
