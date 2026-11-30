# python-kind: library
"""The clauses of IMP-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-006",
        0,
        "`pickle` is banned.",
        "modules_with_similar_names",
        "pickle",
    ),
    (
        "IMP-006",
        0,
        "`marshal` is banned.",
        "modules_with_similar_names",
        "marshal",
    ),
    (
        "IMP-006",
        0,
        "`shelve` is banned.",
        "modules_with_similar_names",
        "shelve",
    ),
    (
        "IMP-006",
        0,
        "`telnetlib` is banned.",
        "modules_with_similar_names",
        "telnetlib",
    ),
    (
        "IMP-006",
        0,
        "`ftplib` is banned.",
        "modules_with_similar_names",
        "ftplib",
    ),
    (
        "IMP-006",
        0,
        "A `from` import of a banned module fails.",
        "modules_with_similar_names",
        "from_a_banned_module",
    ),
    (
        "IMP-006",
        0,
        "An alias does not hide a banned module.",
        "modules_with_similar_names",
        "a_banned_module_with_an_alias",
    ),
    (
        "IMP-006",
        0,
        "A submodule of a banned module fails.",
        "modules_with_similar_names",
        "a_submodule_of_a_banned_module",
    ),
    (
        "IMP-006",
        0,
        "A banned module in a function fails.",
        "modules_with_similar_names",
        "a_banned_module_in_a_function",
    ),
    (
        "IMP-006",
        0,
        "A banned module among others fails.",
        "modules_with_similar_names",
        "a_banned_module_after_a_good_one",
    ),
    (
        "IMP-006",
        0,
        "A name that only looks like a banned module is allowed.",
        "modules_with_similar_names",
        "pickle",
    ),
]
