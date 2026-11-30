# python-kind: library
"""The clauses of IDIOM-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-010",
        0,
        "`now` with a zone is allowed.",
        "now_with_a_zone",
        "now_with_no_zone",
    ),
    (
        "IDIOM-010",
        0,
        "`now` with `tz=` is allowed.",
        "now_with_tz",
        "now_with_no_zone",
    ),
    (
        "IDIOM-010",
        0,
        "`now` on another name is allowed.",
        "another_class",
        "now_with_no_zone",
    ),
    (
        "IDIOM-010",
        0,
        "A `datetime` attribute that is not called is allowed.",
        "another_method",
        "now_with_no_zone",
    ),
    (
        "IDIOM-010",
        0,
        "`datetime.utcnow()` fails.",
        "now_with_a_zone",
        "utcnow",
    ),
    (
        "IDIOM-010",
        0,
        "`datetime.now()` with no zone fails.",
        "now_with_a_zone",
        "now_with_no_zone",
    ),
    (
        "IDIOM-010",
        0,
        "`datetime.now()` with other keywords fails.",
        "now_with_a_zone",
        "now_with_other_keywords",
    ),
    (
        "IDIOM-010",
        0,
        "`datetime.datetime.utcnow()` fails.",
        "now_with_a_zone",
        "through_the_module",
    ),
]
