# python-kind: library
"""The clauses of FUNC-002, one for each statement.

A method or constructor is at most 40 lines, counted from its first
annotation or modifier to its closing brace, both lines included. A
finding is at the name token of the method or constructor (not at the
annotation), once for each one over the limit. A declaration with
neither starts at its first token, and a compact constructor of a
record is a constructor. An initialiser block is not judged. The
lines of a class declared inside a method count in that method, as
the text counts from the first modifier to the closing brace.
"""

__all__ = ["CLAUSES"]

FUNC_002 = "FUNC-002"
AT_40 = "forty_lines"
AT_41 = "forty_one_lines"
ANNOTATION_AT_41 = "annotation_makes_41"
HOLDER_AT_40 = "holder_includes_inner_at_40"

CLAUSES = [
    (
        FUNC_002,
        0,
        (
            "A method of 40 lines passes; one of 41 fails, at its "
            "name token."
        ),
        AT_40,
        AT_41,
    ),
    (
        FUNC_002,
        0,
        (
            "The count starts at the first annotation: a method of "
            "40 lines with its annotation passes, and a method that "
            "is 40 lines without its annotation fails with it, at "
            "the name token on the line below the annotation."
        ),
        "annotation_line_counts",
        ANNOTATION_AT_41,
    ),
    (
        FUNC_002,
        0,
        "A Javadoc comment before the declaration does not count.",
        "javadoc_not_counted",
        AT_41,
    ),
    (
        FUNC_002,
        0,
        (
            "An ordinary comment before the first annotation does "
            "not count."
        ),
        "comment_above_annotation_not_counted",
        ANNOTATION_AT_41,
    ),
    (
        FUNC_002,
        0,
        "Blank lines count: 40 lines with blank lines pass, 41 fail.",
        "blank_lines_at_40",
        "blank_lines_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "Comment lines count, line comments and the lines of a "
            "block comment alike: 40 pass, 41 fail."
        ),
        "comment_lines_at_40",
        "comment_lines_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "A constructor is judged like a method, at its name "
            "token."
        ),
        "constructor_at_40",
        "constructor_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "Once for each method: a method of 60 lines gives one "
            "finding."
        ),
        AT_40,
        "sixty_lines",
    ),
    (
        FUNC_002,
        0,
        "Each method over the limit gives its own finding.",
        AT_40,
        "two_long_methods",
    ),
    (
        FUNC_002,
        0,
        (
            "The lines of a class declared inside a method count in "
            "the method that holds it."
        ),
        HOLDER_AT_40,
        "holder_counts_inner_lines",
    ),
    (
        FUNC_002,
        0,
        (
            "A method of a class declared inside is judged on its "
            "own, at its own name token, as well as the method that "
            "holds it."
        ),
        HOLDER_AT_40,
        "inner_method_over_40",
    ),
    (
        FUNC_002,
        0,
        (
            "A default method of an interface is a method, and its "
            "modifier `default` starts the count."
        ),
        "default_method_at_40",
        "default_method_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "A method of an anonymous class is judged on its own, at "
            "its own name token, as well as the method that holds it."
        ),
        HOLDER_AT_40,
        "anonymous_class_method_over_40",
    ),
    (
        FUNC_002,
        0,
        (
            "A method of a local record is judged on its own, at its "
            "own name token, as well as the method that holds it."
        ),
        HOLDER_AT_40,
        "local_record_method_over_40",
    ),
    (
        FUNC_002,
        0,
        (
            "A method of a local enum is judged on its own, at its "
            "own name token, as well as the method that holds it."
        ),
        HOLDER_AT_40,
        "local_enum_method_over_40",
    ),
    (
        FUNC_002,
        0,
        (
            "A method of a local interface is judged on its own, at "
            "its own name token, as well as the method that holds it."
        ),
        HOLDER_AT_40,
        "local_interface_method_over_40",
    ),
    (
        FUNC_002,
        0,
        (
            "A method with neither annotation nor modifier is counted "
            "from the first token of its declaration: 40 lines pass, "
            "41 fail."
        ),
        "no_modifier_at_40",
        "no_modifier_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "A compact constructor of a record is a constructor: it "
            "is judged, at its name."
        ),
        "compact_constructor_at_40",
        "compact_constructor_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "An initialiser block is not judged: a static block and "
            "an instance block of 46 lines pass."
        ),
        "initialiser_not_judged",
        AT_41,
    ),
    (
        FUNC_002,
        0,
        "A file of kind application is judged.",
        AT_40,
        "application_kind_at_41",
    ),
    (
        FUNC_002,
        0,
        "A file of kind test is judged.",
        AT_40,
        "test_kind_at_41",
    ),
    (
        FUNC_002,
        0,
        "A file with no valid kind line is judged too.",
        AT_40,
        "no_kind_line_at_41",
    ),
    (
        FUNC_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        AT_41,
    ),
]
