# python-kind: library
"""The clauses of STRUCT-004, one for each statement.

Four points have no clause yet, because their reading is open: the
name of the parameter, a `main` in a nested type, three or more
`main` methods, and a `throws` clause.
"""

__all__ = ["CLAUSES"]

STRUCT_004 = "STRUCT-004"
MAIN_WITH_ARRAY = "main_with_array"
NO_MAIN = "no_main"

CLAUSES = [
    (
        STRUCT_004,
        0,
        (
            "An application declares one `public static void "
            "main(String[] args)`."
        ),
        MAIN_WITH_ARRAY,
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        (
            "An application with no `main` fails, at the name token "
            "of the top-level type."
        ),
        MAIN_WITH_ARRAY,
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "The parameter may be written `String... args`.",
        "main_with_varargs",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "A second method named `main` fails, at its name token.",
        MAIN_WITH_ARRAY,
        "two_mains",
    ),
    (
        STRUCT_004,
        0,
        "The `main` is public: a `main` without `public` fails.",
        MAIN_WITH_ARRAY,
        "not_public",
    ),
    (
        STRUCT_004,
        0,
        "The `main` is static: an instance `main` fails.",
        MAIN_WITH_ARRAY,
        "instance_main",
    ),
    (
        STRUCT_004,
        0,
        "The `main` returns void: a `main` that returns `int` fails.",
        MAIN_WITH_ARRAY,
        "main_returns_int",
    ),
    (
        STRUCT_004,
        0,
        "The `main` takes a parameter: `main()` fails.",
        MAIN_WITH_ARRAY,
        "main_without_parameter",
    ),
    (
        STRUCT_004,
        0,
        "The parameter is an array of String: `String args` fails.",
        MAIN_WITH_ARRAY,
        "main_with_string_parameter",
    ),
    (
        STRUCT_004,
        0,
        "The `main` takes one parameter and no more.",
        MAIN_WITH_ARRAY,
        "main_with_two_parameters",
    ),
    (
        STRUCT_004,
        0,
        (
            "A field, a variable and a method that only resemble "
            "`main` (`mainLoop`, `Main`) are not a `main`."
        ),
        "look_alike_names",
        "only_look_alikes",
    ),
    (
        STRUCT_004,
        0,
        "Only an application is judged: a library needs no `main`.",
        "library_has_no_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "A file with no valid kind line is not judged here.",
        "no_kind_line_no_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        NO_MAIN,
    ),
]
