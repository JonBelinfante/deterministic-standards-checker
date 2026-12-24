# python-kind: library
"""The clauses of TYPE-002, one for each statement.

A JDK generic type from the pinned list of fifteen, written without type
arguments (and without `<?>`) in a declaration, a `new`, an `extends`, an
`implements`, a `throws` clause, a `catch` parameter or an explicit type
argument of a generic method call, is a finding, at the first token of the
type name (a qualified name starts at its first part), once for each
fault. The name must be a JDK name. A raw type nested in a type argument or used as an
array element type is judged as well. `instanceof`, class literals, a cast,
a type pattern, a record pattern, a method reference and a name used as a
qualifier are not judged.
"""

__all__ = ["CLAUSES"]

TYPE_002 = "TYPE-002"
TYPE_ARGUMENTS = "type_arguments"
FIELD_RAW_LIST = "field_raw_list"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        TYPE_002,
        0,
        "A field declared with a raw List fails, at the type name.",
        TYPE_ARGUMENTS,
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "A raw Collection fails.",
        TYPE_ARGUMENTS,
        "field_raw_collection",
    ),
    (
        TYPE_002,
        0,
        "A raw Set fails.",
        TYPE_ARGUMENTS,
        "field_raw_set",
    ),
    (
        TYPE_002,
        0,
        "A raw Map fails.",
        TYPE_ARGUMENTS,
        "field_raw_map",
    ),
    (
        TYPE_002,
        0,
        "A raw Queue fails.",
        TYPE_ARGUMENTS,
        "field_raw_queue",
    ),
    (
        TYPE_002,
        0,
        "A raw Deque fails.",
        TYPE_ARGUMENTS,
        "field_raw_deque",
    ),
    (
        TYPE_002,
        0,
        "A raw Iterable fails, and java.lang needs no import.",
        TYPE_ARGUMENTS,
        "field_raw_iterable",
    ),
    (
        TYPE_002,
        0,
        "A raw Iterator fails.",
        TYPE_ARGUMENTS,
        "field_raw_iterator",
    ),
    (
        TYPE_002,
        0,
        "A raw Optional fails.",
        TYPE_ARGUMENTS,
        "field_raw_optional",
    ),
    (
        TYPE_002,
        0,
        "A raw Comparable fails, and java.lang needs no import.",
        TYPE_ARGUMENTS,
        "field_raw_comparable",
    ),
    (
        TYPE_002,
        0,
        "A raw Comparator fails.",
        TYPE_ARGUMENTS,
        "field_raw_comparator",
    ),
    (
        TYPE_002,
        0,
        "A raw Class fails, and java.lang needs no import.",
        TYPE_ARGUMENTS,
        "field_raw_class",
    ),
    (
        TYPE_002,
        0,
        "A raw ArrayList fails.",
        TYPE_ARGUMENTS,
        "field_raw_array_list",
    ),
    (
        TYPE_002,
        0,
        "A raw HashMap fails.",
        TYPE_ARGUMENTS,
        "field_raw_hash_map",
    ),
    (
        TYPE_002,
        0,
        "A raw HashSet fails.",
        TYPE_ARGUMENTS,
        "field_raw_hash_set",
    ),
    (
        TYPE_002,
        0,
        "A type written with `<?>` is not raw.",
        "wildcard_argument",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "A raw type as a method parameter fails.",
        TYPE_ARGUMENTS,
        "parameter_raw_list",
    ),
    (
        TYPE_002,
        0,
        "A raw type as a return type fails.",
        TYPE_ARGUMENTS,
        "return_raw_set",
    ),
    (
        TYPE_002,
        0,
        "A raw type nested in a type argument fails, at the inner name.",
        "nested_with_arguments",
        "argument_raw_list",
    ),
    (
        TYPE_002,
        0,
        "A raw type in a wildcard bound inside a type argument fails.",
        "wildcard_bound_with_arguments",
        "wildcard_bound_raw",
    ),
    (
        TYPE_002,
        0,
        "A raw type used as an array element type fails.",
        "array_with_arguments",
        "array_raw_list",
    ),
    (
        TYPE_002,
        0,
        "A cast to a raw type is not judged.",
        "cast_raw",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "A name used as a qualifier, as Map in Map.Entry, is not judged.",
        "qualifier_map_entry",
        "field_raw_map",
    ),
    (
        TYPE_002,
        0,
        "A raw type in a throws clause fails, at the type name.",
        "throws_not_on_list",
        "throws_raw",
    ),
    (
        TYPE_002,
        0,
        "A raw type in a catch parameter fails, at the type name.",
        "catch_not_on_list",
        "catch_raw",
    ),
    (
        TYPE_002,
        0,
        (
            "A raw type as an explicit type argument of a generic "
            "method call fails."
        ),
        "generic_call_with_arguments",
        "generic_call_raw",
    ),
    (
        TYPE_002,
        0,
        "A raw type as a local variable fails.",
        TYPE_ARGUMENTS,
        "local_raw_list",
    ),
    (
        TYPE_002,
        0,
        "A raw type as a record component fails.",
        TYPE_ARGUMENTS,
        "component_raw_list",
    ),
    (
        TYPE_002,
        0,
        (
            "A raw type after `new` fails, at the type name and not at "
            "the `new`."
        ),
        "new_with_arguments",
        "new_raw_array_list",
    ),
    (
        TYPE_002,
        0,
        (
            "The diamond after `new` is not a raw type (TYPE-001 and "
            "TYPE-003 prescribe it)."
        ),
        "new_diamond",
        "new_raw_array_list",
    ),
    (
        TYPE_002,
        0,
        "A class that extends a raw type fails.",
        "extends_with_arguments",
        "extends_raw",
    ),
    (
        TYPE_002,
        0,
        "A class that implements a raw type fails.",
        "implements_with_arguments",
        "implements_raw",
    ),
    (
        TYPE_002,
        0,
        "An interface that extends a raw type fails.",
        "interface_extends_with_arguments",
        "interface_extends_raw",
    ),
    (
        TYPE_002,
        0,
        "A type parameter bound is an `extends`, so a raw bound fails.",
        "bound_with_arguments",
        "bound_raw",
    ),
    (
        TYPE_002,
        0,
        "A fully qualified raw name fails, at its first part.",
        TYPE_ARGUMENTS,
        "qualified_raw_list",
    ),
    (
        TYPE_002,
        0,
        (
            "An annotation or a modifier before the type does not move "
            "the finding from the type name."
        ),
        TYPE_ARGUMENTS,
        "modifier_before_type",
    ),
    (
        TYPE_002,
        0,
        "A java.util name that is not imported is not a JDK name.",
        "not_imported",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        (
            "A wildcard import does not make a simple name a JDK name, "
            "since only a single-type import does."
        ),
        "wildcard_import",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        (
            "A name imported or written in full from another package is "
            "not a JDK name."
        ),
        "other_package",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        (
            "A java.lang name that the file declares itself is not a "
            "JDK name."
        ),
        "declared_here",
        "field_raw_comparable",
    ),
    (
        TYPE_002,
        0,
        (
            "A java.lang name that the file imports from another package "
            "is not a JDK name."
        ),
        "java_lang_name_imported",
        "field_raw_iterable",
    ),
    (
        TYPE_002,
        0,
        "A JDK generic type that is not on the pinned list is not judged.",
        "not_on_the_list",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "A raw type after `instanceof` is not judged.",
        "instanceof_raw",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "A class literal is not judged.",
        "class_literal",
        "field_raw_class",
    ),
    (
        TYPE_002,
        0,
        "A static call on a generic type is not a declaration.",
        "static_call",
        FIELD_RAW_LIST,
    ),
    (
        TYPE_002,
        0,
        "Once per fault: two raw types on one line are two findings.",
        TYPE_ARGUMENTS,
        "two_raw_one_line",
    ),
    (
        TYPE_002,
        0,
        (
            "A two-part name whose first part is an imported JDK name, "
            "as List.ArrayList, is not judged."
        ),
        "qualified_by_jdk_name",
        "field_raw_array_list",
    ),
    (
        TYPE_002,
        0,
        (
            "A raw type in a type pattern, after instanceof or in a "
            "case label, is not judged."
        ),
        "type_pattern_raw",
        "type_pattern_beside_raw_field",
    ),
    (
        TYPE_002,
        0,
        "A raw type in a record pattern is not judged.",
        "record_pattern_raw",
        "record_pattern_beside_raw_field",
    ),
    (
        TYPE_002,
        0,
        "A method reference such as ArrayList::new is not judged.",
        "method_reference_raw",
        "method_reference_beside_raw_field",
    ),
    (
        TYPE_002,
        0,
        "The rule applies to a test file.",
        TYPE_ARGUMENTS,
        "test_kind",
    ),
    (
        TYPE_002,
        0,
        "A file with no valid kind line is judged too.",
        TYPE_ARGUMENTS,
        "no_kind_line",
    ),
    (
        TYPE_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_RAW_LIST,
    ),
]
