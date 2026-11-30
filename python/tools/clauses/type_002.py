# python-kind: library
"""The clauses of TYPE-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-002",
        0,
        "A public function has a return annotation.",
        "annotated_returns",
        "no_return_annotation",
    ),
    (
        "TYPE-002",
        0,
        "A public method has a return annotation.",
        "annotated_returns",
        "a_method_without_one",
    ),
    (
        "TYPE-002",
        0,
        "`__init__` of a public class has `-> None`.",
        "annotated_returns",
        "an_init_without_none",
    ),
    (
        "TYPE-002",
        0,
        "An async function has a return annotation.",
        "annotated_returns",
        "an_async_function",
    ),
    (
        "TYPE-002",
        0,
        "A property has a return annotation.",
        "annotated_returns",
        "a_property",
    ),
    (
        "TYPE-002",
        0,
        "A class method has a return annotation.",
        "annotated_returns",
        "a_class_method",
    ),
    (
        "TYPE-002",
        0,
        "A private function is not judged.",
        "a_private_function",
        "no_return_annotation",
    ),
    (
        "TYPE-002",
        0,
        "A private method and a dunder method are not judged.",
        "a_private_method",
        "a_method_without_one",
    ),
    (
        "TYPE-002",
        0,
        "A function inside a function is not judged.",
        "a_function_inside_a_function",
        "no_return_annotation",
    ),
    (
        "TYPE-002",
        0,
        "A test is exempt.",
        "a_test_is_exempt",
        "no_return_annotation",
    ),
]
