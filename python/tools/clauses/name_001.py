# python-kind: library
"""The clauses of NAME-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-001",
        0,
        "A function is in snake case.",
        "snake_case_names",
        "a_camel_case_function",
    ),
    (
        "NAME-001",
        0,
        "A method is in snake case.",
        "snake_case_names",
        "a_camel_case_method",
    ),
    (
        "NAME-001",
        0,
        "A parameter is in snake case.",
        "snake_case_names",
        "a_camel_case_parameter",
    ),
    (
        "NAME-001",
        0,
        "A function is not in Pascal case.",
        "snake_case_names",
        "a_pascal_case_function",
    ),
    (
        "NAME-001",
        0,
        "A function is not in capitals.",
        "snake_case_names",
        "an_upper_case_function",
    ),
    (
        "NAME-001",
        0,
        "A local variable is in snake case.",
        "snake_case_names",
        "a_camel_case_local_variable",
    ),
    (
        "NAME-001",
        0,
        "A local variable is not in capitals.",
        "snake_case_names",
        "an_upper_case_local_variable",
    ),
    (
        "NAME-001",
        0,
        "A module variable is in snake case.",
        "a_module_variable_in_snake_case",
        "a_camel_case_module_variable",
    ),
    (
        "NAME-001",
        0,
        "A loop variable is in snake case.",
        "loop_and_with_names",
        "a_camel_case_loop_variable",
    ),
    (
        "NAME-001",
        0,
        "A `with` name is in snake case.",
        "loop_and_with_names",
        "a_camel_case_with_target",
    ),
    (
        "NAME-001",
        0,
        "An `except` name is in snake case.",
        "loop_and_with_names",
        "a_camel_case_exception_name",
    ),
    (
        "NAME-001",
        0,
        "A lambda parameter is in snake case.",
        "snake_case_names",
        "a_camel_case_lambda_parameter",
    ),
    (
        "NAME-001",
        0,
        "A keyword-only parameter is in snake case.",
        "snake_case_names",
        "a_camel_case_keyword_only_parameter",
    ),
    (
        "NAME-001",
        0,
        "A `*args` name is in snake case.",
        "snake_case_names",
        "a_camel_case_vararg",
    ),
    (
        "NAME-001",
        0,
        "A `**kwargs` name is in snake case.",
        "snake_case_names",
        "a_camel_case_keyword_arguments",
    ),
    (
        "NAME-001",
        0,
        "A comprehension variable is in snake case.",
        "loop_and_with_names",
        "a_camel_case_comprehension_variable",
    ),
    (
        "NAME-001",
        0,
        "A walrus name is in snake case.",
        "snake_case_names",
        "a_camel_case_walrus",
    ),
    (
        "NAME-001",
        0,
        "An unpacked name is in snake case.",
        "snake_case_names",
        "a_camel_case_unpacked_name",
    ),
    (
        "NAME-001",
        0,
        "An annotated name is in snake case.",
        "snake_case_names",
        "a_camel_case_annotated_name",
    ),
    (
        "NAME-001",
        0,
        "A name captured by a pattern is in snake case.",
        "snake_case_names",
        "a_camel_case_capture",
    ),
    (
        "NAME-001",
        0,
        (
            "A private name starts with one underscore and is in "
            "snake case."
        ),
        "private_names",
        "a_camel_case_function",
    ),
    (
        "NAME-001",
        0,
        "A dunder method is allowed.",
        "dunder_methods",
        "a_camel_case_method",
    ),
    (
        "NAME-001",
        0,
        "A dunder assignment is allowed.",
        "a_dunder_assignment",
        "a_camel_case_module_variable",
    ),
    (
        "NAME-001",
        0,
        (
            "A constant in capitals, at module or class level, is "
            "allowed."
        ),
        "constants_in_capitals",
        "an_upper_case_local_variable",
    ),
    (
        "NAME-001",
        0,
        "A name made by `TypeVar` and the like is in Pascal case.",
        "type_names_made_by_calls",
        "a_camel_case_module_variable",
    ),
    (
        "NAME-001",
        0,
        (
            "A name with a double underscore inside is not snake "
            "case."
        ),
        "snake_case_names",
        "a_double_underscore_inside_a_name",
    ),
    (
        "NAME-001",
        0,
        "A mangled name is judged by NAME-011.",
        "a_mangled_name_is_name_011",
        "a_camel_case_method",
    ),
    (
        "NAME-001",
        0,
        "A test may define the hooks of `unittest`.",
        "unittest_hooks_in_a_test",
        "a_hook_name_outside_a_test",
    ),
    (
        "NAME-001",
        0,
        "A script may not define them.",
        "unittest_hooks_in_a_test",
        "a_hook_name_in_a_script",
    ),
    (
        "NAME-001",
        0,
        "A test function is in snake case.",
        "unittest_hooks_in_a_test",
        "a_camel_case_test_function",
    ),
]
