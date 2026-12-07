# python-kind: library
"""The clauses of SEC-010, one for each statement."""

__all__ = ["CLAUSES"]

SEC_010 = "SEC-010"
THE_LOOPBACK_ADDRESS = "the_loopback_address"
A_CONSTANT = "a_constant"

CLAUSES = [
    (
        SEC_010,
        0,
        "The loopback address is allowed.",
        THE_LOOPBACK_ADDRESS,
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "A similar address is allowed.",
        "a_similar_address",
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "A longer address is allowed.",
        "a_longer_address",
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "Bytes are not a string.",
        "bytes",
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "A part of an f-string is not the address.",
        "a_part_of_an_f_string",
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "The address as a constant fails.",
        THE_LOOPBACK_ADDRESS,
        A_CONSTANT,
    ),
    (
        SEC_010,
        0,
        "The address as a keyword fails.",
        THE_LOOPBACK_ADDRESS,
        "a_keyword",
    ),
    (
        SEC_010,
        0,
        "The address in a comparison fails.",
        THE_LOOPBACK_ADDRESS,
        "a_comparison",
    ),
    (
        SEC_010,
        0,
        "The address in a tuple fails.",
        THE_LOOPBACK_ADDRESS,
        "a_tuple",
    ),
]
