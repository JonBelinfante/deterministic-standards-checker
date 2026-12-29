# python-kind: library
"""The clauses of SEC-004, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `sec_004.py`.
"""

__all__ = ["CLAUSES"]

SEC_004 = "SEC-004"
SAFE = "parameterised"
CONCAT = "prepare_statement_concat"
QUERY = "execute_query"
NOT_PARSED = "not_parsed"
FORMAT_CALL = "format_call"
FORMATTED_CONSTANT_RECEIVER = "formatted_constant_receiver"
TEXT_BLOCK_CONCAT = "text_block_concat"

CLAUSES = [
    (
        SEC_004,
        0,
        (
            "A text block alone as the query is a string literal, not a "
            "concatenation or a format call: it passes."
        ),
        "text_block_query",
        TEXT_BLOCK_CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "A text block is a string literal as an operand or as the "
            "receiver of `formatted`: a text block `+ TABLE` and a text "
            "block `.formatted(TABLE)` pass."
        ),
        "text_block_constant_operands",
        TEXT_BLOCK_CONCAT,
    ),
    (
        SEC_004,
        0,
        "A file of kind application is judged.",
        SAFE,
        "application_kind",
    ),
    (
        SEC_004,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "A constant name as the whole argument, "
            "`Queries.SELECT_BY_ID` and `SELECT_ALL`, is not judged."
        ),
        "constant_name_argument",
        QUERY,
    ),
    (
        SEC_004,
        0,
        (
            "A concatenation of three or more operands that are all "
            "string literals or constants (`TABLE`, "
            "`Queries.ID_COLUMN`) passes."
        ),
        "constant_operands",
        "several_operands",
    ),
    (
        SEC_004,
        0,
        (
            "A concatenation of string literals only passes."
        ),
        "literal_concatenation",
        CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "Names at the limit of UPPER_SNAKE_CASE pass: `T`, `T2`, "
            "`ACCOUNT_2` and `A_B_9`."
        ),
        "constant_name_boundaries",
        "mixed_case_name",
    ),
    (
        SEC_004,
        0,
        (
            "Only the last part of a qualified name is judged: "
            "`schema.ACCOUNT` is a constant."
        ),
        "qualified_constant_lower_first",
        "qualified_lower_case",
    ),
    (
        SEC_004,
        0,
        (
            "`String.format` and `formatted` with only string literals "
            "and constants pass, including a format with no other "
            "argument."
        ),
        "format_constants",
        FORMAT_CALL,
    ),
    (
        SEC_004,
        0,
        (
            "A query held in a variable first is not followed: "
            "`statement.executeQuery(sql)` passes."
        ),
        "query_in_variable",
        QUERY,
    ),
    (
        SEC_004,
        0,
        (
            "An argument that is a call, `buildQuery(id)` or "
            "`Queries.select(id)`, is neither a concatenation nor a "
            "format call: not judged."
        ),
        "call_argument",
        QUERY,
    ),
    (
        SEC_004,
        0,
        (
            "Methods that are not in the list are not judged: `execute`, "
            "`addBatch`, `createNamedQuery` and `executeQueries`."
        ),
        "other_methods",
        "execute_update",
    ),
    (
        SEC_004,
        0,
        (
            "Other ways of building the text, `\"...\".concat(id)` and a "
            "`StringBuilder`, are not judged."
        ),
        "other_builders",
        CONCAT,
    ),
    (
        SEC_004,
        0,
        "A call with no argument, `statement.executeQuery()`, passes.",
        "no_arguments",
        QUERY,
    ),
    (
        SEC_004,
        0,
        (
            "Only the first argument is judged: a name in a later "
            "argument, `createQuery(SELECT_ALL, type)`, is not a fault."
        ),
        "later_argument",
        "two_arguments",
    ),
    (
        SEC_004,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        QUERY,
    ),
    (
        SEC_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "A receiver of `formatted` that is a field of `this`, "
            "`this.SQL.formatted(\"a\")`, is not a name or a qualified "
            "name, so not a constant: it fails, at the first token of "
            "the argument, `this`."
        ),
        FORMATTED_CONSTANT_RECEIVER,
        "formatted_this_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A receiver of `formatted` that is a field of the result of "
            "a call, `Queries.get().SELECT.formatted(\"a\")`, is not a "
            "name or a qualified name, so not a constant: it fails, at "
            "the first token of the argument, `Queries`."
        ),
        FORMATTED_CONSTANT_RECEIVER,
        "formatted_call_chain_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A field named `formatted`, `config.formatted`, is not a "
            "call of `formatted`: not judged."
        ),
        "field_named_formatted",
        "formatted_call",
    ),
    (
        SEC_004,
        0,
        (
            "A call of another method of `String`, "
            "`String.valueOf(id)`, is not a call of `String.format`: "
            "not judged."
        ),
        "other_string_method",
        FORMAT_CALL,
    ),
    (
        SEC_004,
        0,
        (
            "A `format` of another type, `Other.format(id)`, is not a "
            "call of `String.format`: not judged."
        ),
        "format_of_other_type",
        FORMAT_CALL,
    ),
]
