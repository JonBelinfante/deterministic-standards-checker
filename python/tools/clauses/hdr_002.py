# python-kind: library
"""The clauses of HDR-002, one for each statement."""

__all__ = ["CLAUSES"]

HDR_002 = "HDR-002"
LIBRARY_DOCSTRING_FIRST = "library_docstring_first"
NO_DOCSTRING = "no_docstring"

CLAUSES = [
    (
        HDR_002,
        0,
        "A library's first statement is a docstring.",
        LIBRARY_DOCSTRING_FIRST,
        NO_DOCSTRING,
    ),
    (
        HDR_002,
        0,
        "A script's first statement is a docstring.",
        "script_docstring_first",
        "script_with_no_docstring",
    ),
    (
        HDR_002,
        0,
        "A comment before the docstring is allowed.",
        "a_comment_before_the_docstring",
        NO_DOCSTRING,
    ),
    (
        HDR_002,
        0,
        "A docstring after code is not the module docstring.",
        LIBRARY_DOCSTRING_FIRST,
        "docstring_after_code",
    ),
    (
        HDR_002,
        0,
        "A library with no statement fails, at line 1.",
        LIBRARY_DOCSTRING_FIRST,
        "empty_library",
    ),
    (
        HDR_002,
        0,
        "An f-string is not a docstring.",
        LIBRARY_DOCSTRING_FIRST,
        "an_f_string_is_not_a_docstring",
    ),
    (
        HDR_002,
        0,
        "A bytes literal is not a docstring.",
        LIBRARY_DOCSTRING_FIRST,
        "bytes_are_not_a_docstring",
    ),
    (
        HDR_002,
        0,
        (
            "A docstring after a `__future__` import is not the "
            "docstring."
        ),
        LIBRARY_DOCSTRING_FIRST,
        "docstring_after_a_future_import",
    ),
    (
        HDR_002,
        0,
        "A test module is exempt.",
        "a_test_may_have_none",
        NO_DOCSTRING,
    ),
]
