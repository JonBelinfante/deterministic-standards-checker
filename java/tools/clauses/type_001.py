# python-kind: library
"""The clauses of TYPE-001, one for each statement.

The declared type of a field, a parameter, a return value or a record
component is not a concrete JDK collection: one of ten names, which
since the amendment include ArrayDeque and PriorityQueue. It is a
finding, at the first token of the type name (a qualified name starts at
its first part), once for each fault. The name must be a JDK name from
`java.util`. A local variable is not in the list of declarations the
rule judges. An array is judged by its element type. A concrete
collection inside a type argument is not judged.
"""

__all__ = ["CLAUSES"]

TYPE_001 = "TYPE-001"
INTERFACE_FIELD = "interface_field"
FIELD_ARRAY_LIST = "field_array_list"
NOT_PARSED = "not_parsed"
INTERFACE_DEQUE = "interface_deque"
INTERFACE_QUEUE = "interface_queue"

INTERFACE_ARRAY = "interface_array"
FIELD_ARRAY_DEQUE = "field_array_deque"
FIELD_PRIORITY_QUEUE = "field_priority_queue"

CLAUSES = [
    (
        TYPE_001,
        0,
        "A field declared as ArrayList fails, at the type name.",
        INTERFACE_FIELD,
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "A field declared as LinkedList fails.",
        INTERFACE_FIELD,
        "field_linked_list",
    ),
    (
        TYPE_001,
        0,
        "A field declared as HashMap fails.",
        INTERFACE_FIELD,
        "field_hash_map",
    ),
    (
        TYPE_001,
        0,
        "A field declared as LinkedHashMap fails.",
        INTERFACE_FIELD,
        "field_linked_hash_map",
    ),
    (
        TYPE_001,
        0,
        "A field declared as TreeMap fails.",
        INTERFACE_FIELD,
        "field_tree_map",
    ),
    (
        TYPE_001,
        0,
        "A field declared as HashSet fails.",
        INTERFACE_FIELD,
        "field_hash_set",
    ),
    (
        TYPE_001,
        0,
        "A field declared as LinkedHashSet fails.",
        INTERFACE_FIELD,
        "field_linked_hash_set",
    ),
    (
        TYPE_001,
        0,
        "A field declared as TreeSet fails.",
        INTERFACE_FIELD,
        "field_tree_set",
    ),
    (
        TYPE_001,
        0,
        "A method parameter of a concrete collection type fails.",
        "interface_parameter",
        "parameter_hash_map",
    ),
    (
        TYPE_001,
        0,
        "A constructor parameter of a concrete collection type fails.",
        "interface_parameter",
        "constructor_parameter",
    ),
    (
        TYPE_001,
        0,
        "A return type of a concrete collection type fails.",
        "interface_return",
        "return_tree_map",
    ),
    (
        TYPE_001,
        0,
        "A record component of a concrete collection type fails.",
        "interface_component",
        "component_hash_set",
    ),
    (
        TYPE_001,
        0,
        "The field of a nested type is judged too.",
        INTERFACE_FIELD,
        "nested_field",
    ),
    (
        TYPE_001,
        0,
        (
            "An array field is judged by its element type, so an array "
            "of ArrayList fails."
        ),
        INTERFACE_ARRAY,
        "array_field",
    ),
    (
        TYPE_001,
        0,
        "An array parameter is judged by its element type.",
        INTERFACE_ARRAY,
        "array_parameter",
    ),
    (
        TYPE_001,
        0,
        "An array return type is judged by its element type.",
        INTERFACE_ARRAY,
        "array_return",
    ),
    (
        TYPE_001,
        0,
        "An array record component is judged by its element type.",
        INTERFACE_ARRAY,
        "array_component",
    ),
    (
        TYPE_001,
        0,
        (
            "A concrete collection inside a type argument is not "
            "judged."
        ),
        "type_argument_concrete",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        (
            "A local variable is not a field, parameter, return value or "
            "record component, so it is not judged."
        ),
        "local_concrete",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "A raw concrete collection type is still a concrete collection.",
        INTERFACE_FIELD,
        "raw_array_list",
    ),
    (
        TYPE_001,
        0,
        "A fully qualified java.util name fails, at its first part.",
        INTERFACE_FIELD,
        "qualified_array_list",
    ),
    (
        TYPE_001,
        0,
        (
            "An annotation or a modifier before the type does not move "
            "the finding from the type name."
        ),
        INTERFACE_FIELD,
        "modifier_before_type",
    ),
    (
        TYPE_001,
        0,
        "A simple name that is not imported is not a JDK name.",
        "no_import",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        (
            "A wildcard import does not make a simple name a JDK name, "
            "since only a single-type import does."
        ),
        "wildcard_import",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        (
            "A name imported or written in full from another package is "
            "not a JDK name."
        ),
        "other_package",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "A java.util collection that is not one of the ten is not judged.",
        "not_on_the_list",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "Once per fault: each concrete declared type is a finding.",
        INTERFACE_FIELD,
        "two_faults",
    ),
    (
        TYPE_001,
        0,
        "A return type and a parameter on one line are two findings.",
        INTERFACE_FIELD,
        "return_and_parameter",
    ),
    (
        TYPE_001,
        0,
        (
            "A two-part name whose first part is an imported JDK name, "
            "as List.ArrayList, is not judged."
        ),
        "qualified_by_jdk_name",
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "The rule applies to a test file.",
        INTERFACE_FIELD,
        "test_kind",
    ),
    (
        TYPE_001,
        0,
        "A file with no valid kind line is judged too.",
        INTERFACE_FIELD,
        "no_kind_line",
    ),
    (
        TYPE_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_ARRAY_LIST,
    ),
    (
        TYPE_001,
        0,
        "A field declared as ArrayDeque fails.",
        INTERFACE_DEQUE,
        FIELD_ARRAY_DEQUE,
    ),
    (
        TYPE_001,
        0,
        "A field declared as PriorityQueue fails.",
        INTERFACE_QUEUE,
        FIELD_PRIORITY_QUEUE,
    ),
    (
        TYPE_001,
        0,
        "A parameter declared as ArrayDeque fails.",
        INTERFACE_DEQUE,
        "parameter_array_deque",
    ),
    (
        TYPE_001,
        0,
        "A parameter declared as PriorityQueue fails.",
        INTERFACE_QUEUE,
        "parameter_priority_queue",
    ),
    (
        TYPE_001,
        0,
        "A return type of ArrayDeque fails.",
        INTERFACE_DEQUE,
        "return_array_deque",
    ),
    (
        TYPE_001,
        0,
        "A return type of PriorityQueue fails.",
        INTERFACE_QUEUE,
        "return_priority_queue",
    ),
    (
        TYPE_001,
        0,
        "A record component of type ArrayDeque fails.",
        INTERFACE_DEQUE,
        "component_array_deque",
    ),
    (
        TYPE_001,
        0,
        "A record component of type PriorityQueue fails.",
        INTERFACE_QUEUE,
        "component_priority_queue",
    ),
    (
        TYPE_001,
        0,
        "An array of ArrayDeque is judged by its element type and fails.",
        INTERFACE_DEQUE,
        "array_element_array_deque",
    ),
    (
        TYPE_001,
        0,
        (
            "An array of PriorityQueue is judged by its element type "
            "and fails."
        ),
        INTERFACE_QUEUE,
        "array_element_priority_queue",
    ),
    (
        TYPE_001,
        0,
        "An ArrayDeque inside a type argument is not judged.",
        "type_argument_array_deque",
        FIELD_ARRAY_DEQUE,
    ),
    (
        TYPE_001,
        0,
        "A PriorityQueue inside a type argument is not judged.",
        "type_argument_priority_queue",
        FIELD_PRIORITY_QUEUE,
    ),
    (
        TYPE_001,
        0,
        (
            "A class called ArrayDeque declared in the same file, with "
            "no import of the JDK type, is not a JDK name."
        ),
        "same_file_array_deque",
        FIELD_ARRAY_DEQUE,
    ),
    (
        TYPE_001,
        0,
        (
            "A class called PriorityQueue declared in the same file, "
            "with no import of the JDK type, is not a JDK name."
        ),
        "same_file_priority_queue",
        FIELD_PRIORITY_QUEUE,
    ),
    (
        TYPE_001,
        0,
        (
            "Deque, the interface for ArrayDeque, passes as a field, "
            "parameter, return type, record component and array element."
        ),
        INTERFACE_DEQUE,
        FIELD_ARRAY_DEQUE,
    ),
    (
        TYPE_001,
        0,
        (
            "Queue, the interface for PriorityQueue, passes as a field, "
            "parameter, return type, record component and array element."
        ),
        INTERFACE_QUEUE,
        FIELD_PRIORITY_QUEUE,
    ),
]
