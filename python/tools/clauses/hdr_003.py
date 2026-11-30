# python-kind: library
"""The clauses of HDR-003, one for each statement."""

__all__ = ["CLAUSES"]

HDR_003 = "HDR-003"
ONE_SENTENCE = "one_sentence"
NO_FULL_STOP = "no_full_stop"

CLAUSES = [
    (
        HDR_003,
        0,
        "The first line is one sentence that ends in a full stop.",
        ONE_SENTENCE,
        NO_FULL_STOP,
    ),
    (
        HDR_003,
        0,
        "A full stop in a number does not end a sentence.",
        "a_number_with_a_dot",
        "two_sentences",
    ),
    (
        HDR_003,
        0,
        "A full stop in a dotted name does not end a sentence.",
        "a_dotted_name",
        "two_sentences",
    ),
    (
        HDR_003,
        0,
        "The text after the summary is not judged.",
        "more_after_the_summary",
        NO_FULL_STOP,
    ),
    (
        HDR_003,
        0,
        (
            "The summary is on the first line, not after a line "
            "break."
        ),
        ONE_SENTENCE,
        "the_first_line_is_empty",
    ),
    (
        HDR_003,
        0,
        (
            "A question is not a sentence that states what the file "
            "is for."
        ),
        ONE_SENTENCE,
        "a_question",
    ),
    (
        HDR_003,
        0,
        "The sentence ends on the first line.",
        ONE_SENTENCE,
        "the_sentence_runs_on",
    ),
    (
        HDR_003,
        0,
        "A test docstring is judged too.",
        ONE_SENTENCE,
        "a_test_docstring_is_judged_too",
    ),
    (
        HDR_003,
        0,
        "A script docstring is judged too.",
        ONE_SENTENCE,
        "a_script_docstring_is_judged_too",
    ),
    (
        HDR_003,
        0,
        "A file with no docstring is judged by HDR-002.",
        "no_docstring_is_hdr_002",
        NO_FULL_STOP,
    ),
]
