# python-kind: library
"""The clauses of ANN-003, one for each statement.

An annotation whose only argument is named `value` is written without
the name: `@Retention(value = RetentionPolicy.RUNTIME)` is a finding, at
the `@` of the annotation (the standard's position row for ANN-003),
once for each such annotation. The value may be any expression: a
string, a constant, a number, a class literal or an array. The
annotation is judged wherever it can stand: on a type, a method, a
field, a parameter and a local variable. An annotation inside the
arguments of another is judged on its own and reported at its own `@`.
The spacing of `value = ` does not matter. Not judged: an annotation
that has another argument beside `value`; a sole argument with another
name, in any letter case; the short form; an element named `value` in an
annotation type. The rule is for every kind: a file of kind application,
library or test is judged, and so is a file with no valid kind line. A
file that does not parse is judged by STRUCT-001 only.
"""

__all__ = ["CLAUSES"]

ANN_003 = "ANN-003"
SHORT_FORM = "short_form_everywhere"
VALUE_ON_METHOD = "value_on_method"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        ANN_003,
        0,
        (
            "`@Retention(value = RetentionPolicy.RUNTIME)` fails, at its "
            "`@`; `@Retention(RetentionPolicy.RUNTIME)` passes."
        ),
        "retention_short",
        "retention_value",
    ),
    (
        ANN_003,
        0,
        "An annotation on a method whose only argument is `value` fails.",
        SHORT_FORM,
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        "An annotation on a class whose only argument is `value` fails.",
        SHORT_FORM,
        "value_on_class",
    ),
    (
        ANN_003,
        0,
        (
            "An annotation on a field, on a parameter and on a local "
            "variable is judged too."
        ),
        SHORT_FORM,
        "value_on_variables",
    ),
    (
        ANN_003,
        0,
        "The spacing does not matter: `@Named(value=\"run\")` fails.",
        SHORT_FORM,
        "value_without_spaces",
    ),
    (
        ANN_003,
        0,
        (
            "An array is a value like any other: `value = {\"a\", \"b\"}` "
            "fails."
        ),
        SHORT_FORM,
        "value_with_array",
    ),
    (
        ANN_003,
        0,
        (
            "The value may be a constant, an expression or a class "
            "literal."
        ),
        SHORT_FORM,
        "value_of_any_kind",
    ),
    (
        ANN_003,
        0,
        (
            "An annotation written with its package, "
            "`@javax.inject.Named(value = \"run\")`, is judged."
        ),
        SHORT_FORM,
        "qualified_value",
    ),
    (
        ANN_003,
        0,
        (
            "Once for each annotation: two annotations with `value =` "
            "are two findings."
        ),
        SHORT_FORM,
        "two_annotations",
    ),
    (
        ANN_003,
        0,
        (
            "An annotation inside the arguments of another is judged "
            "too, at its own `@`: `@Outer(value = @Inner(value = 1))` "
            "gives two findings."
        ),
        SHORT_FORM,
        "nested_value",
    ),
    (
        ANN_003,
        0,
        (
            "An inner annotation is judged on its own: in "
            "`@Outer(@Inner(value = 1))` the finding is at `@Inner` "
            "only."
        ),
        SHORT_FORM,
        "inner_value_only",
    ),
    (
        ANN_003,
        0,
        (
            "An annotation that has another argument beside `value` is "
            "not judged, whatever the order."
        ),
        "value_with_other_argument",
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        (
            "A sole argument with another name passes: `name`, `values` "
            "and `Value`."
        ),
        "other_name",
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        (
            "A sole argument that is a constant called `value` or "
            "`VALUE`, with no `value =`, passes."
        ),
        "value_constant",
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        (
            "The element `String value();` of an annotation type is "
            "not an annotation argument."
        ),
        "value_element_not_judged",
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        (
            "Text in a comment, in a Javadoc comment and in a string "
            "that looks like `@Named(value = 1)` is not an annotation."
        ),
        "text_not_annotation",
        VALUE_ON_METHOD,
    ),
    (
        ANN_003,
        0,
        "A file of kind application is judged.",
        SHORT_FORM,
        "application_kind",
    ),
    (
        ANN_003,
        0,
        "A file of kind test is judged.",
        SHORT_FORM,
        "test_kind_judged",
    ),
    (
        ANN_003,
        0,
        (
            "A file with no valid kind line is judged: the rule is for "
            "all kinds."
        ),
        SHORT_FORM,
        "no_kind_line",
    ),
    (
        ANN_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        VALUE_ON_METHOD,
    ),
]
