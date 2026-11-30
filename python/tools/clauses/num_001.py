# python-kind: library
"""The clauses of NUM-001, one for each statement."""

__all__ = ["CLAUSES"]

NUM_001 = "NUM-001"
A_MODULE_CONSTANT = "a_module_constant"
A_NUMBER_IN_CODE = "a_number_in_code"
A_LOWER_CASE_NAME = "a_lower_case_name"
PLAIN_NUMBERS = "plain_numbers"
A_KEYWORD_ARGUMENT = "a_keyword_argument"
A_SLICE_BOUND = "a_slice_bound"
AN_ORDINARY_CLASS = "an_ordinary_class"

CLAUSES = [
    (
        NUM_001,
        0,
        "A number in a module-level constant is allowed.",
        A_MODULE_CONSTANT,
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "Arithmetic in a constant is allowed.",
        "arithmetic_in_a_constant",
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "A constant with an annotation is allowed.",
        "a_constant_with_an_annotation",
        A_LOWER_CASE_NAME,
    ),
    (
        NUM_001,
        0,
        "A constant with two names is allowed.",
        "a_constant_with_two_names",
        A_LOWER_CASE_NAME,
    ),
    (
        NUM_001,
        0,
        "The numbers 0, 1, -1 and 2 are allowed.",
        PLAIN_NUMBERS,
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "A float that equals one of them is allowed.",
        "a_float_that_equals_a_plain_number",
        "a_float",
    ),
    (
        NUM_001,
        0,
        "A boolean is not a number.",
        "a_boolean",
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "A parameter default is allowed.",
        "a_parameter_default",
        A_KEYWORD_ARGUMENT,
    ),
    (
        NUM_001,
        0,
        "A default of a lambda is allowed.",
        "a_default_of_a_lambda",
        A_KEYWORD_ARGUMENT,
    ),
    (
        NUM_001,
        0,
        "A default of an async function is allowed.",
        "a_default_of_an_async_function",
        A_KEYWORD_ARGUMENT,
    ),
    (
        NUM_001,
        0,
        "A slice bound is allowed.",
        A_SLICE_BOUND,
        "an_index",
    ),
    (
        NUM_001,
        0,
        "An `Enum` field is allowed.",
        "an_enum_field",
        AN_ORDINARY_CLASS,
    ),
    (
        NUM_001,
        0,
        "A field of a qualified `Enum` is allowed.",
        "a_qualified_enum_field",
        AN_ORDINARY_CLASS,
    ),
    (
        NUM_001,
        0,
        "A `NamedTuple` field is allowed.",
        "a_named_tuple_field",
        AN_ORDINARY_CLASS,
    ),
    (
        NUM_001,
        0,
        "A test file is not judged.",
        "a_test_file",
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "A number in code fails.",
        A_MODULE_CONSTANT,
        A_NUMBER_IN_CODE,
    ),
    (
        NUM_001,
        0,
        "A float fails.",
        A_MODULE_CONSTANT,
        "a_float",
    ),
    (
        NUM_001,
        0,
        "A complex number fails.",
        A_MODULE_CONSTANT,
        "a_complex_number",
    ),
    (
        NUM_001,
        0,
        "A negative number other than -1 fails.",
        PLAIN_NUMBERS,
        "a_negative_number",
    ),
    (
        NUM_001,
        0,
        "-2 fails.",
        PLAIN_NUMBERS,
        "minus_two",
    ),
    (
        NUM_001,
        0,
        "A constant inside a function fails.",
        A_MODULE_CONSTANT,
        "a_local_constant",
    ),
    (
        NUM_001,
        0,
        "A lower-case name at module level fails.",
        A_MODULE_CONSTANT,
        A_LOWER_CASE_NAME,
    ),
    (
        NUM_001,
        0,
        "A constant in a class that is not an `Enum` fails.",
        A_MODULE_CONSTANT,
        "a_class_constant",
    ),
    (
        NUM_001,
        0,
        "An index fails.",
        A_SLICE_BOUND,
        "an_index",
    ),
    (
        NUM_001,
        0,
        "Arithmetic in a slice bound fails.",
        A_SLICE_BOUND,
        "a_slice_with_arithmetic",
    ),
    (
        NUM_001,
        0,
        "A number as an argument fails.",
        A_MODULE_CONSTANT,
        "an_argument",
    ),
    (
        NUM_001,
        0,
        "A number as a keyword argument fails.",
        A_MODULE_CONSTANT,
        A_KEYWORD_ARGUMENT,
    ),
    (
        NUM_001,
        0,
        "An augmented assignment fails.",
        A_MODULE_CONSTANT,
        "an_augmented_constant",
    ),
    (
        NUM_001,
        0,
        "A constant in a branch fails.",
        A_MODULE_CONSTANT,
        "a_constant_in_a_branch",
    ),
    (
        NUM_001,
        0,
        "A method of an `Enum` fails.",
        "an_enum_field",
        "a_value_of_an_enum_method",
    ),
    (
        NUM_001,
        0,
        "Each number is reported.",
        A_MODULE_CONSTANT,
        "two_numbers",
    ),
]
