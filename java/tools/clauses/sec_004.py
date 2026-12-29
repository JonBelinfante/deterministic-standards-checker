# python-kind: library
"""The clauses of SEC-004, one for each statement.

A call of `executeQuery`, `executeUpdate`, `executeLargeUpdate`,
`prepareStatement`, `prepareCall`, `createQuery` or `createNativeQuery`,
on any receiver, whose query (the first argument) is a `+`
concatenation, or a call of `String.format` or of `formatted`, that has
an operand or an argument which is not a string literal or a constant,
is a finding, at the first token of that argument (the standard's
position row for SEC-004): the first operand of a concatenation, the
`String` of `String.format`, or the first token of the receiver that
`formatted` is called on (a literal, a text block or a name). The count
is once for each call, however many operands are at fault (the
standard's count table). The rule applies to the kinds application and
library, as the Profiles column says (A, L): a file of kind test, and a
file with no valid kind line, are not judged.

A constant is a string literal, or a name or a qualified name whose last
part is written in UPPER_SNAKE_CASE, `[A-Z][A-Z0-9]*(_[A-Z0-9]+)*` as
NAME-004 writes it. So a name in lower case or mixed case, a name with a
trailing underscore, a call, and a number literal (`" LIMIT " + 10`: the
text defines a constant as a string literal or a name, so a number is
neither) are operands that are not constants.

Not judged are a query held in a variable first, an argument that is
neither a concatenation nor a `String.format` or `formatted` call (a
name, a call such as `buildQuery(id)`, `"...".concat(id)`, a
`StringBuilder`), a call with no argument (`statement.executeQuery()`),
a method that is not in the list (`execute`, `addBatch`,
`createNamedQuery`), and an operand or an argument after the first
argument of the call.

Approved readings (Jon, 28 December 2026), all sampled: for `formatted`
the receiver counts as an operand (reading 20), so
`template.formatted(TABLE)` with a variable receiver is a finding, at
the first token of the receiver (which is the first token of the
argument), and a constant receiver with constant arguments passes; every
call of the listed names is judged with or without a receiver (reading
21), so `executeQuery("..." + id)` is a finding, at the literal; a text
block counts as a string literal (reading 22), so a text block alone as
the query passes, a text block with constant operands passes, and a text
block followed by `+ id` fails, at the first token of the text block;
`"... LIMIT " + 10` is a finding (reading 23); `TABLE_` is not a
constant (reading 24); only the first argument of the query call is
judged (reading 25).

Open points, not sampled: a parenthesised argument or operand; a `+`
that is inside the argument of `String.format`; and a method reference.
"""

__all__ = ["CLAUSES"]

SEC_004 = "SEC-004"
SAFE = "parameterised"
CONCAT = "prepare_statement_concat"
QUERY = "execute_query"
FORMAT_CALL = "format_call"
FORMATTED_CONSTANT_RECEIVER = "formatted_constant_receiver"
TEXT_BLOCK_CONCAT = "text_block_concat"

