# python-kind: library
"""The clauses of FLOW-001, one for each statement.

The body of an `if`, `else`, plain `for`, enhanced `for`, `while` or
`do` is a block in braces. A body that is not is a finding, at its
first token, once for each such body. An `else if` is allowed, and the
body of its `if` is judged like any other. An empty statement `;` is
not a block. A lambda body and an arrow `case` body are not judged.
"""

__all__ = ["CLAUSES"]

FLOW_001 = "FLOW-001"
BRACED_BODIES = "braced_bodies"
IF_WITHOUT_BRACES = "if_without_braces"
ELSE_IF_CHAIN = "else_if_chain"

CLAUSES = [
    (
        FLOW_001,
        0,
        (
            "An `if` whose body is a block passes; an `if` whose body "
            "is not fails, at the first token of the body."
        ),
        BRACED_BODIES,
        IF_WITHOUT_BRACES,
    ),
    (
        FLOW_001,
        0,
        (
            "A body on the same line as its `if` fails too, at its "
            "first token."
        ),
        BRACED_BODIES,
        "if_body_same_line",
    ),
    (
        FLOW_001,
        0,
        (
            "A body that starts with a bracket, `(list).clear();`, "
            "fails, at the bracket, which is its first token."
        ),
        BRACED_BODIES,
        "bracketed_body_start",
    ),
    (
        FLOW_001,
        0,
        (
            "A body that starts with nested brackets, "
            "`(find(x)).run();`, fails, at its first bracket."
        ),
        BRACED_BODIES,
        "nested_bracket_body_start",
    ),
    (
        FLOW_001,
        0,
        (
            "An `else` whose body is a block passes; one whose body is "
            "not fails, at the first token of the body."
        ),
        BRACED_BODIES,
        "else_without_braces",
    ),
    (
        FLOW_001,
        0,
        "A plain `for` whose body is not a block fails.",
        BRACED_BODIES,
        "for_without_braces",
    ),
    (
        FLOW_001,
        0,
        "An enhanced `for` whose body is not a block fails.",
        BRACED_BODIES,
        "enhanced_for_without_braces",
    ),
    (
        FLOW_001,
        0,
        "A `while` whose body is not a block fails.",
        BRACED_BODIES,
        "while_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "A `do` whose body is not a block fails, at the first "
            "token of the body."
        ),
        BRACED_BODIES,
        "do_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "An `else if` is allowed: an `else` whose body is an `if` "
            "passes; an `else` whose body is another statement fails."
        ),
        ELSE_IF_CHAIN,
        "else_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "The body of the `if` of an `else if` is judged: without "
            "braces it fails."
        ),
        ELSE_IF_CHAIN,
        "else_if_body_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "An empty statement `;` is not a block in braces: it fails, "
            "at the `;`."
        ),
        BRACED_BODIES,
        "empty_statement_body",
    ),
    (
        FLOW_001,
        0,
        (
            "Once per fault: an `if` and its `else` without braces are "
            "two findings."
        ),
        BRACED_BODIES,
        "if_and_else_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "An `if` that is the unbraced body of another `if` is a "
            "finding, and its own unbraced body is another."
        ),
        BRACED_BODIES,
        "nested_if_without_braces",
    ),
    (
        FLOW_001,
        0,
        (
            "A lambda body and an arrow `case` body are not the body "
            "of an `if`, `else`, `for`, `while` or `do`, and are not "
            "judged."
        ),
        "lambda_and_switch_bodies",
        IF_WITHOUT_BRACES,
    ),
    (
        FLOW_001,
        0,
        "A file of kind application is judged.",
        BRACED_BODIES,
        "application_kind",
    ),
    (
        FLOW_001,
        0,
        "A file of kind test is judged.",
        BRACED_BODIES,
        "test_kind",
    ),
    (
        FLOW_001,
        0,
        "A file with no valid kind line is judged too.",
        BRACED_BODIES,
        "no_kind_line",
    ),
    (
        FLOW_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        IF_WITHOUT_BRACES,
    ),
]
