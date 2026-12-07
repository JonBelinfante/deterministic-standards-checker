# python-kind: library
"""The clauses of IDIOM-010, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_010 = "IDIOM-010"
NOW_WITH_A_ZONE = "now_with_a_zone"
NOW_WITH_NO_ZONE = "now_with_no_zone"

CLAUSES = [
    (
        IDIOM_010,
        0,
        "`now` with a zone is allowed.",
        NOW_WITH_A_ZONE,
        NOW_WITH_NO_ZONE,
    ),
    (
        IDIOM_010,
        0,
        "`now` with `tz=` is allowed.",
        "now_with_tz",
        NOW_WITH_NO_ZONE,
    ),
    (
        IDIOM_010,
        0,
        "`now` on another name is allowed.",
        "another_class",
        NOW_WITH_NO_ZONE,
    ),
    (
        IDIOM_010,
        0,
        "A `datetime` attribute that is not called is allowed.",
        "another_method",
        NOW_WITH_NO_ZONE,
    ),
    (
        IDIOM_010,
        0,
        "`datetime.utcnow()` fails.",
        NOW_WITH_A_ZONE,
        "utcnow",
    ),
    (
        IDIOM_010,
        0,
        "`datetime.now()` with no zone fails.",
        NOW_WITH_A_ZONE,
        NOW_WITH_NO_ZONE,
    ),
    (
        IDIOM_010,
        0,
        "`datetime.now()` with other keywords fails.",
        NOW_WITH_A_ZONE,
        "now_with_other_keywords",
    ),
    (
        IDIOM_010,
        0,
        "`datetime.datetime.utcnow()` fails.",
        NOW_WITH_A_ZONE,
        "through_the_module",
    ),
]
