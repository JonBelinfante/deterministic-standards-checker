# python-kind: library
"""The clauses of SEC-001, one for each statement."""

__all__ = ["CLAUSES"]

SEC_001 = "SEC-001"
VERIFY_TRUE = "verify_true"
VERIFY_FALSE = "verify_false"
A_DEFAULT_CONTEXT = "a_default_context"

CLAUSES = [
    (
        SEC_001,
        0,
        "`verify=True` is allowed.",
        VERIFY_TRUE,
        VERIFY_FALSE,
    ),
    (
        SEC_001,
        0,
        "`verify=` with a path is allowed.",
        "verify_a_path",
        VERIFY_FALSE,
    ),
    (
        SEC_001,
        0,
        "A default context is allowed.",
        A_DEFAULT_CONTEXT,
        "an_unverified_context",
    ),
    (
        SEC_001,
        0,
        "A hostname check that is on is allowed.",
        "hostname_checked",
        "hostname_not_checked",
    ),
    (
        SEC_001,
        0,
        "A mode that requires a certificate is allowed.",
        "certificate_required",
        "no_verification_mode",
    ),
    (
        SEC_001,
        0,
        "Another keyword is allowed.",
        "another_keyword",
        VERIFY_FALSE,
    ),
    (
        SEC_001,
        0,
        "`verify=False` fails.",
        VERIFY_TRUE,
        VERIFY_FALSE,
    ),
    (
        SEC_001,
        0,
        "`verify=False` on a client fails.",
        VERIFY_TRUE,
        "verify_false_on_a_client",
    ),
    (
        SEC_001,
        0,
        "An unverified context fails.",
        A_DEFAULT_CONTEXT,
        "an_unverified_context",
    ),
    (
        SEC_001,
        0,
        "An unverified default context fails.",
        A_DEFAULT_CONTEXT,
        "an_unverified_default",
    ),
    (
        SEC_001,
        0,
        "A hostname check that is off fails.",
        "hostname_checked",
        "hostname_not_checked",
    ),
    (
        SEC_001,
        0,
        "A mode of `CERT_NONE` fails.",
        "certificate_required",
        "no_verification_mode",
    ),
    (
        SEC_001,
        0,
        "An imported unverified context fails.",
        A_DEFAULT_CONTEXT,
        "an_imported_unverified_context",
    ),
    (
        SEC_001,
        0,
        "An alias of `ssl` fails.",
        A_DEFAULT_CONTEXT,
        "an_alias",
    ),
]
