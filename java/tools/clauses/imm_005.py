# python-kind: library
"""The clauses of IMM-005, one for each statement.

A non-private method whose return type is one of fifteen JDK collection
types and that returns a field of its own class directly (`return
names;` or `return this.names;`) is a finding, at the `return` keyword
(the standard's table has the row for IMM-005), once for each `return`.
A field that is initialised, or assigned in a constructor, with
`List.of`, `Set.of`, `Map.of`, `Map.ofEntries` or a call whose name
begins with `copy`, `unmodifiable` or `immutable` is not judged. The rule
is judged in files of kind application and library only.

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
`Map.ofEntries(...)` is exempt (a rule text amendment, agreed by Jon, not
yet made in the approved text).

Open points, not sampled: a field of an enclosing class returned from a
nested class.
"""

__all__ = ["CLAUSES"]

IMM_005 = "IMM-005"
RETURNS_COPY = "returns_copy"
RETURN_LIST = "return_list"
NEW_ARRAY_LIST = "initialised_new_array_list"
SYNCHRONIZED = "synchronized_wrapper"
NOT_PARSED = "not_parsed"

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
        "initialised_list_of",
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
        "constructor_list_of",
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
        "constructor_copy_call",
        "deep_copy_name",
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with a call whose name "
            "begins with `immutable` is not judged."
        ),
        "constructor_immutable_call",
        "deep_copy_name",
    ),
    (
        IMM_005,
        0,
        (
            "A call whose name only contains `copy` (`deepCopy(x)`) "
            "does not begin with it and does not exempt the field."
        ),
        "constructor_copy_call",
        "deep_copy_name",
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
        "initialised_list_of",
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
    (
        IMM_005,
        0,
        "A field assigned in a constructor with `Map.of` is not judged.",
        "constructor_map_of",
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        "A field initialised with `Map.ofEntries(...)` is not judged.",
        "initialised_map_of_entries",
        NEW_ARRAY_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with `Map.ofEntries(...)` "
            "is not judged."
        ),
        "constructor_map_of_entries",
        SYNCHRONIZED,
    ),
    (
        IMM_005,
        0,
        (
            "An exempt assignment in an initialiser block does not "
            "exempt the field."
        ),
        "constructor_list_of",
        "initialiser_block_not_exempt",
    ),
    (
        IMM_005,
        0,
        (
            "A field with one exempt and one non-exempt assignment in "
            "its constructors stays judged."
        ),
        "constructor_list_of",
        "mixed_assignments",
    ),
    (
        IMM_005,
        0,
        (
            "A record component is not a field: the explicit accessor "
            "of a record that returns it is not judged."
        ),
        "record_accessor",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A conditional expression that has the field as an operand "
            "is not a direct return of the field."
        ),
        "conditional_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A cast of the field is not a direct return of the field.",
        "cast_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "The field in parentheses is not a direct return of the "
            "field."
        ),
        "parenthesised_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "The field of another instance (`other.names`) is not direct.",
        "other_instance_field",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A `return` inside a lambda in the method is not counted, "
            "so only the `return` of the method itself is judged."
        ),
        "lambda_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "`return this.holder.items;` is not `this.field`: a field "
            "of another object that has the name of a field is not "
            "direct."
        ),
        "holder_field_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned in a constructor with a call chain that "
            "starts with a plain call (`factory().build()`) is judged."
        ),
        "constructor_copy_call",
        "factory_chain",
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned with a qualified call chain whose last "
            "call is not exempt (`Lists.make().build()`) is judged."
        ),
        "constructor_copy_call",
        "maker_chain",
    ),
    (
        IMM_005,
        0,
        (
            "A fully qualified `java.util.List.of(a)` is a call to "
            "`List.of` and exempts the field."
        ),
        "qualified_list_of",
        "factory_chain",
    ),
    (
        IMM_005,
        0,
        (
            "A field initialised with a field access named like a "
            "copy (`Defaults.copyList`) is not a call and stays "
            "judged."
        ),
        "initialised_copy_of",
        "field_access_named_copy",
    ),
    (
        IMM_005,
        0,
        (
            "A catch parameter that has the name of a field is not "
            "that field."
        ),
        "catch_parameter_shadow",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "An exempt assignment to `other.items` does not exempt "
            "this field."
        ),
        "constructor_list_of",
        "other_assignment_no_effect",
    ),
    (
        IMM_005,
        0,
        "An array element assignment has no effect on the field.",
        "constructor_list_of",
        "array_assignment_no_effect",
    ),
    (
        IMM_005,
        0,
        (
            "A bare assignment to a constructor parameter of the same "
            "name is not an assignment of the field, so the exempt "
            "`this.items = List.copyOf(items)` decides."
        ),
        "parameter_assignment_shadow",
        "synchronized_wrapper",
    ),
    (
        IMM_005,
        0,
        (
            "A non-private method with a primitive, `void` or array "
            "return type is not judged."
        ),
        "primitive_void_array_return",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "The exemption belongs to one field: a method that "
            "returns its neighbour field is judged."
        ),
        "initialised_list_of",
        "exempt_neighbour",
    ),
    (
        IMM_005,
        0,
        "A method annotated `@Override` is not exempt.",
        "private_method",
        "override_not_exempt",
    ),
    (
        IMM_005,
        0,
        (
            "Once for each fault: two `return` statements of fields "
            "are two findings."
        ),
        RETURNS_COPY,
        "two_returns",
    ),
    (
        IMM_005,
        0,
        (
            "The method of a nested class is judged, at its own "
            "`return`."
        ),
        RETURNS_COPY,
        "nested_class",
    ),
    (
        IMM_005,
        0,
        (
            "A return type written in full, `java.util.List`, is a "
            "JDK name and fails."
        ),
        RETURNS_COPY,
        "qualified_return_type",
    ),
    (
        IMM_005,
        0,
        "A simple name that is not imported is not a JDK name.",
        "no_import",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A wildcard import does not make a simple name a JDK name, "
            "since only a single-type import does."
        ),
        "wildcard_import",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A name imported from another package is not a JDK name.",
        "other_package",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        "A file of kind application is judged.",
        RETURNS_COPY,
        "application_kind",
    ),
    (
        IMM_005,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        RETURN_LIST,
    ),
    (
        IMM_005,
        0,
        (
            "A static field initialised with a call of `of` on a new "
            "object, `new Maker().of(\"a\")`, is not initialised with "
            "`List.of`, `Set.of` or `Map.of`: it is judged."
        ),
        "initialised_list_of",
        "initialised_new_object_chain",
    ),
    (
        IMM_005,
        0,
        (
            "A field initialised with a chain that has a call before "
            "its last call is judged by the last call: "
            "`Registry.open().copyNames()` begins with `copy` and is "
            "exempt; `Registry.open().list()` is not, nor is "
            "`Registry.List().of(\"a\")`, which is not `List.of`."
        ),
        "initialised_chain_copy",
        "initialised_call_chain",
    ),
]
