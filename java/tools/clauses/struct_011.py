# python-kind: library
"""The clauses of STRUCT-011, one for each statement.

Each overload that is not next to the one before it is a finding, at
its name token. The rule applies to the body of any type: class,
interface, enum and record, an anonymous or local class, and the body
of an enum constant. Constructors are not overloads that must be
together.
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
        "A constructor between two overloads fails.",
        OVERLOADS_TOGETHER,
        "constructor_between",
    ),
    (
        STRUCT_011,
        0,
        "An initialiser block between two overloads fails.",
        OVERLOADS_TOGETHER,
        "initialiser_between",
    ),
    (
        STRUCT_011,
        0,
        "A static initialiser block between two overloads fails.",
        OVERLOADS_TOGETHER,
        "static_initialiser_between",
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
        (
            "Once per fault: each overload that is not next to the "
            "one before it fails, at its name token."
        ),
        OVERLOADS_TOGETHER,
        "separated_twice",
    ),
    (
        STRUCT_011,
        0,
        "Each name is judged on its own: two names give two findings.",
        OVERLOADS_TOGETHER,
        "two_names_interleaved",
    ),
    (
        STRUCT_011,
        0,
        "Constructors are not overloads that must be together.",
        "constructors_apart",
        "constructor_between",
    ),
    (
        STRUCT_011,
        0,
        "The rule applies to the body of an anonymous class.",
        "anonymous_class_together",
        "anonymous_class_between",
    ),
    (
        STRUCT_011,
        0,
        (
            "The rule applies to the body of an enum constant, as to "
            "an anonymous class."
        ),
        "enum_constant_body_together",
        "enum_constant_body_between",
    ),
    (
        STRUCT_011,
        0,
        "The rule applies to the body of a local class.",
        "local_class_together",
        "local_class_between",
    ),
    (
        STRUCT_011,
        0,
        "The rule applies to the body of an interface.",
        "interface_together",
        "interface_between",
    ),
    (
        STRUCT_011,
        0,
        "The rule applies to the body of an enum.",
        "enum_together",
        "enum_between",
    ),
    (
        STRUCT_011,
        0,
        "The rule applies to the body of a record.",
        "record_together",
        "record_between",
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
