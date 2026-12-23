# python-kind: library
"""The clauses of STRUCT-007, one for each statement.

A file with no top-level type, other than `package-info.java`, has no
clause yet, because the line and column of its finding are open. So
the exemption of `package-info.java` is paired with a fail sample of
another fault; its own fail sample waits for that reading. A file with
three or more top-level types has none either.
"""

__all__ = ["CLAUSES"]

STRUCT_007 = "STRUCT-007"
ONE_CLASS = "one_class"
TWO_CLASSES = "two_classes"

CLAUSES = [
    (
        STRUCT_007,
        0,
        "A file declares one top-level class.",
        ONE_CLASS,
        TWO_CLASSES,
    ),
    (
        STRUCT_007,
        0,
        "A file may declare one top-level interface.",
        "one_interface",
        "class_and_interface",
    ),
    (
        STRUCT_007,
        0,
        "A file may declare one top-level enum.",
        "one_enum",
        "class_and_enum",
    ),
    (
        STRUCT_007,
        0,
        "A file may declare one top-level record.",
        "one_record",
        "class_and_record",
    ),
    (
        STRUCT_007,
        0,
        "A file may declare one top-level annotation type.",
        "one_annotation",
        "class_and_annotation",
    ),
    (
        STRUCT_007,
        0,
        (
            "A second top-level class fails, at the name token of "
            "the second type."
        ),
        ONE_CLASS,
        TWO_CLASSES,
    ),
    (
        STRUCT_007,
        0,
        "A second top-level interface fails, at its name token.",
        "one_interface",
        "class_and_interface",
    ),
    (
        STRUCT_007,
        0,
        "A second top-level enum fails, at its name token.",
        "one_enum",
        "class_and_enum",
    ),
    (
        STRUCT_007,
        0,
        "A second top-level record fails, at its name token.",
        "one_record",
        "class_and_record",
    ),
    (
        STRUCT_007,
        0,
        "A second top-level annotation type fails, at its name token.",
        "one_annotation",
        "class_and_annotation",
    ),
    (
        STRUCT_007,
        0,
        (
            "The convention holds for types that are not public: the "
            "language does not need it, the standard does."
        ),
        ONE_CLASS,
        "two_package_private_types",
    ),
    (
        STRUCT_007,
        0,
        (
            "A nested, local or anonymous type is not a top-level "
            "type."
        ),
        "nested_types",
        TWO_CLASSES,
    ),
    (
        STRUCT_007,
        0,
        "A stray `;` after the type is not a type.",
        "stray_semicolon",
        TWO_CLASSES,
    ),
    (
        STRUCT_007,
        0,
        "A file named `package-info.java`, with no type, is exempt.",
        "package-info",
        TWO_CLASSES,
    ),
    (
        STRUCT_007,
        0,
        "A test with two top-level types fails.",
        ONE_CLASS,
        "test_two_classes",
    ),
    (
        STRUCT_007,
        0,
        "A file with no valid kind line is judged too.",
        ONE_CLASS,
        "no_kind_line_two_classes",
    ),
    (
        STRUCT_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TWO_CLASSES,
    ),
]
