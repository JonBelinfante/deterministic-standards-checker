# python-kind: library
"""The clauses of CLS-002, one for each statement.

A class declaration that has more than 10 instance fields is a finding,
at the name token of the class, once for each class (the standard's
table has the row for CLS-002). Only a class declaration is judged: an
enum, a record, an interface and an annotation type are not. The rule
is judged in files of kind application and library only.

The text says (amended 28 December 2026): each declarator is one field,
so `int a, b;` is two fields; and a nested class is judged on its own
fields, which are not added to those of the class that holds it.

Open points, not sampled: an anonymous class, which has no name token;
a local class.
"""

__all__ = ["CLAUSES"]

CLS_002 = "CLS-002"
TEN = "ten_fields"
ELEVEN = "eleven_fields"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CLS_002,
        0,
        (
            "A class with 10 instance fields passes; one with 11 fails, "
            "at the name token of the class."
        ),
        TEN,
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "Once per class: a class with 15 fields is one finding, not "
            "one for each field over the limit."
        ),
        TEN,
        "fifteen_fields",
    ),
    (
        CLS_002,
        0,
        (
            "Each variable of a declaration is a field: 10 variables in "
            "4 declarations pass, and 11 variables in 10 declarations "
            "fail."
        ),
        "declarators_ten",
        "declarators_eleven",
    ),
    (
        CLS_002,
        0,
        "A static field is not an instance field and is not counted.",
        "static_not_counted",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "A `final` field and a field of any visibility is an "
            "instance field and is counted."
        ),
        TEN,
        "final_fields_counted",
    ),
    (
        CLS_002,
        0,
        (
            "A local variable and a parameter are not fields and are "
            "not counted."
        ),
        "locals_not_fields",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        "An enum is not judged, whatever its fields.",
        "enum_eleven_fields",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        "A record is not judged, whatever its components.",
        "record_eleven_components",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        "An interface is not judged, whatever its constants.",
        "interface_eleven_constants",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        "An annotation type is not judged, whatever its constants.",
        "annotation_eleven_constants",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "The fields of a nested class are not added to those of "
            "the class that holds it."
        ),
        "nested_separate",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "A nested class is judged on its own fields, and the "
            "finding is at its own name token."
        ),
        TEN,
        "nested_class_over",
    ),
    (
        CLS_002,
        0,
        "Once per fault: each class over the limit is a finding.",
        TEN,
        "two_classes",
    ),
    (
        CLS_002,
        0,
        (
            "An annotation or a modifier before the class does not "
            "move the finding from the name token."
        ),
        TEN,
        "annotated_class",
    ),
    (
        CLS_002,
        0,
        "A file of kind application is judged.",
        TEN,
        "application_kind",
    ),
    (
        CLS_002,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        ELEVEN,
    ),
    (
        CLS_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        ELEVEN,
    ),
]
