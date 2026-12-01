# python-kind: library
"""The clauses of RE-003, one for each statement."""

__all__ = ["CLAUSES"]

RE_003 = "RE-003"
COMPILED_AT_MODULE_LEVEL = "compiled_at_module_level"
A_COMPILE_IN_A_FUNCTION = "a_compile_in_a_function"
A_MATCH_IN_A_FUNCTION = "a_match_in_a_function"
A_TEST_OF_A_PATTERN_IN_A_FUNCTION = "a_test_of_a_pattern_in_a_function"

CLAUSES = [
    (
        RE_003,
        0,
        "A pattern compiled at module level is allowed.",
        COMPILED_AT_MODULE_LEVEL,
        A_COMPILE_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A `match` at module level is allowed.",
        "a_match_at_module_level",
        A_MATCH_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A pattern compiled in a class body is allowed.",
        "compiled_in_a_class_body",
        A_COMPILE_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A method of a compiled pattern is allowed.",
        "a_method_of_a_compiled_pattern",
        A_MATCH_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A test is not judged.",
        "a_test",
        A_COMPILE_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A `match` in a function fails.",
        COMPILED_AT_MODULE_LEVEL,
        A_MATCH_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A `compile` in a function fails.",
        COMPILED_AT_MODULE_LEVEL,
        A_COMPILE_IN_A_FUNCTION,
    ),
    (
        RE_003,
        0,
        "A `sub` in a method fails.",
        COMPILED_AT_MODULE_LEVEL,
        "a_sub_in_a_method",
    ),
    (
        RE_003,
        0,
        "A `match` in a lambda fails.",
        COMPILED_AT_MODULE_LEVEL,
        "a_lambda",
    ),
    (
        RE_003,
        0,
        "A `search` in a nested function fails.",
        COMPILED_AT_MODULE_LEVEL,
        "a_nested_function",
    ),
    (
        RE_003,
        0,
        "A `split` in an async function fails.",
        COMPILED_AT_MODULE_LEVEL,
        "an_async_function",
    ),
    (
        RE_003,
        0,
        "An imported `match` in a function fails.",
        COMPILED_AT_MODULE_LEVEL,
        "an_imported_function",
    ),
    (
        RE_003,
        0,
        "A call in a `try` that catches `re.error` is not judged.",
        A_TEST_OF_A_PATTERN_IN_A_FUNCTION,
        "a_test_that_catches_another_error",
    ),
    (
        RE_003,
        0,
        "A handler for another error does not count.",
        A_TEST_OF_A_PATTERN_IN_A_FUNCTION,
        "a_test_that_catches_another_error",
    ),
    (
        RE_003,
        0,
        "A call after the `try` is judged.",
        A_TEST_OF_A_PATTERN_IN_A_FUNCTION,
        "a_call_after_the_try",
    ),
]
