# python-kind: library
"""The clauses of FLOW-007, one for each statement.

An `if` / `else if` chain of 4 or more branches that each compare the
same simple name with a string literal by `.equals`, or with a `char`
or integer literal by `==`, is a finding, at the first `if` of the
chain, once for each chain however long. The boundary samples are at 3
branches (a pass) and 4 (a fail). Different names, a qualified name, a
string compared by `==`, an integer compared by `.equals`, a branch
that compares with a name or by another operator, and an `else` block
that holds an `if` are not the pattern. A final `else` is allowed and
not counted; either operand order counts (`"a".equals(x)`, `1 == x`);
every comparing branch of the chain must match, so one other branch
anywhere clears the chain (Jon's readings, Q147). A unary minus
directly before an integer literal counts as an integer literal, so
`code == -1` and `-2 == code` count (Jon's reading, Q151).
"""

__all__ = ["CLAUSES"]

FLOW_007 = "FLOW-007"
THREE_INT = "three_int_branches"
FOUR_INT = "four_int_branches"
THREE_STRING = "three_string_branches"
FOUR_STRING = "four_string_branches"

CLAUSES = [
    (
        FLOW_007,
        0,
        (
            "Three branches that compare one name with an integer "
            "literal by `==` pass; four fail, at the first `if`."
        ),
        THREE_INT,
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "Three branches that compare one name with a `char` "
            "literal by `==` pass; four fail."
        ),
        "three_char_branches",
        "four_char_branches",
    ),
    (
        FLOW_007,
        0,
        (
            "Three branches that compare one name with a string "
            "literal by `.equals` pass; four fail."
        ),
        THREE_STRING,
        FOUR_STRING,
    ),
    (
        FLOW_007,
        0,
        (
            "Once per chain: a chain of five such branches is one "
            "finding, at its first `if`."
        ),
        THREE_INT,
        "five_branches",
    ),
    (
        FLOW_007,
        0,
        "Each chain is a finding of its own: two chains are two findings.",
        THREE_INT,
        "two_chains",
    ),
    (
        FLOW_007,
        0,
        "Branches that compare different names are not the pattern.",
        "different_names",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        "A qualified name such as `this.code` is not a simple name.",
        "qualified_name",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A string compared by `==` is not compared by `.equals`, "
            "and is not counted."
        ),
        "string_by_double_equals",
        FOUR_STRING,
    ),
    (
        FLOW_007,
        0,
        (
            "An integer compared by `.equals` is not compared by `==`, "
            "and is not counted."
        ),
        "integer_by_equals",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A branch that compares the name with another name, not a "
            "literal, is not counted."
        ),
        "last_branch_not_literal",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        "A branch that compares by `>`, not `==`, is not counted.",
        "last_branch_other_operator",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "An `else` block that holds an `if` is not an `else if`: "
            "the two chains are judged apart."
        ),
        "else_block_holding_if",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A final `else` is not counted: three branches and an "
            "`else` pass; four and an `else` fail, at the first `if`."
        ),
        "three_branches_and_else",
        "four_branches_and_else",
    ),
    (
        FLOW_007,
        0,
        "The string literal written first, `\"add\".equals(name)`, counts.",
        THREE_STRING,
        "literal_first_string",
    ),
    (
        FLOW_007,
        0,
        "The integer literal written first, `1 == code`, counts.",
        THREE_INT,
        "literal_first_int",
    ),
    (
        FLOW_007,
        0,
        "Branches that mix the two orders count together.",
        THREE_INT,
        "mixed_order",
    ),
    (
        FLOW_007,
        0,
        (
            "Every comparing branch must match: a first branch that "
            "compares by `>` clears the chain, even with four after it."
        ),
        "first_branch_other_operator",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A branch in the middle that compares by `>` clears the "
            "chain, even with four matching branches around it."
        ),
        "middle_branch_other_operator",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A branch that tests a plain boolean, `else if (flag)`, "
            "clears the chain, even with four matching branches."
        ),
        "flag_branch",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "`request.name.equals(\"add\")` compares a qualified name, "
            "not a simple name, and is not counted."
        ),
        "qualified_equals",
        FOUR_STRING,
    ),
    (
        FLOW_007,
        0,
        "Branches that compare by `!=` are not counted.",
        "not_equals_branches",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        "A call of `startsWith` is not `.equals`, and is not counted.",
        "starts_with_branches",
        FOUR_STRING,
    ),
    (
        FLOW_007,
        0,
        (
            "An `equals` call with two arguments does not compare the "
            "name with one literal, and is not counted."
        ),
        "two_argument_equals",
        FOUR_STRING,
    ),
    (
        FLOW_007,
        0,
        (
            "A comparison in extra brackets, `((code == 3))`, is "
            "counted: four such branches fail, at the first `if`."
        ),
        THREE_INT,
        "bracketed_comparison",
    ),
    (
        FLOW_007,
        0,
        (
            "A bracketed receiver in extra brackets, "
            "`((name).equals(\"remove\"))`, is counted."
        ),
        THREE_STRING,
        "bracketed_receiver",
    ),
    (
        FLOW_007,
        0,
        (
            "A minus sign directly before an integer literal counts as "
            "an integer literal: four negative branches fail, at the "
            "first `if`."
        ),
        THREE_INT,
        "negative_int_branches",
    ),
    (
        FLOW_007,
        0,
        (
            "Negative and positive integer literals count together in "
            "one chain."
        ),
        THREE_INT,
        "mixed_sign_branches",
    ),
    (
        FLOW_007,
        0,
        "A file of kind application is judged.",
        THREE_INT,
        "application_kind",
    ),
    (
        FLOW_007,
        0,
        "A file of kind test is judged.",
        THREE_INT,
        "test_kind",
    ),
    (
        FLOW_007,
        0,
        "A file with no valid kind line is judged too.",
        THREE_INT,
        "no_kind_line",
    ),
    (
        FLOW_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A minus sign before a name, `code == -limit`, is not part "
            "of an integer literal: the branch compares something "
            "else, and the chain is not judged."
        ),
        "negative_name_branch",
        FOUR_INT,
    ),
    (
        FLOW_007,
        0,
        (
            "A comparison outside an `if` chain, `return "
            "(isReady(flag)) == true;`, is not judged."
        ),
        "returned_bracketed_call",
        FOUR_INT,
    ),
]
