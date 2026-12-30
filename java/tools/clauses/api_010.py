# python-kind: library
"""The clauses of API-010, one for each statement.

Three forms are findings. A call of `getBytes()` with no arguments whose
receiver is a string literal, or a simple name, or `this.name`, where
every declaration of that name in the file (a field, a parameter or a
local variable) has the type `String`: a finding at the first token of
the call, which is the first token of the receiver (the literal, the
name, or the `this`). A `new FileReader(x)` or `new FileWriter(x)` with
one argument, or with two arguments when the second is the literal
`true` or `false`: a finding at the type name after `new`. A `new
String(x)` where `x` is a name every declaration of which in the file
has the type `byte[]`: a finding at the `String` after `new`. Each
position is the standard's row for API-010. The count is the default,
once for each fault. The rule is judged in files of every kind, as the
Profiles column says (A, L, T), and a file with no valid kind line is
judged too.

A `getBytes()` is judged only on a receiver that the file shows to be a
`String`: a name with no declaration in the file, a name that is
declared with another type in some place, a receiver that is a call, and
a receiver that is a longer name (`order.name`) are not judged, and nor
is a call with no receiver. The three `new` forms must be JDK names
(Definitions): a `FileReader` or `FileWriter` that is not imported by
name from `java.io` (a wildcard import is banned by IMP-001), and one
imported from another package, is not the JDK type; a `String` that the
file declares is not the JDK type. A `new String` with more than one
argument, or with an argument that is not a name declared `byte[]`, is
not judged.

A receiver declared with `var` is not declared `String`, as for API-005
and FLOW-011 (the written type counts, with no inference), and is not
judged.

Open points, not sampled: the position of `new java.io.FileReader(file)`
written in full; `new String(this.bytes)`; `byte... bytes` as a
declaration of `byte[]`; an untyped lambda parameter that shares a name
with a `String`; a `String` receiver whose declared type is a `String`
that the file declares; and a text block as the receiver.
"""

__all__ = ["CLAUSES"]

API_010 = "API-010"
CHARSET = "charset_named"
LITERAL = "literal_get_bytes"
FILE_READER = "file_reader_one_argument"
NEW_STRING = "new_string_bytes"
NOT_PARSED = "not_parsed"

PARAMETER_GET_BYTES = "parameter_get_bytes"
THIS_NAME_GET_BYTES = "this_name_get_bytes"

