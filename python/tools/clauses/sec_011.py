# python-kind: library
"""The clauses of SEC-011, one for each statement."""

__all__ = ["CLAUSES"]

SEC_011 = "SEC-011"
TEMPFILE = "tempfile"
TMP = "tmp"
VAR_TMP = "var_tmp"

CLAUSES = [
    (
        SEC_011,
        0,
        "`tempfile` is allowed.",
        TEMPFILE,
        TMP,
    ),
    (
        SEC_011,
        0,
        "A name that only starts the same is allowed.",
        "a_name_that_starts_the_same",
        TMP,
    ),
    (
        SEC_011,
        0,
        "A relative path is allowed.",
        "a_relative_path",
        TMP,
    ),
    (
        SEC_011,
        0,
        "A `/var/tmp` look-alike is allowed.",
        "a_var_name_that_starts_the_same",
        VAR_TMP,
    ),
    (
        SEC_011,
        0,
        "Another path under `/var` is allowed.",
        "another_var_path",
        VAR_TMP,
    ),
    (
        SEC_011,
        0,
        "Bytes are not a string.",
        "bytes",
        TMP,
    ),
    (
        SEC_011,
        0,
        "`/tmp` fails.",
        TEMPFILE,
        TMP,
    ),
    (
        SEC_011,
        0,
        "A file in `/tmp` fails.",
        TEMPFILE,
        "a_file_in_tmp",
    ),
    (
        SEC_011,
        0,
        "`/var/tmp` fails.",
        TEMPFILE,
        VAR_TMP,
    ),
    (
        SEC_011,
        0,
        "A file in `/var/tmp` fails.",
        TEMPFILE,
        "a_file_in_var_tmp",
    ),
    (
        SEC_011,
        0,
        "A path given as an argument fails.",
        TEMPFILE,
        "an_argument",
    ),
]
