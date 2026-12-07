# python-kind: library
"""The clauses of CMT-001, one for each statement."""

__all__ = ["CLAUSES"]

CMT_001 = "CMT-001"
PROSE = "prose"
AN_ASSIGNMENT = "an_assignment"

CLAUSES = [
    (
        CMT_001,
        0,
        "A comment that is prose is allowed.",
        PROSE,
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "A comment that says `return value` is not code.",
        "return_value",
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "Words that look like code but do not parse are allowed.",
        "words_that_look_like_code",
        "a_call",
    ),
    (
        CMT_001,
        0,
        "An assignment fails.",
        PROSE,
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "An augmented assignment fails.",
        PROSE,
        "an_augmented_assignment",
    ),
    (
        CMT_001,
        0,
        "An annotated assignment with a value fails.",
        PROSE,
        "an_annotated_assignment_with_a_value",
    ),
    (
        CMT_001,
        0,
        "An annotation with no value is not an assignment.",
        "an_annotation_without_a_value",
        "an_annotated_assignment_with_a_value",
    ),
    (
        CMT_001,
        0,
        "An assignment to a tuple fails.",
        PROSE,
        "an_assignment_to_a_tuple",
    ),
    (
        CMT_001,
        0,
        "An assignment to an attribute fails.",
        PROSE,
        "an_assignment_to_an_attribute",
    ),
    (
        CMT_001,
        0,
        "A call with arguments fails.",
        PROSE,
        "a_call",
    ),
    (
        CMT_001,
        0,
        "A call with no arguments fails.",
        PROSE,
        "a_call_with_no_arguments",
    ),
    (
        CMT_001,
        0,
        "A method call fails.",
        PROSE,
        "a_method_call",
    ),
    (
        CMT_001,
        0,
        "A `def` header fails.",
        PROSE,
        "a_def_header",
    ),
    (
        CMT_001,
        0,
        "A `class` header fails.",
        PROSE,
        "a_class_header",
    ),
    (
        CMT_001,
        0,
        "An `if` header fails.",
        PROSE,
        "an_if_header",
    ),
    (
        CMT_001,
        0,
        "A `for` header fails.",
        PROSE,
        "a_for_header",
    ),
    (
        CMT_001,
        0,
        "A `while` header fails.",
        PROSE,
        "a_while_header",
    ),
    (
        CMT_001,
        0,
        "An expression that is not a call is not code.",
        "an_expression_that_is_not_a_call",
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "An inline comment is judged too.",
        PROSE,
        "an_inline_comment_that_is_code",
    ),
    (
        CMT_001,
        0,
        "An indented comment is judged too.",
        PROSE,
        "an_indented_comment_that_is_code",
    ),
    (
        CMT_001,
        0,
        "More than one hash does not hide the code.",
        PROSE,
        "a_comment_with_two_hashes",
    ),
    (
        CMT_001,
        0,
        "A note for later is not code.",
        "a_note_for_later",
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "An empty comment and a banner are not code.",
        "empty_and_banner_comments",
        AN_ASSIGNMENT,
    ),
    (
        CMT_001,
        0,
        "Every comment of code is reported.",
        PROSE,
        "every_line_is_reported",
    ),
]