CLAUSES = [
    (
        API_010,
        0,
        (
            "`\"abc\".getBytes()` with no arguments fails, at the first "
            "token of the call, the string literal."
        ),
        CHARSET,
        LITERAL,
    ),
    (
        API_010,
        0,
        (
            "`text.getBytes()` on a parameter declared `String` fails, "
            "at `text`."
        ),
        CHARSET,
        PARAMETER_GET_BYTES,
    ),
    (
        API_010,
        0,
        "`text.getBytes()` on a field declared `String` fails.",
        CHARSET,
        "field_get_bytes",
    ),
    (
        API_010,
        0,
        "`text.getBytes()` on a local variable declared `String` fails.",
        CHARSET,
        "local_get_bytes",
    ),
    (
        API_010,
        0,
        (
            "`this.text.getBytes()` on a field declared `String` fails, "
            "at the `this`."
        ),
        CHARSET,
        THIS_NAME_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "A name declared more than once, every time as `String`, "
            "is judged at each call."
        ),
        CHARSET,
        "repeated_declarations",
    ),
    (
        API_010,
        0,
        (
            "`new FileReader(file)` with one argument fails, at the "
            "type name after `new`, `FileReader`."
        ),
        CHARSET,
        FILE_READER,
    ),
    (
        API_010,
        0,
        (
            "`new FileReader(name)` with a string as its one argument "
            "fails."
        ),
        CHARSET,
        "file_reader_string_argument",
    ),
    (
        API_010,
        0,
        "`new FileWriter(file)` with one argument fails.",
        CHARSET,
        "file_writer_one_argument",
    ),
    (
        API_010,
        0,
        (
            "`new FileWriter(file, true)` with the literal `true` as "
            "the second argument fails."
        ),
        CHARSET,
        "file_writer_append_true",
    ),
    (
        API_010,
        0,
        (
            "`new FileWriter(file, false)` with the literal `false` as "
            "the second argument fails."
        ),
        CHARSET,
        "file_writer_append_false",
    ),
    (
        API_010,
        0,
        (
            "`new String(bytes)` where `bytes` is a parameter declared "
            "`byte[]` fails, at `String`."
        ),
        CHARSET,
        NEW_STRING,
    ),
    (
        API_010,
        0,
        (
            "`new String(bytes)` where `bytes` is a local variable "
            "declared `byte[]` fails."
        ),
        CHARSET,
        "new_string_local",
    ),
    (
        API_010,
        0,
        (
            "Once for each fault: two `getBytes()` calls are two "
            "findings."
        ),
        CHARSET,
        "two_findings",
    ),
    (
        API_010,
        0,
        "A file of kind application is judged.",
        CHARSET,
        "application_kind",
    ),
    (
        API_010,
        0,
        "A file of kind test is judged.",
        CHARSET,
        "test_kind",
    ),
    (
        API_010,
        0,
        "A file with no valid kind line is judged too.",
        CHARSET,
        "no_kind_line",
    ),
    (
        API_010,
        0,
        (
            "A character set that is named passes: `getBytes` with an "
            "argument, `new FileReader(file, charset)`, `new "
            "FileWriter(file, charset)`, a `FileWriter` with three "
            "arguments and `new String(bytes, charset)`."
        ),
        CHARSET,
        LITERAL,
    ),
    (
        API_010,
        0,
        (
            "A name declared `String` in one place and with another "
            "type in another is not judged: not every declaration is "
            "`String`."
        ),
        "mixed_declarations",
        "repeated_declarations",
    ),
    (
        API_010,
        0,
        (
            "A name with no declaration in the file is not shown to be "
            "a `String`: `payload.getBytes()` is not judged."
        ),
        "undeclared_receiver",
        PARAMETER_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "`chunk.getBytes()` on a variable declared with another "
            "type is not judged."
        ),
        "other_type_receiver",
        PARAMETER_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "A receiver that is a call, `text.trim().getBytes()` and "
            "`getName().getBytes()`, is not judged."
        ),
        "call_receiver",
        PARAMETER_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "A receiver that is a longer name, `order.name.getBytes()`, "
            "is not judged: only a simple name and `this.name` are."
        ),
        "qualified_name_receiver",
        THIS_NAME_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "A receiver declared with `var` is not declared `String`: "
            "`text.getBytes()` is not judged."
        ),
        "var_receiver",
        "local_get_bytes",
    ),
    (
        API_010,
        0,
        "A call of `getBytes()` with no receiver is not judged.",
        "no_receiver",
        LITERAL,
    ),
    (
        API_010,
        0,
        (
            "`new FileWriter(file, append)` with a second argument that "
            "is a variable and not the literal `true` or `false` is not "
            "judged."
        ),
        "file_writer_variable",
        "file_writer_append_true",
    ),
    (
        API_010,
        0,
        (
            "A `FileReader` or `FileWriter` that is not imported by "
            "name is not a JDK name: `new FileReader(file)` is not "
            "judged."
        ),
        "not_imported",
        FILE_READER,
    ),
    (
        API_010,
        0,
        (
            "A `FileWriter` imported by name from another package is "
            "not the JDK type: `new FileWriter(file)` is not judged."
        ),
        "imported_other_package",
        "file_writer_one_argument",
    ),
    (
        API_010,
        0,
        (
            "`new String(x)` is not judged when `x` is declared "
            "`char[]`, is a literal, an undeclared name, a call or a "
            "`StringBuilder`, nor when there are three arguments."
        ),
        "new_string_other",
        NEW_STRING,
    ),
    (
        API_010,
        0,
        (
            "A name declared `byte[]` in one place and `char[]` in "
            "another is not judged: not every declaration is `byte[]`."
        ),
        "new_string_mixed_declarations",
        NEW_STRING,
    ),
    (
        API_010,
        0,
        (
            "A `String` that the file declares is not the JDK type: "
            "`new String(bytes)` is not judged."
        ),
        "declared_string",
        NEW_STRING,
    ),
    (
        API_010,
        0,
        (
            "Other readers and streams, `new InputStreamReader(in)`, "
            "`new BufferedReader(reader)`, `new FileInputStream(file)` "
            "and `new FileOutputStream(file)`, are not judged."
        ),
        "other_readers",
        FILE_READER,
    ),
    (
        API_010,
        0,
        "A method reference, `String::getBytes`, is not a call.",
        "method_reference",
        LITERAL,
    ),
    (
        API_010,
        0,
        (
            "The text of a call or of a `new` in a comment or in a "
            "string literal is not a call."
        ),
        "comment_and_string",
        LITERAL,
    ),
    (
        API_010,
        0,
        (
            "`this.name().getBytes()` has a call as its receiver, not "
            "`this.name`, even when the file declares a field `String "
            "name`: not judged."
        ),
        "this_call_receiver",
        THIS_NAME_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "`String s = this.name;`, a read of the field with no "
            "`getBytes()` call, is not judged."
        ),
        "this_name_no_call",
        THIS_NAME_GET_BYTES,
    ),
    (
        API_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        LITERAL,
    ),
]
