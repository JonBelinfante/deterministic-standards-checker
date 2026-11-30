# python-kind: library
"""The clauses of HDR-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "HDR-003",
        0,
        "The first line is one sentence that ends in a full stop.",
        "one_sentence",
        "no_full_stop",
    ),
    (
        "HDR-003",
        0,
        "A full stop in a number does not end a sentence.",
        "a_number_with_a_dot",
        "two_sentences",
    ),
    (
        "HDR-003",
        0,
        "A full stop in a dotted name does not end a sentence.",
        "a_dotted_name",
        "two_sentences",
    ),
    (
        "HDR-003",
        0,
        "The text after the summary is not judged.",
        "more_after_the_summary",
        "no_full_stop",
    ),
    (
        "HDR-003",
        0,
        (
            "The summary is on the first line, not after a line "
            "break."
        ),
        "one_sentence",
        "the_first_line_is_empty",
    ),
    (
        "HDR-003",
        0,
        (
            "A question is not a sentence that states what the file "
            "is for."
        ),
        "one_sentence",
        "a_question",
    ),
    (
        "HDR-003",
        0,
        "The sentence ends on the first line.",
        "one_sentence",
        "the_sentence_runs_on",
    ),
    (
        "HDR-003",
        0,
        "A test docstring is judged too.",
        "one_sentence",
        "a_test_docstring_is_judged_too",
    ),
    (
        "HDR-003",
        0,
        "A script docstring is judged too.",
        "one_sentence",
        "a_script_docstring_is_judged_too",
    ),
    (
        "HDR-003",
        0,
        "A file with no docstring is judged by HDR-002.",
        "no_docstring_is_hdr_002",
        "no_full_stop",
    ),
]
