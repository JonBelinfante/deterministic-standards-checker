# python-kind: library
"""The clauses of OPT-002, one for each statement.

A method whose return type is a reference type other than the ones
OPT-001 judges has no `return null;`, unless it is annotated
`@Override` or `@Nullable`. Each `return null;` is a finding, at its
`return` keyword (the standard's position table), once for each such
statement. A `return` in a lambda is not counted. A primitive type and
`void` are not reference types. An array type is a reference type (JLS
4.3). The rule applies to the kinds application and library only: a
test, and a file with no valid kind line, are not judged.

Decided readings (Jon's decision Q175): the collection name must be a
JDK name (Definitions), so a collection name with no import is not
judged by OPT-001 and is judged here; a `return null;` inside an
anonymous or local class belongs to the method of that class and is
judged by that method's return type; the exemption is an annotation
`@Override` or `@Nullable`, written simple or qualified, among the
modifiers of the method (also after `public`), and an annotation inside
the type (`Supplier<@Nullable String>`) does not exempt; `return
(null);` and `return (String) null;` are not the statement `return
null;` and are not findings.

Open point, not sampled: the same simple name declared with two types.
"""

__all__ = ["CLAUSES"]

OPT_002 = "OPT-002"
PLAIN = "non_null_return"
NULL_STRING = "null_string"
OTHER_ANNOTATION = "other_annotation"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        OPT_002,
        0,
        (
            "A method whose return type is `String` and that has "
            "`return null;` fails, at the `return` keyword."
        ),
        PLAIN,
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        "A type that the file declares is a reference type.",
        PLAIN,
        "null_declared_type",
    ),
    (
        OPT_002,
        0,
        (
            "A type that the file neither declares nor imports is a "
            "reference type."
        ),
        PLAIN,
        "null_unknown_type",
    ),
    (
        OPT_002,
        0,
        "A boxed type such as `Integer` is a reference type.",
        PLAIN,
        "null_boxed",
    ),
    (
        OPT_002,
        0,
        "A type variable is a reference type.",
        PLAIN,
        "null_type_variable",
    ),
    (
        OPT_002,
        0,
        (
            "An array type, including an array of a collection type, "
            "is a reference type that OPT-001 does not judge."
        ),
        PLAIN,
        "null_array",
    ),
    (
        OPT_002,
        0,
        (
            "A reference type that OPT-001 does not name (`Iterable`, "
            "`OptionalInt`, `Stream`, `Map.Entry`, an array, `String`) "
            "is judged here."
        ),
        PLAIN,
        "null_unlisted_types",
    ),
    (
        OPT_002,
        0,
        (
            "A `List` that is imported from another package is not a "
            "JDK collection, so OPT-001 does not judge it and this "
            "rule does."
        ),
        PLAIN,
        "null_other_package_list",
    ),
    (
        OPT_002,
        0,
        (
            "The collection types and `Optional` that OPT-001 judges "
            "are not judged here."
        ),
        "listed_types_not_judged",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "A method whose return type is `void` or a primitive type "
            "is not a method of a reference type."
        ),
        "void_and_primitive",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "Once for each `return null;`: two in one method are two "
            "findings."
        ),
        PLAIN,
        "two_nulls_in_method",
    ),
    (
        OPT_002,
        0,
        "A `return null;` inside a `catch` block is judged.",
        PLAIN,
        "null_in_catch",
    ),
    (
        OPT_002,
        0,
        (
            "A `return` in a lambda is not counted; a `return null;` "
            "of the method itself, beside a lambda, still is."
        ),
        "lambda_return_not_counted",
        "null_beside_lambda",
    ),
    (
        OPT_002,
        0,
        "A method annotated `@Override` is exempt.",
        "override_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_002,
        0,
        "A method annotated `@Nullable` is exempt.",
        "nullable_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_002,
        0,
        (
            "An annotation other than `@Override` or `@Nullable` does "
            "not exempt; `@Override` still exempts when another "
            "annotation stands beside it."
        ),
        "override_with_other_annotation",
        OTHER_ANNOTATION,
    ),
    (
        OPT_002,
        0,
        (
            "The exemption belongs to the annotated method only; a "
            "second method of the class is still judged."
        ),
        "override_exempt",
        "annotation_on_other_method",
    ),
    (
        OPT_002,
        0,
        "A default method of an interface is judged too.",
        PLAIN,
        "interface_default_method",
    ),
    (
        OPT_002,
        0,
        "A method of a nested type is judged too.",
        PLAIN,
        "nested_type",
    ),
    (
        OPT_002,
        0,
        (
            "Only the statement `return null;` is judged: a "
            "conditional that may give `null`, and a returned "
            "variable that holds `null`, are not."
        ),
        "null_by_other_forms",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "A collection name that the file does not import is not a "
            "JDK name, so OPT-001 does not judge it and this rule "
            "does."
        ),
        PLAIN,
        "null_unimported_list",
    ),
    (
        OPT_002,
        0,
        (
            "A `return null;` in a method of an anonymous class "
            "belongs to that method, and is judged by its return "
            "type, here `String`."
        ),
        "anonymous_method_listed_type",
        "anonymous_class_method",
    ),
    (
        OPT_002,
        0,
        (
            "A `return null;` in a method of a local class belongs to "
            "that method, and is judged by its return type, here "
            "`String`; one whose return type is `List` is not judged "
            "here."
        ),
        "anonymous_method_listed_type",
        "local_class_method",
    ),
    (
        OPT_002,
        0,
        (
            "An annotation written qualified, `@java.lang.Override` "
            "or `@javax.annotation.Nullable`, exempts the method."
        ),
        "qualified_annotations_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_002,
        0,
        (
            "`@Nullable` among the modifiers, after `public` and "
            "before the return type, annotates the method and exempts "
            "it."
        ),
        "nullable_after_modifier",
        OTHER_ANNOTATION,
    ),
    (
        OPT_002,
        0,
        (
            "`@Nullable` inside the return type, on a type argument, "
            "does not annotate the method and does not exempt it."
        ),
        "nullable_exempt",
        "type_argument_annotation",
    ),
    (
        OPT_002,
        0,
        (
            "`return (null);` and `return (String) null;` are not the "
            "statement `return null;` and are not findings."
        ),
        "parenthesised_null",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "A two-part type name such as `Map.List` is a reference "
            "type that OPT-001 does not judge, so it is judged here."
        ),
        PLAIN,
        "two_part_type",
    ),
    (
        OPT_002,
        0,
        (
            "`java.util.List` written fully qualified, with no "
            "import, is a JDK name and is judged by OPT-001, so it is "
            "not judged here."
        ),
        "qualified_list_not_judged",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        "A file of kind library is judged.",
        PLAIN,
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        "A file of kind application is judged.",
        PLAIN,
        "application_kind",
    ),
    (
        OPT_002,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        NULL_STRING,
    ),
    (
        OPT_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NULL_STRING,
    ),
]
