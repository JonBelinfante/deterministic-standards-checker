# python-kind: library
"""The clauses of NAME-005, one for each statement."""

__all__ = ["CLAUSES"]

NAME_005 = "NAME-005"
NAMES_OF_TWO_LETTERS = "names_of_two_letters"
A_VARIABLE = "a_variable"
LOOP_COUNTERS = "loop_counters"
AN_EXCEPT_NAME = "an_except_name"
TYPE_VARIABLES = "type_variables"

CLAUSES = [
    (
        NAME_005,
        0,
        "A parameter is not one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_parameter",
    ),
    (
        NAME_005,
        0,
        "A variable is not one letter.",
        NAMES_OF_TWO_LETTERS,
        A_VARIABLE,
    ),
    (
        NAME_005,
        0,
        "A function is not named with one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_function",
    ),
    (
        NAME_005,
        0,
        "A class is not named with one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_class",
    ),
    (
        NAME_005,
        0,
        "`l` is never used.",
        LOOP_COUNTERS,
        "the_letter_l",
    ),
    (
        NAME_005,
        0,
        "A loop counter is `i`, `j` or `k`.",
        LOOP_COUNTERS,
        "a_loop_counter_of_another_letter",
    ),
    (
        NAME_005,
        0,
        (
            "A comprehension variable of one letter is `i`, `j` or "
            "`k`."
        ),
        LOOP_COUNTERS,
        "a_comprehension_variable",
    ),
    (
        NAME_005,
        0,
        "`e` is allowed in `except ... as e`.",
        AN_EXCEPT_NAME,
        "an_except_name_of_another_letter",
    ),
    (
        NAME_005,
        0,
        "`e` is not allowed as a variable.",
        AN_EXCEPT_NAME,
        "e_as_a_variable",
    ),
    (
        NAME_005,
        0,
        "`i` is not allowed in `except`.",
        AN_EXCEPT_NAME,
        "i_as_an_except_name",
    ),
    (
        NAME_005,
        0,
        "`f` is allowed in `with ... as f`.",
        "a_with_name",
        "a_with_name_of_another_letter",
    ),
    (
        NAME_005,
        0,
        "`f` is not allowed as a variable.",
        "a_with_name",
        "f_as_a_variable",
    ),
    (
        NAME_005,
        0,
        "`i` is not allowed as a variable.",
        LOOP_COUNTERS,
        "i_as_a_variable",
    ),
    (
        NAME_005,
        0,
        "`j` is not allowed as a parameter.",
        LOOP_COUNTERS,
        "j_as_a_parameter",
    ),
    (
        NAME_005,
        0,
        "The underscore is allowed.",
        "the_underscore",
        A_VARIABLE,
    ),
    (
        NAME_005,
        0,
        "A single capital letter is allowed as a type variable.",
        TYPE_VARIABLES,
        "a_single_capital_that_is_not_a_type_variable",
    ),
    (
        NAME_005,
        0,
        "`O` is never used, even as a type variable.",
        TYPE_VARIABLES,
        "an_upper_o_type_variable",
    ),
    (
        NAME_005,
        0,
        "`I` is never used, even as a type variable.",
        TYPE_VARIABLES,
        "an_upper_i_type_variable",
    ),
    (
        NAME_005,
        0,
        "A capital loop counter is not allowed.",
        LOOP_COUNTERS,
        "an_upper_l_loop_counter",
    ),
    (
        NAME_005,
        0,
        "A lambda parameter is not one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_lambda_parameter",
    ),
    (
        NAME_005,
        0,
        "A keyword-only parameter is not one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_keyword_only_parameter",
    ),
    (
        NAME_005,
        0,
        "A `*args` name is not one letter.",
        NAMES_OF_TWO_LETTERS,
        "a_vararg",
    ),
    (
        NAME_005,
        0,
        "An annotated variable is not one letter.",
        NAMES_OF_TWO_LETTERS,
        "an_annotated_variable",
    ),
    (
        NAME_005,
        0,
        "An attribute is not a name that this rule judges.",
        "an_attribute",
        A_VARIABLE,
    ),
    (
        NAME_005,
        0,
        "A keyword argument is not a name that this rule judges.",
        "a_keyword_argument",
        "a_parameter",
    ),
    (
        NAME_005,
        0,
        "An import alias is not judged here.",
        "an_import_alias",
        A_VARIABLE,
    ),
]
