# python-kind: library
"""The clauses of IDIOM-007, one for each statement.

An `if` / `else if` chain of 3 or more branches that each test the
same simple name with `instanceof` is a finding, at the first `if` of
the chain, once for each chain however long (the standard, "How
findings are reported": FLOW-007 and IDIOM-007 are at the first `if`,
once per chain). The boundary samples are at 2 branches (a pass) and
3 (a fail). A binding variable (`x instanceof T t`) is still a test of
`x`. Different names, a qualified name, a branch that tests something
else, an `else` block that holds an `if`, and separate `if` statements
are not the pattern. Jon's readings (Q152, Q155, Q156): a final `else`
is not counted, so three `instanceof` branches and an `else` fail and
two and an `else` pass; one branch that tests something else, in any
place in the chain, clears it; and `x instanceof T && flag` and
`!(x instanceof T)` are not tests of `x` by `instanceof`.
"""

__all__ = ["CLAUSES"]

IDIOM_007 = "IDIOM-007"
TWO = "two_branches"
THREE = "three_branches"

CLAUSES = [
    (
        IDIOM_007,
        0,
        (
            "Two branches that test one name with `instanceof` pass; "
            "three fail, at the first `if`."
        ),
        TWO,
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "Once per chain: a chain of five such branches is one "
            "finding, at its first `if`."
        ),
        TWO,
        "five_branches",
    ),
    (
        IDIOM_007,
        0,
        "Each chain is a finding of its own: two chains are two findings.",
        TWO,
        "two_chains",
    ),
    (
        IDIOM_007,
        0,
        (
            "A binding variable does not clear the chain: `value "
            "instanceof String text` still tests `value`."
        ),
        TWO,
        "binding_patterns",
    ),
    (
        IDIOM_007,
        0,
        "Branches that test different names are not the pattern.",
        "different_names",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        "A qualified name such as `this.value` is not a simple name.",
        "qualified_name",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "A chain of three branches of which one does not test with "
            "`instanceof` is not the pattern."
        ),
        "last_branch_other_test",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "An `else` block that holds an `if` is not an `else if`: "
            "the two chains are judged apart."
        ),
        "else_block_holding_if",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "Three separate `if` statements, with no `else`, are not "
            "a chain."
        ),
        "separate_ifs",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "A final `else` is not counted: three `instanceof` "
            "branches and an `else` fail, at the first `if`."
        ),
        TWO,
        "three_branches_and_else",
    ),
    (
        IDIOM_007,
        0,
        "Two `instanceof` branches and an `else` pass.",
        "two_branches_and_else",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "A first branch that tests something else clears the "
            "chain, even with three `instanceof` branches after it."
        ),
        "first_branch_other_test",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "A branch in the middle that tests something else clears "
            "the chain, even with three `instanceof` branches around "
            "it."
        ),
        "middle_branch_other_test",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "`x instanceof T && flag` is not a test of `x` by "
            "`instanceof`: three such branches pass."
        ),
        "and_flag_branches",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "`!(x instanceof T)` is not a test of `x` by "
            "`instanceof`: three such branches pass."
        ),
        "negated_branches",
        THREE,
    ),
    (
        IDIOM_007,
        0,
        (
            "Extra brackets round a condition, `if ((value instanceof "
            "String text))`, do not hide the test: three such "
            "branches fail, at the first `if` (Q161)."
        ),
        TWO,
        "extra_brackets",
    ),
    (
        IDIOM_007,
        0,
        "A file of kind application is judged.",
        TWO,
        "application_kind",
    ),
    (
        IDIOM_007,
        0,
        "A file of kind test is judged.",
        TWO,
        "test_kind",
    ),
    (
        IDIOM_007,
        0,
        "A file with no valid kind line is judged too.",
        TWO,
        "no_kind_line",
    ),
    (
        IDIOM_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        THREE,
    ),
]
