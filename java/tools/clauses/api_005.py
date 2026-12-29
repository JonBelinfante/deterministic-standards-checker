# python-kind: library
"""The clauses of API-005, one for each statement.

A call of `exec` on `Runtime.getRuntime()`, or on a variable that the
file declares `Runtime` (a field, a parameter or a local variable), is a
finding, at the first token of the call, which is the first token of the
receiver: `Runtime` of `Runtime.getRuntime().exec(...)`, the variable
name of `runtime.exec(...)` (the standard's table has no row for
API-005: the default of the first token of the expression applies).
Every form of `exec` is judged, whatever its arguments, and a call
chained after it, `.waitFor()`, does not make a second finding. The
count is the default, once for each fault: each call is a finding. There
is no exemption for `main`. The rule is judged in files of every kind.

Jon's readings (Q177): a variable counts by its written type `Runtime`,
resolved over the whole file, so `var runtime = Runtime.getRuntime();`
is not a variable declared `Runtime`, and a name declared `Runtime` in
one place makes `exec` on a variable of that name judged everywhere in
the file, even where it is declared with another type.
`this.runtime.exec(...)` is judged, at the `this`. The JDK-name
definition applies: a `Runtime` that the file declares is not the JDK
type, and `java.lang.Runtime` written in full is judged, at `java`.

Also (Jon's reading Q182 and the verifier's survivors): a variable
declared `java.lang.Runtime` counts, and one declared `other.Runtime`
does not; a variable declared in the header of a `try` with resources
counts, and a resource that only names an existing variable declares
none; `java.lang().Runtime.getRuntime().exec(c)` has a call in its name
and `java.util.Runtime.getRuntime().exec(c)` names another type: neither
is judged; a field of another type (`this.name.length()`,
`this.other.run()`) is not judged because a `Runtime` field sits beside
it.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_005 = "API-005"
PROCESS_BUILDER = "process_builder_start"
CHAINED_EXEC = "chained_exec"
NOT_PARSED = "not_parsed"

VARIABLE_FIELD = "variable_field"

CLAUSES = [
    (
        API_005,
        0,
        (
            "`Runtime.getRuntime().exec(\"ls -l\")` fails, at the first "
            "token of the call, `Runtime`."
        ),
        PROCESS_BUILDER,
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "Every form of `exec` is judged: a string, an array of "
            "strings, and a string with an environment each fail."
        ),
        PROCESS_BUILDER,
        "exec_forms",
    ),
    (
        API_005,
        0,
        (
            "`exec` on a field declared `Runtime` fails, at the name of "
            "the variable."
        ),
        PROCESS_BUILDER,
        VARIABLE_FIELD,
    ),
    (
        API_005,
        0,
        "`exec` on a parameter declared `Runtime` fails.",
        PROCESS_BUILDER,
        "variable_parameter",
    ),
    (
        API_005,
        0,
        "`exec` on a local variable declared `Runtime` fails.",
        PROCESS_BUILDER,
        "variable_local",
    ),
    (
        API_005,
        0,
        (
            "A call chained after `exec`, `.waitFor()`, is not a "
            "second finding: the call is reported once, at `Runtime`."
        ),
        PROCESS_BUILDER,
        "chained_after_exec",
    ),
    (
        API_005,
        0,
        (
            "Once for each fault: a call on a variable and a call on "
            "`Runtime.getRuntime()` are two findings."
        ),
        PROCESS_BUILDER,
        "two_findings",
    ),
    (
        API_005,
        0,
        (
            "A file of kind application is judged, and `main` is not "
            "exempt."
        ),
        PROCESS_BUILDER,
        "application_kind",
    ),
    (
        API_005,
        0,
        "A file of kind test is judged.",
        PROCESS_BUILDER,
        "test_kind",
    ),
    (
        API_005,
        0,
        "A file with no valid kind line is judged too.",
        PROCESS_BUILDER,
        "no_kind_line",
    ),
    (
        API_005,
        0,
        (
            "Other calls are not judged: `exec` on another receiver or "
            "with no receiver, and other methods of `Runtime`, such as "
            "`availableProcessors()` and `gc()`."
        ),
        "other_calls",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "A variable named `runtime` that is declared with another "
            "type is not a variable declared `Runtime`: `exec` on it is "
            "not judged."
        ),
        "other_type_variable",
        "variable_parameter",
    ),
    (
        API_005,
        0,
        (
            "A variable declared with `var` is not declared `Runtime`: "
            "`exec` on it is not judged."
        ),
        "var_variable",
        "variable_local",
    ),
    (
        API_005,
        0,
        (
            "`this.runtime.exec(...)` on a field declared `Runtime` "
            "fails, at the `this`."
        ),
        PROCESS_BUILDER,
        "this_field",
    ),
    (
        API_005,
        0,
        (
            "A name declared `Runtime` in one place is judged by that "
            "declaration everywhere in the file: `exec` on a variable "
            "of that name declared with another type fails."
        ),
        "other_type_variable",
        "name_declared_elsewhere",
    ),
    (
        API_005,
        0,
        (
            "A `Runtime` that the file declares is not the JDK type: "
            "`exec` on it, and on a variable declared with it, is not "
            "judged."
        ),
        "declared_runtime",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "`java.lang.Runtime.getRuntime().exec(...)` written in "
            "full is judged, at `java`."
        ),
        PROCESS_BUILDER,
        "qualified_runtime",
    ),
    (
        API_005,
        0,
        (
            "A variable declared `java.lang.Runtime` counts: `exec` on "
            "it fails, at the variable."
        ),
        PROCESS_BUILDER,
        "qualified_variable",
    ),
    (
        API_005,
        0,
        (
            "A variable declared in the header of a try with "
            "resources, `try (Runtime rt = ...)`, counts: `exec` on it "
            "fails."
        ),
        PROCESS_BUILDER,
        "try_resource",
    ),
    (
        API_005,
        0,
        (
            "A resource that only names an existing variable, "
            "`try (existing)`, declares none: not judged."
        ),
        "try_existing",
        "try_resource",
    ),
    (
        API_005,
        0,
        (
            "A variable declared `other.Runtime` is not declared "
            "`Runtime`: not judged."
        ),
        "other_package_runtime",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "`java.lang().Runtime.getRuntime().exec(c)` has a call in "
            "its name: not judged."
        ),
        "lang_call_name",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "`java.util.Runtime.getRuntime().exec(c)` names another "
            "type: not judged."
        ),
        "util_runtime",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "A variable of another type declared beside a `Runtime`, "
            "`int count = 0;`, is not judged."
        ),
        "int_beside_runtime",
        VARIABLE_FIELD,
    ),
    (
        API_005,
        0,
        (
            "`this.name.length()` and `this.other.run()` on fields of "
            "another type are not judged."
        ),
        "this_other_field",
        "this_field",
    ),
    (
        API_005,
        0,
        "A method reference, `runtime::exec`, is not a call.",
        "method_reference",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CHAINED_EXEC,
    ),
    (
        API_005,
        0,
        (
            "`exec` on a field or a local variable of a nested type, "
            "`Map.Vector` with `Map` imported, is not on a variable "
            "declared `Runtime`: not judged."
        ),
        "nested_type_variable",
        VARIABLE_FIELD,
    ),
]
