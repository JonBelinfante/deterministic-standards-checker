# python-kind: library
"""The clauses of ERR-006, one for each statement.

A local variable that is assigned `new` of a closeable JDK name, in its
declaration or in an assignment anywhere in the same method, and is
closed by a `close()` call in a `finally` block of that method, is a
finding, at the name token of the variable's declaration (the
standard's table), once for each such variable (the declaration is the
one position, however many assignments the variable has). The closeable
names are the JDK names from `java.io` whose simple name ends in
`InputStream`, `OutputStream`, `Reader` or `Writer` (fixed by that
ending, not by a list, decision E2), and the JDK names `Scanner`,
`Socket` and `ServerSocket`. The type after `new` decides, not the
declared type. A `close()` call anywhere in the `finally` block
counts, nested in an `if` or a `try` as well. Whether the name is a JDK
name follows the Definitions: imported by name, or written fully
qualified; a name from a wildcard import, a name that is not imported
and a name imported from another package are not. The rule is judged in
files of every kind.

Jon's readings (Q173, Q174): a constructor and an initialiser count as
a method; a lambda belongs to the method that holds it, so a local of a
lambda body is a local of that method; a parameter that is assigned
`new` is not judged; the same name declared in two scopes is two
variables, each judged on its own declaration.
"""

__all__ = ["CLAUSES"]

ERR_006 = "ERR-006"
TRY_WITH = "try_with_resources"
READER = "file_reader_closed"
NOT_PARSED = "not_parsed"

CLOSED_WITHOUT_FINALLY = "closed_without_finally"

