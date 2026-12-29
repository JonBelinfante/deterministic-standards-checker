# python-kind: library
"""The clauses of CMT-002, one for each statement.

The words `TODO`, `FIXME` and `XXX` in a comment take the form `//
TODO(ABC-123): text`: the word, a ticket in parentheses, a colon and the
text. A word with no ticket, with empty parentheses, with a person's
name in place of the ticket, or with no colon is a finding. The finding
is at the word, not at the comment marker (the standard's default
position for a comment names CMT-002 as the exception), once for each
fault: every word in the wrong form is a finding, so a comment with two
of them gives two. The rule looks at every kind of comment: `//`, `/*
... */` and Javadoc. The word in a string literal or in an identifier is
not in a comment. The rule is for every kind: a file of kind
application, library or test is judged, and so is a file with no valid
kind line. A file that does not parse is judged by STRUCT-001 only.

Jon's readings (Q191): (1) `TODO`, `FIXME` and `XXX` each keep their own
name with a ticket, so `FIXME(ABC-123): text` and `XXX(ABC-123): text`
conform; (2) a ticket matches `[A-Z][A-Z0-9]*-[0-9]+`, so `abc-123`,
`ABC123` and `#123` are findings; (3) only whole upper-case words are
judged, so `todo`, `Todo`, `TODOS` and `XXXL` are not; (4) the form is
the word, a ticket and a colon, wherever the word stands in any kind of
comment (`//`, block or Javadoc, at the start or in the middle); the
text after the colon may be empty, and no space after the colon is not a
finding.

Jon's decision (Q194), no reading changes: samples that pin the edges of
Q191: a `// TODO` comment at the end of a file with no final newline,
and a ticket cut short there; no opening parenthesis; a ticket that
starts with a digit or a hyphen, has an underscore or a space in place
of the hyphen, or has a letter after the hyphen.
"""

__all__ = ["CLAUSES"]

CMT_002 = "CMT-002"
TICKETED = "ticketed_todos"
TODO_WITHOUT_TICKET = "todo_without_ticket"

TICKET_SHAPES = "ticket_shapes"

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
        "`FIXME(ABC-123): text` and `XXX(ABC-123): text` conform.",
        "ticketed_fixme_and_xxx",
        "fixme_without_ticket",
    ),
    (
        CMT_002,
        0,
        "A ticket in lower case (`abc-123`) is not a ticket and fails.",
        TICKET_SHAPES,
        "ticket_lower_case",
    ),
    (
        CMT_002,
        0,
        "A ticket with no hyphen (`ABC123`) is not a ticket and fails.",
        TICKET_SHAPES,
        "ticket_without_hyphen",
    ),
    (
        CMT_002,
        0,
        "A ticket written `#123` is not a ticket and fails.",
        TICKET_SHAPES,
        "ticket_hash",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket is upper-case letters or digits starting with a "
            "letter, a hyphen and digits: `A-1`, `AB2C-45` conform."
        ),
        TICKET_SHAPES,
        "ticket_lower_case",
    ),
    (
        CMT_002,
        0,
        (
            "Only whole upper-case words are judged: `todo`, `Todo`, "
            "`fixme`, `TODOS` and `XXXL` are not."
        ),
        "other_case_and_longer_words",
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        (
            "The form is accepted in a `/* ... */` comment, in a "
            "Javadoc comment, in the middle of a comment and after code."
        ),
        "ticketed_in_any_comment",
        "block_comment",
    ),
    (
        CMT_002,
        0,
        "The text after the colon may be empty.",
        "empty_text_after_colon",
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        "No space after the colon is not a finding.",
        "no_space_after_colon",
        TODO_WITHOUT_TICKET,
    ),
    (
        CMT_002,
        0,
        (
            "A file that ends in a `// TODO` comment with no final "
            "newline gives a finding, at the word."
        ),
        TICKETED,
        "todo_at_end_of_file",
    ),
    (
        CMT_002,
        0,
        (
            "A file that ends in `// TODO(ABC`, with no closing "
            "parenthesis and no final newline, gives a finding."
        ),
        TICKETED,
        "unclosed_parenthesis_at_end_of_file",
    ),
    (
        CMT_002,
        0,
        (
            "A file that ends in `// TODO(ABC-123`, with no closing "
            "parenthesis and no final newline, gives a finding."
        ),
        TICKETED,
        "unclosed_ticket_at_end_of_file",
    ),
    (
        CMT_002,
        0,
        "A ticket with no opening parenthesis (`TODO ABC-123): text`) fails.",
        TICKETED,
        "no_opening_parenthesis",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket whose first character is a digit (`1-23`) is not "
            "a ticket and fails."
        ),
        TICKET_SHAPES,
        "ticket_starts_with_digit",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket whose first character is a hyphen (`-1`) is not a "
            "ticket and fails."
        ),
        TICKET_SHAPES,
        "ticket_starts_with_hyphen",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket with an underscore in place of the hyphen "
            "(`ABC_123`) fails."
        ),
        TICKET_SHAPES,
        "ticket_with_underscore",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket with a space in place of the hyphen (`ABC 123`) "
            "fails."
        ),
        TICKET_SHAPES,
        "ticket_with_space",
    ),
    (
        CMT_002,
        0,
        (
            "A ticket with a letter after the hyphen (`ABC-x1`) is not "
            "a ticket and fails."
        ),
        TICKET_SHAPES,
        "ticket_with_letter_after_hyphen",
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
