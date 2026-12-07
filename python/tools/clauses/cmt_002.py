# python-kind: library
"""The clauses of CMT-002, one for each statement."""

__all__ = ["CLAUSES"]

CMT_002 = "CMT-002"
A_TICKET = "a_ticket"
TODO_WITH_NO_TICKET = "todo_with_no_ticket"

CLAUSES = [
    (
        CMT_002,
        0,
        "A TODO names a ticket.",
        A_TICKET,
        TODO_WITH_NO_TICKET,
    ),
    (
        CMT_002,
        0,
        "A TODO never names a person.",
        A_TICKET,
        "todo_with_a_person",
    ),
    (
        CMT_002,
        0,
        "The ticket is in capitals.",
        A_TICKET,
        "todo_with_a_lower_case_ticket",
    ),
    (
        CMT_002,
        0,
        "The ticket has a number.",
        A_TICKET,
        "todo_with_a_ticket_with_no_number",
    ),
    (
        CMT_002,
        0,
        "The ticket is not empty.",
        A_TICKET,
        "todo_with_an_empty_ticket",
    ),
    (
        CMT_002,
        0,
        "A colon follows the ticket.",
        A_TICKET,
        "todo_with_no_colon",
    ),
    (
        CMT_002,
        0,
        "Text follows the colon.",
        A_TICKET,
        "todo_with_no_text",
    ),
    (
        CMT_002,
        0,
        "A space follows the colon.",
        A_TICKET,
        "todo_with_no_space_after_the_colon",
    ),
    (
        CMT_002,
        0,
        "The bracket of the ticket is closed.",
        A_TICKET,
        "todo_with_no_closing_bracket",
    ),
    (
        CMT_002,
        0,
        "A FIXME names a ticket.",
        A_TICKET,
        "fixme_with_no_ticket",
    ),
    (
        CMT_002,
        0,
        "An XXX names a ticket.",
        A_TICKET,
        "xxx_with_no_ticket",
    ),
    (
        CMT_002,
        0,
        "The marker is in capitals.",
        A_TICKET,
        "a_marker_in_lower_case",
    ),
    (
        CMT_002,
        0,
        "The marker is not in mixed case.",
        A_TICKET,
        "a_marker_in_mixed_case",
    ),
    (
        CMT_002,
        0,
        "An inline note is judged too.",
        A_TICKET,
        "an_inline_note",
    ),
    (
        CMT_002,
        0,
        "A ticket has one hyphen.",
        A_TICKET,
        "a_ticket_with_two_hyphens",
    ),
    (
        CMT_002,
        0,
        "A word that only starts like a marker is not a marker.",
        "a_word_that_only_starts_like_a_marker",
        TODO_WITH_NO_TICKET,
    ),
    (
        CMT_002,
        0,
        "A marker inside a comment is not a note.",
        "a_marker_inside_a_comment",
        TODO_WITH_NO_TICKET,
    ),
    (
        CMT_002,
        0,
        "A comment with no marker is not judged.",
        "no_marker",
        TODO_WITH_NO_TICKET,
    ),
]
