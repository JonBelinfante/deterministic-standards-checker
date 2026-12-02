# python-kind: library
"""Clauses for NAM-006, NAM-007 and FUN-004.

Version 3 clauses for NAM-006, NAM-007 and FUN-004 (decision 018).

Each row: rule, 0 (the number is taken from the order), what that part
of the rule text requires, a sample that must pass the rule, and a
sample that must fail it.
"""

__all__ = ["CLAUSES"]

NAM_006 = "NAM-006"
TWO_LETTER_WORD = "two-letter-word"
NAM_007 = "NAM-007"
CLEAR_NAMES = "clear-names"
VAGUE_WORD = "vague-word"
FUN_004 = "FUN-004"
READ_VERB_READS = "read-verb-reads"
READ_VERB_DELETES = "read-verb-deletes"

CLAUSES = [
    # NAM-006: every word of a function name says something.
    (
        NAM_006, 0,
        "Words of three or more letters are accepted.",
        "long-words",
        TWO_LETTER_WORD,
    ),
    (
        NAM_006, 0,
        "A word of one or two letters that is not on the short list is "
        "reported.",
        "long-words",
        TWO_LETTER_WORD,
    ),
    (
        NAM_006, 0,
        "The fifteen short words (`at as by db id in ip is no of ok on or to "
        "up`) are accepted.",
        "short-words-on-the-list",
        TWO_LETTER_WORD,
    ),
    (
        NAM_006, 0,
        "One letter followed by digits, or only digits, is not a word and is "
        "reported; digits after three or more letters are accepted.",
        "digits-inside-longer-words",
        "letter-and-digits",
    ),
    (
        NAM_006, 0,
        "A name that starts or ends with an underscore is reported.",
        "no-edge-underscores",
        "edge-underscores",
    ),
    (
        NAM_006, 0,
        "In a library name `lib_name::func` each part is checked.",
        "library-name",
        "library-short-part",
    ),
    (
        NAM_006, 0,
        "A single-letter name is left to NAM-004 and is not reported here.",
        "single-letter-is-nam-004",
        TWO_LETTER_WORD,
    ),
    # NAM-007: no vague words.
    (
        NAM_007, 0,
        "A name without a vague word is accepted; a name with one is "
        "reported.",
        CLEAR_NAMES,
        VAGUE_WORD,
    ),
    (
        NAM_007, 0,
        "A vague word is reported whether it comes first, in the middle or "
        "last.",
        CLEAR_NAMES,
        "vague-word-positions",
    ),
    (
        NAM_007, 0,
        "`tmp` and `temp` are not vague words.",
        "tmp-and-temp-are-fine",
        VAGUE_WORD,
    ),
    (
        NAM_007, 0,
        "Only whole words are matched: `utilities`, `functions` and "
        "`barcode` are accepted.",
        "words-that-contain-a-vague-word",
        VAGUE_WORD,
    ),
    (
        NAM_007, 0,
        "In a library name both parts are checked.",
        CLEAR_NAMES,
        "vague-library-name",
    ),
    # FUN-004: a read-verb name must not delete, stop a process or run
    # unseen code.
    (
        FUN_004, 0,
        "A read-verb function that runs `rm`, `rmdir`, `unlink`, `shred` or "
        "`truncate` is reported.",
        READ_VERB_READS,
        READ_VERB_DELETES,
    ),
    (
        FUN_004, 0,
        "`find -delete` and `find -exec rm` are reported; `find -exec` of a "
        "command that only reads is accepted.",
        "find-exec-of-a-reader",
        "find-deletes",
    ),
    (
        FUN_004, 0,
        "`kill`, `pkill` and `killall` are reported; `kill -0` and `kill "
        "-l`, which only test and list, are accepted.",
        "kill-zero-tests-a-process",
        "read-verb-stops-a-process",
    ),
    (
        FUN_004, 0,
        "`eval`, `source` and `.` are reported.",
        READ_VERB_READS,
        "read-verb-runs-unseen-code",
    ),
    (
        FUN_004, 0,
        "A command word that is not plain text, such as `\"${cmd[@]}\"` or "
        "`${tool}`, is reported.",
        READ_VERB_READS,
        "read-verb-runs-a-variable-command",
    ),
    (
        FUN_004, 0,
        "`command -v` is a lookup, not a run, and is accepted.",
        "command-v-and-lookup",
        READ_VERB_DELETES,
    ),
    (
        FUN_004, 0,
        "A function that does not start with a read verb may delete, stop a "
        "process or run code.",
        "other-verbs-may-delete",
        READ_VERB_DELETES,
    ),
    (
        FUN_004, 0,
        "A call to a function of the file that deletes, at any depth, is "
        "reported at the call.",
        "calls-a-reading-helper",
        "calls-a-deleting-helper",
    ),
    (
        FUN_004, 0,
        "A called function that itself starts with a read verb is judged on "
        "its own and is not reported again at the call.",
        "calls-a-reading-helper",
        "reader-helper-reported-once",
    ),
    (
        FUN_004, 0,
        "Every one of the thirteen read verbs counts; a name that only "
        "begins with the same letters (`checkout_files`) does not.",
        "lookalike-verbs",
        "every-read-verb",
    ),
    (
        FUN_004, 0,
        "A name that is only a read verb (`report`, `list`) counts.",
        READ_VERB_READS,
        "verb-alone",
    ),
]
