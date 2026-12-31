# python-kind: library
"""The clauses of IDIOM-008, one for each statement.

A `final` class with no annotation and no `extends` clause, that holds
only private final instance fields (at least one), one constructor that
assigns each field from the parameter of the same name, an accessor
named like each field that returns it, and no other instance member
except `equals`, `hashCode` and `toString`, is a finding at the name
token of the class, once for each class (not for each field). The rule
is judged in files of kind application and library only.

Jon's answers to the readings (Q158): static members (a constant, a
static method, a nested type) do not stop the finding; the parameters
and the assignments must both be in the order of the fields; a
constructor with a statement besides the assignments is not judged; and
only an annotation on the class counts, not one on a member. A `public`
class whose constructor is `private` is not judged; its clauses are in
the second part, `idiom_008_b.py`. The visibility of the accessors is
not judged. Every class in a sample has the two fields `name` and
`count`, or the one or none that the clause names.
"""

__all__ = ["CLAUSES"]

IDIOM_008 = "IDIOM-008"
RECORD = "already_a_record"
CANONICAL = "canonical_class"

CLAUSES = [
    (
        IDIOM_008,
        0,
        (
            "A record passes; a final class of two private final "
            "fields, a constructor that assigns each from the "
            "parameter of the same name, and an accessor for each "
            "fails, at the name token of the class and once, not for "
            "each field."
        ),
        RECORD,
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "The class must be `final`.",
        "not_final",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "A class with an annotation is not judged.",
        "annotated_class",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "A class with an `extends` clause is not judged.",
        "has_extends",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "Only `extends` is excluded: a class with an `implements` "
            "clause is judged."
        ),
        "has_extends",
        "has_implements",
    ),
    (
        IDIOM_008,
        0,
        "Every field must be private.",
        "field_not_private",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "Every field must be final.",
        "field_not_final",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "At least one field: a class with none passes, and one "
            "with a single field fails."
        ),
        "no_fields",
        "one_field",
    ),
    (
        IDIOM_008,
        0,
        "There must be one constructor: two constructors pass.",
        "two_constructors",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "A class with no constructor passes.",
        "no_constructor",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The constructor assigns each field from the parameter of "
            "the same name: a field assigned from a parameter of "
            "another name passes."
        ),
        "constructor_other_name",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "The constructor assigns each field: one that misses a field passes.",
        "constructor_misses_field",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A field assigned from something other than the "
            "parameter itself (`name.trim()`) passes."
        ),
        "constructor_transforms",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "In the order declared: a constructor whose parameters and "
            "assignments are both in the reverse of the order of the "
            "fields passes."
        ),
        "constructor_reversed_order",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "In the order declared: a constructor whose parameters are "
            "out of the order of the fields passes, though its "
            "assignments are in order."
        ),
        "parameters_out_of_order",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "In the order declared: a constructor whose assignments "
            "are out of the order of the fields passes, though its "
            "parameters are in order."
        ),
        "assignments_out_of_order",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A constructor with a statement besides the assignments "
            "(`Objects.requireNonNull(name);`) is not judged."
        ),
        "constructor_extra_statement",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A static constant does not stop the finding: it is not "
            "an instance member."
        ),
        RECORD,
        "static_constant",
    ),
    (
        IDIOM_008,
        0,
        "A static method does not stop the finding.",
        RECORD,
        "static_method",
    ),
    (
        IDIOM_008,
        0,
        "A nested type does not stop the finding.",
        RECORD,
        "nested_type",
    ),
    (
        IDIOM_008,
        0,
        (
            "Only an annotation on the class counts: an annotation on "
            "a field or on a method does not stop the finding."
        ),
        "annotated_class",
        "member_annotation",
    ),
    (
        IDIOM_008,
        0,
        "Every field has an accessor: a class that lacks one passes.",
        "accessor_missing",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The accessor is named like the field: `getName` is not "
            "`name`, and the class passes."
        ),
        "getter_not_named_like_field",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The accessor returns the field: one that returns "
            "`name.trim()` passes."
        ),
        "accessor_returns_other",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "An accessor that returns the field as `this.name` is an "
            "accessor too."
        ),
        "accessor_returns_other",
        "accessor_returns_this_field",
    ),
    (
        IDIOM_008,
        0,
        (
            "No other instance method: a class with one more instance "
            "method passes."
        ),
        "extra_instance_method",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "`equals`, `hashCode` and `toString` are the exceptions: "
            "a class that also has the three fails."
        ),
        "extra_instance_method",
        "equals_hash_code_to_string",
    ),
    (
        IDIOM_008,
        0,
        (
            "Once for each class: two such classes in one file are two "
            "findings, each at its own name."
        ),
        RECORD,
        "two_classes",
    ),
    (
        IDIOM_008,
        0,
        (
            "One declaration of two fields, `private final int a, b;`, "
            "is two private final fields: the class fails, with a "
            "constructor and an accessor for each."
        ),
        "no_fields",
        "multiple_declarators",
    ),
    (
        IDIOM_008,
        0,
        (
            "Brackets round a name do not hide it: `this.name = "
            "(name);` and `return (name);` in an otherwise "
            "record-shaped class fail."
        ),
        RECORD,
        "bracketed_names",
    ),
    (
        IDIOM_008,
        0,
        (
            "The target of an assignment is `this.name`: `Holder.name "
            "= name;` is not an assignment of the field."
        ),
        "other_target_assignment",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The target is the field itself: `this.name.value = name;` "
            "is not an assignment of the field."
        ),
        "nested_field_assignment",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The accessor returns the field itself: `return "
            "this.name.value;` is not a return of the field."
        ),
        "nested_field_return",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "The accessor returns the field, not a call: `return "
            "this.count();` does not return it."
        ),
        "accessor_calls_itself",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A `static { }` initialiser block is a static member and "
            "does not stop the finding."
        ),
        RECORD,
        "static_initialiser_block",
    ),
    (
        IDIOM_008,
        0,
        (
            "A plain `{ }` initialiser block is an instance member "
            "other than the three allowed, and the class passes."
        ),
        "instance_initialiser_block",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A constructor statement that is not an expression "
            "statement (an `if`) is not judged."
        ),
        "constructor_if_statement",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A constructor statement that is a call (`init(name);`) "
            "is not judged."
        ),
        "constructor_call_statement",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "An accessor has no parameter: `count(int extra)` is not "
            "an accessor, and the class passes."
        ),
        "accessor_with_parameter",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "An accessor body is the one `return`: a body with a call "
            "before it is not an accessor, and the class passes."
        ),
        "accessor_two_statements",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        "A file of kind application is judged.",
        RECORD,
        "application_kind",
    ),
    (
        IDIOM_008,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        CANONICAL,
    ),
    (
        IDIOM_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        CANONICAL,
    ),
]
