# python-kind: library
"""The clauses of TEST-001, one for each statement."""

__all__ = ["CLAUSES"]

TEST_001 = "TEST-001"
A_CLASS_AND_MATCH = "a_class_and_match"
NO_MATCH = "no_match"
EXCEPTION = "exception"
AN_IMPORTED_RAISES = "an_imported_raises"

CLAUSES = [
    (
        TEST_001,
        0,
        "A class with `match=` is allowed.",
        A_CLASS_AND_MATCH,
        NO_MATCH,
    ),
    (
        TEST_001,
        0,
        "A tuple of classes with `match=` is allowed.",
        "a_tuple_and_match",
        "a_tuple_with_exception",
    ),
    (
        TEST_001,
        0,
        "Keywords that are passed on are allowed.",
        "hidden_keywords",
        NO_MATCH,
    ),
    (
        TEST_001,
        0,
        "A `raises` of another name is allowed.",
        "another_call",
        EXCEPTION,
    ),
    (
        TEST_001,
        0,
        "An imported `raises` with `match=` is allowed.",
        AN_IMPORTED_RAISES,
        AN_IMPORTED_RAISES,
    ),
    (
        TEST_001,
        0,
        "A library is not judged.",
        "a_library",
        EXCEPTION,
    ),
    (
        TEST_001,
        0,
        "`Exception` fails.",
        A_CLASS_AND_MATCH,
        EXCEPTION,
    ),
    (
        TEST_001,
        0,
        "`BaseException` fails.",
        A_CLASS_AND_MATCH,
        "base_exception",
    ),
    (
        TEST_001,
        0,
        "A call with no `match=` fails.",
        A_CLASS_AND_MATCH,
        NO_MATCH,
    ),
    (
        TEST_001,
        0,
        "A tuple with `Exception` fails.",
        A_CLASS_AND_MATCH,
        "a_tuple_with_exception",
    ),
    (
        TEST_001,
        0,
        "An imported `raises` with no `match=` fails.",
        A_CLASS_AND_MATCH,
        AN_IMPORTED_RAISES,
    ),
    (
        TEST_001,
        0,
        "Another keyword is not `match=`.",
        A_CLASS_AND_MATCH,
        "a_match_on_another_keyword",
    ),
]
