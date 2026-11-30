# python-kind: library
"""The clauses of IDIOM-017, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-017",
        0,
        "A loop over the file is allowed.",
        "the_file_itself",
        "a_loop",
    ),
    (
        "IDIOM-017",
        0,
        "`readlines()` in an assignment is allowed.",
        "readlines_in_an_assignment",
        "a_loop",
    ),
    (
        "IDIOM-017",
        0,
        "A loop over `read().splitlines()` is allowed.",
        "read_in_a_loop",
        "a_loop",
    ),
    (
        "IDIOM-017",
        0,
        "A loop over `readline()` is allowed.",
        "readline_in_a_loop",
        "a_loop",
    ),
    (
        "IDIOM-017",
        0,
        "A loop over `readlines()` fails.",
        "the_file_itself",
        "a_loop",
    ),
    (
        "IDIOM-017",
        0,
        "An async loop over `readlines()` fails.",
        "the_file_itself",
        "an_async_loop",
    ),
    (
        "IDIOM-017",
        0,
        "A comprehension over `readlines()` fails.",
        "the_file_itself",
        "a_comprehension",
    ),
    (
        "IDIOM-017",
        0,
        "A loop over `readlines()` of an opened path fails.",
        "the_file_itself",
        "a_path_read",
    ),
]
