# python-kind: library
"""The clauses of IMM-005, one for each statement.

A non-private method whose return type is one of fifteen JDK collection
types and that returns a field of its own class directly (`return
names;` or `return this.names;`) is a finding, at the `return` keyword
(the standard's table has the row for IMM-005), once for each `return`.
A field that is initialised, or assigned in a constructor, with
`List.of`, `Set.of`, `Map.of`, `Map.ofEntries` or a call whose name
begins with `copy`, `unmodifiable` or `immutable` is not judged. The
rule is judged in files of kind application and library only.

Assumed, not in the text: the return type must be a JDK name, because
the standard's definition of a JDK name says that every rule that names
a JDK type uses it, although the text of IMM-005 does not repeat the
words. A static field of the class is a field of its own class. A local
variable or a parameter that has the name of a field is not that field.
`@Override` gives no exemption, since the text lists none. The
exemption is judged field by field.

Decided by Jon (Q178): a record component is not a field, so the
explicit accessor of a record that returns it passes; only a bare
`field` or `this.field` returned by the method itself is direct, so
`cond ? items : x`, a cast, parentheses and `other.items` pass; a
`return` inside a lambda is not counted; only the declaration
initialiser and constructors are judged for the exempt calls, so an
exempt assignment in an initialiser block does not exempt, and a field
with one exempt and one non-exempt assignment stays judged;
`Map.ofEntries(...)` is exempt (a rule text amendment, agreed by Jon,
not yet made in the approved text).

Open points, not sampled: a field of an enclosing class returned from a
nested class.
"""

__all__ = ["CLAUSES"]

IMM_005 = "IMM-005"
RETURNS_COPY = "returns_copy"
RETURN_LIST = "return_list"
NEW_ARRAY_LIST = "initialised_new_array_list"
SYNCHRONIZED = "synchronized_wrapper"
INITIALISED_LIST_OF = "initialised_list_of"
CONSTRUCTOR_LIST_OF = "constructor_list_of"
CONSTRUCTOR_COPY_CALL = "constructor_copy_call"
DEEP_COPY_NAME = "deep_copy_name"

CLAUSES = [
    (
        IMM_005,
        0,
        (
            "A public method that returns a field of type `List` "
            "directly fails, at the `return` keyword."
        ),
        RETURNS_COPY,
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A method that returns a `Collection` field directly fails.",
        RETURNS_COPY,
        "return_collection",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `Set` field directly fails.",
        RETURNS_COPY,
        "return_set",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `Map` field directly fails.",
        RETURNS_COPY,
        "return_map",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `Queue` field directly fails.",
        RETURNS_COPY,
        "return_queue",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `Deque` field directly fails.",
        RETURNS_COPY,
        "return_deque",
    ),
    (
        IMM_005,
        0,
        "A method that returns an `ArrayList` field directly fails.",
        RETURNS_COPY,
        "return_array_list",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `LinkedList` field directly fails.",
        RETURNS_COPY,
        "return_linked_list",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `HashMap` field directly fails.",
        RETURNS_COPY,
        "return_hash_map",
    ),
    (
        IMM_005,
        0,
        (
            "A method that returns a `LinkedHashMap` field directly "
            "fails."
        ),
        RETURNS_COPY,
        "return_linked_hash_map",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `TreeMap` field directly fails.",
        RETURNS_COPY,
        "return_tree_map",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `HashSet` field directly fails.",
        RETURNS_COPY,
        "return_hash_set",
    ),
    (
        IMM_005,
        0,
        (
            "A method that returns a `LinkedHashSet` field directly "
            "fails."
        ),
        RETURNS_COPY,
        "return_linked_hash_set",
    ),
    (
        IMM_005,
        0,
        "A method that returns a `TreeSet` field directly fails.",
        RETURNS_COPY,
        "return_tree_set",
    ),
    (
        IMM_005,
        0,
        "A method that returns an `ArrayDeque` field directly fails.",
        RETURNS_COPY,
        "return_array_deque",
    ),
    (
        IMM_005,
        0,
        "`return this.names;` returns the field directly and fails.",
        RETURNS_COPY,
        "return_this_field",
    ),
    (
        IMM_005,
        0,
        (
            "A static method that returns a static field directly "
            "fails."
        ),
        RETURNS_COPY,
        "static_field",
    ),
    (
        IMM_005,
        0,
        "A protected method is non-private and is judged.",
        RETURNS_COPY,
        "protected_method",
    ),
    (
        IMM_005,
        0,
        "A package-private method is non-private and is judged.",
        RETURNS_COPY,
        "package_private_method",
    ),
    (
        IMM_005,
        0,
        "A private method is not judged.",
        "private_method",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A return type that is not a collection of the list "
            "(`Iterable`, `String`) is not judged."
        ),
        "not_a_collection",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A copy, a new collection, an unmodifiable view or a "
            "stream result is not the field itself."
        ),
        RETURNS_COPY,
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A local variable or a parameter that is returned is not a field.",
        "returns_local",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A parameter or a local variable that has the name of a "
            "field is not that field."
        ),
        "shadowing_names",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A field initialised with `List.of` is not judged.",
        INITIALISED_LIST_OF,
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        "A field initialised with `Set.of` is not judged.",
        "initialised_set_of",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        "A field initialised with `Map.of` is not judged.",
        "initialised_map_of",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field initialised with a call whose name begins with "
            "`copy` (`List.copyOf(x)`) is not judged."
        ),
        "initialised_copy_of",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field initialised with a call whose name begins with "
            "`unmodifiable` is not judged."
        ),
        "initialised_unmodifiable",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with `List.of` is not "
            "judged."
        ),
        CONSTRUCTOR_LIST_OF,
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with `List.copyOf(x)` "
            "is not judged."
        ),
        "constructor_copy_of",
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with "
            "`Collections.unmodifiableList(x)` is not judged."
        ),
        "constructor_unmodifiable",
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with a plain call "
            "`copy(x)` is not judged."
        ),
        CONSTRUCTOR_COPY_CALL,
        DEEP_COPY_NAME,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with a call whose name "
            "begins with `immutable` is not judged."
        ),
        "constructor_immutable_call",
        DEEP_COPY_NAME,
    ),
    (
        IMM_005,
        0,
        (
            "A call whose name only contains `copy` (`deepCopy(x)`) "
            "does not begin with it and does not exempt the field."
        ),
        CONSTRUCTOR_COPY_CALL,
        DEEP_COPY_NAME,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with another call "
            "(`Collections.synchronizedList(x)`) is judged."
        ),
        "constructor_unmodifiable",
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        "A field initialised with `new ArrayList<>()` is judged.",
        INITIALISED_LIST_OF,
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field initialised with a call whose name begins with "
            "`immutable` is not judged."
        ),
        "initialised_immutable",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        "A field assigned in a constructor with `Set.of` is not judged.",
        "constructor_set_of",
        SYNCHRONIZED,
    ),
]
