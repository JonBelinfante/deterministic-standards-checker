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

Two more cases are not judged, when the clause names `Throwable` and not
`Exception`: a method, never a constructor, that is `private` or has no
access modifier (in a class, enum, record, anonymous class or enum
constant body: in an interface it is public); and the one abstract
method of an interface annotated with the JDK `@FunctionalInterface`.

Jon's reading of 30 December 2026: a `private` method of a functional
interface that declares `throws Throwable` is not judged, by the first
of the two cases.
"""

__all__ = ["CLAUSES"]

ERR_004 = "ERR-004"
SPECIFIC = "specific_throws"
THROWS_EXCEPTION = "throws_exception"
NOT_PARSED = "not_parsed"
NON_PUBLIC_THROWABLE = "private_throwable"
PACKAGE_THROWABLE = "package_private_throwable"
INTERFACE_THROWABLE = "interface_throwable"
FUNCTIONAL = "functional_interface"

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
    (
        ERR_004,
        0,
        (
            "A `private` method that declares `throws Throwable` is not "
            "judged; a `private` or package-private method that declares "
            "`throws Exception` is."
        ),
        NON_PUBLIC_THROWABLE,
        "private_exception",
    ),
    (
        ERR_004,
        0,
        (
            "The exemption needs a clause that does not name `Exception`: "
            "a `private` method with `throws Throwable, Exception` is one "
            "finding."
        ),
        NON_PUBLIC_THROWABLE,
        "private_both_names",
    ),
    (
        ERR_004,
        0,
        (
            "Another exception beside `Throwable` does not end the "
            "exemption: `throws IOException, Throwable` on a `private` "
            "method is not judged."
        ),
        "private_throwable_in_list",
        "private_both_names",
    ),
    (
        ERR_004,
        0,
        (
            "A method with no access modifier in a class, an enum, a "
            "record, an anonymous class or an enum constant body is not "
            "judged for `throws Throwable`; a `protected` one is."
        ),
        PACKAGE_THROWABLE,
        "protected_throwable",
    ),
    (
        ERR_004,
        0,
        (
            "The access is that of the method, not of its class: a "
            "`public` method of a package-private class is judged."
        ),
        PACKAGE_THROWABLE,
        "public_in_package_class",
    ),
    (
        ERR_004,
        0,
        (
            "A constructor is never exempt: a `private` or "
            "package-private one that declares `throws Throwable` fails."
        ),
        NON_PUBLIC_THROWABLE,
        "private_constructor_throwable",
    ),
    (
        ERR_004,
        0,
        (
            "A method of an interface with no access modifier is public "
            "and is judged for `throws Throwable`."
        ),
        PACKAGE_THROWABLE,
        INTERFACE_THROWABLE,
    ),
    (
        ERR_004,
        0,
        (
            "A `private` method of an interface with no "
            "`@FunctionalInterface` is not judged for `throws Throwable`."
        ),
        "private_interface_method",
        INTERFACE_THROWABLE,
    ),
    (
        ERR_004,
        0,
        (
            "The abstract method of an interface annotated "
            "`@FunctionalInterface`, in full too, is not judged for "
            "`throws Throwable`; with no annotation it is."
        ),
        FUNCTIONAL,
        INTERFACE_THROWABLE,
    ),
    (
        ERR_004,
        0,
        (
            "The abstract method of a functional interface that declares "
            "`throws Exception` fails."
        ),
        FUNCTIONAL,
        "functional_interface_exception",
    ),
    (
        ERR_004,
        0,
        (
            "The abstract method of a functional interface that declares "
            "`throws Exception, Throwable` is one finding."
        ),
        FUNCTIONAL,
        "functional_interface_both_names",
    ),
    (
        ERR_004,
        0,
        (
            "A `default` or `static` method of a functional interface is "
            "judged for `throws Throwable`."
        ),
        FUNCTIONAL,
        "functional_interface_other_methods",
    ),
    (
        ERR_004,
        0,
        (
            "A `private` method of a functional interface is not judged "
            "for `throws Throwable`, like any private method; a `default` "
            "or `static` one is."
        ),
        "functional_private_method",
        "functional_interface_other_methods",
    ),
    (
        ERR_004,
        0,
        (
            "The annotation exempts a method of an interface only: a "
            "`public` or `protected` method of a class that has it fails."
        ),
        FUNCTIONAL,
        "functional_interface_on_class",
    ),
    (
        ERR_004,
        0,
        (
            "A `public` or `protected` method of an anonymous class is "
            "judged for `throws Throwable`."
        ),
        PACKAGE_THROWABLE,
        "anonymous_public_throwable",
    ),
    (
        ERR_004,
        0,
        (
            "The abstract method of an interface with no modifier and no "
            "annotation is public, and is judged for `throws Throwable`."
        ),
        FUNCTIONAL,
        "package_interface_throwable",
    ),
    (
        ERR_004,
        0,
        (
            "`FunctionalInterface` must be a JDK name: one imported from "
            "another package does not exempt."
        ),
        FUNCTIONAL,
        "other_functional_interface",
    ),
]
