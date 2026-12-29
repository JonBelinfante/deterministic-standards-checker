# python-kind: library
"""The clauses of CLS-007, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `cls_007.py`.
"""

__all__ = ["CLAUSES"]

CLS_007 = "CLS-007"
USED_FIELD = "used_field"
UNUSED_FIELD = "unused_field"
UNUSED_METHOD = "unused_method"
NOT_PARSED = "not_parsed"
OVERLOAD_USED_ONLY_BY_OVERLOAD = "overload_used_only_by_overload"
INNER_BODIES_USED = "inner_bodies_used"

CLAUSES = [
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
        OVERLOAD_USED_ONLY_BY_OVERLOAD,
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
        OVERLOAD_USED_ONLY_BY_OVERLOAD,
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
        OVERLOAD_USED_ONLY_BY_OVERLOAD,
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
        INNER_BODIES_USED,
        "local_class_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A private field and a private method of an anonymous "
            "class are judged."
        ),
        INNER_BODIES_USED,
        "anonymous_class_judged",
    ),
    (
        CLS_007,
        0,
        (
            "A private field and a private method in the body of an "
            "enum constant are judged."
        ),
        INNER_BODIES_USED,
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
