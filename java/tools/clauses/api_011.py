# python-kind: library
"""The clauses of API-011, one for each statement.

The format of `String.format` is the first argument, or the second when
the first is `Locale.` followed by an upper-case name, `Locale.of(...)`,
`Locale.forLanguageTag(...)` or `new Locale(...)`. It is a finding when
that format is a `+` concatenation with an operand that is not a string
literal or a constant. A constant is a string literal, or a name or a
qualified name whose last part is written in UPPER_SNAKE_CASE
(`[A-Z][A-Z0-9]*(_[A-Z0-9]+)*`, NAME-004), so `GREETING` and
`Messages.GREETING` are constants and `Messages.greeting` is not. A
finding is at the first token of the concatenation, which is the first
token of its first operand (the standard's position row for API-011). It
is one finding for each call, however many operands are at fault (the
standard's table of the count). A format held in a variable is not
followed, and a first argument that is not one of the four locale forms
(a variable, or `Locale.getDefault()`) is itself the format. `String`
must be a JDK name: a `String` that the file declares is not the JDK
type, and `java.lang.String.format(...)` written in full is judged. The
rule is judged in files of every kind, as the Profiles column says (A,
L, T), and a file with no valid kind line is judged too.

For `formatted` the format is the receiver. A receiver that is a
literal, a name, a call or a parenthesised concatenation of constants is
not a finding, and is sampled as such. A receiver that is a
concatenation with an operand that is not a constant can only be written
in parentheses, and is a finding at the first token of the
concatenation, which is the first operand and not the `(` (the
standard's position row: the first token of the concatenation).

Open points, not sampled: a parenthesised format argument,
`String.format(("a " + b), c)`; a text block as an operand of the
concatenation; and a locale form written in full,
`java.util.Locale.ROOT`.
"""

__all__ = ["CLAUSES"]

API_011 = "API-011"
LITERAL = "literal_format"
VARIABLE_OPERAND = "variable_operand"
NOT_PARSED = "not_parsed"

LOCALE_CONSTANT = "locale_constant"

