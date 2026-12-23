# python-kind: library
"""The clauses of STRUCT-011, one for each statement.

Five points have no clause yet, because their reading is open: a
constructor or an initialiser block between overloads, constructors
that share the class name, the methods of an interface, an enum or a
record, and an overload that is separated more than once.
"""

__all__ = ["CLAUSES"]

STRUCT_011 = "STRUCT-011"
OVERLOADS_TOGETHER = "overloads_together"
METHOD_BETWEEN = "method_between"

CLAUSES = [
    (
        STRUCT_011,
        0,
        "Overloads declared next to each other are in order.",
        OVERLOADS_TOGETHER,
        METHOD_BETWEEN,
    ),
    (
        STRUCT_011,
        0,
        (
            "A method with another name between two overloads fails, "
            "at the name token of the second overload."
        ),
        OVERLOADS_TOGETHER,
        METHOD_BETWEEN,
    ),
    (
        STRUCT_011,
        0,
        "A field between two overloads fails.",
        OVERLOADS_TOGETHER,
        "field_between",
    ),
    (
        STRUCT_011,
        0,
        "A nested type between two overloads fails.",
        OVERLOADS_TOGETHER,
        "nested_class_between",
    ),
    (
        STRUCT_011,
        0,
        (
            "An overload that follows a separated one, and is next "
            "to it, adds no finding."
        ),
        OVERLOADS_TOGETHER,
        "separated_overload_one_finding",
    ),
    (
        STRUCT_011,
        0,
        "A comment or a blank line between overloads is no member.",
        "comments_between",
        METHOD_BETWEEN,
    ),
    (
        STRUCT_011,
        0,
        "Names that differ in letter case are different names.",
        "case_differs",
        METHOD_BETWEEN,
    ),
    (
        STRUCT_011,
        0,
        (
            "A method of a nested class that has the same name is of "
            "another class."
        ),
        "same_name_in_two_classes",
        "nested_class_between",
    ),
    (
        STRUCT_011,
        0,
        "A file with no valid kind line is judged too.",
        OVERLOADS_TOGETHER,
        "no_kind_line_method_between",
    ),
    (
        STRUCT_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        METHOD_BETWEEN,
    ),
]
