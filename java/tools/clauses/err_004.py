# python-kind: library
"""The clauses of ERR-004, one for each statement.

A method or constructor that declares `throws Exception` or `throws
Throwable` is a finding, at the name token of the method or
constructor. A method annotated `@Override` is exempt (a constructor
has no exemption, and `main` of an application has none either: only
ERR-002 exempts `main`). The name must be a JDK name (Definitions):
`Exception` and `Throwable` are in `java.lang`, so they count unless the
file declares or imports another type of that name. The rule applies to
the kinds application and library only: a test, and a file with no
valid kind line, are not judged. The default count is once for each
fault; a `throws` list that names only one of the two is one finding.

Jon's readings (Q173, Q174): `throws Exception, Throwable` in one
declaration is one finding for the method, at its name token; a method
of an anonymous class and of an enum constant body is judged.
"""

__all__ = ["CLAUSES"]

ERR_004 = "ERR-004"
SPECIFIC = "specific_throws"
THROWS_EXCEPTION = "throws_exception"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        ERR_004,
        0,
        (
            "A method that declares `throws Exception` fails, at the "
            "name token of the method."
        ),
        SPECIFIC,
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        "A method that declares `throws Throwable` fails.",
        SPECIFIC,
        "throws_throwable",
    ),
    (
        ERR_004,
        0,
        (
            "A constructor that declares `throws Exception` fails, at "
            "its name token."
        ),
        SPECIFIC,
        "constructor_throws",
    ),
    (
        ERR_004,
        0,
        "A method of an interface is judged too.",
        SPECIFIC,
        "interface_method",
    ),
    (
        ERR_004,
        0,
        "An abstract method is judged too.",
        SPECIFIC,
        "abstract_method",
    ),
    (
        ERR_004,
        0,
        "A method of a nested type is judged too.",
        SPECIFIC,
        "nested_type",
    ),
    (
        ERR_004,
        0,
        (
            "`Exception` among other names in the `throws` list "
            "fails: one finding for the method."
        ),
        SPECIFIC,
        "throws_in_list",
    ),
    (
        ERR_004,
        0,
        "`java.lang.Exception` written fully qualified is judged.",
        "qualified_other_package",
        "qualified_name",
    ),
    (
        ERR_004,
        0,
        (
            "A method annotated `@Override` is exempt; an annotation "
            "other than `@Override` does not exempt."
        ),
        "override_exempt",
        "other_annotation",
    ),
    (
        ERR_004,
        0,
        (
            "`@Override` is still the exemption when another "
            "annotation stands beside it."
        ),
        "override_with_other_annotation",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "The `main` method of an application is not exempt: only "
            "`@Override` is. A file of kind application is judged."
        ),
        SPECIFIC,
        "main_in_application",
    ),
    (
        ERR_004,
        0,
        (
            "Once for each fault: two methods that declare it are "
            "two findings."
        ),
        SPECIFIC,
        "two_findings",
    ),
    (
        ERR_004,
        0,
        (
            "A type variable in the `throws` list, `throws T` where "
            "`T extends Exception`, is not `Exception`."
        ),
        "generic_throws",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "A Javadoc `@throws Exception` is not a `throws` clause "
            "of the method."
        ),
        "javadoc_throws",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "A type named `Exception` that the file declares is not "
            "a JDK name: not judged."
        ),
        "declared_exception_class",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "An `Exception` imported from another package is not a "
            "JDK name: not judged."
        ),
        "other_package_import",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "An `Exception` written with the name of another package "
            "is not a JDK name: not judged."
        ),
        "qualified_other_package",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        "A file of kind library is judged.",
        SPECIFIC,
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        THROWS_EXCEPTION,
    ),
    (
        ERR_004,
        0,
        (
            "`throws Exception, Throwable` in one declaration is one "
            "finding for the method, at its name token."
        ),
        SPECIFIC,
        "throws_both_names",
    ),
    (
        ERR_004,
        0,
        "A method of an anonymous class is judged.",
        SPECIFIC,
        "anonymous_class_method",
    ),
    (
        ERR_004,
        0,
        "A method of an enum constant body is judged.",
        SPECIFIC,
        "enum_constant_body_method",
    ),
    (
        ERR_004,
        0,
        (
            "A two-part name whose first part resolves to `java.lang`, "
            "`String.Exception`, is not `java.lang.Exception`: not "
            "judged."
        ),
        "qualified_first_part",
        "qualified_name",
    ),
]
