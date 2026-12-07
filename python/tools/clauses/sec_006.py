# python-kind: library
"""The clauses of SEC-006, one for each statement."""

__all__ = ["CLAUSES"]

SEC_006 = "SEC-006"
AN_EMPTY_STRING = "an_empty_string"
A_PASSWORD_FILE = "a_password"

CLAUSES = [
    (
        SEC_006,
        0,
        "The empty string is allowed.",
        AN_EMPTY_STRING,
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A name with `KEY` inside a part is not sensitive.",
        "a_name_that_has_key_inside",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A path to a key is not a secret.",
        "a_path_to_a_key",
        "a_cache_key",
    ),
    (
        SEC_006,
        0,
        "A value from the environment is allowed.",
        "a_value_from_the_environment",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A name that is not sensitive is allowed.",
        "a_name_that_is_not_sensitive",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A number is allowed.",
        "a_number",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A keyword given a name is allowed.",
        "a_keyword_that_is_a_name",
        "a_keyword_argument",
    ),
    (
        SEC_006,
        0,
        "A digest is not a secret.",
        "a_digest",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "An f-string is allowed.",
        "an_f_string",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A test is not judged.",
        "a_test",
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "A string given to a password fails.",
        AN_EMPTY_STRING,
        A_PASSWORD_FILE,
    ),
    (
        SEC_006,
        0,
        "`CACHE_KEY` fails.",
        AN_EMPTY_STRING,
        "a_cache_key",
    ),
    (
        SEC_006,
        0,
        "An attribute fails.",
        AN_EMPTY_STRING,
        "an_attribute",
    ),
    (
        SEC_006,
        0,
        "An annotated name fails.",
        AN_EMPTY_STRING,
        "an_annotated_name",
    ),
    (
        SEC_006,
        0,
        "A lower-case name fails.",
        AN_EMPTY_STRING,
        "lower_case",
    ),
    (
        SEC_006,
        0,
        "A mixed-case name fails.",
        AN_EMPTY_STRING,
        "mixed_case",
    ),
    (
        SEC_006,
        0,
        "A keyword argument fails.",
        AN_EMPTY_STRING,
        "a_keyword_argument",
    ),
    (
        SEC_006,
        0,
        "`CREDENTIALS` fails.",
        AN_EMPTY_STRING,
        "a_credential",
    ),
    (
        SEC_006,
        0,
        "A name in a function fails.",
        AN_EMPTY_STRING,
        "in_a_function",
    ),
    (
        SEC_006,
        0,
        "Each name of a chain is reported.",
        AN_EMPTY_STRING,
        "two_names",
    ),
]
