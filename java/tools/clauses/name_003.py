# python-kind: library
"""The clauses of NAME-003, one for each statement.

A name of a field, parameter, local variable, record component, lambda
parameter, pattern variable or catch parameter that does not match
[a-z][a-zA-Z0-9]* is a finding, at its name token, once for each name.
A static final field may also be written in UPPER_SNAKE_CASE.
"""

__all__ = ["CLAUSES"]

NAME_003 = "NAME-003"
LOWER_CAMEL_VALUES = "lower_camel_values"
LAMBDA_PATTERN_RECORD = "lambda_pattern_record_lower"
INSTANCE_FIELD_UPPER = "instance_field_upper"
NOT_PARSED = "not_parsed"

STATIC_FINAL_EITHER_STYLE = "static_final_either_style"
FINAL_FIELD_UPPER = "final_field_upper"

CLAUSES = [
    (
        NAME_003,
        0,
        (
            "A field name that starts with an upper-case letter fails, "
            "at the name token."
        ),
        LOWER_CAMEL_VALUES,
        INSTANCE_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        "An underscore in a field name fails.",
        LOWER_CAMEL_VALUES,
        "field_underscore",
    ),
    (
        NAME_003,
        0,
        "A parameter name is judged.",
        LOWER_CAMEL_VALUES,
        "parameter_upper",
    ),
    (
        NAME_003,
        0,
        "A constructor parameter name is judged.",
        LOWER_CAMEL_VALUES,
        "constructor_parameter_upper",
    ),
    (
        NAME_003,
        0,
        "A local variable name is judged.",
        LOWER_CAMEL_VALUES,
        "local_upper",
    ),
    (
        NAME_003,
        0,
        "The variable of an enhanced for statement is judged.",
        LOWER_CAMEL_VALUES,
        "enhanced_for_upper",
    ),
    (
        NAME_003,
        0,
        "A record component name is judged.",
        LAMBDA_PATTERN_RECORD,
        "record_component_upper",
    ),
    (
        NAME_003,
        0,
        "A lambda parameter name is judged.",
        LAMBDA_PATTERN_RECORD,
        "lambda_parameter_upper",
    ),
    (
        NAME_003,
        0,
        "A pattern variable name is judged.",
        LAMBDA_PATTERN_RECORD,
        "pattern_variable_upper",
    ),
    (
        NAME_003,
        0,
        "A catch parameter name is judged.",
        LOWER_CAMEL_VALUES,
        "catch_parameter_upper",
    ),
    (
        NAME_003,
        0,
        "Digits after the first letter are allowed.",
        LOWER_CAMEL_VALUES,
        INSTANCE_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        "Once per fault: each badly named parameter is a finding.",
        LOWER_CAMEL_VALUES,
        "two_bad_parameters",
    ),
    (
        NAME_003,
        0,
        (
            "A static final field may be written in lowerCamelCase or "
            "in UPPER_SNAKE_CASE."
        ),
        STATIC_FINAL_EITHER_STYLE,
        FINAL_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        (
            "A static final field is still judged: a name in neither "
            "style fails, whatever its type."
        ),
        STATIC_FINAL_EITHER_STYLE,
        "static_final_unlisted_bad_name",
    ),
    (
        NAME_003,
        0,
        (
            "A static final field of a listed type with a name in "
            "neither style fails too."
        ),
        STATIC_FINAL_EITHER_STYLE,
        "static_final_listed_bad_name",
    ),
    (
        NAME_003,
        0,
        (
            "A static final field of a listed type may be in "
            "lowerCamelCase here: NAME-004 judges that."
        ),
        "static_final_listed_lower_camel",
        "static_final_listed_bad_name",
    ),
    (
        NAME_003,
        0,
        (
            "A field of an interface is static final without the "
            "modifiers, so UPPER_SNAKE_CASE is allowed."
        ),
        "interface_constant_upper",
        "interface_constant_bad",
    ),
    (
        NAME_003,
        0,
        (
            "A field of an annotation type is static final too, and "
            "is judged the same way."
        ),
        "annotation_constant_upper",
        "annotation_constant_bad",
    ),
    (
        NAME_003,
        0,
        (
            "A try-with-resources variable is a local variable and is "
            "judged, at its name token."
        ),
        "try_resource_good_name",
        "try_resource_bad_name",
    ),
    (
        NAME_003,
        0,
        (
            "A resource that names an existing variable is not a "
            "declaration: the variable is judged where it is declared, "
            "and the resource adds no finding."
        ),
        "try_resource_existing_variable",
        "try_resource_existing_bad_name",
    ),
    (
        NAME_003,
        0,
        (
            "A constant with exactly the modifiers static final is "
            "named in UPPER_SNAKE_CASE without a finding."
        ),
        "static_final_no_other_modifiers",
        FINAL_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        "A final field that is not static is not a constant.",
        LOWER_CAMEL_VALUES,
        FINAL_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        "A static field that is not final is not a constant.",
        LOWER_CAMEL_VALUES,
        "static_not_final_upper",
    ),
    (
        NAME_003,
        0,
        "A final local variable is not a constant.",
        LOWER_CAMEL_VALUES,
        "final_local_upper",
    ),
    (
        NAME_003,
        0,
        "A test is judged like any other file: no underscore in a local.",
        LOWER_CAMEL_VALUES,
        "test_local_underscore",
    ),
    (
        NAME_003,
        0,
        "An enum constant is judged by NAME-005 and not here.",
        "enum_constants_not_judged",
        INSTANCE_FIELD_UPPER,
    ),
    (
        NAME_003,
        0,
        "A file with no valid kind line is judged too.",
        LOWER_CAMEL_VALUES,
        "no_kind_line",
    ),
    (
        NAME_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        INSTANCE_FIELD_UPPER,
    ),
]
