# python-kind: library
"""The clauses of STRUCT-004, one for each statement.

A `main` is judged by `public`, `static`, its return type and its
parameter type only. Other modifiers and annotations are not judged.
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
            "of its first top-level type."
        ),
        MAIN_WITH_ARRAY,
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        (
            "With two top-level types and no `main`, the finding is at "
            "the first type, once."
        ),
        MAIN_WITH_ARRAY,
        "no_main_two_types",
    ),
    (
        STRUCT_004,
        0,
        (
            "An application with no top-level type at all fails, at "
            "line 1 column 1."
        ),
        MAIN_WITH_ARRAY,
        "no_type_at_all",
    ),
    (
        STRUCT_004,
        0,
        "`final` on the `main` does not make the signature wrong.",
        "final_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "`synchronized` on the `main` does not make it wrong.",
        "synchronized_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "`strictfp` on the `main` does not make it wrong.",
        "strictfp_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "An annotation on the `main` does not make it wrong.",
        "annotated_main",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        (
            "A later `main` that is also wrong gives two findings at "
            "its name token: one extra `main`, one wrong signature."
        ),
        MAIN_WITH_ARRAY,
        "second_main_also_wrong",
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
        "The name of the parameter does not matter.",
        "parameter_named_other",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "A `final` parameter is allowed.",
        "final_parameter",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "A `throws` clause is allowed.",
        "throws_clause",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        "The array brackets may follow the name: `String args[]`.",
        "c_style_array",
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
        (
            "Once per fault: each `main` after the first fails, at "
            "its own name token."
        ),
        MAIN_WITH_ARRAY,
        "three_mains",
    ),
    (
        STRUCT_004,
        0,
        (
            "A `main` with a wrong signature is a finding of its own, "
            "besides the one for the `main` after it."
        ),
        MAIN_WITH_ARRAY,
        "wrong_first_then_second",
    ),
    (
        STRUCT_004,
        0,
        (
            "Only the methods of the top-level type count: a `main` "
            "in a nested type is ignored."
        ),
        "nested_main_ignored",
        NO_MAIN,
    ),
    (
        STRUCT_004,
        0,
        (
            "A file whose only `main` is in a nested type has none, "
            "and fails at the name token of the top-level type."
        ),
        MAIN_WITH_ARRAY,
        "main_only_in_nested_type",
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
        "An array of a primitive type fails: `int[] args`.",
        MAIN_WITH_ARRAY,
        "main_with_int_array",
    ),
    (
        STRUCT_004,
        0,
        "An array of another class type fails: `Object[] args`.",
        MAIN_WITH_ARRAY,
        "main_with_object_array",
    ),
    (
        STRUCT_004,
        0,
        "Type arguments on `String` fail: `String<Integer>[] args`.",
        MAIN_WITH_ARRAY,
        "main_with_generic_string_array",
    ),
    (
        STRUCT_004,
        0,
        "A fully qualified `java.lang.String[]` is accepted.",
        "main_with_qualified_string",
        NO_MAIN,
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