CLAUSES = [
    (
        SEC_004,
        0,
        (
            "`connection.prepareStatement(\"...\" + id + \"...\")` fails, "
            "at the first token of the argument, the first string "
            "literal."
        ),
        SAFE,
        CONCAT,
    ),
    (
        SEC_004,
        0,
        (
            "`statement.executeQuery(\"...\" + id)` fails, at the first "
            "token of the argument."
        ),
        SAFE,
        QUERY,
    ),
    (
        SEC_004,
        0,
        "`statement.executeUpdate(\"...\" + id)` fails.",
        SAFE,
        "execute_update",
    ),
    (
        SEC_004,
        0,
        "`statement.executeLargeUpdate(\"...\" + id)` fails.",
        SAFE,
        "execute_large_update",
    ),
    (
        SEC_004,
        0,
        "`connection.prepareCall(\"...\" + id + \"...\")` fails.",
        SAFE,
        "prepare_call",
    ),
    (
        SEC_004,
        0,
        "`entityManager.createQuery(\"...\" + id)` fails.",
        SAFE,
        "create_query",
    ),
    (
        SEC_004,
        0,
        "`entityManager.createNativeQuery(\"...\" + id)` fails.",
        SAFE,
        "create_native_query",
    ),
    (
        SEC_004,
        0,
        (
            "`String.format(\"... %s\", id)` as the argument fails, at "
            "its first token, `String`."
        ),
        SAFE,
        FORMAT_CALL,
    ),
    (
        SEC_004,
        0,
        (
            "`\"... %s\".formatted(id)` as the argument fails, at its "
            "first token, the string literal."
        ),
        SAFE,
        "formatted_call",
    ),
    (
        SEC_004,
        0,
        (
            "A text block with `.formatted(id)` as the argument fails, "
            "at the first token of the text block."
        ),
        SAFE,
        "text_block_formatted",
    ),
    (
        SEC_004,
        0,
        (
            "A call as an operand, `\"...\" + tableName() + \"...\"`, is "
            "not a string literal or a constant: it fails."
        ),
        SAFE,
        "call_operand",
    ),
    (
        SEC_004,
        0,
        (
            "A name in lower case as the first operand, `prefix + "
            "\"...\"`, fails, at the name."
        ),
        SAFE,
        "name_first_operand",
    ),
    (
        SEC_004,
        0,
        (
            "A qualified name whose last part is in lower case, "
            "`config.table`, is not a constant: it fails."
        ),
        SAFE,
        "qualified_lower_case",
    ),
    (
        SEC_004,
        0,
        (
            "A name in mixed case, `Table`, is not UPPER_SNAKE_CASE: "
            "it fails."
        ),
        SAFE,
        "mixed_case_name",
    ),
    (
        SEC_004,
        0,
        (
            "A name with a trailing underscore, `TABLE_`, does not "
            "match UPPER_SNAKE_CASE as NAME-004 writes it: it fails."
        ),
        SAFE,
        "trailing_underscore",
    ),
    (
        SEC_004,
        0,
        (
            "A number literal as an operand, `\"... LIMIT \" + 10`, is "
            "not a string literal or a constant: it fails."
        ),
        SAFE,
        "number_literal_operand",
    ),
    (
        SEC_004,
        0,
        (
            "Once for each call, however many operands are at fault: "
            "`\"...\" + table + \"...\" + id` is one finding."
        ),
        SAFE,
        "several_operands",
    ),
    (
        SEC_004,
        0,
        (
            "A receiver that is a call, `connection.createStatement()"
            ".executeQuery(\"...\" + id)`, is judged: the finding is at "
            "the first token of the argument."
        ),
        SAFE,
        "chained_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "The query is the first argument: `entityManager"
            ".createQuery(\"...\" + id, Account.class)` fails, at the "
            "first token of the first argument."
        ),
        SAFE,
        "two_arguments",
    ),
    (
        SEC_004,
        0,
        (
            "Once for each fault: an `executeUpdate` and an "
            "`executeQuery` that are both built from a value are two "
            "findings."
        ),
        SAFE,
        "two_findings",
    ),
    (
        SEC_004,
        0,
        (
            "For `formatted` the receiver counts as an operand (approved "
            "reading 20): `template.formatted(TABLE)` with a variable "
            "receiver fails, at the first token of the receiver."
        ),
        FORMATTED_CONSTANT_RECEIVER,
        "formatted_variable_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A constant receiver with constant arguments passes: "
            "`TEMPLATE.formatted(TABLE)` and "
            "`Queries.TEMPLATE.formatted(Queries.TABLE)`."
        ),
        FORMATTED_CONSTANT_RECEIVER,
        "formatted_variable_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A call with no receiver is judged (approved reading 21): "
            "`executeQuery(\"...\" + id)` fails, at the first token of "
            "the argument."
        ),
        "no_receiver_constant",
        "no_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A call with no receiver and a constant query, "
            "`executeQuery(SELECT_ALL)` and `executeQuery(\"...\" + "
            "TABLE)`, passes."
        ),
        "no_receiver_constant",
        "no_receiver",
    ),
    (
        SEC_004,
        0,
        (
            "A text block counts as a string literal (approved reading "
            "22): a text block followed by `+ id` fails, at the first "
            "token of the text block."
        ),
        "text_block_query",
        TEXT_BLOCK_CONCAT,
    ),
]
