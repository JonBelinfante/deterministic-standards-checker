# python-kind: library
"""The clauses of IDIOM-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-009",
        0,
        "A file opened in a `with` is allowed.",
        "open_in_a_with",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "Two items in one `with` are allowed.",
        "two_items",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "A file wrapped in `closing` in a `with` is allowed.",
        "closing",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "An async `with` is allowed.",
        "an_async_with",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "A call that opens nothing is allowed.",
        "another_call",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "A file opened outside a `with` fails.",
        "open_in_a_with",
        "open_by_itself",
    ),
    (
        "IDIOM-009",
        0,
        "A file opened and read in one expression fails.",
        "open_in_a_with",
        "open_in_a_read",
    ),
    (
        "IDIOM-009",
        0,
        "A socket outside a `with` fails.",
        "open_in_a_with",
        "a_socket",
    ),
    (
        "IDIOM-009",
        0,
        "A connection outside a `with` fails.",
        "open_in_a_with",
        "a_connection",
    ),
    (
        "IDIOM-009",
        0,
        "A network connection outside a `with` fails.",
        "open_in_a_with",
        "a_network_connection",
    ),
    (
        "IDIOM-009",
        0,
        "`path.open()` outside a `with` fails.",
        "open_in_a_with",
        "a_path_open",
    ),
    (
        "IDIOM-009",
        0,
        "A call after the `with` fails.",
        "open_in_a_with",
        "a_call_after_the_with",
    ),
]
