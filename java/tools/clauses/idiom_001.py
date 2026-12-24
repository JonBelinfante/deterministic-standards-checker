# python-kind: library
"""The clauses of IDIOM-001, one for each statement.

A `switch` statement or expression has no colon label (`case X:`,
`default:`). A finding is at the `switch` keyword, once for each
`switch` however many colon labels it has (the standard, "How findings
are reported": IDIOM-001 is at the `switch` keyword, and is once per
`switch`, not each label). A `switch` inside another is judged on its
own. A colon that is not a case label (a conditional, a label on a
statement, an enhanced `for`, an `assert` message, an interface
`default` method) is not a finding.
"""

__all__ = ["CLAUSES"]

IDIOM_001 = "IDIOM-001"
ARROW = "arrow_switch"
COLON = "colon_case"

CLAUSES = [
    (
        IDIOM_001,
        0,
        (
            "A `switch` statement with arrow labels passes; one with a "
            "`case X:` label fails, at the `switch` keyword."
        ),
        ARROW,
        COLON,
    ),
    (
        IDIOM_001,
        0,
        "A `default:` label is a colon label, and fails.",
        ARROW,
        "default_colon",
    ),
    (
        IDIOM_001,
        0,
        (
            "A `switch` expression with colon labels fails, at its "
            "`switch` keyword."
        ),
        "ternary_in_arrow_arm",
        "colon_switch_expression",
    ),
    (
        IDIOM_001,
        0,
        "A pattern label with a colon (`case String text:`) fails.",
        ARROW,
        "pattern_colon_label",
    ),
    (
        IDIOM_001,
        0,
        (
            "Once per `switch`, not each label: a `switch` with many "
            "colon labels is one finding."
        ),
        ARROW,
        "many_colon_labels",
    ),
    (
        IDIOM_001,
        0,
        "Each `switch` is a finding of its own: two are two findings.",
        ARROW,
        "two_switches",
    ),
    (
        IDIOM_001,
        0,
        "A colon `switch` inside another colon `switch` is a second finding.",
        ARROW,
        "nested_colon_switches",
    ),
    (
        IDIOM_001,
        0,
        (
            "A colon `switch` inside an arm of an arrow `switch` is "
            "one finding, at the inner `switch`."
        ),
        ARROW,
        "colon_inside_arrow_arm",
    ),
    (
        IDIOM_001,
        0,
        (
            "The colon of a conditional in an arrow arm is not a label, "
            "and passes."
        ),
        "ternary_in_arrow_arm",
        COLON,
    ),
    (
        IDIOM_001,
        0,
        (
            "A statement label, an enhanced `for`, an `assert` message "
            "and an interface `default` method are not colon labels, "
            "and pass."
        ),
        "other_colons",
        COLON,
    ),
    (
        IDIOM_001,
        0,
        "A file of kind application is judged.",
        ARROW,
        "application_kind",
    ),
    (
        IDIOM_001,
        0,
        "A file of kind test is judged.",
        ARROW,
        "test_kind",
    ),
    (
        IDIOM_001,
        0,
        "A file with no valid kind line is judged too.",
        ARROW,
        "no_kind_line",
    ),
    (
        IDIOM_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        COLON,
    ),
]
