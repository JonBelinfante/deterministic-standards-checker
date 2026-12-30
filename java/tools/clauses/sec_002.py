# python-kind: library
"""The clauses of SEC-002, one for each statement.

A call of `MessageDigest.getInstance` whose first argument is a string
literal that is `MD2`, `MD4`, `MD5`, `SHA-1` or `SHA1`, in any letter
case, is a finding, at the first token of the call, `MessageDigest` (the
standard's position row for SEC-002). A second argument (a provider
name) does not change that. The count is the default, once for each
fault: each such call is a finding. The rule applies to the kinds
application and library, as the Profiles column says (A, L): a file of
kind test, and a file with no valid kind line, are not judged.
`MessageDigest` must be a JDK name (Definitions): a single-type import
of `java.security.MessageDigest`.

Not judged are other names (`SHA-256`, `SHA-512`, `SHA3-256`), an
argument that is not a string literal (a parameter, or a constant that
holds `"MD5"`: a constant is not followed), a `getInstance` of another
class (`Mac`, `Signature`), and another method of `MessageDigest`.

Approved readings (Jon, 28 December 2026): a call written with a
qualified name is reported at its first token (reading 18):
`java.security .MessageDigest.getInstance("MD5")` is at `java`, and the
qualified name is the JDK name without an import; a name written with
the package of another type (`com.example.crypto.MessageDigest`) is not
the JDK name (Definitions). A text block counts as a string literal
(reading 22): three quote marks and a line end, then `MD5`, is judged as
the literal `MD5`. (A text block cannot be written on one line: the
opening three quote marks must end their line.) The value of the literal
must be exactly one of the five names, apart from letter case, and white
space around the name is not ignored (reading 27): `" MD5"`, and a text
block whose closing delimiter is on its own line (its value is `MD5` and
a line end), are not findings. By the same reading `"MD5withRSA"` and
`"SHA"` are not among the names; they are not sampled.

Open points, not sampled: a parenthesised literal; and a concatenation
of literals.
"""

__all__ = ["CLAUSES"]

SEC_002 = "SEC-002"
STRONG = "strong_digest"
NOT_PARSED = "not_parsed"

MD5 = "md5"
TEXT_BLOCK_ARGUMENT = "text_block_argument"

