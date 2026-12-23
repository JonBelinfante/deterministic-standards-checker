# python-kind: library
"""The clauses of LAY-008, one for each statement.

A statement that begins on the line where another statement ends, or
where a `{` ends, is a finding, at its first token. The standard
counts the rule once per line. The body of an arrow `case` label is
exempt.
"""

__all__ = ["CLAUSES"]

LAY_008 = "LAY-008"
ONE_PER_LINE = "one_statement_per_line"
TWO_ON_ONE_LINE = "two_statements_on_one_line"
AFTER_OPEN_BRACE = "statement_after_open_brace"

CLAUSES = [
    (
        LAY_008,
        0,
        (
            "A statement that begins on the line where another "
            "statement ends fails, at its first token."
        ),
        ONE_PER_LINE,
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        (
            "A statement that begins on the line where a `{` ends "
            "fails, at its first token."
        ),
        ONE_PER_LINE,
        AFTER_OPEN_BRACE,
    ),
    (
        LAY_008,
        0,
        "The body of a method written on the line of its `{` fails.",
        ONE_PER_LINE,
        "method_body_on_one_line",
    ),
    (
        LAY_008,
        0,
        (
            "A statement that begins on the line where a block "
            "statement ends, at its `}`, fails."
        ),
        ONE_PER_LINE,
        "statement_after_block_end",
    ),
    (
        LAY_008,
        0,
        (
            "A statement that begins on the last line of a statement "
            "that spans several lines fails."
        ),
        ONE_PER_LINE,
        "statement_after_multiline_statement",
    ),
    (
        LAY_008,
        0,
        "Two local variable declarations on one line fail.",
        ONE_PER_LINE,
        "declarations_on_one_line",
    ),
    (
        LAY_008,
        0,
        "The semicolons of a `for` header do not end statements.",
        "for_header_semicolons",
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        "Braces with nothing between them begin no statement.",
        "empty_braces",
        "method_body_on_one_line",
    ),
    (
        LAY_008,
        0,
        "An array initialiser begins no statement.",
        "array_initialiser_on_one_line",
        AFTER_OPEN_BRACE,
    ),
    (
        LAY_008,
        0,
        "Semicolons inside a string literal end no statement.",
        "semicolons_in_string",
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        "Text in a comment is no statement.",
        "statements_in_comment",
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        (
            "The body of an arrow `case` label is exempt, on the line "
            "of the `{` and of the body before it; the body of a "
            "colon `case` label is not."
        ),
        "arrow_cases_on_one_line",
        "colon_case_after_open_brace",
    ),
    (
        LAY_008,
        0,
        "The expression body of a lambda is no statement.",
        "lambda_expression_body",
        AFTER_OPEN_BRACE,
    ),
    (
        LAY_008,
        0,
        (
            "Once per line: a line with three statements gives one "
            "finding, at the second statement, the first that offends."
        ),
        ONE_PER_LINE,
        "three_statements_one_finding",
    ),
    (
        LAY_008,
        0,
        (
            "`} else {`, `} else if (...) {`, `} catch (...) {` and "
            "`} finally {` begin no new statement."
        ),
        "else_catch_finally_braces",
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        (
            "Fields and other members are not statements: two fields "
            "on one line pass."
        ),
        "fields_on_one_line",
        TWO_ON_ONE_LINE,
    ),
    (
        LAY_008,
        0,
        (
            "Only the body of an arrow `case` label as a whole is "
            "exempt: statements of a block body on its own lines pass."
        ),
        "arrow_case_block_body_on_lines",
        AFTER_OPEN_BRACE,
    ),
    (
        LAY_008,
        0,
        (
            "Statements inside the block of an arrow `case` body are "
            "judged: two on one line give one finding, at the first."
        ),
        "arrow_case_block_body_on_lines",
        "arrow_case_block_statements_on_one_line",
    ),
    (
        LAY_008,
        0,
        (
            "A statement after the `{` of a `switch` whose `{` is on "
            "its own line fails, at the statement."
        ),
        ONE_PER_LINE,
        "switch_brace_on_its_own_line",
    ),
    (
        LAY_008,
        0,
        (
            "A statement that follows a block closed by a `}` in "
            "column 1 on the same line fails, at the statement."
        ),
        ONE_PER_LINE,
        "statement_after_block_end_at_column_zero",
    ),
    (
        LAY_008,
        0,
        (
            "A body nested in a body is judged once: two statements "
            "on one line in the block of a lambda give one finding."
        ),
        "nested_bodies_one_statement_per_line",
        "nested_lambda_body_judged_once",
    ),
    (
        LAY_008,
        0,
        (
            "A body nested in a body is judged once: two statements "
            "on one line in a method of an anonymous class give one "
            "finding."
        ),
        "nested_bodies_one_statement_per_line",
        "nested_anonymous_class_body_judged_once",
    ),
    (
        LAY_008,
        0,
        "A file with no valid kind line is judged too.",
        ONE_PER_LINE,
        "no_kind_line_two_statements",
    ),
    (
        LAY_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TWO_ON_ONE_LINE,
    ),
]
