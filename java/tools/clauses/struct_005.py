# python-kind: library
"""The clauses of STRUCT-005, one for each statement.

A method named `main` anywhere in the file counts, nested types
included.
"""

__all__ = ["CLAUSES"]

STRUCT_005 = "STRUCT-005"
LIBRARY_WITHOUT_MAIN = "library_without_main"
LIBRARY_WITH_MAIN = "library_with_main"

CLAUSES = [
    (
        STRUCT_005,
        0,
        (
            "A library with a method named `main` fails, at the name "
            "token of the method."
        ),
        LIBRARY_WITHOUT_MAIN,
        LIBRARY_WITH_MAIN,
    ),
    (
        STRUCT_005,
        0,
        (
            "A test with a method named `main` fails, at the name "
            "token of the method."
        ),
        "test_without_main",
        "test_with_main",
    ),
    (
        STRUCT_005,
        0,
        "An instance method named `main` fails too.",
        LIBRARY_WITHOUT_MAIN,
        "instance_main",
    ),
    (
        STRUCT_005,
        0,
        "A method named `main` fails whatever its parameters and type.",
        LIBRARY_WITHOUT_MAIN,
        "main_with_other_signature",
    ),
    (
        STRUCT_005,
        0,
        "Once per fault: two methods named `main` give two findings.",
        LIBRARY_WITHOUT_MAIN,
        "two_mains",
    ),
    (
        STRUCT_005,
        0,
        "A method named `main` in a nested type fails, at its name token.",
        LIBRARY_WITHOUT_MAIN,
        "nested_main",
    ),
    (
        STRUCT_005,
        0,
        "A `main` in the top-level type and one in a nested type both fail.",
        LIBRARY_WITHOUT_MAIN,
        "main_in_two_types",
    ),
    (
        STRUCT_005,
        0,
        "A method named `main` in an interface fails too.",
        LIBRARY_WITHOUT_MAIN,
        "interface_main",
    ),
    (
        STRUCT_005,
        0,
        (
            "A field, a variable, a call and a method that only "
            "resemble `main` are not a method named `main`."
        ),
        "look_alike_names",
        LIBRARY_WITH_MAIN,
    ),
    (
        STRUCT_005,
        0,
        "An application is not judged here: it has a `main`.",
        "application_with_main",
        LIBRARY_WITH_MAIN,
    ),
    (
        STRUCT_005,
        0,
        "A file with no valid kind line is not judged here.",
        "no_kind_line_with_main",
        LIBRARY_WITH_MAIN,
    ),
    (
        STRUCT_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        LIBRARY_WITH_MAIN,
    ),
]