CLAUSES = [
    (
        SEC_002,
        0,
        (
            "`MessageDigest.getInstance(\"MD5\")` fails, at the first "
            "token of the call, `MessageDigest`."
        ),
        STRONG,
        MD5,
    ),
    (
        SEC_002,
        0,
        "`MessageDigest.getInstance(\"MD2\")` fails, at `MessageDigest`.",
        STRONG,
        "md2",
    ),
    (
        SEC_002,
        0,
        "`MessageDigest.getInstance(\"MD4\")` fails, at `MessageDigest`.",
        STRONG,
        "md4",
    ),
    (
        SEC_002,
        0,
        (
            "`MessageDigest.getInstance(\"SHA-1\")` fails, at "
            "`MessageDigest`."
        ),
        STRONG,
        "sha_1",
    ),
    (
        SEC_002,
        0,
        (
            "`MessageDigest.getInstance(\"SHA1\")`, with no hyphen, "
            "fails, at `MessageDigest`."
        ),
        STRONG,
        "sha1_no_hyphen",
    ),
    (
        SEC_002,
        0,
        (
            "The letter case does not matter: `\"md5\"` in lower case "
            "fails."
        ),
        STRONG,
        "lower_case",
    ),
    (
        SEC_002,
        0,
        (
            "The letter case does not matter: `\"Sha-1\"` in mixed case "
            "fails."
        ),
        STRONG,
        "mixed_case",
    ),
    (
        SEC_002,
        0,
        (
            "`MessageDigest.getInstance(\"MD5\", \"SUN\")` with a "
            "provider as a second argument fails, at `MessageDigest`."
        ),
        STRONG,
        "with_provider",
    ),
    (
        SEC_002,
        0,
        (
            "A call that is the start of a chain, "
            "`MessageDigest.getInstance(\"MD5\").digest(data)`, fails, "
            "at `MessageDigest`."
        ),
        STRONG,
        "chained_call",
    ),
    (
        SEC_002,
        0,
        (
            "Once for each fault: a call with `\"MD5\"` and a call with "
            "`\"SHA-1\"` are two findings."
        ),
        STRONG,
        "two_findings",
    ),
    (
        SEC_002,
        0,
        (
            "A call written with a qualified name, `java.security"
            ".MessageDigest.getInstance(\"MD5\")`, fails (approved "
            "reading 18), at the first token of the call, `java`."
        ),
        STRONG,
        "qualified_call",
    ),
    (
        SEC_002,
        0,
        (
            "A text block counts as a string literal (approved reading "
            "22): `MessageDigest.getInstance(` with a text block whose "
            "text is `MD5` fails, at `MessageDigest`."
        ),
        STRONG,
        TEXT_BLOCK_ARGUMENT,
    ),
    (
        SEC_002,
        0,
        (
            "A text block whose text is `SHA-256` is judged as that "
            "literal and passes (approved reading 22)."
        ),
        "text_block_strong",
        TEXT_BLOCK_ARGUMENT,
    ),
    (
        SEC_002,
        0,
        (
            "A qualified name of a package other than `java.security`, "
            "`com.example.crypto.MessageDigest.getInstance(\"MD5\")`, is "
            "not the JDK name: not judged."
        ),
        "qualified_other_package",
        "qualified_call",
    ),
    (
        SEC_002,
        0,
        "A file of kind application is judged.",
        STRONG,
        "application_kind",
    ),
    (
        SEC_002,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "Other names are not judged: `\"SHA-224\"`, `\"SHA-384\"` "
            "and `\"sha3-512\"` pass, as do `\"SHA-256\"`, `\"SHA-512\"` "
            "and `\"SHA3-256\"`."
        ),
        "other_names",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "An argument that is not a string literal is not judged: a "
            "parameter, and a constant that holds `\"MD5\"` (a constant "
            "is not followed)."
        ),
        "non_literal_argument",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A `getInstance` of another class is not judged: "
            "`Mac.getInstance(\"HmacMD5\")` and "
            "`Signature.getInstance(\"SHA1withRSA\")`."
        ),
        "other_get_instance",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "The name `\"MD5\"` anywhere but as the argument of "
            "`MessageDigest.getInstance` is not judged, nor is another "
            "method of `MessageDigest` (`isEqual`)."
        ),
        "literal_elsewhere",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A `MessageDigest` that is not imported by name is not a JDK "
            "name: `MessageDigest.getInstance(\"MD5\")` is not judged."
        ),
        "not_imported",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A `MessageDigest` imported by name from another package is "
            "not the JDK type: not judged."
        ),
        "imported_other_package",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A `MessageDigest` that the file declares is not the JDK "
            "type: not judged."
        ),
        "declared_in_file",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A field after the type, `MessageDigest.SOME_FIELD`, is not "
            "a call: not judged."
        ),
        "field_of_type",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "`MessageDigest.getInstance()` with no arguments is not "
            "called with a string literal: it passes."
        ),
        "no_arguments",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "Another method of `MessageDigest` called with the literal, "
            "`MessageDigest.isEqual(\"MD5\", other)`, is not "
            "`getInstance`: not judged."
        ),
        "other_method_with_name",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "A method reference, `java.security.MessageDigest"
            "::getInstance` or `MessageDigest::getInstance`, is not a "
            "call."
        ),
        "method_reference",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "White space around the name is not ignored (approved "
            "reading 27): a text block whose closing delimiter is on its "
            "own line has the value `MD5` and a line end, which is not "
            "one of the names, and passes."
        ),
        "text_block_line_end",
        TEXT_BLOCK_ARGUMENT,
    ),
    (
        SEC_002,
        0,
        (
            "White space around the name is not ignored (approved "
            "reading 27): `MessageDigest.getInstance(\" MD5\")`, with a "
            "space before the name, passes."
        ),
        "leading_space",
        MD5,
    ),
    (
        SEC_002,
        0,
        (
            "The value of a text block is what is left when the "
            "smallest indentation of its lines, the line of the "
            "closing delimiter included, is removed: `MD5` with spaces "
            "left before it passes, and `MD5\\` above a delimiter that "
            "is indented further has the value `MD5` and fails."
        ),
        "text_block_uneven_indent",
        "text_block_delimiter_right",
    ),
]
