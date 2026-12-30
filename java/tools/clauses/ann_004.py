# python-kind: library
"""The clauses of ANN-004, one for each statement.

An annotation argument that is an array with exactly one element is
written without braces: `@Target({ElementType.TYPE})` is a finding, and
so is `roles = {"admin"}`. The finding is at the `@` of the annotation
(the standard's position row for ANN-004), once for each annotation,
however many of its arguments are at fault (the count table:
"annotation, however many arguments are at fault"). A trailing comma
does not make a second element. An empty array `{}` and an array of two
or more elements are not judged. The element may be of any kind: a
string, a class literal, a number, a constant, an annotation. The
annotation is judged wherever it can stand: on a type, a method, a
field, a parameter and a local variable. An annotation inside the
arguments of another is judged on its own and reported at its own `@`;
an outer annotation whose array holds one inner annotation is reported
at its own `@`. An ordinary array initialiser (`String[] x = {"a"};`) is
not an annotation argument. The rule is for every kind: a file of kind
application, library or test is judged, and so is a file with no valid
kind line. A file that does not parse is judged by STRUCT-001 only.

The default value of an element in an annotation type: "The same holds
for the default value of an element in an annotation type". `String[]
roles() default {"admin"};` stands in no annotation, so the position row
of the standard ("the `@` of the annotation") does not reach it. Jon
approved the reading (the open point raised with the first samples): a
default of one braced element is a finding, reported at the `{` of the
default value (the first token of the faulty expression), once for each
such default. Two faulty defaults in one annotation type are two
findings. A default written as a single value without braces, and a
default of `{}` or of two or more elements, are sampled, and pass.
"""

__all__ = ["CLAUSES"]

ANN_004 = "ANN-004"
NO_BRACES = "no_braces"
TARGET_BRACES = "target_braces"
NAMED_BRACES = "named_braces"
NOT_PARSED = "not_parsed"

DEFAULT_VALUES_NOT_JUDGED = "default_values_not_judged"

CLAUSES = [
    (
        ANN_004,
        0,
        (
            "`@Target({ElementType.TYPE})` fails, at its `@`; "
            "`@Target(ElementType.TYPE)` passes."
        ),
        "target_short",
        TARGET_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "A named argument is judged: `roles = {\"admin\"}` fails, "
            "`roles = \"admin\"` passes."
        ),
        NO_BRACES,
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "A trailing comma does not make a second element: "
            "`{\"admin\",}` fails."
        ),
        "two_with_trailing_comma",
        "trailing_comma",
    ),
    (
        ANN_004,
        0,
        (
            "A comma inside a string is not a separator: "
            "`{\"admin,staff\"}` is one element and fails."
        ),
        NO_BRACES,
        "comma_in_string",
    ),
    (
        ANN_004,
        0,
        "An empty array `{}` is not judged.",
        "empty_array",
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "An array of two or more elements is not judged, also an "
            "array of annotations."
        ),
        "two_elements",
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "Once for each annotation: two arguments at fault in one "
            "annotation are one finding."
        ),
        NO_BRACES,
        "two_faulty_one_finding",
    ),
    (
        ANN_004,
        0,
        (
            "An annotation with one array at fault and one array that "
            "is sound is one finding."
        ),
        NO_BRACES,
        "faulty_and_sound_array",
    ),
    (
        ANN_004,
        0,
        (
            "Once for each annotation: two annotations at fault are two "
            "findings."
        ),
        NO_BRACES,
        "two_annotations",
    ),
    (
        ANN_004,
        0,
        (
            "The one element may be of any kind: a class literal, a "
            "number, a constant."
        ),
        NO_BRACES,
        "elements_of_any_kind",
    ),
    (
        ANN_004,
        0,
        (
            "An array of one inner annotation fails, at the `@` of the "
            "outer annotation: `@Outer({@Inner(\"a\")})`."
        ),
        NO_BRACES,
        "outer_array_of_annotation",
    ),
    (
        ANN_004,
        0,
        (
            "An inner annotation is judged on its own, at its own `@`: "
            "in `@Outer(@Inner({\"a\"}))` the finding is at `@Inner`."
        ),
        NO_BRACES,
        "inner_array",
    ),
    (
        ANN_004,
        0,
        (
            "An annotation written with its package, "
            "`@javax.annotation.security.RolesAllowed({\"admin\"})`, is "
            "judged."
        ),
        NO_BRACES,
        "qualified_braces",
    ),
    (
        ANN_004,
        0,
        "An annotation on a class is judged.",
        NO_BRACES,
        "braces_on_class",
    ),
    (
        ANN_004,
        0,
        (
            "An annotation on a field, on a parameter and on a local "
            "variable is judged."
        ),
        NO_BRACES,
        "braces_on_variables",
    ),
    (
        ANN_004,
        0,
        (
            "An array whose braces and element stand on several lines "
            "is judged, at the `@` on its first line."
        ),
        NO_BRACES,
        "braces_on_several_lines",
    ),
    (
        ANN_004,
        0,
        (
            "A comment and white space inside the braces do not make a "
            "second element."
        ),
        NO_BRACES,
        "braces_with_comment",
    ),
    (
        ANN_004,
        0,
        (
            "An ordinary array initialiser is not an annotation "
            "argument: `String[] x = {\"a\"};` and "
            "`new String[] {\"a\"}` pass."
        ),
        "ordinary_arrays",
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "The body of a `default` method of an interface is not the "
            "default value of an annotation element."
        ),
        "default_method_body",
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "In an annotation type, a default written as a single value "
            "without braces passes; a default of `{}` or of two or more "
            "elements is not judged."
        ),
        DEFAULT_VALUES_NOT_JUDGED,
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        (
            "In an annotation type, a default of one braced element "
            "fails, at the `{` of the default value: "
            "`String[] roles() default {\"admin\"};`."
        ),
        DEFAULT_VALUES_NOT_JUDGED,
        "default_braces_single",
    ),
    (
        ANN_004,
        0,
        (
            "Once for each default: two defaults of one braced element "
            "in one annotation type are two findings, and a default of "
            "`{}` between them is not judged."
        ),
        DEFAULT_VALUES_NOT_JUDGED,
        "default_braces_two_defaults",
    ),
    (
        ANN_004,
        0,
        (
            "Text in a comment, in a Javadoc comment and in a string "
            "that looks like `@Secured({\"admin\"})` is not an "
            "annotation."
        ),
        "text_not_annotation",
        NAMED_BRACES,
    ),
    (
        ANN_004,
        0,
        "A file of kind application is judged.",
        NO_BRACES,
        "application_kind",
    ),
    (
        ANN_004,
        0,
        "A file of kind test is judged.",
        NO_BRACES,
        "test_kind_judged",
    ),
    (
        ANN_004,
        0,
        (
            "A file with no valid kind line is judged: the rule is for "
            "all kinds."
        ),
        NO_BRACES,
        "no_kind_line",
    ),
    (
        ANN_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NAMED_BRACES,
    ),
]
