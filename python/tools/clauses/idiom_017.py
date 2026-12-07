# python-kind: library
"""The clauses of IDIOM-017, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_017 = "IDIOM-017"
THE_FILE_ITSELF = "the_file_itself"
A_LOOP = "a_loop"

CLAUSES = [
    (
        IDIOM_017,
        0,
        "A loop over the file is allowed.",
        THE_FILE_ITSELF,
        A_LOOP,
    ),
    (
        IDIOM_017,
        0,
        "`readlines()` in an assignment is allowed.",
        "readlines_in_an_assignment",
        A_LOOP,
    ),
    (
        IDIOM_017,
        0,
        "A loop over `read().splitlines()` is allowed.",
        "read_in_a_loop",
        A_LOOP,
    ),
    (
        IDIOM_017,
        0,
        "A loop over `readline()` is allowed.",
        "readline_in_a_loop",
        A_LOOP,
    ),
    (
        IDIOM_017,
        0,
        "A loop over `readlines()` fails.",
        THE_FILE_ITSELF,
        A_LOOP,
    ),
    (
        IDIOM_017,
        0,
        "An async loop over `readlines()` fails.",
        THE_FILE_ITSELF,
        "an_async_loop",
    ),
    (
        IDIOM_017,
        0,
        "A comprehension over `readlines()` fails.",
        THE_FILE_ITSELF,
        "a_comprehension",
    ),
    (
        IDIOM_017,
        0,
        "A loop over `readlines()` of an opened path fails.",
        THE_FILE_ITSELF,
        "a_path_read",
    ),
]
