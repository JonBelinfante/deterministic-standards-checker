# python-kind: library
"""The clauses of CLS-007, one for each statement.

A `private` field or method whose name appears as an identifier nowhere
else in the file is a finding, at the name token of the member (the
standard's table has the row for CLS-007). The rule is judged in files
of every kind.

Jon's reading (28 December 2026): the declaration of an overload is not
a use of the name, and a method name is reported once, at the first
overload (the standard's count table has no row for this yet, and the
rule text does not say it). A field is reported once for each
declarator, at the name token of that declarator (the same reading as
CLS-002, that each declarator is one field).

The text takes a name to appear as an identifier token, so a name in a
comment or a string, or as part of a longer identifier, is not a use.

Jon's readings 22 to 27 (28 December 2026, java-part2-readings.md):

22. A name used only inside the bodies of its own overloads (a private
    method that calls itself, or that only another uncalled overload of
    the same name calls) is not used, and is reported.
23. The declaration of another member of the same name (a private
    field beside a method `size()`, or the same private field name in
    two types) is never a use.
24. One finding for each method name, at the first judged overload (the
    first that is private and has no annotation); an annotation exempts
    only its own member.
25. A name in a Javadoc `{@link}` is not a use (a Javadoc comment is a
    comment).
26. The private members of a local class, an anonymous class and the
    body of an enum constant are judged.
27. Each declarator is one field; a private nested type and a record
    component are not judged (their private members are).

Four more readings, approved by Jon on 28 December 2026, settle what
was once left open ("Not sampled / open points"):

a. A non-private or annotated overload that nothing in the file calls,
   but which calls a private overload of its name, counts as a use: the
   private overload is not reported (reading 22 holds only for a caller
   that is itself private and judged).
b. A private field named only inside its own initialiser is not used,
   and is reported (the initialiser is part of its declaration).
c. One finding for each name, for each type and for each kind: the same
   unused private method name in two types is two findings, and an
   unused private field and an unused private method that share a name
   are two findings.
"""

__all__ = ["CLAUSES"]

