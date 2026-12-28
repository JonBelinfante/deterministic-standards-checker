# python-kind: library
"""The clauses of API-008, one for each statement.

A `new` of `Integer`, `Long`, `Short`, `Byte`, `Character`, `Boolean`,
`Float` or `Double` with an argument list, `new Integer(...)`, is a finding,
at the type name token after `new` (the standard's position row for
API-008), not at the `new`. The count is the default, once for each fault:
each `new` is a finding. The rule is judged in files of every kind, as the
Profiles column says (A, L, T), and a file with no valid kind line is
judged too. The name must be a JDK name (Definitions): a class of that name
that the file declares, or one imported by name from another package, is not
the JDK type. The creation of an array of the type, `new Integer[3]`, has no
argument list and is not a `new` of the class.

Open points, not sampled: the position of `new java.lang.Integer(5)`
written in full (the first part, `java`, or the simple name), and the
method reference `Integer::new`.
"""

__all__ = ["CLAUSES"]

API_008 = "API-008"
VALUE_OF = "value_of_and_boxing"
NEW_INTEGER = "new_integer"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        API_008,
        0,
        (
            "`new Integer(5)` fails, at the type name token after "
            "`new`, `Integer`."
        ),
        VALUE_OF,
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        "`new Long(5L)` fails, at `Long`.",
        VALUE_OF,
        "new_long",
    ),
    (
        API_008,
        0,
        "`new Short((short) 5)` fails, at `Short`.",
        VALUE_OF,
        "new_short",
    ),
    (
        API_008,
        0,
        "`new Byte((byte) 5)` fails, at `Byte`.",
        VALUE_OF,
        "new_byte",
    ),
    (
        API_008,
        0,
        "`new Character('a')` fails, at `Character`.",
        VALUE_OF,
        "new_character",
    ),
    (
        API_008,
        0,
        "`new Boolean(true)` fails, at `Boolean`.",
        VALUE_OF,
        "new_boolean",
    ),
    (
        API_008,
        0,
        "`new Float(1.5f)` fails, at `Float`.",
        VALUE_OF,
        "new_float",
    ),
    (
        API_008,
        0,
        "`new Double(1.5)` fails, at `Double`.",
        VALUE_OF,
        "new_double",
    ),
    (
        API_008,
        0,
        (
            "The argument does not matter: `new Integer(text)` with a "
            "string fails."
        ),
        VALUE_OF,
        "string_argument",
    ),
    (
        API_008,
        0,
        (
            "Once for each fault: a `new Integer(1)` and a `new "
            "Long(2L)` are two findings."
        ),
        VALUE_OF,
        "two_findings",
    ),
    (
        API_008,
        0,
        "A file of kind application is judged.",
        VALUE_OF,
        "application_kind",
    ),
    (
        API_008,
        0,
        "A file of kind test is judged.",
        VALUE_OF,
        "test_kind",
    ),
    (
        API_008,
        0,
        "A file with no valid kind line is judged too.",
        VALUE_OF,
        "no_kind_line",
    ),
    (
        API_008,
        0,
        (
            "The creation of an array of a boxed type, `new Integer[3]`, "
            "is not a `new` of the class: not judged."
        ),
        "array_creation",
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        (
            "Other classes are not judged: `new BigInteger(\"1\")`, "
            "`new AtomicInteger(1)`, `new Object()`, and classes whose "
            "names only start with a boxed name."
        ),
        "other_classes",
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        (
            "An `Integer` that the file declares is not the JDK type: "
            "`new Integer(5)` is not judged."
        ),
        "declared_integer",
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        (
            "A `Long` imported by name from another package is not the "
            "JDK type: `new Long(5)` is not judged."
        ),
        "imported_other_type",
        "new_long",
    ),
    (
        API_008,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a `new` expression."
        ),
        "comment_and_string",
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        (
            "A qualified creation, `outer.new Integer(1)`, is the "
            "creation of a member class of `outer` and not a `new` of "
            "the JDK class: not judged."
        ),
        "qualified_creation",
        NEW_INTEGER,
    ),
    (
        API_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NEW_INTEGER,
    ),
]
