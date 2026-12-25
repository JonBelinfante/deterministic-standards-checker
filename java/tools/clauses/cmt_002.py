# python-kind: library
"""The clauses of CMT-002, one for each statement.

The words `TODO`, `FIXME` and `XXX` in a comment take the form
`// TODO(ABC-123): text`: the word, a ticket in parentheses, a colon and the
text. A word with no ticket, with empty parentheses, with a person's name in
place of the ticket, or with no colon is a finding. The finding is at the
word, not at the comment marker (the standard's default position for a
comment names CMT-002 as the exception), once for each fault: every word in
the wrong form is a finding, so a comment with two of them gives two. The
rule looks at every kind of comment: `//`, `/* ... */` and Javadoc. The
word in a string literal or in an identifier is not in a comment. The rule
is for every kind: a file of kind application, library or test is judged,
and so is a file with no valid kind line. A file that does not parse is
judged by STRUCT-001 only.

Open points, not sampled: `FIXME` and `XXX` with a ticket (may each keep its
own name, or must the word be `TODO`); the exact shape of a ticket (lower
case letters, digits in the key, `#123`); the words in lower or mixed case
(`todo`); the words inside a longer word (`TODOS`); a well-formed to-do
inside `/* */`, in Javadoc or in the middle of a comment; empty text after
the colon, or no space after it.
"""

__all__ = ["CLAUSES"]

CMT_002 = "CMT-002"
TICKETED = "ticketed_todos"
TODO_WITHOUT_TICKET = "todo_without_ticket"

CLAUSES = [
    (
        CMT_002,
        0,
        "A `TODO` with no ticket fails, at the word `TODO`.",
        TICKETED,
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        "A `FIXME` with no ticket fails, at the word `FIXME`.",
        TICKETED,
        "fixme_without_ticket",
    ),
    (
        CMT_002,
        0,
        "An `XXX` with no ticket fails, at the word `XXX`.",
        TICKETED,
        "xxx_without_ticket",
    ),
    (
        CMT_002,
        0,
        "A `TODO` with a ticket and no colon fails.",
        TICKETED,
        "todo_without_colon",
    ),
    (
        CMT_002,
        0,
        "A `TODO` with empty parentheses names no ticket and fails.",
        TICKETED,
        "todo_empty_parentheses",
    ),
    (
        CMT_002,
        0,
        (
            "A `TODO`, `FIXME` or `XXX` that names a person and not a "
            "ticket fails, each at its own word."
        ),
        TICKETED,
        "person_named",
    ),
    (
        CMT_002,
        0,
        (
            "The word is found in the middle of a comment, and the "
            "finding is at the word."
        ),
        TICKETED,
        "mid_comment",
    ),
    (
        CMT_002,
        0,
        "A word in a `/* ... */` comment is judged, at the word.",
        TICKETED,
        "block_comment",
    ),
    (
        CMT_002,
        0,
        (
            "A word on a later line of a block comment is reported on "
            "its own line and column."
        ),
        TICKETED,
        "block_comment_second_line",
    ),
    (
        CMT_002,
        0,
        "A word in a Javadoc comment is judged, at the word.",
        TICKETED,
        "javadoc_comment",
    ),
    (
        CMT_002,
        0,
        "A word in a comment after code on the same line is judged.",
        TICKETED,
        "trailing_comment",
    ),
    (
        CMT_002,
        0,
        (
            "Once for each fault: two words in one comment are two "
            "findings, each at its own word."
        ),
        TICKETED,
        "two_words",
    ),
    (
        CMT_002,
        0,
        "`// TODO(ABC-123): text` conforms: it names a ticket.",
        TICKETED,
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        (
            "The word in a string literal, or in an identifier, is not "
            "in a comment: not judged."
        ),
        "not_in_a_comment",
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        "A file of kind application is judged.",
        TICKETED,
        "application_kind",
    ),
    (
        CMT_002,
        0,
        "A file of kind test is judged.",
        TICKETED,
        "test_kind_judged",
    ),
    (
        CMT_002,
        0,
        "A file with no valid kind line is judged: the rule is for all kinds.",
        TICKETED,
        "no_kind_line",
    ),
    (
        CMT_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TODO_WITHOUT_TICKET,
    ),
]
