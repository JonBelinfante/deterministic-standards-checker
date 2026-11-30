# python-kind: library
"""The clauses of LOG-003, one for each statement."""

__all__ = ["CLAUSES"]

LOG_003 = "LOG-003"
LAZY_ARGUMENTS = "lazy_arguments"
AN_F_STRING = "an_f_string"
AN_F_STRING_WITH_A_LEVEL = "an_f_string_with_a_level"

CLAUSES = [
    (
        LOG_003,
        0,
        "Lazy arguments are allowed.",
        LAZY_ARGUMENTS,
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A plain message is allowed.",
        "a_plain_message",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A call with a level and lazy arguments is allowed.",
        "a_log_call_with_a_level",
        AN_F_STRING_WITH_A_LEVEL,
    ),
    (
        LOG_003,
        0,
        "A name as the message is allowed.",
        "a_name_as_the_message",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A call with no argument is allowed.",
        "no_argument",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A call with a level and no message is allowed.",
        "a_level_only",
        AN_F_STRING_WITH_A_LEVEL,
    ),
    (
        LOG_003,
        0,
        "A call on another name is not judged.",
        "another_name",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "`%` formatting is left to IDIOM-002.",
        "percent_formatting",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A method that is not a level is not judged.",
        "a_method_that_is_not_a_level",
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "An f-string fails.",
        LAZY_ARGUMENTS,
        AN_F_STRING,
    ),
    (
        LOG_003,
        0,
        "A concatenation fails.",
        LAZY_ARGUMENTS,
        "a_concatenation",
    ),
    (
        LOG_003,
        0,
        "An f-string after a level fails.",
        LAZY_ARGUMENTS,
        AN_F_STRING_WITH_A_LEVEL,
    ),
    (
        LOG_003,
        0,
        "An f-string on the root logger fails.",
        LAZY_ARGUMENTS,
        "the_root_logger",
    ),
    (
        LOG_003,
        0,
        "An f-string on an attribute logger fails.",
        LAZY_ARGUMENTS,
        "an_attribute_logger",
    ),
    (
        LOG_003,
        0,
        "A long concatenation fails.",
        LAZY_ARGUMENTS,
        "a_long_concatenation",
    ),
    (
        LOG_003,
        0,
        "An f-string with arguments fails.",
        LAZY_ARGUMENTS,
        "an_f_string_with_arguments",
    ),
]
