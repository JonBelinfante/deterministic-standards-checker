# python-kind: library
"""The clauses of IO-005, one for each statement."""

__all__ = ["CLAUSES"]

IO_005 = "IO-005"
URLOPEN_WITH_A_TIMEOUT = "urlopen_with_a_timeout"
CREATE_CONNECTION_WITH_NO_TIMEOUT = "create_connection_with_no_timeout"
REQUESTS_GET = "requests_get"

CLAUSES = [
    (
        IO_005,
        0,
        "`urlopen` with a timeout is allowed.",
        URLOPEN_WITH_A_TIMEOUT,
        "urlopen_with_no_timeout",
    ),
    (
        IO_005,
        0,
        "`urlopen` with a positional timeout is allowed.",
        "urlopen_with_a_positional_timeout",
        "urlopen_with_data_only",
    ),
    (
        IO_005,
        0,
        "`create_connection` with a timeout is allowed.",
        "create_connection_with_a_timeout",
        CREATE_CONNECTION_WITH_NO_TIMEOUT,
    ),
    (
        IO_005,
        0,
        (
            "`create_connection` with a positional timeout is "
            "allowed."
        ),
        "create_connection_with_a_positional_timeout",
        CREATE_CONNECTION_WITH_NO_TIMEOUT,
    ),
    (
        IO_005,
        0,
        "`requests.get` with a timeout is allowed.",
        "requests_with_a_timeout",
        REQUESTS_GET,
    ),
    (
        IO_005,
        0,
        "`httpx.post` with a timeout is allowed.",
        "httpx_with_a_timeout",
        "httpx_get",
    ),
    (
        IO_005,
        0,
        "A session is allowed.",
        "a_session",
        REQUESTS_GET,
    ),
    (
        IO_005,
        0,
        "Keywords that are passed on are allowed.",
        "hidden_keywords",
        REQUESTS_GET,
    ),
    (
        IO_005,
        0,
        "A `get` of another name is allowed.",
        "another_call",
        REQUESTS_GET,
    ),
    (
        IO_005,
        0,
        "`urlopen` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "urlopen_with_no_timeout",
    ),
    (
        IO_005,
        0,
        "`urlopen` with data and no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "urlopen_with_data_only",
    ),
    (
        IO_005,
        0,
        "`create_connection` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        CREATE_CONNECTION_WITH_NO_TIMEOUT,
    ),
    (
        IO_005,
        0,
        "`requests.get` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        REQUESTS_GET,
    ),
    (
        IO_005,
        0,
        "`requests.post` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "requests_post_with_data",
    ),
    (
        IO_005,
        0,
        "`httpx.get` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "httpx_get",
    ),
    (
        IO_005,
        0,
        "`httpx.stream` with no timeout fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "httpx_stream",
    ),
    (
        IO_005,
        0,
        "An imported `urlopen` fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "an_imported_urlopen",
    ),
    (
        IO_005,
        0,
        "An alias of `requests` fails.",
        URLOPEN_WITH_A_TIMEOUT,
        "an_alias",
    ),
]
