# python-kind: library
"""The clauses of IDIOM-003, one for each statement.

A `switch` statement with a `default` arm, whose every arm is one
assignment to the same variable or field, or one `throw`, is a
finding. The standard's table has no row for IDIOM-003, so the default
position applies: the first token of the statement, the `switch`
keyword, once for each `switch`. Jon's readings (Q152, Q155, Q156):
only the plain `=` is an assignment, so arms of `+=` pass; `this.x`
and `x` are the same field; only the arrow form counts, so the colon
form passes; and at least one arm must assign, so a `switch` whose
arms all `throw` passes.
"""

__all__ = ["CLAUSES"]

IDIOM_003 = "IDIOM-003"
EXPRESSION = "assignment_of_switch_expression"
ASSIGNMENTS = "assignments_with_default"

CLAUSES = [
    (
        IDIOM_003,
        0,
        (
            "An assignment of a `switch` expression passes; a `switch` "
            "statement with a `default` arm and one assignment to the "
            "same variable in every arm fails, at the `switch` keyword."
        ),
        EXPRESSION,
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "An arm that is one `throw` counts with the arms that "
            "assign: `default -> throw ...;` fails."
        ),
        EXPRESSION,
        "assignments_and_throw",
    ),
    (
        IDIOM_003,
        0,
        "The same field in every arm, `this.label = ...`, fails.",
        EXPRESSION,
        "field_target",
    ),
    (
        IDIOM_003,
        0,
        (
            "A `switch` with no `default` arm is not the pattern, "
            "and passes."
        ),
        "no_default",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        "Arms that assign different variables pass.",
        "different_variables",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "An arm that has two statements is not one assignment, "
            "and the `switch` passes."
        ),
        "arm_with_two_statements",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "An arm that is a call, not an assignment, clears the "
            "`switch`."
        ),
        "arm_not_assignment",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        "Once per fault: two such `switch` statements are two findings.",
        EXPRESSION,
        "two_switches",
    ),
    (
        IDIOM_003,
        0,
        (
            "Only a plain `=` is an assignment: arms of `+=` pass."
        ),
        "compound_assignments",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "`this.label` and `label` are the same field: arms that "
            "mix the two forms fail."
        ),
        EXPRESSION,
        "this_and_plain_field",
    ),
    (
        IDIOM_003,
        0,
        "Only the arrow form counts: a colon `switch` passes.",
        "colon_assignments",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "At least one arm must assign: a `switch` whose arms all "
            "`throw` passes."
        ),
        "all_throw_arms",
        ASSIGNMENTS,
    ),
    (
        IDIOM_003,
        0,
        (
            "An arm that is one assignment inside braces, `case 1 -> "
            "{ label = ...; }`, counts as one assignment: with a "
            "`default` the `switch` fails, at the `switch` keyword "
            "(Q161)."
        ),
        EXPRESSION,
        "braced_assignments",
    ),
    (
        IDIOM_003,
        0,
        "A file of kind application is judged.",
        EXPRESSION,
        "application_kind",
    ),
    (
        IDIOM_003,
        0,
        "A file of kind test is judged.",
        EXPRESSION,
        "test_kind",
    ),
    (
        IDIOM_003,
        0,
        "A file with no valid kind line is judged too.",
        EXPRESSION,
        "no_kind_line",
    ),
    (
        IDIOM_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        ASSIGNMENTS,
    ),
]
