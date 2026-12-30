# python-kind: library
"""The clauses of CMT-004, one for each statement.

An annotation `@SuppressWarnings` or `@SuppressFBWarnings` is a finding,
with any value: a string, an array, a named `value =`, other elements,
or none. The finding is at the `@` of the annotation (the standard's
position row for CMT-004), once for each fault: every such annotation is
a finding, so a declaration with two of them gives two, and an
annotation after another one on the same line is reported at its own
`@`. The annotation is judged wherever it can stand: on a type, a
method, a constructor, a field, a parameter and a local variable. A name
in a comment, in a string or in an import is not an annotation, and
another annotation, even one whose name begins with the same letters, is
not judged. The rule is for every kind: a file of kind application,
library or test is judged, and so is a file with no valid kind line. A
file that does not parse is judged by STRUCT-001 only.

Jon's readings (Q192): (4) an annotation written with its package counts
by its last part, so `@java.lang.SuppressWarnings` and
`@edu.umd.cs.findbugs.annotations.SuppressFBWarnings` are findings; (5)
one finding for each annotation, at its `@`.
"""

__all__ = ["CLAUSES"]

CMT_004 = "CMT-004"
OTHER = "other_annotations"
METHOD = "suppress_warnings_method"

CLAUSES = [
    (
        CMT_004,
        0,
        (
            "A `@SuppressWarnings` annotation on a method fails, at its "
            "`@`."
        ),
        OTHER,
        METHOD,
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation on a class fails.",
        OTHER,
        "suppress_warnings_class",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation on a field fails.",
        OTHER,
        "suppress_warnings_field",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation on a local variable fails.",
        OTHER,
        "suppress_warnings_local",
    ),
    (
        CMT_004,
        0,
        (
            "A `@SuppressWarnings` annotation on a parameter fails, at "
            "its `@`."
        ),
        OTHER,
        "suppress_warnings_parameter",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation on a constructor fails.",
        OTHER,
        "suppress_warnings_constructor",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation with an array value fails.",
        OTHER,
        "array_value",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressWarnings` annotation with a named `value =` fails.",
        OTHER,
        "named_value",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressFBWarnings` annotation with a value fails.",
        OTHER,
        "suppress_fb_warnings_value",
    ),
    (
        CMT_004,
        0,
        (
            "A `@SuppressFBWarnings` annotation with a value and a "
            "justification fails."
        ),
        OTHER,
        "suppress_fb_warnings_justification",
    ),
    (
        CMT_004,
        0,
        "A `@SuppressFBWarnings` annotation with no value fails.",
        OTHER,
        "suppress_fb_warnings_no_value",
    ),
    (
        CMT_004,
        0,
        (
            "An annotation after another annotation on the same line is "
            "reported at its own `@`."
        ),
        OTHER,
        "after_another_annotation",
    ),
    (
        CMT_004,
        0,
        (
            "Once for each fault: two suppression annotations are two "
            "findings."
        ),
        OTHER,
        "two_annotations",
    ),
    (
        CMT_004,
        0,
        "Other annotations, such as `@Deprecated` and `@Override`, pass.",
        OTHER,
        METHOD,
    ),
    (
        CMT_004,
        0,
        (
            "An annotation whose name only begins with "
            "`SuppressWarnings` is another annotation: not judged."
        ),
        "longer_annotation_name",
        METHOD,
    ),
    (
        CMT_004,
        0,
        (
            "The name in a comment, in a Javadoc comment and in a string "
            "literal is not an annotation: not judged."
        ),
        "text_not_annotation",
        METHOD,
    ),
    (
        CMT_004,
        0,
        "An import of the annotation is not the annotation: not judged.",
        "import_only",
        METHOD,
    ),
    (
        CMT_004,
        0,
        (
            "An annotation written with its package counts by its last "
            "part: `@java.lang.SuppressWarnings` fails, at its `@`."
        ),
        OTHER,
        "qualified_suppress_warnings",
    ),
    (
        CMT_004,
        0,
        (
            "`@edu.umd.cs.findbugs.annotations.SuppressFBWarnings` "
            "counts by its last part and fails, at its `@`."
        ),
        OTHER,
        "qualified_suppress_fb_warnings",
    ),
    (
        CMT_004,
        0,
        "A file of kind application is judged.",
        OTHER,
        "application_kind",
    ),
    (
        CMT_004,
        0,
        "A file of kind test is judged.",
        OTHER,
        "test_kind_judged",
    ),
    (
        CMT_004,
        0,
        "A file with no valid kind line is judged: the rule is for all kinds.",
        OTHER,
        "no_kind_line",
    ),
    (
        CMT_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        METHOD,
    ),
]
