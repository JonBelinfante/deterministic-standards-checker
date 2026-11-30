# python-kind: library
"""The clauses of DOC-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-001",
        0,
        "A public function has a docstring.",
        "documented",
        "a_function",
    ),
    (
        "DOC-001",
        0,
        "A public class has a docstring.",
        "documented",
        "a_class",
    ),
    (
        "DOC-001",
        0,
        "A public method has a docstring.",
        "documented",
        "a_method",
    ),
    (
        "DOC-001",
        0,
        "A public async function has a docstring.",
        "documented",
        "an_async_function",
    ),
    (
        "DOC-001",
        0,
        "A property has a docstring.",
        "documented",
        "a_property",
    ),
    (
        "DOC-001",
        0,
        "A method of a nested class has a docstring.",
        "documented",
        "a_method_of_a_nested_class",
    ),
    (
        "DOC-001",
        0,
        "A decorated function has a docstring.",
        "documented",
        "a_decorated_function",
    ),
    (
        "DOC-001",
        0,
        "A name that starts with an underscore needs none.",
        "private_names",
        "a_function",
    ),
    (
        "DOC-001",
        0,
        "A function inside a function needs none.",
        "a_function_inside_a_function",
        "a_function",
    ),
    (
        "DOC-001",
        0,
        "A method marked `override` needs none.",
        "override_methods",
        "a_method",
    ),
    (
        "DOC-001",
        0,
        "Only the name `override` exempts a method.",
        "override_methods",
        "an_override_that_is_not_the_name",
    ),
    (
        "DOC-001",
        0,
        "Every name without a docstring is reported.",
        "documented",
        "every_name_is_reported",
    ),
    (
        "DOC-001",
        0,
        "Tests, test classes and their hooks need none.",
        "tests_need_no_docstring",
        "a_helper_in_a_test",
    ),
    (
        "DOC-001",
        0,
        "A class in a test that is not a test class needs one.",
        "tests_need_no_docstring",
        "a_public_class_in_a_test_that_is_not_a_test_class",
    ),
]
