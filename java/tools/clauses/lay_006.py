# python-kind: library
"""The clauses of LAY-006, one for each statement."""

__all__ = ["CLAUSES"]

LAY_006 = "LAY-006"
NON_ASCII_TEXT = "non_ascii_text"
ESCAPE_IN_STRING = "escape_in_string"
JUST_OUTSIDE = "bidi_just_outside_the_ranges"
TAB_NOT_HERE = "tab_is_judged_by_lay_003"

BIDI_IN_COMMENT = "bidi_in_comment"
CONTROL_CHAR_C1 = "control_char_c1"

CLAUSES = [
    (
        LAY_006,
        0,
        (
            "A bidirectional override such as U+202E fails, at the "
            "character."
        ),
        NON_ASCII_TEXT,
        BIDI_IN_COMMENT,
    ),
    (
        LAY_006,
        0,
        "The first of U+202A to U+202E fails, also inside a string.",
        ESCAPE_IN_STRING,
        "bidi_in_string",
    ),
    (
        LAY_006,
        0,
        "U+2066 is the first of the isolates U+2066 to U+2069: it fails.",
        JUST_OUTSIDE,
        "bidi_isolate_start",
    ),
    (
        LAY_006,
        0,
        "U+2069 is the last of the isolates: it fails.",
        JUST_OUTSIDE,
        "bidi_isolate_end",
    ),
    (
        LAY_006,
        0,
        "Once per fault: two bidirectional characters give two findings.",
        NON_ASCII_TEXT,
        "two_bidi_one_line",
    ),
    (
        LAY_006,
        0,
        (
            "A Unicode escape of a bidirectional character, written in "
            "a string, is text and passes."
        ),
        ESCAPE_IN_STRING,
        "bidi_in_string",
    ),
    (
        LAY_006,
        0,
        "A form feed is a control character other than LF, CR and tab.",
        NON_ASCII_TEXT,
        "form_feed_in_comment",
    ),
    (
        LAY_006,
        0,
        (
            "A control character inside a string literal fails; an "
            "escape for it passes."
        ),
        "control_escapes_in_string",
        "control_char_in_string",
    ),
    (
        LAY_006,
        0,
        "U+0008, just below the tab, is a control character: it fails.",
        TAB_NOT_HERE,
        "control_char_below_tab",
    ),
    (
        LAY_006,
        0,
        "U+000E, just above CR, is a control character: it fails.",
        TAB_NOT_HERE,
        "control_char_above_cr",
    ),
    (
        LAY_006,
        0,
        "A tab is not judged here: LAY-003 judges it.",
        TAB_NOT_HERE,
        "form_feed_in_comment",
    ),
    (
        LAY_006,
        0,
        (
            "U+2029 and U+202F, either side of U+202A to U+202E, are not "
            "bidirectional overrides."
        ),
        JUST_OUTSIDE,
        BIDI_IN_COMMENT,
    ),
    (
        LAY_006,
        0,
        "DEL (U+007F) is a control character: it fails.",
        NON_ASCII_TEXT,
        "control_char_del",
    ),
    (
        LAY_006,
        0,
        "A C1 control such as U+0085 is a control character: it fails.",
        NON_ASCII_TEXT,
        CONTROL_CHAR_C1,
    ),
    (
        LAY_006,
        0,
        (
            "A format character such as U+200B or U+206A is not a "
            "control character."
        ),
        "format_characters",
        CONTROL_CHAR_C1,
    ),
    (
        LAY_006,
        0,
        "A no-break space (U+00A0) is not a control character.",
        "nbsp_in_comment",
        CONTROL_CHAR_C1,
    ),
    (
        LAY_006,
        0,
        "Ordinary non-ASCII text is not a control character.",
        NON_ASCII_TEXT,
        BIDI_IN_COMMENT,
    ),
]
