# python-kind: library
"""The clauses of TYPE-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-008",
        0,
        "A parameter that defaults to `None` lists `None`.",
        "optional_with_none",
        "an_implicit_optional",
    ),
    (
        "TYPE-008",
        0,
        "A keyword-only parameter lists `None`.",
        "keyword_only_optional",
        "a_keyword_only_parameter",
    ),
    (
        "TYPE-008",
        0,
        "A method parameter lists `None`.",
        "optional_with_none",
        "a_method",
    ),
    (
        "TYPE-008",
        0,
        "A private function is judged too.",
        "optional_with_none",
        "a_private_function",
    ),
    (
        "TYPE-008",
        0,
        "A generic lists `None` too.",
        "a_generic_that_lists_none",
        "a_generic",
    ),
    (
        "TYPE-008",
        0,
        "An async function is judged too.",
        "optional_with_none",
        "an_async_function",
    ),
    (
        "TYPE-008",
        0,
        "A positional-only parameter lists `None`.",
        "optional_with_none",
        "a_positional_only_parameter",
    ),
    (
        "TYPE-008",
        0,
        "The second parameter is judged on its own.",
        "optional_with_none",
        "the_second_parameter",
    ),
    (
        "TYPE-008",
        0,
        "A default that is not `None` is not judged.",
        "no_none_default",
        "an_implicit_optional",
    ),
    (
        "TYPE-008",
        0,
        "A parameter with no annotation is judged by TYPE-001.",
        "an_unannotated_none_default",
        "an_implicit_optional",
    ),
    (
        "TYPE-008",
        0,
        "`None` itself as the annotation is allowed.",
        "a_none_annotation",
        "an_implicit_optional",
    ),
]
