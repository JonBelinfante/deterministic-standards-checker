# python-kind: library
"""The clauses of IDIOM-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-007",
        0,
        "A test of the dict itself is allowed.",
        "the_dict_itself",
        "in_keys",
    ),
    (
        "IDIOM-007",
        0,
        "A loop over the dict is allowed.",
        "a_loop_over_the_dict",
        "a_loop_over_keys",
    ),
    (
        "IDIOM-007",
        0,
        "`.keys()` for a list is allowed.",
        "keys_for_a_list",
        "in_keys",
    ),
    (
        "IDIOM-007",
        0,
        "`.keys()` with an argument is allowed.",
        "keys_with_an_argument",
        "in_keys",
    ),
    (
        "IDIOM-007",
        0,
        "`in table.keys()` fails.",
        "the_dict_itself",
        "in_keys",
    ),
    (
        "IDIOM-007",
        0,
        "`not in table.keys()` fails.",
        "the_dict_itself",
        "not_in_keys",
    ),
    (
        "IDIOM-007",
        0,
        "A loop over `.keys()` fails.",
        "the_dict_itself",
        "a_loop_over_keys",
    ),
    (
        "IDIOM-007",
        0,
        "A comprehension over `.keys()` fails.",
        "the_dict_itself",
        "a_comprehension_over_keys",
    ),
]