CLAUSES = [
    (
        API_011,
        0,
        (
            "`String.format(\"user \" + name, count)` with a variable "
            "operand fails, at the first token of the concatenation."
        ),
        LITERAL,
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A method call as an operand, `\"user \" + getName()`, "
            "fails."
        ),
        LITERAL,
        "method_call_operand",
    ),
    (
        API_011,
        0,
        (
            "A qualified name whose last part is lower case, "
            "`\"user \" + user.name`, is not a constant: it fails."
        ),
        LITERAL,
        "qualified_lower_operand",
    ),
    (
        API_011,
        0,
        (
            "A number literal as an operand, `\"id \" + 42`, is not a "
            "string literal or a constant: it fails."
        ),
        LITERAL,
        "number_operand",
    ),
    (
        API_011,
        0,
        (
            "A concatenation that starts with a variable, `prefix + \": "
            "%s\"`, fails, at the variable."
        ),
        LITERAL,
        "name_first",
    ),
    (
        API_011,
        0,
        (
            "A qualified name whose last part is not UPPER_SNAKE_CASE, "
            "`Messages.greeting + \" %s\"`, fails, at `Messages`."
        ),
        LITERAL,
        "qualified_not_upper",
    ),
    (
        API_011,
        0,
        (
            "A constant beside a value, `GREETING + name`, fails: one "
            "operand that is not a constant is enough."
        ),
        LITERAL,
        "constant_and_value",
    ),
    (
        API_011,
        0,
        (
            "Once for each call: two operands that are values are one "
            "finding, at the first token of the concatenation."
        ),
        LITERAL,
        "two_bad_operands",
    ),
    (
        API_011,
        0,
        (
            "A call with no value arguments, `String.format(\"user \" + "
            "name)`, fails."
        ),
        LITERAL,
        "format_only",
    ),
    (
        API_011,
        0,
        (
            "When the first argument is `Locale.ROOT`, the format is the "
            "second argument: `String.format(Locale.ROOT, \"user \" + "
            "name, count)` fails, at the first token of the "
            "concatenation."
        ),
        LITERAL,
        LOCALE_CONSTANT,
    ),
    (
        API_011,
        0,
        (
            "When the first argument is `Locale.of(\"en\")`, the format "
            "is the second argument: it fails."
        ),
        LITERAL,
        "locale_of",
    ),
    (
        API_011,
        0,
        (
            "When the first argument is `Locale.forLanguageTag(\"en\")`, "
            "the format is the second argument: it fails."
        ),
        LITERAL,
        "locale_for_language_tag",
    ),
    (
        API_011,
        0,
        (
            "When the first argument is `new Locale(\"en\")`, the format "
            "is the second argument: it fails."
        ),
        LITERAL,
        "locale_new",
    ),
    (
        API_011,
        0,
        (
            "`java.lang.String.format(...)` written in full is judged, "
            "at the first token of the concatenation."
        ),
        LITERAL,
        "qualified_string",
    ),
    (
        API_011,
        0,
        (
            "Once for each fault: two `String.format` calls with a "
            "value in the format are two findings."
        ),
        LITERAL,
        "two_findings",
    ),
    (
        API_011,
        0,
        "A file of kind application is judged.",
        LITERAL,
        "application_kind",
    ),
    (
        API_011,
        0,
        "A file of kind test is judged.",
        LITERAL,
        "test_kind",
    ),
    (
        API_011,
        0,
        "A file with no valid kind line is judged too.",
        LITERAL,
        "no_kind_line",
    ),
    (
        API_011,
        0,
        (
            "A format that is a literal, with or without a locale "
            "first, passes."
        ),
        LITERAL,
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A concatenation of string literals and constants passes: "
            "`GREETING`, `Messages.GREETING` and `Messages.MAX_SIZE` "
            "are constants."
        ),
        "constants_only",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A concatenation in a later argument, a value of the "
            "format and not the format, passes, with and without a "
            "locale."
        ),
        "value_in_later_argument",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A format held in a variable is not followed: "
            "`String.format(pattern, count)` passes."
        ),
        "format_in_variable",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A format that is not a concatenation, a call, a "
            "conditional, a constant name or a qualified constant, "
            "passes."
        ),
        "not_a_concatenation",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A first argument that is not one of the four locale forms, "
            "`locale` and `Locale.getDefault()`, is itself the format: "
            "a concatenation in the second argument is not judged."
        ),
        "unlisted_locale_forms",
        LOCALE_CONSTANT,
    ),
    (
        API_011,
        0,
        (
            "`(\"user \" + name).formatted(count)`, a receiver that is a "
            "concatenation with a value operand, fails, at the first "
            "token of the concatenation, the literal, and not at the "
            "parenthesis."
        ),
        "formatted_receivers",
        "formatted_value",
    ),
    (
        API_011,
        0,
        (
            "`formatted` on a literal, a constant, a variable, a "
            "parenthesised concatenation of constants, or a name inside "
            "a larger concatenation, passes."
        ),
        "formatted_receivers",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "Other calls named `format` or `printf`, "
            "`MessageFormat.format`, `formatter.format`, "
            "`Other.format` and `format(...)` with no receiver, are not "
            "judged."
        ),
        "other_format_calls",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A `String` that the file declares is not the JDK type: "
            "`String.format(\"user \" + name)` is not judged."
        ),
        "declared_string",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A method reference, `String::format` or "
            "`String::formatted`, is not a call."
        ),
        "method_reference",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A first argument that is not a locale form is the format, "
            "so a concatenation in a later argument is not judged: "
            "`this.pattern`, `Messages.GREETING` and `new Foo()`."
        ),
        "first_argument_is_format",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "`Locale.` followed by a longer chain, `Locale.FOO.BAR`, is "
            "not `Locale.` followed by an upper-case name: it is the "
            "format, and a concatenation in the second argument is not "
            "judged."
        ),
        "locale_longer_chain",
        LOCALE_CONSTANT,
    ),
    (
        API_011,
        0,
        (
            "A call with no format argument, `String.format()`, or with "
            "only a locale, `String.format(Locale.ROOT)`, has no format "
            "to judge: not judged."
        ),
        "missing_format_argument",
        VARIABLE_OPERAND,
    ),
    (
        API_011,
        0,
        (
            "A locale and a format that is a concatenation, with no "
            "other argument, `String.format(Locale.ROOT, \"user \" + "
            "name)`, fails, at the first token of the concatenation."
        ),
        LITERAL,
        "locale_two_arguments",
    ),
    (
        API_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        VARIABLE_OPERAND,
    ),
]
