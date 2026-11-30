# python-kind: library
"""The clauses of NAME-007, one for each statement."""

__all__ = ["CLAUSES"]

NAME_007 = "NAME-007"
TEST_FUNCTIONS = "test_functions"
CHECKS = "checks"
TEST_FUNCTION_NOT_NAMED_TEST = "test_function_not_named_test"
TEST_METHODS = "test_methods"

CLAUSES = [
    (
        NAME_007,
        0,
        "A test file is named `test_*.py`.",
        TEST_FUNCTIONS,
        CHECKS,
    ),
    (
        NAME_007,
        0,
        "A function that asserts is named `test_...`.",
        TEST_FUNCTIONS,
        TEST_FUNCTION_NOT_NAMED_TEST,
    ),
    (
        NAME_007,
        0,
        (
            "A function that asserts is not named `test` and a "
            "capital."
        ),
        TEST_FUNCTIONS,
        "test_function_named_testone",
    ),
    (
        NAME_007,
        0,
        "A method that asserts is named `test_...`.",
        TEST_METHODS,
        "test_method_not_named_test",
    ),
    (
        NAME_007,
        0,
        "A function that uses `pytest.raises` is a test.",
        TEST_FUNCTIONS,
        "test_function_with_pytest_raises",
    ),
    (
        NAME_007,
        0,
        "A method that calls `self.fail` is a test.",
        TEST_METHODS,
        "test_helper_that_fails",
    ),
    (
        NAME_007,
        0,
        "An async function that asserts is a test.",
        TEST_FUNCTIONS,
        "test_async_function_not_named_test",
    ),
    (
        NAME_007,
        0,
        "A private helper may assert.",
        "test_private_helper_that_asserts",
        TEST_FUNCTION_NOT_NAMED_TEST,
    ),
    (
        NAME_007,
        0,
        "A helper that checks nothing is not a test.",
        "test_helper_with_no_assert",
        TEST_FUNCTION_NOT_NAMED_TEST,
    ),
    (
        NAME_007,
        0,
        "A function inside a test is not judged.",
        "test_nested_helper_that_asserts",
        TEST_FUNCTION_NOT_NAMED_TEST,
    ),
    (
        NAME_007,
        0,
        "The hooks of `unittest` are not tests.",
        TEST_METHODS,
        "test_method_not_named_test",
    ),
    (
        NAME_007,
        0,
        "`conftest.py` is a name that pytest reads.",
        "conftest",
        CHECKS,
    ),
    (
        NAME_007,
        0,
        "`__init__.py` may be in a test folder.",
        "__init__",
        CHECKS,
    ),
    (
        NAME_007,
        0,
        "Every function is reported.",
        TEST_FUNCTIONS,
        "test_every_function_is_reported",
    ),
    (
        NAME_007,
        0,
        "The file name and a function are both reported.",
        TEST_FUNCTIONS,
        "name_and_function",
    ),
    (
        NAME_007,
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        TEST_FUNCTION_NOT_NAMED_TEST,
    ),
]
