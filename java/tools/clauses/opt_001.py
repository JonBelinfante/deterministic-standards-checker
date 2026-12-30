# python-kind: library
"""The clauses of OPT-001, one for each statement.

A method whose return type is a JDK collection (`Collection`, `List`,
`Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`,
`LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or
`ArrayDeque`) or `Optional` has no `return null;`. Each `return null;`
is a finding, at its `return` keyword (the standard's position table),
once for each such statement. A `return` in a lambda is not counted. A
method annotated `@Override` or `@Nullable` is exempt. The rule applies
to the kinds application and library only: a test, and a file with no
valid kind line, are not judged.

Decided readings (Jon's decision Q175): the collection name must be a
JDK name (Definitions), so a name with no import is not judged here;
a `return null;` inside an anonymous or local class belongs to the
method of that class and is judged by that method's return type; the
exemption is an annotation `@Override` or `@Nullable`, written simple
or qualified, among the modifiers of the method (also after `public`),
and an annotation inside the type (`List<@Nullable String>`) does not
exempt; `return (null);` and `return (List<String>) null;` are not the
statement `return null;` and are not findings.

Open points, not sampled: a `return null;` of a method whose return
type is a type variable bounded by a collection; the same simple name
declared with two types.
"""

__all__ = ["CLAUSES"]

OPT_001 = "OPT-001"
EMPTY = "empty_collection"
NULL_LIST = "null_list"
OTHER_ANNOTATION = "other_annotation"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        OPT_001,
        0,
        (
            "A method whose return type is `List` and that has "
            "`return null;` fails, at the `return` keyword."
        ),
        EMPTY,
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "Each of the interfaces `Collection`, `Deque`, `List`, "
            "`Map`, `Queue` and `Set` is judged."
        ),
        EMPTY,
        "collection_interfaces",
    ),
    (
        OPT_001,
        0,
        (
            "Each of the nine concrete types `ArrayDeque`, "
            "`ArrayList`, `HashMap`, `HashSet`, `LinkedHashMap`, "
            "`LinkedHashSet`, `LinkedList`, `TreeMap` and `TreeSet` "
            "is judged."
        ),
        EMPTY,
        "collection_classes",
    ),
    (
        OPT_001,
        0,
        "A method whose return type is `Optional` is judged too.",
        "optional_empty",
        "optional_null",
    ),
    (
        OPT_001,
        0,
        "A collection type written fully qualified is judged.",
        EMPTY,
        "qualified_list",
    ),
    (
        OPT_001,
        0,
        (
            "Once for each `return null;`: two in one method are two "
            "findings."
        ),
        EMPTY,
        "two_nulls_in_method",
    ),
    (
        OPT_001,
        0,
        "A `return null;` inside a `catch` block is judged.",
        EMPTY,
        "null_in_catch",
    ),
    (
        OPT_001,
        0,
        (
            "A `return` in a lambda is not counted; a `return null;` "
            "of the method itself, beside a lambda, still is."
        ),
        "lambda_return_not_counted",
        "null_beside_lambda",
    ),
    (
        OPT_001,
        0,
        "A method annotated `@Override` is exempt.",
        "override_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_001,
        0,
        "A method annotated `@Nullable` is exempt.",
        "nullable_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_001,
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
        OPT_001,
        0,
        (
            "The exemption belongs to the annotated method only; a "
            "second method of the class is still judged."
        ),
        "override_exempt",
        "annotation_on_other_method",
    ),
    (
        OPT_001,
        0,
        "A default method of an interface is judged too.",
        EMPTY,
        "interface_default_method",
    ),
    (
        OPT_001,
        0,
        "A method of a nested type is judged too.",
        EMPTY,
        "nested_type",
    ),
    (
        OPT_001,
        0,
        "A generic method is judged too.",
        EMPTY,
        "generic_method",
    ),
    (
        OPT_001,
        0,
        (
            "Only the statement `return null;` is judged: a "
            "conditional that may give `null`, and a returned "
            "variable that holds `null`, are not."
        ),
        "null_by_other_forms",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A return type that the list does not name (`Iterable`, "
            "`OptionalInt`, `Stream`, `Map.Entry`, an array, `String`) "
            "is not judged by this rule."
        ),
        "unlisted_types",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A `List` that is imported from another package is not a "
            "JDK collection."
        ),
        "other_package_list",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A collection name that the file does not import is not a "
            "JDK name, so it is not judged by this rule."
        ),
        "no_import_list",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A `return null;` in a method of an anonymous class "
            "belongs to that method, and is judged by its return "
            "type; the outer method is not judged for it."
        ),
        "anonymous_method_other_type",
        "anonymous_class_method",
    ),
    (
        OPT_001,
        0,
        (
            "A `return null;` in a method of a local class belongs to "
            "that method, and is judged by its return type."
        ),
        "anonymous_method_other_type",
        "local_class_method",
    ),
    (
        OPT_001,
        0,
        (
            "An annotation written qualified, `@java.lang.Override` "
            "or `@javax.annotation.Nullable`, exempts the method."
        ),
        "qualified_annotations_exempt",
        OTHER_ANNOTATION,
    ),
    (
        OPT_001,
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
        OPT_001,
        0,
        (
            "`@Nullable` inside the return type, on a type argument, "
            "does not annotate the method and does not exempt it."
        ),
        "nullable_exempt",
        "type_argument_annotation",
    ),
    (
        OPT_001,
        0,
        (
            "`return (null);` and `return (List<String>) null;` are "
            "not the statement `return null;` and are not findings."
        ),
        "parenthesised_null",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A two-part type name such as `Map.List` is not `List` "
            "or `Map`, even with `java.util.Map` imported, so it is "
            "not judged by this rule."
        ),
        "two_part_type",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        "A file of kind library is judged.",
        EMPTY,
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        "A file of kind application is judged.",
        EMPTY,
        "application_kind",
    ),
    (
        OPT_001,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        NULL_LIST,
    ),
    (
        OPT_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NULL_LIST,
    ),
]
