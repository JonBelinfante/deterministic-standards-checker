# python-kind: library
"""The clauses of CLS-008, one for each statement.

A class whose own `implements` clause names `Serializable` and that does
not declare a field `static final long serialVersionUID` is a finding,
at the name token of the class, once for each class (the standard's
table has the row for CLS-008; the count is the default, once per
fault). `Serializable` is a JDK name when the file imports
`java.io.Serializable` by name or writes it as `java.io.Serializable`
(Definitions, "JDK name"). The rule is judged in files of every kind.

The text names `static final long` and the name; it does not name a
visibility, so a field of any visibility is enough. A nested class and a
local class are classes and are judged on their own `implements` clause.
"""

__all__ = ["CLAUSES"]

CLS_008 = "CLS-008"
HAS_UID = "has_uid"
MISSING_UID = "missing_uid"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CLS_008,
        0,
        (
            "A class that implements an imported `Serializable` and "
            "declares the field passes; without it, it fails, at the "
            "name token of the class."
        ),
        HAS_UID,
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "`java.io.Serializable` written in full is the JDK name: "
            "judged in the same way."
        ),
        "qualified_has_uid",
        "qualified_missing_uid",
    ),
    (
        CLS_008,
        0,
        (
            "`Serializable` anywhere in the `implements` list counts, "
            "not only the first."
        ),
        "among_several_has_uid",
        "among_several_missing_uid",
    ),
    (
        CLS_008,
        0,
        (
            "A `Serializable` that is not imported is not a JDK name: "
            "not judged."
        ),
        "not_imported_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A wildcard import does not make `Serializable` a JDK "
            "name: not judged."
        ),
        "wildcard_import_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A `Serializable` imported from another package is not a "
            "JDK name: not judged."
        ),
        "other_package_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A `Serializable` declared in the file is not a JDK name: "
            "not judged."
        ),
        "declared_in_file_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        "The field may have any visibility: one with none is enough.",
        "uid_not_private",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        "A field that is `final` but not `static` does not count.",
        HAS_UID,
        "uid_not_static",
    ),
    (
        CLS_008,
        0,
        "A field that is `static` but not `final` does not count.",
        HAS_UID,
        "uid_not_final",
    ),
    (
        CLS_008,
        0,
        "A field of type `int` does not count.",
        HAS_UID,
        "uid_type_int",
    ),
    (
        CLS_008,
        0,
        "A field of type `Long` does not count.",
        HAS_UID,
        "uid_type_boxed",
    ),
    (
        CLS_008,
        0,
        "A field named `serialVersionUid` does not count.",
        HAS_UID,
        "uid_wrong_case",
    ),
    (
        CLS_008,
        0,
        "A method named `serialVersionUID` does not count.",
        HAS_UID,
        "uid_as_method",
    ),
    (
        CLS_008,
        0,
        "A local variable named `serialVersionUID` does not count.",
        HAS_UID,
        "uid_as_local",
    ),
    (
        CLS_008,
        0,
        (
            "A field of a nested class does not count for the class "
            "that holds it."
        ),
        HAS_UID,
        "uid_in_nested_class_only",
    ),
    (
        CLS_008,
        0,
        "An enum is not judged.",
        "enum_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        "A record is not judged.",
        "record_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        "An interface is not judged.",
        "interface_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        "An anonymous class is not judged.",
        "anonymous_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A class that is serialisable only through a supertype of "
            "the file (a class, or an interface that extends "
            "`Serializable`) is not judged; the class that names "
            "`Serializable` itself is."
        ),
        "supertype_only",
        "base_without_uid",
    ),
    (
        CLS_008,
        0,
        (
            "`Externalizable` is not `Serializable` by name: a class "
            "that implements it is not judged."
        ),
        "externalizable_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A class that extends `Exception` is serialisable only "
            "through a supertype: not judged."
        ),
        "exception_subclass_not_judged",
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "A nested class is judged on its own `implements` clause, "
            "at its own name token."
        ),
        HAS_UID,
        "nested_class_missing_uid",
    ),
    (
        CLS_008,
        0,
        (
            "A local class is judged on its own `implements` clause, "
            "at its own name token."
        ),
        HAS_UID,
        "local_class_missing_uid",
    ),
    (
        CLS_008,
        0,
        "Once per fault: each class that lacks the field is a finding.",
        HAS_UID,
        "two_classes",
    ),
    (
        CLS_008,
        0,
        (
            "An annotation or a modifier before the class does not "
            "move the finding from the name token, and an annotation "
            "does not exempt the class."
        ),
        HAS_UID,
        "annotated_class",
    ),
    (
        CLS_008,
        0,
        "A file of kind application is judged.",
        HAS_UID,
        "application_kind",
    ),
    (
        CLS_008,
        0,
        "A file of kind test is judged.",
        HAS_UID,
        "test_kind",
    ),
    (
        CLS_008,
        0,
        "A file with no valid kind line is judged too.",
        HAS_UID,
        "no_kind_line",
    ),
    (
        CLS_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        MISSING_UID,
    ),
    (
        CLS_008,
        0,
        (
            "Members that are not fields (a `static { }` initialiser "
            "block, a `static final` method) do not count as the "
            "field: a class that has only those, and no "
            "`serialVersionUID`, is reported, at the name token of "
            "the class."
        ),
        HAS_UID,
        "missing_uid_other_members",
    ),
]
