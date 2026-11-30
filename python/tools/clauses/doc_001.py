# python-kind: library
"""The clauses of DOC-001, one for each statement."""

__all__ = ["CLAUSES"]

DOC_001 = "DOC-001"
DOCUMENTED = "documented"
A_FUNCTION = "a_function"

CLAUSES = [
    (
        DOC_001,
        0,
        "A public function has a docstring.",
        DOCUMENTED,
        A_FUNCTION,
    ),
    (
        DOC_001,
        0,
        "A public class has a docstring.",
        DOCUMENTED,
        "a_class",
    ),
    (
        DOC_001,
        0,
        "A public method has a docstring.",
        DOCUMENTED,
        "a_method",
    ),
    (
        DOC_001,
        0,
        "A public async function has a docstring.",
        DOCUMENTED,
        "an_async_function",
    ),
    (
        DOC_001,
        0,
        "A property has a docstring.",
        DOCUMENTED,
        "a_property",
    ),
    (
        DOC_001,
        0,
        "A method of a nested class has a docstring.",
        DOCUMENTED,
        "a_method_of_a_nested_class",
    ),
    (
        DOC_001,
        0,
        "A decorated function has a docstring.",
        DOCUMENTED,
        "a_decorated_function",
    ),
    (
        DOC_001,
        0,
        "A name that starts with an underscore needs none.",
        "private_names",
        A_FUNCTION,
    ),
    (
        DOC_001,
        0,
        "A function inside a function needs none.",
        "a_function_inside_a_function",
        A_FUNCTION,
    ),
    (
        DOC_001,
        0,
        "A method marked `override` needs none.",
        "override_methods",
        "a_method",
    ),
    (
        DOC_001,
        0,
        "Only the name `override` exempts a method.",
        "override_methods",
        "an_override_that_is_not_the_name",
    ),
    (
        DOC_001,
        0,
        "Every name without a docstring is reported.",
        DOCUMENTED,
        "every_name_is_reported",
    ),
    (
        DOC_001,
        0,
        "Tests, test classes and their hooks need none.",
        "tests_need_no_docstring",
        "a_helper_in_a_test",
    ),
    (
        DOC_001,
        0,
        "A class in a test that is not a test class needs one.",
        "tests_need_no_docstring",
        "a_public_class_in_a_test_that_is_not_a_test_class",
    ),
]
