# python-kind: library
"""The clauses of NAME-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-007",
        0,
        "A test file is named `test_*.py`.",
        "test_functions",
        "checks",
    ),
    (
        "NAME-007",
        0,
        "A function that asserts is named `test_...`.",
        "test_functions",
        "test_function_not_named_test",
    ),
    (
        "NAME-007",
        0,
        (
            "A function that asserts is not named `test` and a "
            "capital."
        ),
        "test_functions",
        "test_function_named_testone",
    ),
    (
        "NAME-007",
        0,
        "A method that asserts is named `test_...`.",
        "test_methods",
        "test_method_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "A function that uses `pytest.raises` is a test.",
        "test_functions",
        "test_function_with_pytest_raises",
    ),
    (
        "NAME-007",
        0,
        "A method that calls `self.fail` is a test.",
        "test_methods",
        "test_helper_that_fails",
    ),
    (
        "NAME-007",
        0,
        "An async function that asserts is a test.",
        "test_functions",
        "test_async_function_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "A private helper may assert.",
        "test_private_helper_that_asserts",
        "test_function_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "A helper that checks nothing is not a test.",
        "test_helper_with_no_assert",
        "test_function_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "A function inside a test is not judged.",
        "test_nested_helper_that_asserts",
        "test_function_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "The hooks of `unittest` are not tests.",
        "test_methods",
        "test_method_not_named_test",
    ),
    (
        "NAME-007",
        0,
        "`conftest.py` is a name that pytest reads.",
        "conftest",
        "checks",
    ),
    (
        "NAME-007",
        0,
        "`__init__.py` may be in a test folder.",
        "__init__",
        "checks",
    ),
    (
        "NAME-007",
        0,
        "Every function is reported.",
        "test_functions",
        "test_every_function_is_reported",
    ),
    (
        "NAME-007",
        0,
        "The file name and a function are both reported.",
        "test_functions",
        "name_and_function",
    ),
    (
        "NAME-007",
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        "test_function_not_named_test",
    ),
]
