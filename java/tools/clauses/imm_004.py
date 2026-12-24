# python-kind: library
"""The clauses of IMM-004, one for each statement.

A `static final` field whose initialiser is `new` of one of nine JDK
collections (`ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`,
`TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque`) is a
finding, at the name token of the field (the standard's table has the
row for IMM-001 to IMM-004, and the finding is not at the `new`), once
for each fault. The name must be a JDK name: a single-type import from
`java.util`, or the name written in full. The rule is judged in files of
kind application and library only.

Assumed, not in the text: the declared type of the field does not
matter, and arguments, a raw name or an explicit type argument do not
change the result.

Decided by Jon (Q178): only the initialiser expression itself is
judged, so a call that wraps a `new` (`List.copyOf(new ArrayList<>(...))`)
passes; an assignment in a `static {}` block is not an initialiser and
passes; an anonymous subclass (`new ArrayList<String>() {{ }}`) is a
`new` of the collection and fails; an array creation (`new
ArrayList[3]`) is not a collection `new` and passes; a field of an
interface is `static final` without the modifiers written and is judged,
so `List<String> NAMES = new ArrayList<>();` in an interface fails.
"""

__all__ = ["CLAUSES"]

IMM_004 = "IMM-004"
LIST_OF = "list_of"
ARRAY_LIST = "array_list"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMM_004,
        0,
        (
            "A `static final` field initialised with `new ArrayList` "
            "fails, at the name token of the field."
        ),
        LIST_OF,
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        "A `static final` field initialised with `new LinkedList` fails.",
        LIST_OF,
        "linked_list",
    ),
    (
        IMM_004,
        0,
        "A `static final` field initialised with `new HashMap` fails.",
        LIST_OF,
        "hash_map",
    ),
    (
        IMM_004,
        0,
        (
            "A `static final` field initialised with `new "
            "LinkedHashMap` fails."
        ),
        LIST_OF,
        "linked_hash_map",
    ),
    (
        IMM_004,
        0,
        "A `static final` field initialised with `new TreeMap` fails.",
        LIST_OF,
        "tree_map",
    ),
    (
        IMM_004,
        0,
        "A `static final` field initialised with `new HashSet` fails.",
        LIST_OF,
        "hash_set",
    ),
    (
        IMM_004,
        0,
        (
            "A `static final` field initialised with `new "
            "LinkedHashSet` fails."
        ),
        LIST_OF,
        "linked_hash_set",
    ),
    (
        IMM_004,
        0,
        "A `static final` field initialised with `new TreeSet` fails.",
        LIST_OF,
        "tree_set",
    ),
    (
        IMM_004,
        0,
        (
            "A `static final` field initialised with `new ArrayDeque` "
            "fails."
        ),
        LIST_OF,
        "array_deque",
    ),
    (
        IMM_004,
        0,
        (
            "The name written in full, `new java.util.ArrayList<>()`, "
            "is a JDK name and fails, at the name token of the field."
        ),
        LIST_OF,
        "qualified_array_list",
    ),
    (
        IMM_004,
        0,
        "A raw `new ArrayList()` fails.",
        LIST_OF,
        "raw_new",
    ),
    (
        IMM_004,
        0,
        "An explicit type argument, `new ArrayList<String>()`, fails.",
        LIST_OF,
        "explicit_type_argument",
    ),
    (
        IMM_004,
        0,
        "Arguments to the constructor do not exempt it.",
        LIST_OF,
        "with_arguments",
    ),
    (
        IMM_004,
        0,
        "The order of the modifiers does not matter.",
        LIST_OF,
        "modifier_order",
    ),
    (
        IMM_004,
        0,
        (
            "A package-private field with exactly `static final` is "
            "judged, at its name token."
        ),
        LIST_OF,
        "package_private_modifiers",
    ),
    (
        IMM_004,
        0,
        "A `public static final` field is judged too.",
        LIST_OF,
        "public_field",
    ),
    (
        IMM_004,
        0,
        (
            "The field of a nested class is judged, at its own name "
            "token."
        ),
        LIST_OF,
        "nested_class",
    ),
    (
        IMM_004,
        0,
        "Once for each fault: two such fields are two findings.",
        LIST_OF,
        "two_faults",
    ),
    (
        IMM_004,
        0,
        (
            "A field initialised with `List.of`, `Set.of`, `Map.of` or "
            "`Map.ofEntries` is not judged."
        ),
        LIST_OF,
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A field whose initialiser is a call, such as "
            "`List.copyOf(new ArrayList<>(...))`, is not initialised "
            "with `new`."
        ),
        "copy_of_new",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A field built by a method that creates the collection "
            "inside the method is not judged."
        ),
        "built_in_method",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A JDK collection that is not one of the nine "
            "(`PriorityQueue`, `IdentityHashMap`) is not judged."
        ),
        "not_on_the_list",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        "A `final` field that is not `static` is not judged.",
        "final_not_static",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A `static` field that is not `final` is not judged by "
            "this rule."
        ),
        "static_not_final",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        "A simple name that is not imported is not a JDK name.",
        "no_import",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A wildcard import does not make a simple name a JDK name, "
            "since only a single-type import does."
        ),
        "wildcard_import",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A name imported or written in full from another package "
            "is not a JDK name."
        ),
        "other_package",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A field of an interface is `static final` by the "
            "language, so `new ArrayList<>()` in it fails, at the "
            "name token."
        ),
        LIST_OF,
        "interface_field",
    ),
    (
        IMM_004,
        0,
        (
            "An anonymous subclass, `new ArrayList<String>() {{ }}`, "
            "is a `new` of the collection and fails."
        ),
        LIST_OF,
        "anonymous_subclass",
    ),
    (
        IMM_004,
        0,
        (
            "An array creation, `new ArrayList[3]`, is not a `new` "
            "of a collection and is not judged."
        ),
        "array_creation",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "An assignment in a `static {}` block is not an "
            "initialiser and is not judged."
        ),
        "static_block_assignment",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "Once for each fault, even when two fields share one "
            "declaration: each name token is a finding."
        ),
        LIST_OF,
        "two_declarators",
    ),
    (
        IMM_004,
        0,
        "A file of kind application is judged.",
        LIST_OF,
        "application_kind",
    ),
    (
        IMM_004,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        ARRAY_LIST,
    ),
    (
        IMM_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        ARRAY_LIST,
    ),
]
