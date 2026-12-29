# python-kind: library
"""The clauses of IMM-005, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `imm_005.py`.
"""

__all__ = ["CLAUSES"]

IMM_005 = "IMM-005"
RETURNS_COPY = "returns_copy"
RETURN_LIST = "return_list"
NEW_ARRAY_LIST = "initialised_new_array_list"
SYNCHRONIZED = "synchronized_wrapper"
NOT_PARSED = "not_parsed"
INITIALISED_LIST_OF = "initialised_list_of"
CONSTRUCTOR_LIST_OF = "constructor_list_of"
CONSTRUCTOR_COPY_CALL = "constructor_copy_call"

CLAUSES = [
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
        CONSTRUCTOR_LIST_OF,
        "initialiser_block_not_exempt",
    ),
    (
        IMM_005,
        0,
        (
            "A field with one exempt and one non-exempt assignment in "
            "its constructors stays judged."
        ),
        CONSTRUCTOR_LIST_OF,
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
        CONSTRUCTOR_COPY_CALL,
        "factory_chain",
    ),
    (
        IMM_005,
        0,
        (
            "A field assigned with a qualified call chain whose last "
            "call is not exempt (`Lists.make().build()`) is judged."
        ),
        CONSTRUCTOR_COPY_CALL,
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
        CONSTRUCTOR_LIST_OF,
        "other_assignment_no_effect",
    ),
    (
        IMM_005,
        0,
        "An array element assignment has no effect on the field.",
        CONSTRUCTOR_LIST_OF,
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
        INITIALISED_LIST_OF,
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
        INITIALISED_LIST_OF,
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
