# python-kind: library
"""The clauses of TYPE-002, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_002 = "TYPE-002"
ANNOTATED_RETURNS = "annotated_returns"
NO_RETURN_ANNOTATION = "no_return_annotation"

CLAUSES = [
    (
        TYPE_002,
        0,
        "A public function has a return annotation.",
        ANNOTATED_RETURNS,
        NO_RETURN_ANNOTATION,
    ),
    (
        TYPE_002,
        0,
        "A public method has a return annotation.",
        ANNOTATED_RETURNS,
        "a_method_without_one",
    ),
    (
        TYPE_002,
        0,
        "`__init__` of a public class has `-> None`.",
        ANNOTATED_RETURNS,
        "an_init_without_none",
    ),
    (
        TYPE_002,
        0,
        "An async function has a return annotation.",
        ANNOTATED_RETURNS,
        "an_async_function",
    ),
    (
        TYPE_002,
        0,
        "A property has a return annotation.",
        ANNOTATED_RETURNS,
        "a_property",
    ),
    (
        TYPE_002,
        0,
        "A class method has a return annotation.",
        ANNOTATED_RETURNS,
        "a_class_method",
    ),
    (
        TYPE_002,
        0,
        "A private function is not judged.",
        "a_private_function",
        NO_RETURN_ANNOTATION,
    ),
    (
        TYPE_002,
        0,
        "A private method and a dunder method are not judged.",
        "a_private_method",
        "a_method_without_one",
    ),
    (
        TYPE_002,
        0,
        "A function inside a function is not judged.",
        "a_function_inside_a_function",
        NO_RETURN_ANNOTATION,
    ),
    (
        TYPE_002,
        0,
        "A test is exempt.",
        "a_test_is_exempt",
        NO_RETURN_ANNOTATION,
    ),
]