CLS_007 = "CLS-007"
USED_FIELD = "used_field"
UNUSED_FIELD = "unused_field"
USED_METHOD = "used_method"
UNUSED_METHOD = "unused_method"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CLS_007,
        0,
        (
            "A private field whose name appears nowhere else fails, at "
            "the name token of the field; one that is read passes."
        ),
        USED_FIELD,
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "A private method whose name appears nowhere else fails, "
            "at the name token of the method; one that is called "
            "passes."
        ),
        USED_METHOD,
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        "A use of a field as `this.name` counts.",
        "used_this_field",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A use of a field as `other.name` counts.",
        "used_other_field",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A use of a method as `this.name(...)` counts.",
        "used_this_method",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        "A use of a method as `this::name` counts.",
        "used_reference_this",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        "A use of a method as `Type::name` counts.",
        "used_reference_type",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        "A parameter of the same name as a field counts as a use.",
        "field_name_as_parameter",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A local variable of the same name as a field counts as a use.",
        "field_name_as_local",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "A local variable of the same name as a method counts as "
            "a use."
        ),
        "method_name_as_local",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        (
            "A method that only an unused method calls is used: only "
            "the unused one is reported."
        ),
        USED_METHOD,
        "used_only_by_unused_method",
    ),
    (
        CLS_007,
        0,
        (
            "All overloads of one name count together: a call of one "
            "makes them all used; with no call, the declaration of an "
            "overload is not a use, and the name is reported, at the "
            "first overload."
        ),
        "overloads_one_used",
        "overloads_unused",
    ),
    (
        CLS_007,
        0,
        (
            "One finding for each name, not for each overload: two "
            "names with two overloads each are two findings, each at "
            "its first overload."
        ),
        USED_METHOD,
        "overloads_two_names",
    ),
    (
        CLS_007,
        0,
        (
            "A field that is assigned but never read is not judged: "
            "the assignment is a use of the name."
        ),
        "assigned_never_read",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A private static final field is a field and is judged.",
        USED_FIELD,
        "static_private_unused",
    ),
    (
        CLS_007,
        0,
        (
            "Each variable of a field declaration is a field: in "
            "`private int used, unused;` the finding is at `unused`."
        ),
        USED_FIELD,
        "declarator_unused",
    ),
    (
        CLS_007,
        0,
        "A private member of a nested class is judged.",
        "used_by_enclosing_type",
        "nested_type_member_unused",
    ),
    (
        CLS_007,
        0,
        (
            "A private method of an enum, a record and an interface "
            "is judged, each at its own name token."
        ),
        USED_METHOD,
        "types_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A use in another type of the file counts: a nested class "
            "reads the private field of the class that holds it."
        ),
        "used_in_other_type",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "A use in another type of the file counts: the class that "
            "holds a nested class reads its private field."
        ),
        "used_by_enclosing_type",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "A member that is not private (package, protected, "
            "public) is not judged."
        ),
        "non_private_not_judged",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A private nested type is not a field or a method: not judged.",
        "private_type_not_judged",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A record component is not a private field in the text.",
        "record_component_not_judged",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A local variable and a parameter are not judged.",
        "local_variable_not_judged",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A field that has an annotation is not judged.",
        "annotated_field",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        "A method that has an annotation is not judged.",
        "annotated_method",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        (
            "Any annotation exempts, whatever its name, simple or "
            "qualified."
        ),
        "annotated_other",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "An annotation on a parameter of the method is not an "
            "annotation of the member."
        ),
        USED_METHOD,
        "annotated_parameter_not_exempt",
    ),
    (
        CLS_007,
        0,
        (
            "An annotation on the class does not exempt its members."
        ),
        USED_FIELD,
        "annotated_class_not_exempt",
    ),
    (
        CLS_007,
        0,
        "A field named `serialVersionUID` is not judged.",
        "serial_version_uid",
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "Only a field is exempt by that name: a method named "
            "`serialVersionUID` is judged."
        ),
        "serial_version_uid",
        "serial_version_uid_method",
    ),
    (
        CLS_007,
        0,
        (
            "A method named `readObject`, `readObjectNoData`, "
            "`readResolve`, `writeObject` or `writeReplace` is not "
            "judged."
        ),
        "serialisation_methods",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        (
            "Only a method is exempt by those names: a field named "
            "`readObject` is judged."
        ),
        "serialisation_methods",
        "exempt_name_as_field",
    ),
    (
        CLS_007,
        0,
        (
            "A name that is near one of the five (`readObjects`, "
            "`writeObjectNow`, `readresolve`) is not exempt: three "
            "findings, one for each."
        ),
        "serialisation_methods",
        "method_name_lookalikes",
    ),
    (
        CLS_007,
        0,
        "A constructor is not judged, however it is declared.",
        "constructor_not_judged",
        UNUSED_METHOD,
    ),
    (
        CLS_007,
        0,
        (
            "The name in a comment or a string literal is not a use "
            "of it."
        ),
        USED_FIELD,
        "comment_and_string_not_a_use",
    ),
    (
        CLS_007,
        0,
        (
            "A longer identifier that contains the name (`counter`, "
            "`recount` for `count`) is not a use of it."
        ),
        USED_FIELD,
        "longer_identifier_not_a_use",
    ),
    (
        CLS_007,
        0,
        "Once per fault: an unused field and an unused method are two.",
        USED_FIELD,
        "two_unused",
    ),
    (
        CLS_007,
        0,
        "A file of kind application is judged.",
        USED_FIELD,
        "application_kind",
    ),
    (
        CLS_007,
        0,
        "A file of kind test is judged.",
        USED_FIELD,
        "test_kind",
    ),
    (
        CLS_007,
        0,
        "A file with no valid kind line is judged too.",
        USED_FIELD,
        "no_kind_line",
    ),
    (
        CLS_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        UNUSED_FIELD,
    ),
    (
        CLS_007,
        0,
        (
            "A private method that only calls itself is not used: "
            "the call in its own body is not a use, and the method is "
            "reported."
        ),
        "self_call_and_outside_use",
        "self_call_only",
    ),
    (
        CLS_007,
        0,
        (
            "A private method that only another overload of its name "
            "calls is not used when nothing else calls that name: it "
            "is reported once, at the first overload."
        ),
        "overloads_one_used",
        "overload_used_only_by_overload",
    ),
    (
        CLS_007,
        0,
        (
            "The declaration of another member of the same name is "
            "not a use: a private field beside a method of that name "
            "that does not read it is reported."
        ),
        "field_read_beside_method_same_name",
        "field_beside_method_same_name",
    ),
    (
        CLS_007,
        0,
        (
            "The declaration of another member of the same name is "
            "not a use: a private method beside a field of that name "
            "that nothing calls is reported."
        ),
        "method_called_beside_field_same_name",
        "method_beside_field_same_name",
    ),
    (
        CLS_007,
        0,
        (
            "The declaration of the same private field name in "
            "another type is not a use: two unused fields of one name "
            "in two types are two findings."
        ),
        "same_field_name_in_two_types_used",
        "same_field_name_in_two_types",
    ),
    (
        CLS_007,
        0,
        (
            "A non-private overload that nothing calls, but which "
            "calls a private overload of its name, is a use: that "
            "private overload is not reported, though a private "
            "caller that nothing calls does not save it."
        ),
        "public_overload_calls_private",
        "overload_used_only_by_overload",
    ),
    (
        CLS_007,
        0,
        (
            "An annotated overload that nothing calls, but which calls "
            "a private overload of its name, is a use: that private "
            "overload is not reported."
        ),
        "annotated_overload_calls_private",
        "overload_used_only_by_overload",
    ),
    (
        CLS_007,
        0,
        (
            "A private field named only inside its own initialiser is "
            "not used: it is reported, at the name token of the "
            "field; with a use outside the initialiser it passes."
        ),
        "field_initialiser_and_outside_use",
        "field_read_only_in_own_initialiser",
    ),
    (
        CLS_007,
        0,
        (
            "One finding for each name in each type: the same unused "
            "private method name in two types is two findings, one at "
            "each method."
        ),
        "same_method_name_in_two_types_used",
        "same_method_name_in_two_types",
    ),
    (
        CLS_007,
        0,
        (
            "One finding for each name of each kind: an unused "
            "private field and an unused private method that share a "
            "name are two findings, one at each name token."
        ),
        "field_and_method_same_name_both_used",
        "field_and_method_same_name_both_unused",
    ),
    (
        CLS_007,
        0,
        (
            "A method name is reported at the first judged overload: "
            "an earlier overload that is not private is skipped."
        ),
        "non_private_not_judged",
        "overloads_first_not_private",
    ),
    (
        CLS_007,
        0,
        (
            "A method name is reported at the first judged overload: "
            "an earlier overload that has an annotation is skipped, "
            "and the annotation exempts only its own member."
        ),
        "overloads_all_annotated",
        "overloads_first_annotated",
    ),
    (
        CLS_007,
        0,
        (
            "An annotation exempts only its own field: an unused "
            "private field beside it is still reported."
        ),
        "annotated_field",
        "annotated_field_neighbour_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A name in a Javadoc `{@link}` is not a use of it."
        ),
        "javadoc_link_and_real_use",
        "javadoc_link_not_a_use",
    ),
    (
        CLS_007,
        0,
        (
            "A private field and a private method of a local class "
            "are judged."
        ),
        "inner_bodies_used",
        "local_class_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A private field and a private method of an anonymous "
            "class are judged."
        ),
        "inner_bodies_used",
        "anonymous_class_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A private field and a private method in the body of an "
            "enum constant are judged."
        ),
        "inner_bodies_used",
        "enum_constant_body_judged",
    ),
    (
        CLS_007,
        0,
        (
            "Each declarator is one field: in `private int first, "
            "second;` two unused names are two findings, one at each "
            "name token."
        ),
        "declarators_both_used",
        "declarators_both_unused",
    ),
    (
        CLS_007,
        0,
        (
            "A private nested type is not judged, but a private "
            "member inside it is: one finding, at the member."
        ),
        "private_type_not_judged",
        "private_type_member_unused",
    ),
    (
        CLS_007,
        0,
        (
            "A record component is not judged, but an unused private "
            "member of the record is."
        ),
        "record_component_not_judged",
        "record_private_member_unused",
    ),
    (
        CLS_007,
        0,
        (
            "A private field whose initialiser ends in its own name "
            "(`private int count = this.count;`) and that is used "
            "nowhere else is reported, at the name token of the "
            "field: the declaration runs to the last token of the "
            "initialiser, and a name inside it is not a use."
        ),
        "field_initialiser_and_outside_use",
        "field_initialiser_ends_in_own_name",
    ),
]
