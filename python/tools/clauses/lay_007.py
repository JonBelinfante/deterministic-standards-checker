# python-kind: library
"""The clauses of LAY-007, one for each statement."""

__all__ = ["CLAUSES"]

LAY_007 = "LAY-007"
PLAIN_TEXT = "plain_text"
A_TAB_IN_A_STRING = "a_tab_in_a_string"
A_CONTROL_CHARACTER_IN_A_STRING = "a_control_character_in_a_string"

CLAUSES = [
    (
        LAY_007,
        0,
        "Plain text has nothing to report.",
        PLAIN_TEXT,
        "a_right_to_left_override",
    ),
    (
        LAY_007,
        0,
        "A right-to-left override fails.",
        PLAIN_TEXT,
        "a_right_to_left_override",
    ),
    (
        LAY_007,
        0,
        "A left-to-right override fails.",
        PLAIN_TEXT,
        "a_left_to_right_override",
    ),
    (
        LAY_007,
        0,
        "An embedding fails.",
        PLAIN_TEXT,
        "a_left_to_right_embedding",
    ),
    (
        LAY_007,
        0,
        "The other embedding fails.",
        PLAIN_TEXT,
        "a_right_to_left_embedding",
    ),
    (
        LAY_007,
        0,
        "A pop of a directional format fails.",
        PLAIN_TEXT,
        "a_pop_directional_format",
    ),
    (
        LAY_007,
        0,
        "An isolate fails.",
        PLAIN_TEXT,
        "a_left_to_right_isolate",
    ),
    (
        LAY_007,
        0,
        "The other isolates fail.",
        PLAIN_TEXT,
        "a_right_to_left_isolate",
    ),
    (
        LAY_007,
        0,
        "A first-strong isolate fails.",
        PLAIN_TEXT,
        "a_first_strong_isolate",
    ),
    (
        LAY_007,
        0,
        "A pop of an isolate fails.",
        PLAIN_TEXT,
        "a_pop_directional_isolate",
    ),
    (
        LAY_007,
        0,
        "A left-to-right mark fails.",
        PLAIN_TEXT,
        "a_left_to_right_mark",
    ),
    (
        LAY_007,
        0,
        "A right-to-left mark fails.",
        PLAIN_TEXT,
        "a_right_to_left_mark",
    ),
    (
        LAY_007,
        0,
        "An Arabic letter mark fails.",
        PLAIN_TEXT,
        "an_arabic_letter_mark",
    ),
    (
        LAY_007,
        0,
        "A bidirectional character in a comment fails.",
        PLAIN_TEXT,
        "a_bidi_character_in_a_comment",
    ),
    (
        LAY_007,
        0,
        "A bidirectional character in a docstring fails.",
        PLAIN_TEXT,
        "a_bidi_character_in_a_docstring",
    ),
    (
        LAY_007,
        0,
        "A control character in a string fails.",
        A_TAB_IN_A_STRING,
        A_CONTROL_CHARACTER_IN_A_STRING,
    ),
    (
        LAY_007,
        0,
        "A form feed in a string fails.",
        A_TAB_IN_A_STRING,
        "a_form_feed_in_a_string",
    ),
    (
        LAY_007,
        0,
        "A delete character in a string fails.",
        A_TAB_IN_A_STRING,
        "a_delete_in_a_string",
    ),
    (
        LAY_007,
        0,
        "A control character of the second block fails.",
        A_TAB_IN_A_STRING,
        "a_c1_control_in_a_string",
    ),
    (
        LAY_007,
        0,
        "A control character in a single-quoted string fails.",
        A_TAB_IN_A_STRING,
        "a_bell_in_a_single_quoted_string",
    ),
    (
        LAY_007,
        0,
        "A newline in a triple-quoted string is not a fault.",
        "a_newline_in_a_triple_quoted_string",
        "a_control_character_on_a_later_line_of_a_string",
    ),
    (
        LAY_007,
        0,
        "An escape sequence is text and not a character.",
        "an_escape_sequence_is_text",
        A_CONTROL_CHARACTER_IN_A_STRING,
    ),
    (
        LAY_007,
        0,
        (
            "A control character in a comment is judged by no rule "
            "here."
        ),
        "a_control_character_in_a_comment",
        A_CONTROL_CHARACTER_IN_A_STRING,
    ),
    (
        LAY_007,
        0,
        "Non-ASCII text is allowed.",
        "non_ascii_text",
        A_CONTROL_CHARACTER_IN_A_STRING,
    ),
    (
        LAY_007,
        0,
        "The column counts characters.",
        PLAIN_TEXT,
        "the_column_counts_characters",
    ),
    (
        LAY_007,
        0,
        "Every such character is reported.",
        PLAIN_TEXT,
        "every_character_is_reported",
    ),
]
