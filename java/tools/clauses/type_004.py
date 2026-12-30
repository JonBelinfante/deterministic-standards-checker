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
METHOD_PARAMETERS_ON_TYPE = "method_parameters_on_type"
METHOD_BODY_BRACKETS = "method_body_brackets"
METHOD_AND_PARAMETER = "method_and_parameter"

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
    (
        TYPE_004,
        0,
        (
            "The brackets of a method are looked for after its parameter "
            "list: the `[` of an array parameter, `int[] sizes`, is on a "
            "type and is not the one reported."
        ),
        METHOD_PARAMETERS_ON_TYPE,
        "method_array_parameter",
    ),
    (
        TYPE_004,
        0,
        (
            "The parameter list ends at its own closing bracket, not at "
            "that of an annotation on a parameter."
        ),
        METHOD_PARAMETERS_ON_TYPE,
        "method_annotated_parameter",
    ),
    (
        TYPE_004,
        0,
        (
            "The `[` of a type argument in the parameter list, "
            "`List<int[]> rows`, is not the one reported for the method."
        ),
        METHOD_PARAMETERS_ON_TYPE,
        "method_generic_parameter",
    ),
    (
        TYPE_004,
        0,
        (
            "A method with an empty parameter list fails at the first "
            "`[` after `()`, not at a `[` in its body."
        ),
        METHOD_BODY_BRACKETS,
        "method_empty_list",
    ),
    (
        TYPE_004,
        0,
        (
            "A parameter with brackets after its name and a method with "
            "brackets after its list are two findings, the parameter "
            "first."
        ),
        METHOD_PARAMETERS_ON_TYPE,
        METHOD_AND_PARAMETER,
    ),
    (
        TYPE_004,
        0,
        (
            "A parameter with no brackets is not a finding because a "
            "later parameter has some."
        ),
        "parameter_before_array",
        METHOD_AND_PARAMETER,
    ),
    (
        TYPE_004,
        0,
        (
            "A method with several pairs of brackets after its parameter "
            "list is one finding, at the first `[`."
        ),
        METHOD_BODY_BRACKETS,
        "method_two_pairs",
    ),
    (
        TYPE_004,
        0,
        (
            "A method with brackets on its type and again after its "
            "parameter list fails, at the `[` after the list."
        ),
        METHOD_BODY_BRACKETS,
        "method_mixed_form",
    ),
    (
        TYPE_004,
        0,
        (
            "Brackets in the body of a method are not brackets after its "
            "parameter list."
        ),
        METHOD_BODY_BRACKETS,
        "method_empty_list",
    ),
    (
        TYPE_004,
        0,
        (
            "A `[` in the iterated expression of a for-each, "
            "`tables[0]`, is not judged: the finding is at the `[` after "
            "the variable."
        ),
        "foreach_element_on_type",
        "foreach_over_element",
    ),
    (
        TYPE_004,
        0,
        (
            "A declarator with a `[` only in its initialiser is not a "
            "finding, also when a later declarator of the same "
            "declaration is one."
        ),
        "brackets_in_initialiser",
        "second_declarator_only",
    ),
]
