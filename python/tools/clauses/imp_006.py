# python-kind: library
"""The clauses of IMP-006, one for each statement."""

__all__ = ["CLAUSES"]

IMP_006 = "IMP-006"
MODULES_WITH_SIMILAR_NAMES = "modules_with_similar_names"

CLAUSES = [
    (
        IMP_006,
        0,
        "`pickle` is banned.",
        MODULES_WITH_SIMILAR_NAMES,
        "pickle",
    ),
    (
        IMP_006,
        0,
        "`marshal` is banned.",
        MODULES_WITH_SIMILAR_NAMES,
        "marshal",
    ),
    (
        IMP_006,
        0,
        "`shelve` is banned.",
        MODULES_WITH_SIMILAR_NAMES,
        "shelve",
    ),
    (
        IMP_006,
        0,
        "`telnetlib` is banned.",
        MODULES_WITH_SIMILAR_NAMES,
        "telnetlib",
    ),
    (
        IMP_006,
        0,
        "`ftplib` is banned.",
        MODULES_WITH_SIMILAR_NAMES,
        "ftplib",
    ),
    (
        IMP_006,
        0,
        "A `from` import of a banned module fails.",
        MODULES_WITH_SIMILAR_NAMES,
        "from_a_banned_module",
    ),
    (
        IMP_006,
        0,
        "An alias does not hide a banned module.",
        MODULES_WITH_SIMILAR_NAMES,
        "a_banned_module_with_an_alias",
    ),
    (
        IMP_006,
        0,
        "A submodule of a banned module fails.",
        MODULES_WITH_SIMILAR_NAMES,
        "a_submodule_of_a_banned_module",
    ),
    (
        IMP_006,
        0,
        "A banned module in a function fails.",
        MODULES_WITH_SIMILAR_NAMES,
        "a_banned_module_in_a_function",
    ),
    (
        IMP_006,
        0,
        "A banned module among others fails.",
        MODULES_WITH_SIMILAR_NAMES,
        "a_banned_module_after_a_good_one",
    ),
    (
        IMP_006,
        0,
        "A name that only looks like a banned module is allowed.",
        MODULES_WITH_SIMILAR_NAMES,
        "pickle",
    ),
]
