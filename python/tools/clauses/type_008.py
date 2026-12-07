# python-kind: library
"""The clauses of TYPE-008, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_008 = "TYPE-008"
OPTIONAL_WITH_NONE = "optional_with_none"
AN_IMPLICIT_OPTIONAL = "an_implicit_optional"

CLAUSES = [
    (
        TYPE_008,
        0,
        "A parameter that defaults to `None` lists `None`.",
        OPTIONAL_WITH_NONE,
        AN_IMPLICIT_OPTIONAL,
    ),
    (
        TYPE_008,
        0,
        "A keyword-only parameter lists `None`.",
        "keyword_only_optional",
        "a_keyword_only_parameter",
    ),
    (
        TYPE_008,
        0,
        "A method parameter lists `None`.",
        OPTIONAL_WITH_NONE,
        "a_method",
    ),
    (
        TYPE_008,
        0,
        "A private function is judged too.",
        OPTIONAL_WITH_NONE,
        "a_private_function",
    ),
    (
        TYPE_008,
        0,
        "A generic lists `None` too.",
        "a_generic_that_lists_none",
        "a_generic",
    ),
    (
        TYPE_008,
        0,
        "An async function is judged too.",
        OPTIONAL_WITH_NONE,
        "an_async_function",
    ),
    (
        TYPE_008,
        0,
        "A positional-only parameter lists `None`.",
        OPTIONAL_WITH_NONE,
        "a_positional_only_parameter",
    ),
    (
        TYPE_008,
        0,
        "The second parameter is judged on its own.",
        OPTIONAL_WITH_NONE,
        "the_second_parameter",
    ),
    (
        TYPE_008,
        0,
        "A default that is not `None` is not judged.",
        "no_none_default",
        AN_IMPLICIT_OPTIONAL,
    ),
    (
        TYPE_008,
        0,
        "A parameter with no annotation is judged by TYPE-001.",
        "an_unannotated_none_default",
        AN_IMPLICIT_OPTIONAL,
    ),
    (
        TYPE_008,
        0,
        "`None` itself as the annotation is allowed.",
        "a_none_annotation",
        AN_IMPLICIT_OPTIONAL,
    ),
]
