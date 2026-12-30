# python-kind: library
"""The clauses of FLOW-010, one for each statement.

The condition of an `if`, `while`, `do` or `?:`, and the middle part of
a `for`, has no assignment, `=` or a compound form, at any depth of
parentheses, `!`, `&&`, `||` or comparison. A finding is at the first
token of the assignment, its target (the position table of the
standard), once for each assignment. `++` and `--` are not assignments,
and an assignment inside a lambda or a class body in the condition is
not in the condition. Not judged: the condition of a `while` or a
`do`-`while` that is one comparison, or two or more comparisons joined
by `&&`, in which every assignment is in its own parentheses and is a
direct operand of a comparison (`==`, `!=`, `<`, `<=`, `>`, `>=`). The
condition of a `for`, of an `if` and of a `?:` has no exemption (Jon: a
`for` is not exempt). A unary minus before a literal is part of the
literal.

Left out of the samples, as open (see the readings of the report): an
assignment reached through a call argument, arithmetic, an array index
or `instanceof`; a comparison wrapped in its own parentheses; and
whether the outer assignment of `(a = (b = c)) != null` in a `while` is
a finding too (the samples put that form in an `if`, where both are).
"""

__all__ = ["CLAUSES"]

FLOW_010 = "FLOW-010"
CLEAN = "no_assignment_in_conditions"
IN_IF = "assignment_in_if"
IN_WHILE = "assignment_in_while"
IN_DO_WHILE = "assignment_in_do_while"
IDIOM_WHILE = "read_idiom_in_while"

CLAUSES = [
    (
        FLOW_010,
        0,
        (
            "An assignment in the condition of an `if`, "
            "`if (ready = check())`, fails, at the target of the "
            "assignment; an `if` with no assignment passes."
        ),
        CLEAN,
        IN_IF,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment in the condition of a `while` fails, at "
            "its target, when it is not the read idiom."
        ),
        CLEAN,
        IN_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment in the condition of a `do`-`while` fails, "
            "at its target, when it is not the read idiom."
        ),
        CLEAN,
        IN_DO_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment in the condition of a `?:`, "
            "`(ready = check()) ? 1 : 2`, fails, at its target."
        ),
        CLEAN,
        "assignment_in_conditional",
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment in the condition (the middle part) of a "
            "`for` fails, at its target."
        ),
        CLEAN,
        "assignment_in_for",
    ),
    (
        FLOW_010,
        0,
        (
            "A compound assignment, `+=`, `>>>=` or `|=`, fails like "
            "`=`, at its target."
        ),
        CLEAN,
        "compound_assignment",
    ),
    (
        FLOW_010,
        0,
        "An assignment under `!` fails.",
        CLEAN,
        "assignment_under_not",
    ),
    (
        FLOW_010,
        0,
        "An assignment under `&&` or under `||` fails.",
        CLEAN,
        "assignment_under_logical_operators",
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment at any depth of parentheses fails, at its "
            "target and not at the bracket."
        ),
        CLEAN,
        "assignment_in_parentheses",
    ),
    (
        FLOW_010,
        0,
        (
            "The condition of an `if` has no exemption: the read idiom "
            "fails there, with the assignment on either side of the "
            "comparison."
        ),
        IDIOM_WHILE,
        "read_idiom_in_if",
    ),
    (
        FLOW_010,
        0,
        "The condition of a `?:` has no exemption: the read idiom fails.",
        IDIOM_WHILE,
        "read_idiom_in_conditional",
    ),
    (
        FLOW_010,
        0,
        (
            "The condition of a `for` has no exemption: the read "
            "idiom fails there."
        ),
        IDIOM_WHILE,
        "read_idiom_in_for",
    ),
    (
        FLOW_010,
        0,
        (
            "The position is the first token of the target: `this` "
            "for `this.ready = ...`, `flags` for `flags[0] = ...`."
        ),
        CLEAN,
        "target_forms",
    ),
    (
        FLOW_010,
        0,
        (
            "Once per fault: two assignments in one condition are two "
            "findings."
        ),
        CLEAN,
        "two_assignments_in_if",
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment that is not a direct operand of a "
            "comparison, the inner one of `(a = (b = c)) != null`, "
            "is a finding, at its target (in an `if`, the outer one "
            "is a finding too)."
        ),
        IDIOM_WHILE,
        "nested_assignment_in_if",
    ),
    (
        FLOW_010,
        0,
        (
            "`++` and `--` are not assignments: a condition with "
            "them passes."
        ),
        "increment_and_decrement",
        IN_IF,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment inside a lambda or a class body that sits "
            "in the condition is not in the condition."
        ),
        "assignment_in_lambda_or_class_body",
        IN_IF,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment that is not in a condition passes: the "
            "init and update of a `for`, a statement, the branch of "
            "a `?:`, the right side of an assignment."
        ),
        "assignment_outside_conditions",
        "assignment_in_for",
    ),
    (
        FLOW_010,
        0,
        (
            "The condition of a `while` that is one comparison whose "
            "operand is an assignment in its own parentheses passes: "
            "`!= null`, `> 0`, and `>= 0 && total < limit`."
        ),
        IDIOM_WHILE,
        IN_WHILE,
    ),
    (
        FLOW_010,
        0,
        "The same idiom in the condition of a `do`-`while` passes.",
        "read_idiom_in_do_while",
        IN_DO_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "The six operators `==`, `!=`, `<`, `<=`, `>` and `>=` "
            "all make the idiom."
        ),
        "read_idiom_operators",
        IN_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "The assignment may be the right operand of the "
            "comparison: `null != (line = next())`."
        ),
        "read_idiom_assignment_on_the_right",
        IN_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "An assignment in more than one pair of parentheses is "
            "still the idiom in a `while`; in an `if` it fails."
        ),
        "read_idiom_double_parentheses",
        "assignment_in_parentheses",
    ),
    (
        FLOW_010,
        0,
        (
            "Parentheses alone do not make the idiom: an assignment in "
            "its own parentheses that is not an operand of a "
            "comparison, `while ((ready = check()))`, fails."
        ),
        "read_idiom_double_parentheses",
        "parenthesised_assignment_in_while",
    ),
    (
        FLOW_010,
        0,
        (
            "A unary minus before a literal is part of the literal: "
            "`!= -1` is the idiom."
        ),
        "read_idiom_minus_literal",
        IN_WHILE,
    ),
    (
        FLOW_010,
        0,
        (
            "Two or more comparisons joined by `&&`, each assignment "
            "in its own parentheses, are the idiom."
        ),
        "read_idiom_two_comparisons",
        "two_assignments_in_if",
    ),
    (
        FLOW_010,
        0,
        (
            "A condition joined by `||` is not the idiom: every "
            "assignment in it fails, at its target."
        ),
        IDIOM_WHILE,
        "while_with_or",
    ),
    (
        FLOW_010,
        0,
        (
            "A condition joined by `&&` to an operand that is not a "
            "comparison is not the idiom: the assignment fails."
        ),
        IDIOM_WHILE,
        "while_and_with_plain_operand",
    ),
    (
        FLOW_010,
        0,
        "A file of kind application is judged.",
        CLEAN,
        "application_kind",
    ),
    (
        FLOW_010,
        0,
        "A file of kind test is judged.",
        CLEAN,
        "test_kind",
    ),
    (
        FLOW_010,
        0,
        "A file with no valid kind line is judged too.",
        CLEAN,
        "no_kind_line",
    ),
    (
        FLOW_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        IN_IF,
    ),
]