CLAUSES = [
    (
        ERR_006,
        0,
        (
            "A `FileReader` assigned `new` and closed in a `finally` "
            "fails, at the name token of the variable's declaration; "
            "declared in a try-with-resources header it passes."
        ),
        TRY_WITH,
        READER,
    ),
    (
        ERR_006,
        0,
        "A name ending in `InputStream` is judged.",
        TRY_WITH,
        "file_input_stream_closed",
    ),
    (
        ERR_006,
        0,
        "A name ending in `OutputStream` is judged.",
        TRY_WITH,
        "file_output_stream_closed",
    ),
    (
        ERR_006,
        0,
        "A name ending in `Writer` is judged.",
        TRY_WITH,
        "file_writer_closed",
    ),
    (
        ERR_006,
        0,
        (
            "The ending decides, not a list: `PrintWriter` is judged "
            "as well."
        ),
        TRY_WITH,
        "print_writer_closed",
    ),
    (
        ERR_006,
        0,
        "The JDK name `Scanner` is judged.",
        TRY_WITH,
        "scanner_closed",
    ),
    (
        ERR_006,
        0,
        "The JDK name `Socket` is judged.",
        TRY_WITH,
        "socket_closed",
    ),
    (
        ERR_006,
        0,
        "The JDK name `ServerSocket` is judged.",
        TRY_WITH,
        "server_socket_closed",
    ),
    (
        ERR_006,
        0,
        (
            "The type after `new` decides: `InputStream in = new "
            "FileInputStream(...)` is judged."
        ),
        TRY_WITH,
        "interface_type_declared",
    ),
    (
        ERR_006,
        0,
        "A variable declared with `var` is judged.",
        TRY_WITH,
        "var_declaration",
    ),
    (
        ERR_006,
        0,
        (
            "A variable declared as `null` and assigned `new` later "
            "in the method is judged, at its declaration."
        ),
        TRY_WITH,
        "later_assignment",
    ),
    (
        ERR_006,
        0,
        (
            "A `close()` inside an `if` in the `finally` block "
            "counts."
        ),
        TRY_WITH,
        "close_in_if",
    ),
    (
        ERR_006,
        0,
        (
            "A `close()` inside a `try` in the `finally` block "
            "counts."
        ),
        TRY_WITH,
        "close_in_nested_try",
    ),
    (
        ERR_006,
        0,
        (
            "Assigned `new` twice, the variable is one finding, at "
            "its declaration."
        ),
        TRY_WITH,
        "second_assignment",
    ),
    (
        ERR_006,
        0,
        "Two such variables are two findings, one at each declaration.",
        TRY_WITH,
        "two_variables",
    ),
    (
        ERR_006,
        0,
        (
            "Only the variable closed in the `finally` is judged: the "
            "one that is not closed there is not a finding."
        ),
        TRY_WITH,
        "only_closed_variable_judged",
    ),
    (
        ERR_006,
        0,
        "A type written fully qualified is a JDK name: judged.",
        TRY_WITH,
        "qualified_name",
    ),
    (
        ERR_006,
        0,
        (
            "A variable that is closed after the use and not in a "
            "`finally` is not judged."
        ),
        CLOSED_WITHOUT_FINALLY,
        READER,
    ),
    (
        ERR_006,
        0,
        "A `finally` that does not close the variable is not judged.",
        "finally_without_close",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A helper that closes the variable, `closeQuietly(x)`, is "
            "not a `close()` call on it."
        ),
        "helper_close",
        READER,
    ),
    (
        ERR_006,
        0,
        "Closing another variable in the `finally` is not judged.",
        "other_variable_closed",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "`PrintStream` ends in `Stream`, not in `InputStream` or "
            "`OutputStream`: not judged."
        ),
        "print_stream_closed",
        "file_output_stream_closed",
    ),
    (
        ERR_006,
        0,
        (
            "A name from a package other than `java.io`, "
            "`GZIPInputStream` of `java.util.zip`, is not judged."
        ),
        "zip_stream_closed",
        "file_input_stream_closed",
    ),
    (
        ERR_006,
        0,
        "A `Scanner` that is not imported is not a JDK name.",
        "scanner_not_imported",
        "scanner_closed",
    ),
    (
        ERR_006,
        0,
        (
            "A `FileReader` imported from another package is not a "
            "JDK name."
        ),
        "other_package_import",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A name that comes only from a wildcard import is not "
            "imported by name, and is not a JDK name."
        ),
        "wildcard_import",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A variable that is not assigned `new`, one given by a "
            "call such as `Files.newInputStream(path)`, is not "
            "judged."
        ),
        "factory_method",
        "interface_type_declared",
    ),
    (
        ERR_006,
        0,
        (
            "The `new` and the `close()` must be in the same method: "
            "a `finally` close of a parameter in another method does "
            "not make the local of the first method a finding."
        ),
        "closed_in_another_method",
        READER,
    ),
    (
        ERR_006,
        0,
        "A field is not a local variable: not judged.",
        "field_not_local",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A parameter that is only closed, not assigned `new`, is "
            "not judged."
        ),
        "parameter_closed",
        READER,
    ),
    (
        ERR_006,
        0,
        "A file of kind library is judged.",
        TRY_WITH,
        READER,
    ),
    (
        ERR_006,
        0,
        "A file of kind application is judged.",
        TRY_WITH,
        "application_kind",
    ),
    (
        ERR_006,
        0,
        "A file of kind test is judged.",
        TRY_WITH,
        "test_kind",
    ),
    (
        ERR_006,
        0,
        "A file with no valid kind line is judged too.",
        TRY_WITH,
        "no_kind_line",
    ),
    (
        ERR_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        READER,
    ),
    (
        ERR_006,
        0,
        "A constructor counts as a method: its local is judged.",
        TRY_WITH,
        "constructor_method",
    ),
    (
        ERR_006,
        0,
        "An initialiser block counts as a method: its local is judged.",
        TRY_WITH,
        "initialiser_block",
    ),
    (
        ERR_006,
        0,
        (
            "A lambda belongs to the method that holds it: a local of "
            "a lambda body is judged, at its declaration."
        ),
        TRY_WITH,
        "lambda_body",
    ),
    (
        ERR_006,
        0,
        (
            "A parameter that is assigned `new` and closed in a "
            "`finally` is not a local variable: not judged."
        ),
        "parameter_assigned_new",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "The same name declared in two scopes is two variables: "
            "each one closed in a `finally` is a finding of its own."
        ),
        TRY_WITH,
        "same_name_two_scopes",
    ),
    (
        ERR_006,
        0,
        (
            "The same name declared in two scopes is judged by "
            "variable: only the one closed in a `finally` is a "
            "finding."
        ),
        CLOSED_WITHOUT_FINALLY,
        "same_name_one_closed",
    ),
    (
        ERR_006,
        0,
        (
            "A local of a method of an anonymous class is judged on "
            "its own: one finding, at the inner declaration only."
        ),
        CLOSED_WITHOUT_FINALLY,
        "anonymous_class_local",
    ),
    (
        ERR_006,
        0,
        (
            "A local declared with no initialiser and assigned `new` "
            "later is judged, at its declaration."
        ),
        TRY_WITH,
        "declarator_without_initialiser",
    ),
    (
        ERR_006,
        0,
        (
            "A `finally` that only flushes the variable does not "
            "close it: not judged."
        ),
        "finally_flush_only",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "`close(x)` with an argument is not a `close()` call: not "
            "judged."
        ),
        "close_with_argument",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A close through another receiver, `current().close()`, is "
            "not a close of the variable: not judged."
        ),
        "close_through_method_call",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "`this.in.close()` closes the field, not the local of the "
            "same name: not judged."
        ),
        "close_through_this_field",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A two-part name that starts with an imported type, `new "
            "File.FileReader(...)`, is not the JDK name `FileReader`: "
            "not judged."
        ),
        "file_dot_name",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A local of an inner block is out of scope in the "
            "`finally`: the `r` closed there is the field, not the "
            "local."
        ),
        "field_shadowed_in_block",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "A local declared in a switch group is out of scope after "
            "the `switch`: the `r` closed after it is the field."
        ),
        "switch_group_local",
        READER,
    ),
    (
        ERR_006,
        0,
        (
            "An assignment whose value is not a closeable `new` "
            "(`reader = null;`, `count = 5;`) does not make the "
            "variable a finding."
        ),
        "assignment_not_new",
        READER,
    ),
]
