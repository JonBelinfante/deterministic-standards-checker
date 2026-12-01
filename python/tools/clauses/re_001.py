# python-kind: library
"""The clauses of RE-001, one for each statement."""

__all__ = ["CLAUSES"]

RE_001 = "RE-001"
A_LITERAL = "a_literal"
A_PARAMETER = "a_parameter"
A_TEST_OF_A_PATTERN = "a_test_of_a_pattern"
A_TEST_THAT_CATCHES_ANOTHER_ERROR = "a_test_that_catches_another_error"

CLAUSES = [
    (
        RE_001,
        0,
        "A literal is allowed.",
        A_LITERAL,
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A literal in a `match` is allowed.",
        "a_literal_in_a_match",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A module-level constant is allowed.",
        "a_module_constant",
        "a_name_set_to_a_value",
    ),
    (
        RE_001,
        0,
        "A bytes literal is allowed.",
        "a_bytes_literal",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A pattern given by keyword is allowed.",
        "a_keyword_pattern",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A call with no pattern is not judged.",
        "no_pattern",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A function that takes no pattern is not judged.",
        "a_function_not_judged",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A method of a compiled pattern is not judged.",
        "a_compiled_pattern_method",
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "A parameter fails.",
        A_LITERAL,
        A_PARAMETER,
    ),
    (
        RE_001,
        0,
        "An f-string fails.",
        A_LITERAL,
        "an_f_string",
    ),
    (
        RE_001,
        0,
        "A sum of strings fails.",
        A_LITERAL,
        "a_sum",
    ),
    (
        RE_001,
        0,
        "A call fails.",
        A_LITERAL,
        "a_call",
    ),
    (
        RE_001,
        0,
        "An attribute fails.",
        A_LITERAL,
        "an_attribute",
    ),
    (
        RE_001,
        0,
        "A constant set in a function fails.",
        A_LITERAL,
        "a_local_constant",
    ),
    (
        RE_001,
        0,
        "A name that is not a literal fails.",
        A_LITERAL,
        "a_name_set_to_a_value",
    ),
    (
        RE_001,
        0,
        "An imported function is judged.",
        A_LITERAL,
        "an_imported_function",
    ),
    (
        RE_001,
        0,
        "A call in a `try` that catches `re.error` is not judged.",
        A_TEST_OF_A_PATTERN,
        A_TEST_THAT_CATCHES_ANOTHER_ERROR,
    ),
    (
        RE_001,
        0,
        "A tuple of errors that holds `re.error` counts.",
        "a_test_with_a_tuple_of_errors",
        A_TEST_THAT_CATCHES_ANOTHER_ERROR,
    ),
    (
        RE_001,
        0,
        "An alias of `re` counts.",
        "a_test_through_an_alias",
        A_TEST_THAT_CATCHES_ANOTHER_ERROR,
    ),
    (
        RE_001,
        0,
        "A handler for another error does not count.",
        A_TEST_OF_A_PATTERN,
        A_TEST_THAT_CATCHES_ANOTHER_ERROR,
    ),
    (
        RE_001,
        0,
        "A `try` with no handler does not count.",
        A_TEST_OF_A_PATTERN,
        "a_try_with_no_handler",
    ),
    (
        RE_001,
        0,
        "A bare handler does not count.",
        A_TEST_OF_A_PATTERN,
        "a_bare_handler",
    ),
    (
        RE_001,
        0,
        "A call in the handler is judged.",
        A_TEST_OF_A_PATTERN,
        "a_call_in_the_handler",
    ),
    (
        RE_001,
        0,
        "A call after the `try` is judged.",
        A_TEST_OF_A_PATTERN,
        "a_call_after_the_try",
    ),
]
