# python-kind: library
"""The clauses of STRUCT-007, one for each statement.

The exemption of `package-info.java` depends on the file name, so its
sample is judged under that path (`paths.json`). Its fail partner has
the same text and is judged under its own name. The samples of a file
in a folder, and of a name that only ends in `package-info.java`, are
judged under paths from `paths.json` too.
"""

__all__ = ["CLAUSES"]

STRUCT_007 = "STRUCT-007"
ONE_CLASS = "one_class"
TWO_CLASSES = "two_classes"
PACKAGE_INFO_IN_FOLDER = "package_info_in_folder"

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
        "package_info",
        "kind_line_and_package_only",
    ),
    (
        STRUCT_007,
        0,
        (
            "A file with no top-level type fails, at line 1 column 1: "
            "a kind line and a package only."
        ),
        ONE_CLASS,
        "kind_line_and_package_only",
    ),
    (
        STRUCT_007,
        0,
        "A file with no top-level type fails, at line 1 column 1: empty.",
        ONE_CLASS,
        "empty_file",
    ),
    (
        STRUCT_007,
        0,
        (
            "Once per fault: with three top-level types, the second "
            "and the third each fail, at their name tokens."
        ),
        ONE_CLASS,
        "three_classes",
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
    (
        STRUCT_007,
        0,
        (
            "The exemption is judged on the file's own name, the last "
            "part of its path: `a/b/package-info.java` is exempt, and "
            "`my-package-info.java` is another name and fails, at line "
            "1 column 1."
        ),
        PACKAGE_INFO_IN_FOLDER,
        "my_package_info",
    ),
    (
        STRUCT_007,
        0,
        (
            "A name in a folder that only ends in `package-info.java`, "
            "`b/xpackage-info.java`, is not exempt: it fails, at line 1 "
            "column 1."
        ),
        PACKAGE_INFO_IN_FOLDER,
        "xpackage_info_in_folder",
    ),
]
