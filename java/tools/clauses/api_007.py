# python-kind: library
"""The clauses of API-007, one for each statement.

A library does not print to `System.out` or `System.err`. A call of
`print`, `println`, `printf`, `format`, `write` or `append` whose
receiver is exactly `System.out` or `System.err`, and a call of
`printStackTrace` with exactly `System.out` or `System.err` as its
argument, is a finding, at the first token of the call: `System` of
`System.err.println(...)`, the first token of the receiver of
`e.printStackTrace(System.out)`, and the name token when the call has no
receiver (the standard's position row for API-007). The count is the
default, once for each fault: each call is a finding. The rule applies
to the kind library only: a file of kind application, a file of kind
test and a file with no valid kind line are not judged (the Profiles
column; the standard's list of rules that do not apply to a test file).
`System` must be a JDK name (Definitions): a `System` that the file
declares, or imports from another package, is not the JDK type, and
`java.lang.System.out.println(x)` written in full is judged, at `java`
(the first part of the call, as for API-004).

Only calls on the stream itself are judged. A call on the result of a
print call, `System.out.append("a").append("b")`, has a receiver that is
not `System.out`, so it is one finding, at `System`. A call on a
variable that holds the stream (`out.println(x)`) has a receiver that is
not `System.out`. A method that is not a print method (`flush`, `close`,
`checkError`) is not judged.

A call inside a top-level type whose last word is `Logger` is not
judged, in a nested type of it too. A word ends at an upper-case letter,
a digit or an underscore, as CLS-004 reads it (`ConsoleLogger2` ends in
`Logger`). The name of a nested type does not count.

Open points, not sampled: `import static java.lang.System.out;` followed
by `out.println(x)`. The method reference `System.out::println` is not a
call and is sampled as not judged.
"""

__all__ = ["CLAUSES"]

