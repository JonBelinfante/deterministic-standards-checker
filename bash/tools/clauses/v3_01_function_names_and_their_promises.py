"""Version 3 clauses for NAM-006, NAM-007 and FUN-004 (decision 018).

Each row: rule, 0 (the number is taken from the order), what that part of the rule text requires, a sample that
must pass the rule, and a sample that must fail it.
"""
CLAUSES = [
    # NAM-006: every word of a function name says something.
    ("NAM-006", 0, "Words of three or more letters are accepted.", "long-words", "two-letter-word"),
    ("NAM-006", 0, "A word of one or two letters that is not on the short list is reported.", "long-words", "two-letter-word"),
    ("NAM-006", 0, "The fifteen short words (`at as by db id in ip is no of ok on or to up`) are accepted.", "short-words-on-the-list", "two-letter-word"),
    ("NAM-006", 0, "One letter followed by digits, or only digits, is not a word and is reported; digits after three or more letters are accepted.", "digits-inside-longer-words", "letter-and-digits"),
    ("NAM-006", 0, "A name that starts or ends with an underscore is reported.", "no-edge-underscores", "edge-underscores"),
    ("NAM-006", 0, "In a library name `lib_name::func` each part is checked.", "library-name", "library-short-part"),
    ("NAM-006", 0, "A single-letter name is left to NAM-004 and is not reported here.", "single-letter-is-nam-004", "two-letter-word"),
    # NAM-007: no vague words.
    ("NAM-007", 0, "A name without a vague word is accepted; a name with one is reported.", "clear-names", "vague-word"),
    ("NAM-007", 0, "A vague word is reported whether it comes first, in the middle or last.", "clear-names", "vague-word-positions"),
    ("NAM-007", 0, "`tmp` and `temp` are not vague words.", "tmp-and-temp-are-fine", "vague-word"),
    ("NAM-007", 0, "Only whole words are matched: `utilities`, `functions` and `barcode` are accepted.", "words-that-contain-a-vague-word", "vague-word"),
    ("NAM-007", 0, "In a library name both parts are checked.", "clear-names", "vague-library-name"),
    # FUN-004: a read-verb name must not delete, stop a process or run unseen code.
    ("FUN-004", 0, "A read-verb function that runs `rm`, `rmdir`, `unlink`, `shred` or `truncate` is reported.", "read-verb-reads", "read-verb-deletes"),
    ("FUN-004", 0, "`find -delete` and `find -exec rm` are reported; `find -exec` of a command that only reads is accepted.", "find-exec-of-a-reader", "find-deletes"),
    ("FUN-004", 0, "`kill`, `pkill` and `killall` are reported; `kill -0` and `kill -l`, which only test and list, are accepted.", "kill-zero-tests-a-process", "read-verb-stops-a-process"),
    ("FUN-004", 0, "`eval`, `source` and `.` are reported.", "read-verb-reads", "read-verb-runs-unseen-code"),
    ("FUN-004", 0, "A command word that is not plain text, such as `\"${cmd[@]}\"` or `${tool}`, is reported.", "read-verb-reads", "read-verb-runs-a-variable-command"),
    ("FUN-004", 0, "`command -v` is a lookup, not a run, and is accepted.", "command-v-and-lookup", "read-verb-deletes"),
    ("FUN-004", 0, "A function that does not start with a read verb may delete, stop a process or run code.", "other-verbs-may-delete", "read-verb-deletes"),
    ("FUN-004", 0, "A call to a function of the file that deletes, at any depth, is reported at the call.", "calls-a-reading-helper", "calls-a-deleting-helper"),
    ("FUN-004", 0, "A called function that itself starts with a read verb is judged on its own and is not reported again at the call.", "calls-a-reading-helper", "reader-helper-reported-once"),
    ("FUN-004", 0, "Every one of the thirteen read verbs counts; a name that only begins with the same letters (`checkout_files`) does not.", "lookalike-verbs", "every-read-verb"),
    ("FUN-004", 0, "A name that is only a read verb (`report`, `list`) counts.", "read-verb-reads", "verb-alone"),
]
