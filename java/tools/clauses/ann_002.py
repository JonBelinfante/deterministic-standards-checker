# python-kind: library
"""The clauses of ANN-002, one for each statement.

A marker annotation, one with no arguments, is written without
parentheses: `@Override()` is a finding, at its `@` (the standard's
position row for ANN-002), once for each such annotation. The annotation
is judged wherever it can stand: on a type, a method, a constructor, a
field, a parameter, a local variable, an enum constant, a record
component, and inside a type (`List<@Nullable() String>`). An annotation
inside the arguments of another is judged on its own and reported at its
own `@`. White space or a comment between the parentheses, or between
the name and the parentheses, does not give the annotation an argument.
An annotation with any argument, even `{}`, is not a marker annotation.
The element of an annotation type (`String value();`) is not an
annotation. The rule is for every kind: a file of kind application,
library or test is judged, and so is a file with no valid kind line. A
file that does not parse is judged by STRUCT-001 only.
"""

__all__ = ["CLAUSES"]

ANN_002 = "ANN-002"
MARKER_OK = "marker_without_parens"
EMPTY_PARENS = "empty_parens_method"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        ANN_002,
        0,
        "A marker annotation written `@Override()` fails, at its `@`.",
        MARKER_OK,
        EMPTY_PARENS,
    ),
    (
        ANN_002,
        0,
        "A marker annotation on a class is judged.",
        MARKER_OK,
        "empty_parens_class",
    ),
    (
        ANN_002,
        0,
        "A marker annotation on a constructor is judged.",
        MARKER_OK,
        "empty_parens_constructor",
    ),
    (
        ANN_002,
        0,
        (
            "A marker annotation on a field, on a parameter and on a "
            "local variable is judged."
        ),
        MARKER_OK,
        "empty_parens_variables",
    ),
    (
        ANN_002,
        0,
        "A marker annotation on an enum constant is judged.",
        MARKER_OK,
        "empty_parens_enum_constant",
    ),
    (
        ANN_002,
        0,
        "A marker annotation on a record component is judged.",
        MARKER_OK,
        "empty_parens_record_component",
    ),
    (
        ANN_002,
        0,
        (
            "A marker annotation inside a type, on a type argument, is "
            "judged."
        ),
        MARKER_OK,
        "empty_parens_type_argument",
    ),
    (
        ANN_002,
        0,
        (
            "An annotation written with its package, "
            "`@java.lang.Override()`, is judged."
        ),
        MARKER_OK,
        "qualified_empty_parens",
    ),
    (
        ANN_002,
        0,
        (
            "White space or a comment inside the parentheses, or white "
            "space before them, does not give the annotation an "
            "argument: `@Override( )`, `@Override ()` and "
            "`@Override(/* none */)` fail."
        ),
        MARKER_OK,
        "empty_parens_with_space",
    ),
    (
        ANN_002,
        0,
        "Once for each annotation: two markers with `()` are two findings.",
        MARKER_OK,
        "two_markers",
    ),
    (
        ANN_002,
        0,
        (
            "An annotation inside the arguments of another is judged on "
            "its own, at its own `@`: in `@Outer(@Inner())` the finding "
            "is at `@Inner`."
        ),
        MARKER_OK,
        "nested_empty_parens",
    ),
    (
        ANN_002,
        0,
        (
            "An annotation with an argument is not a marker annotation: "
            "`@Named(\"\")`, `@Target({})` and `@Task(name = \"run\")` "
            "pass."
        ),
        "annotation_with_arguments",
        EMPTY_PARENS,
    ),
    (
        ANN_002,
        0,
        (
            "The element of an annotation type, `String value();`, is "
            "not an annotation."
        ),
        "annotation_type_element",
        EMPTY_PARENS,
    ),
    (
        ANN_002,
        0,
        (
            "Text in a comment, in a Javadoc comment and in a string "
            "that looks like `@Override()` is not an annotation."
        ),
        "text_not_annotation",
        EMPTY_PARENS,
    ),
    (
        ANN_002,
        0,
        "A file of kind application is judged.",
        MARKER_OK,
        "application_kind",
    ),
    (
        ANN_002,
        0,
        "A file of kind test is judged.",
        MARKER_OK,
        "test_kind_judged",
    ),
    (
        ANN_002,
        0,
        (
            "A file with no valid kind line is judged: the rule is for "
            "all kinds."
        ),
        MARKER_OK,
        "no_kind_line",
    ),
    (
        ANN_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        EMPTY_PARENS,
    ),
]
