# python-kind: library
"""The clauses of API-009, one for each statement.

A call of a method named `toLowerCase` or `toUpperCase` with no
arguments is a finding, at the first token of the call: the first token
of the receiver, or the name of the method when there is no receiver
(the standard's position row for API-009). A call with an argument, the
locale, is not a finding. The rule reads the method name and does not
look at the type of the receiver, so a method of that name on any
receiver is judged. The count is the default, once for each fault: each
call is a finding, and two calls in one chain are two findings at the
same position. The rule is judged in files of every kind, as the
Profiles column says (A, L, T), and a file with no valid kind line is
judged too.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_009 = "API-009"
LOCALE = "locale_argument"
TO_LOWER_CASE = "to_lower_case"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        API_009,
        0,
        (
            "`text.toLowerCase()` with no argument fails, at the first "
            "token of the call, `text`."
        ),
        LOCALE,
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        "`text.toUpperCase()` with no argument fails, at `text`.",
        LOCALE,
        "to_upper_case",
    ),
    (
        API_009,
        0,
        (
            "A string literal as the receiver, `\"Hello\".toUpperCase()`, "
            "fails, at the literal."
        ),
        LOCALE,
        "literal_receiver",
    ),
    (
        API_009,
        0,
        (
            "A chained receiver, `text.trim().toLowerCase()`, fails, at "
            "the first token of the receiver, `text`."
        ),
        LOCALE,
        "chained_receiver",
    ),
    (
        API_009,
        0,
        (
            "A call with no receiver, `toLowerCase()`, fails, at the "
            "name."
        ),
        LOCALE,
        "no_receiver",
    ),
    (
        API_009,
        0,
        (
            "The type of the receiver is not looked at: `toLowerCase()` "
            "on a variable that is not a `String` fails."
        ),
        LOCALE,
        "other_receiver_type",
    ),
    (
        API_009,
        0,
        (
            "Once for each fault: a `toLowerCase()` call and a "
            "`toUpperCase()` call are two findings."
        ),
        LOCALE,
        "two_findings",
    ),
    (
        API_009,
        0,
        (
            "`text.toLowerCase().toUpperCase()` is two findings, at the "
            "same position, `text`."
        ),
        LOCALE,
        "both_in_chain",
    ),
    (
        API_009,
        0,
        (
            "A call with a locale chained before a call with none, "
            "`text.toLowerCase(Locale.ROOT).toUpperCase()`, is one "
            "finding, for the call with none."
        ),
        LOCALE,
        "locale_then_none",
    ),
    (
        API_009,
        0,
        "A file of kind application is judged.",
        LOCALE,
        "application_kind",
    ),
    (
        API_009,
        0,
        "A file of kind test is judged.",
        LOCALE,
        "test_kind",
    ),
    (
        API_009,
        0,
        "A file with no valid kind line is judged too.",
        LOCALE,
        "no_kind_line",
    ),
    (
        API_009,
        0,
        (
            "A call with a locale argument passes: `Locale.ROOT`, "
            "`Locale.getDefault()` and a variable, for both names."
        ),
        LOCALE,
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "Any argument counts: `Character.toLowerCase(letter)` is "
            "not judged."
        ),
        "any_argument",
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "The declaration of a method named `toLowerCase` or "
            "`toUpperCase` is not a call."
        ),
        "declaration_not_call",
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "A method reference, `String::toLowerCase`, is not a call."
        ),
        "method_reference",
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "Methods with a similar name, such as `toLowerCaseRoot`, "
            "`toLower`, `tolowercase`, `lowerCase`, `toUpper`, "
            "`ToUpperCase` and `toUpperCases`, are not judged."
        ),
        "similar_names",
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        TO_LOWER_CASE,
    ),
    (
        API_009,
        0,
        (
            "A call with no receiver is not a finding when the name is "
            "another, `helper();`, or when the call has the locale "
            "argument, `toLowerCase(Locale.ROOT)`."
        ),
        "no_receiver_calls",
        "no_receiver",
    ),
    (
        API_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        TO_LOWER_CASE,
    ),
]
