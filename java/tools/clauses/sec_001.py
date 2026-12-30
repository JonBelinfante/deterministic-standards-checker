# python-kind: library
"""The clauses of SEC-001, one for each statement.

A `new SecretKeySpec(...)`, `new PBEKeySpec(...)` or `new
IvParameterSpec(...)` whose first argument is a string literal, a call
of `getBytes` or `toCharArray` on a string literal (with or without
arguments of its own), or an array creation with an initialiser (`new
byte[] {1, 2, 3}`) is a finding, at the first token of that first
argument (the standard's position row for SEC-001): the literal, or the
`new` of the array. The count is the default, once for each fault: each
`new` of the three is a finding. Only the first argument is judged: a
literal in a later argument (`"AES"`, a salt) is not a fault. The rule
applies to the kinds application and library, as the Profiles column
says (A, L): a file of kind test, and a file with no valid kind line,
are not judged. The three names must be JDK names (Definitions): a
single-type import from `javax.crypto.spec`, or the name written fully
qualified.

Not judged are a first argument that is a name, a constant, a call that
is not on a literal (`System.getenv("KEY").getBytes()`), a call on a
literal that is itself a call (`"abc".trim().getBytes()`: the `getBytes`
is not on the literal), an array creation with no initialiser (`new
byte[16]`), and other classes (`GCMParameterSpec`, `DESKeySpec`).

Approved readings (Jon, 28 December 2026): a text block counts as a
string literal (reading 22), so a text block as the first argument, or
as the receiver of `getBytes` or `toCharArray`, is a finding at its
first token; `"...".trim().getBytes()` passes (reading 26, sampled
above).

Open points, not sampled: a parenthesised first argument; an empty
initialiser (`new byte[] {}`); an array initialiser whose elements are
variables; a concatenation of literals (`"a" + "b"`);
`SecretKeySpec::new`; an anonymous subclass `new SecretKeySpec(...) {
}`.
"""

__all__ = ["CLAUSES"]