API_007 = "API-007"
NO_PRINTING = "no_printing"
PRINTLN_OUT = "println_out"
STACK_TRACE_OUT = "stack_trace_out"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        API_007,
        0,
        (
            "`System.out.println(x)` in a library fails, at the first "
            "token of the call, `System`."
        ),
        NO_PRINTING,
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        "`System.err.printf(\"%s\", x)` fails, at `System`.",
        NO_PRINTING,
        "printf_err",
    ),
    (
        API_007,
        0,
        (
            "Each of `print`, `println`, `printf`, `format`, `write` and "
            "`append` on `System.out` fails."
        ),
        NO_PRINTING,
        "six_names_out",
    ),
    (
        API_007,
        0,
        (
            "Each of `print`, `println`, `printf`, `format`, `write` and "
            "`append` on `System.err` fails."
        ),
        NO_PRINTING,
        "six_names_err",
    ),
    (
        API_007,
        0,
        "A print call with no arguments, `System.out.println()`, fails.",
        NO_PRINTING,
        "no_arguments",
    ),
    (
        API_007,
        0,
        (
            "`e.printStackTrace(System.out)` fails, at the first token "
            "of the receiver, `e`."
        ),
        NO_PRINTING,
        STACK_TRACE_OUT,
    ),
    (
        API_007,
        0,
        "`e.printStackTrace(System.err)` fails, at `e`.",
        NO_PRINTING,
        "stack_trace_err",
    ),
    (
        API_007,
        0,
        (
            "`printStackTrace(System.err)` with no receiver fails, at "
            "the name token."
        ),
        NO_PRINTING,
        "stack_trace_no_receiver",
    ),
    (
        API_007,
        0,
        (
            "`error.getCause().printStackTrace(System.err)` fails, at "
            "the first token of the receiver, `error`."
        ),
        NO_PRINTING,
        "stack_trace_chained_receiver",
    ),
    (
        API_007,
        0,
        (
            "`java.lang.System.out.println(x)` written in full is "
            "judged, at `java`."
        ),
        NO_PRINTING,
        "qualified_system",
    ),
    (
        API_007,
        0,
        (
            "A call on the result of a print call, "
            "`System.out.append(\"a\").append(\"b\")`, is not a second "
            "finding: the receiver of the second call is not "
            "`System.out`."
        ),
        NO_PRINTING,
        "chained_append",
    ),
    (
        API_007,
        0,
        (
            "A print call is judged anywhere: in a static initialiser, "
            "in a constructor and in a lambda body each fail."
        ),
        NO_PRINTING,
        "anywhere",
    ),
    (
        API_007,
        0,
        (
            "Once for each fault: a call on `System.out` and a call on "
            "`System.err` are two findings."
        ),
        NO_PRINTING,
        "two_findings",
    ),
    (
        API_007,
        0,
        "A file of kind library is judged.",
        NO_PRINTING,
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        "A file of kind application is not judged.",
        "application_kind",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        "A file of kind test is not judged.",
        "test_kind",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "`System.out` or `System.err` passed as an argument, "
            "`new PrintWriter(System.out, true)`, is not judged."
        ),
        "passed_as_argument",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "`System.out` or `System.err` stored in a variable or a "
            "field, `PrintStream out = System.out;`, is not judged."
        ),
        "stored_in_variable_or_field",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        "`System.out` or `System.err` that is returned is not judged.",
        "returned",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "`System.setOut(...)` and `System.setErr(...)` are not "
            "judged."
        ),
        "set_out",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A print call on a variable that holds the stream, "
            "`out.println(x)` and `this.out.println(x)`, is not judged: "
            "its receiver is not `System.out`."
        ),
        "variable_receiver",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "`printStackTrace()` with no argument, with another "
            "argument and with `System.out` only inside another "
            "argument, `printStackTrace(new PrintWriter(System.out))`, "
            "is not judged."
        ),
        "other_stack_trace",
        STACK_TRACE_OUT,
    ),
    (
        API_007,
        0,
        (
            "Methods of the stream that are not print methods, `flush`, "
            "`close` and `checkError`, are not judged."
        ),
        "other_methods",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "Calls that only look like them, `System.in.read()`, "
            "`System.console().printf(...)`, `holder.out.println(x)`, "
            "`System.getProperty(...)` and `System.lineSeparator()`, "
            "are not judged."
        ),
        "lookalikes",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        "A method reference, `System.out::println`, is not a call.",
        "method_reference",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A `System` that the file declares is not the JDK type: "
            "`System.out.println(x)` is not judged."
        ),
        "declared_system",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A `System` imported by name from another package is not "
            "the JDK type: `System.out.println(x)` is not judged."
        ),
        "imported_other_system",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A receiver that only looks like the stream is not judged: "
            "`java.lang.System` with no field, `System.in.println(x)`, "
            "`System.foo.println(x)` and `System.out().println(x)`."
        ),
        "stream_lookalike_receivers",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "`System.out.println` with no call, `Object o = "
            "System.out.println;`, and `System.out` passed to a method "
            "of another name, `show(System.out);`, are not judged."
        ),
        "stream_not_called",
        PRINTLN_OUT,
    ),
    (
        API_007,
        0,
        (
            "A call anywhere inside a top-level type whose last word is "
            "`Logger`, `ConsoleLogger`, is not judged; in "
            "`LoggerFactory`, where it is the first word, it is."
        ),
        "logger_type",
        "logger_first_word",
    ),
    (
        API_007,
        0,
        (
            "A type of any kind named just `Logger` is not judged; "
            "`Loggers`, `Blogger` and `Consolelogger` have another last "
            "word, and are."
        ),
        "logger_alone",
        "logger_look_alikes",
    ),
    (
        API_007,
        0,
        (
            "A digit or an underscore after the word does not hide it: "
            "`ConsoleLogger2` and `File_Logger_` are not judged."
        ),
        "logger_digit",
        "logger_look_alikes",
    ),
    (
        API_007,
        0,
        (
            "The top-level type decides: a nested `ConsoleLogger` in a "
            "type of another name is judged."
        ),
        "logger_type",
        "nested_logger",
    ),
    (
        API_007,
        0,
        (
            "A call in no type at all, in the annotation of the package "
            "line of a `package-info.java`, is judged, at `System`."
        ),
        NO_PRINTING,
        "package_annotation",
    ),
    (
        API_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        PRINTLN_OUT,
    ),
]
