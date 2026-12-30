# python-kind: library
"""The clauses of LAY-009, one for each statement.

A declaration that declares more than one variable is a finding, at
the name token of the second variable. The header of a `for`
statement is exempt.
"""

__all__ = ["CLAUSES"]

LAY_009 = "LAY-009"
ONE_EACH = "one_variable_each"
TWO_LOCALS = "two_locals"

CLAUSES = [
    (
        LAY_009,
        0,
        (
            "A local variable declaration of two variables fails, at "
            "the name of the second."
        ),
        ONE_EACH,
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        "Two variables with initialisers in one declaration fail.",
        ONE_EACH,
        "two_with_initialisers",
    ),
    (
        LAY_009,
        0,
        "A field declaration of two variables fails.",
        ONE_EACH,
        "two_fields",
    ),
    (
        LAY_009,
        0,
        "Two constants in one declaration fail.",
        ONE_EACH,
        "constants_declared_together",
    ),
    (
        LAY_009,
        0,
        "A second variable with an array dimension of its own fails.",
        ONE_EACH,
        "array_dimension_on_second",
    ),
    (
        LAY_009,
        0,
        (
            "The commas inside the type arguments of a type are not "
            "variable separators; two variables of such a type fail."
        ),
        "generic_type_arguments",
        "generic_type_pair",
    ),
    (
        LAY_009,
        0,
        "The header of a `for` statement is exempt.",
        "for_header_declares_two",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        "A declaration in the body of a `for` statement is judged.",
        "for_header_declares_two",
        "for_body_declaration",
    ),
    (
        LAY_009,
        0,
        "The parameters of a method are not a declaration of two.",
        "parameters_are_not_declarations",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        "The components of a record are not a declaration of two.",
        "record_components",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        "The constants of an enum are not a declaration of two.",
        "enum_constants_together",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        "The parameters of a lambda are not a declaration of two.",
        "lambda_parameters",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        (
            "The resources of a `try` statement are two declarations, "
            "not one of two."
        ),
        "two_resources",
        TWO_LOCALS,
    ),
    (
        LAY_009,
        0,
        (
            "One finding for each declaration: three variables give "
            "one finding, at the second."
        ),
        ONE_EACH,
        "three_variables_one_finding",
    ),
    (
        LAY_009,
        0,
        "A file with no valid kind line is judged too.",
        ONE_EACH,
        "no_kind_line_two_locals",
    ),
    (
        LAY_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TWO_LOCALS,
    ),
]
