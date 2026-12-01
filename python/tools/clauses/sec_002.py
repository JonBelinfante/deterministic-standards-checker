# python-kind: library
"""The clauses of SEC-002, one for each statement."""

__all__ = ["CLAUSES"]

SEC_002 = "SEC-002"
SHA256 = "sha256"
MD5 = "md5"

CLAUSES = [
    (
        SEC_002,
        0,
        "`sha256` is allowed.",
        SHA256,
        MD5,
    ),
    (
        SEC_002,
        0,
        "`md5` with `usedforsecurity=False` is allowed.",
        "md5_not_for_security",
        MD5,
    ),
    (
        SEC_002,
        0,
        "`sha1` with `usedforsecurity=False` is allowed.",
        "sha1_not_for_security",
        "sha1",
    ),
    (
        SEC_002,
        0,
        "An `md5` of another name is allowed.",
        "another_md5",
        MD5,
    ),
    (
        SEC_002,
        0,
        "`md5` fails.",
        SHA256,
        MD5,
    ),
    (
        SEC_002,
        0,
        "`sha1` fails.",
        SHA256,
        "sha1",
    ),
    (
        SEC_002,
        0,
        "`usedforsecurity=True` fails.",
        SHA256,
        "used_for_security",
    ),
    (
        SEC_002,
        0,
        "An imported `md5` fails.",
        SHA256,
        "an_imported_md5",
    ),
    (
        SEC_002,
        0,
        "An alias of `hashlib` fails.",
        SHA256,
        "an_alias",
    ),
]
