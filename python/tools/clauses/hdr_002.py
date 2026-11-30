# python-kind: library
"""The clauses of HDR-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "HDR-002",
        0,
        "A library's first statement is a docstring.",
        "library_docstring_first",
        "no_docstring",
    ),
    (
        "HDR-002",
        0,
        "A script's first statement is a docstring.",
        "script_docstring_first",
        "script_with_no_docstring",
    ),
    (
        "HDR-002",
        0,
        "A comment before the docstring is allowed.",
        "a_comment_before_the_docstring",
        "no_docstring",
    ),
    (
        "HDR-002",
        0,
        "A docstring after code is not the module docstring.",
        "library_docstring_first",
        "docstring_after_code",
    ),
    (
        "HDR-002",
        0,
        "A library with no statement fails, at line 1.",
        "library_docstring_first",
        "empty_library",
    ),
    (
        "HDR-002",
        0,
        "An f-string is not a docstring.",
        "library_docstring_first",
        "an_f_string_is_not_a_docstring",
    ),
    (
        "HDR-002",
        0,
        "A bytes literal is not a docstring.",
        "library_docstring_first",
        "bytes_are_not_a_docstring",
    ),
    (
        "HDR-002",
        0,
        (
            "A docstring after a `__future__` import is not the "
            "docstring."
        ),
        "library_docstring_first",
        "docstring_after_a_future_import",
    ),
    (
        "HDR-002",
        0,
        "A test module is exempt.",
        "a_test_may_have_none",
        "no_docstring",
    ),
]