SEC_001 = "SEC-001"
FROM_OUTSIDE = "key_from_outside"
SPEC_BYTES = "secret_key_spec_get_bytes"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        SEC_001,
        0,
        (
            "`new SecretKeySpec(\"...\".getBytes(), \"AES\")` fails, at "
            "the first token of the first argument, the string literal."
        ),
        FROM_OUTSIDE,
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "`new SecretKeySpec(\"...\", \"AES\")` with a string literal "
            "as the first argument fails, at the literal."
        ),
        FROM_OUTSIDE,
        "secret_key_spec_literal",
    ),
    (
        SEC_001,
        0,
        (
            "A `getBytes` with an argument on a string literal, "
            "`\"...\".getBytes(StandardCharsets.UTF_8)`, fails."
        ),
        FROM_OUTSIDE,
        "get_bytes_with_charset",
    ),
    (
        SEC_001,
        0,
        (
            "`new PBEKeySpec(\"password\".toCharArray())` fails, at the "
            "string literal."
        ),
        FROM_OUTSIDE,
        "pbe_key_spec_to_char_array",
    ),
    (
        SEC_001,
        0,
        (
            "`new PBEKeySpec` with four arguments fails when its first "
            "argument is `\"...\".toCharArray()`."
        ),
        FROM_OUTSIDE,
        "pbe_key_spec_four_arguments",
    ),
    (
        SEC_001,
        0,
        (
            "`new IvParameterSpec(\"...\".getBytes())` fails, at the "
            "string literal."
        ),
        FROM_OUTSIDE,
        "iv_parameter_spec_get_bytes",
    ),
    (
        SEC_001,
        0,
        (
            "`new IvParameterSpec(\"...\")` with a string literal as its "
            "argument fails, at the literal."
        ),
        FROM_OUTSIDE,
        "iv_parameter_spec_literal",
    ),
    (
        SEC_001,
        0,
        (
            "`new SecretKeySpec(new byte[] {1, 2, 3, 4}, \"AES\")`, an "
            "array creation with an initialiser, fails, at the `new` of "
            "the array."
        ),
        FROM_OUTSIDE,
        "array_initialiser_key",
    ),
    (
        SEC_001,
        0,
        (
            "`new IvParameterSpec(new byte[] {1, 2, 3, 4})` fails, at "
            "the `new` of the array."
        ),
        FROM_OUTSIDE,
        "array_initialiser_iv",
    ),
    (
        SEC_001,
        0,
        (
            "`new PBEKeySpec(new char[] {'p', 'w'})` fails, at the `new` "
            "of the array."
        ),
        FROM_OUTSIDE,
        "char_array_initialiser",
    ),
    (
        SEC_001,
        0,
        (
            "`new SecretKeySpec(\"...\".getBytes(), 0, 16, \"AES\")` with "
            "four arguments fails: the first argument is judged."
        ),
        FROM_OUTSIDE,
        "four_argument_key_spec",
    ),
    (
        SEC_001,
        0,
        (
            "A name written fully qualified is a JDK name: `new "
            "javax.crypto.spec.SecretKeySpec(\"...\".getBytes(), "
            "\"AES\")` fails, at the first token of the argument."
        ),
        FROM_OUTSIDE,
        "fully_qualified_key_spec",
    ),
    (
        SEC_001,
        0,
        (
            "Once for each fault: a bad `new IvParameterSpec` and a bad "
            "`new SecretKeySpec` are two findings."
        ),
        FROM_OUTSIDE,
        "two_findings",
    ),
    (
        SEC_001,
        0,
        (
            "A text block counts as a string literal (approved reading "
            "22): `new IvParameterSpec(\"\"\"...\"\"\")` fails, at the "
            "first token of the text block."
        ),
        FROM_OUTSIDE,
        "text_block_literal",
    ),
    (
        SEC_001,
        0,
        (
            "A text block as the receiver of `getBytes` counts as a "
            "string literal (approved reading 22): `new SecretKeySpec("
            "\"\"\"...\"\"\".getBytes(), \"AES\")` fails, at the first "
            "token of the text block."
        ),
        FROM_OUTSIDE,
        "text_block_get_bytes",
    ),
    (
        SEC_001,
        0,
        "A file of kind application is judged.",
        FROM_OUTSIDE,
        "application_kind",
    ),
    (
        SEC_001,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "Only the first argument is judged: a literal in a later "
            "argument (`\"AES\"`, a salt from `\"salt\".getBytes()`, or "
            "the offset and length of a key) is not a fault."
        ),
        "later_arguments",
        "pbe_key_spec_four_arguments",
    ),
    (
        SEC_001,
        0,
        (
            "A `getBytes` or `toCharArray` on a name is not on a string "
            "literal: a constant `KEY.getBytes()`, `text.getBytes()` and "
            "`password.toCharArray()` are not judged (a constant is not "
            "followed to its value)."
        ),
        "name_receiver",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "An array creation with no initialiser, `new byte[16]` and "
            "`new char[8]`, is not judged."
        ),
        "array_without_initialiser",
        "array_initialiser_key",
    ),
    (
        SEC_001,
        0,
        (
            "A `getBytes` or `toCharArray` on a call, "
            "`System.getenv(\"APP_KEY\").getBytes()`, is not on a string "
            "literal: not judged."
        ),
        "call_receiver",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "`\"...\".trim().getBytes()` is a `getBytes` on a call, not "
            "on the literal: not judged."
        ),
        "literal_then_other_call",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "Other constructors are not judged: `new "
            "GCMParameterSpec(128, \"...\".getBytes())` and `new "
            "DESKeySpec(\"...\".getBytes())`."
        ),
        "other_specs",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A `SecretKeySpec` that is not imported by name is not a JDK "
            "name: `new SecretKeySpec(\"...\".getBytes(), \"AES\")` is "
            "not judged."
        ),
        "not_imported",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A `SecretKeySpec` imported by name from another package is "
            "not the JDK type: not judged."
        ),
        "imported_other_package",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A `SecretKeySpec` that the file declares is not the JDK "
            "type: not judged."
        ),
        "declared_in_file",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "The text of a `new` in a comment or in a string literal is "
            "not a `new` expression."
        ),
        "comment_and_string",
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        SPEC_BYTES,
    ),
    (
        SEC_001,
        0,
        (
            "A `new SecretKeySpec()` with no arguments has no first "
            "argument to judge: it passes."
        ),
        "new_without_arguments",
        SPEC_BYTES,
    ),
]
