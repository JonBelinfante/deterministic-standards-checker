# python-kind: library
"""The clauses of IDIOM-009, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_009 = "IDIOM-009"
OPEN_IN_A_WITH = "open_in_a_with"
OPEN_BY_ITSELF = "open_by_itself"

CLAUSES = [
    (
        IDIOM_009,
        0,
        "A file opened in a `with` is allowed.",
        OPEN_IN_A_WITH,
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "Two items in one `with` are allowed.",
        "two_items",
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "A file wrapped in `closing` in a `with` is allowed.",
        "closing",
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "An async `with` is allowed.",
        "an_async_with",
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "A call that opens nothing is allowed.",
        "another_call",
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "A file opened outside a `with` fails.",
        OPEN_IN_A_WITH,
        OPEN_BY_ITSELF,
    ),
    (
        IDIOM_009,
        0,
        "A file opened and read in one expression fails.",
        OPEN_IN_A_WITH,
        "open_in_a_read",
    ),
    (
        IDIOM_009,
        0,
        "A socket outside a `with` fails.",
        OPEN_IN_A_WITH,
        "a_socket",
    ),
    (
        IDIOM_009,
        0,
        "A connection outside a `with` fails.",
        OPEN_IN_A_WITH,
        "a_connection",
    ),
    (
        IDIOM_009,
        0,
        "A network connection outside a `with` fails.",
        OPEN_IN_A_WITH,
        "a_network_connection",
    ),
    (
        IDIOM_009,
        0,
        "`path.open()` outside a `with` fails.",
        OPEN_IN_A_WITH,
        "a_path_open",
    ),
    (
        IDIOM_009,
        0,
        "A call after the `with` fails.",
        OPEN_IN_A_WITH,
        "a_call_after_the_with",
    ),
]
