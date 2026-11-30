# python-kind: library
"""The clauses of IDIOM-007, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_007 = "IDIOM-007"
THE_DICT_ITSELF = "the_dict_itself"
IN_KEYS = "in_keys"

CLAUSES = [
    (
        IDIOM_007,
        0,
        "A test of the dict itself is allowed.",
        THE_DICT_ITSELF,
        IN_KEYS,
    ),
    (
        IDIOM_007,
        0,
        "A loop over the dict is allowed.",
        "a_loop_over_the_dict",
        "a_loop_over_keys",
    ),
    (
        IDIOM_007,
        0,
        "`.keys()` for a list is allowed.",
        "keys_for_a_list",
        IN_KEYS,
    ),
    (
        IDIOM_007,
        0,
        "`.keys()` with an argument is allowed.",
        "keys_with_an_argument",
        IN_KEYS,
    ),
    (
        IDIOM_007,
        0,
        "`in table.keys()` fails.",
        THE_DICT_ITSELF,
        IN_KEYS,
    ),
    (
        IDIOM_007,
        0,
        "`not in table.keys()` fails.",
        THE_DICT_ITSELF,
        "not_in_keys",
    ),
    (
        IDIOM_007,
        0,
        "A loop over `.keys()` fails.",
        THE_DICT_ITSELF,
        "a_loop_over_keys",
    ),
    (
        IDIOM_007,
        0,
        "A comprehension over `.keys()` fails.",
        THE_DICT_ITSELF,
        "a_comprehension_over_keys",
    ),
]
