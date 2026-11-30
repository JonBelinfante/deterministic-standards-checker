# python-kind: library
"""The clauses of TYPE-001, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_001 = "TYPE-001"
ALL_ANNOTATED = "all_annotated"
A_PARAMETER = "a_parameter"
SELF_AND_CLS_ARE_LEFT_OUT = "self_and_cls_are_left_out"
A_METHOD_PARAMETER = "a_method_parameter"

CLAUSES = [
    (
        TYPE_001,
        0,
        "A parameter is annotated.",
        ALL_ANNOTATED,
        A_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "Every parameter is annotated, not only the first.",
        ALL_ANNOTATED,
        "a_second_parameter",
    ),
    (
        TYPE_001,
        0,
        "A `*args` parameter is annotated.",
        ALL_ANNOTATED,
        "a_vararg",
    ),
    (
        TYPE_001,
        0,
        "A `**kwargs` parameter is annotated.",
        ALL_ANNOTATED,
        "a_keyword_arguments",
    ),
    (
        TYPE_001,
        0,
        "A keyword-only parameter is annotated.",
        ALL_ANNOTATED,
        "a_keyword_only_parameter",
    ),
    (
        TYPE_001,
        0,
        "A positional-only parameter is annotated.",
        ALL_ANNOTATED,
        "a_positional_only_parameter",
    ),
    (
        TYPE_001,
        0,
        "A method parameter is annotated.",
        SELF_AND_CLS_ARE_LEFT_OUT,
        A_METHOD_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "An `__init__` parameter is annotated.",
        SELF_AND_CLS_ARE_LEFT_OUT,
        "an_init_parameter",
    ),
    (
        TYPE_001,
        0,
        "A first `self` or `cls` is not annotated.",
        SELF_AND_CLS_ARE_LEFT_OUT,
        A_METHOD_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "A `self` that is not first is annotated.",
        ALL_ANNOTATED,
        "self_that_is_not_first",
    ),
    (
        TYPE_001,
        0,
        "An async function is judged too.",
        ALL_ANNOTATED,
        "an_async_function",
    ),
    (
        TYPE_001,
        0,
        "A private function is not judged.",
        "a_private_function",
        A_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "A method of a private class is not judged.",
        "a_private_class",
        A_METHOD_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "A function inside a function is not judged.",
        "a_function_inside_a_function",
        A_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "A function with no parameters has nothing to annotate.",
        "no_parameters",
        A_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "A test is exempt.",
        "a_test_is_exempt",
        A_PARAMETER,
    ),
    (
        TYPE_001,
        0,
        "Every parameter is reported.",
        ALL_ANNOTATED,
        "every_parameter_is_reported",
    ),
]
