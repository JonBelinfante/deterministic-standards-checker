# python-kind: library
"""The clauses of SEC-011, one for each statement."""

__all__ = ["CLAUSES"]

SEC_011 = "SEC-011"
TEMPFILE = "tempfile"
TMP = "tmp"
VAR_TMP = "var_tmp"
MODULE_TUPLE = "a_module_tuple"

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
    (
        SEC_011,
        0,
        "A bare `/tmp` or `/var/tmp` in a module-level tuple is allowed.",
        MODULE_TUPLE,
        TMP,
    ),
    (
        SEC_011,
        0,
        "A bare folder in a module-level list is allowed.",
        "a_module_list",
        "a_dict",
    ),
    (
        SEC_011,
        0,
        "A bare folder in a module-level set is allowed.",
        "a_module_set",
        "a_frozenset",
    ),
    (
        SEC_011,
        0,
        "A bare folder in an annotated assignment is allowed.",
        "an_annotated_tuple",
        VAR_TMP,
    ),
    (
        SEC_011,
        0,
        "A folder with a trailing slash in a collection fails.",
        MODULE_TUPLE,
        "a_trailing_slash_in_a_tuple",
    ),
    (
        SEC_011,
        0,
        "A path under a folder in a collection fails.",
        MODULE_TUPLE,
        "a_file_in_a_tuple",
    ),
    (
        SEC_011,
        0,
        "A folder in a nested collection fails.",
        MODULE_TUPLE,
        "a_nested_tuple",
    ),
    (
        SEC_011,
        0,
        "A folder in a collection inside a function fails.",
        MODULE_TUPLE,
        "a_tuple_in_a_function",
    ),
    (
        SEC_011,
        0,
        "A folder in a collection inside a class fails.",
        MODULE_TUPLE,
        "a_tuple_in_a_class",
    ),
    (
        SEC_011,
        0,
        "A collection that is not directly in the module body fails.",
        MODULE_TUPLE,
        "a_tuple_in_a_block",
    ),
    (
        SEC_011,
        0,
        "A folder in a collection passed to a call fails.",
        MODULE_TUPLE,
        "a_tuple_as_an_argument",
    ),
    (
        SEC_011,
        0,
        "A collection that is only part of the value fails.",
        MODULE_TUPLE,
        "a_concatenation",
    ),
    (
        SEC_011,
        0,
        "A collection unpacked into several names fails.",
        MODULE_TUPLE,
        "an_unpacked_tuple",
    ),
    (
        SEC_011,
        0,
        "A collection assigned to an attribute fails.",
        MODULE_TUPLE,
        "an_attribute_target",
    ),
]
