# python-kind: library
"""The clauses of API-004, one for each statement.

A call of `System.exit`, `Runtime.getRuntime().exit` or
`Runtime.getRuntime().halt` is a finding unless it is in the `main`
method of a file of kind application. The finding is at the first token
of the call: `System` of `System.exit(1)`, `Runtime` of
`Runtime.getRuntime().halt(1)` (the standard's table has no row for
API-004: the default of the first token of the expression applies). The
count is the default, once for each fault: each call is a finding. A call
in a constructor, in an initialiser, in any other method, or in a `main`
of a library or of a test, is a finding. The rule is judged in files of
every kind, and a file with no valid kind line is not an application. Only
the three forms the text names are judged: a call of `exit` or `halt` on a
variable that is declared `Runtime` is not one of them.

Jon's readings (Q177): a call in a lambda inside `main` is in `main`; a
call in a method of an anonymous or a local class inside `main` is not
(that method is its own method); only a `main` declared directly in the
top-level type counts, so a `main` of a nested type is not the `main`;
the JDK-name definition applies, so a `System` or a `Runtime` that the
file declares is not the JDK type, and `java.lang.System.exit(1)` and
`java.lang.Runtime.getRuntime().halt(1)` are judged, at `java`.

Also (Jon's reading Q182 and the verifier's survivors): the call is judged
where it is written. A field initialiser of a local class or an anonymous
class inside `main` is in that class, not in `main`, so it is a finding. A
call in the constructor arguments of an anonymous class,
`new Thread(Runtime.getRuntime().halt(1)) { }`, is written in `main`, so it
passes. A call in an annotation argument on a method other than `main` is a
finding. `java.lang().System.exit(1)` has a call in its name and is not
`System.exit`. `Runtime rt = Runtime.getRuntime();` is no call of `exit` or
`halt`.

Open points, not sampled: a `main` with a wrong signature or an overload
of `main` in the top-level type.
"""

__all__ = ["CLAUSES"]

API_004 = "API-004"
MAIN = "main_in_application"
OTHER_METHOD = "system_exit_other_method"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        API_004,
        0,
        (
            "`System.exit(1)` in a method of an application other than "
            "`main` fails, at the first token of the call, `System`."
        ),
        MAIN,
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "`Runtime.getRuntime().exit(1)` in another method fails, at "
            "`Runtime`."
        ),
        MAIN,
        "runtime_exit_other_method",
    ),
    (
        API_004,
        0,
        (
            "`Runtime.getRuntime().halt(1)` in another method fails, at "
            "`Runtime`."
        ),
        MAIN,
        "runtime_halt_other_method",
    ),
    (
        API_004,
        0,
        (
            "All three calls are allowed in the `main` method of an "
            "application, nested in an `if` or a `try` as well."
        ),
        MAIN,
        "runtime_halt_other_method",
    ),
    (
        API_004,
        0,
        "A call in a constructor fails, even in an application.",
        MAIN,
        "constructor",
    ),
    (
        API_004,
        0,
        "A call in a static initialiser fails, even in an application.",
        MAIN,
        "static_initialiser",
    ),
    (
        API_004,
        0,
        "A call in a method of a file of kind library fails.",
        MAIN,
        "library_method",
    ),
    (
        API_004,
        0,
        (
            "A `main` method of a library is not the `main` of an "
            "application: the call fails."
        ),
        MAIN,
        "library_main",
    ),
    (
        API_004,
        0,
        (
            "A `main` method of a file of kind test is not the `main` "
            "of an application: the call fails."
        ),
        MAIN,
        "test_main",
    ),
    (
        API_004,
        0,
        "A file of kind test is judged: a call in another method fails.",
        MAIN,
        "test_kind",
    ),
    (
        API_004,
        0,
        (
            "A file with no valid kind line is judged too, and is not "
            "an application: a call outside `main` fails."
        ),
        MAIN,
        "no_kind_line",
    ),
    (
        API_004,
        0,
        "A call in a lambda inside `main` is in `main`: it passes.",
        "lambda_in_main",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "A call in a method of an anonymous class inside `main` "
            "fails, at the call."
        ),
        MAIN,
        "anonymous_class_in_main",
    ),
    (
        API_004,
        0,
        (
            "A call in a method of a local class inside `main` fails, "
            "at the call."
        ),
        MAIN,
        "local_class_in_main",
    ),
    (
        API_004,
        0,
        (
            "A `main` of a nested type is not the `main` of the "
            "application: the call fails."
        ),
        MAIN,
        "nested_type_main",
    ),
    (
        API_004,
        0,
        (
            "A `System` that the file declares is not the JDK type: "
            "`System.exit(1)` is not judged."
        ),
        "declared_system",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "A `Runtime` that the file declares is not the JDK type: "
            "`Runtime.getRuntime().exit(1)` and `.halt(2)` are not "
            "judged."
        ),
        "declared_runtime",
        "runtime_exit_other_method",
    ),
    (
        API_004,
        0,
        (
            "`java.lang.System.exit(1)` written in full is judged, at "
            "the first part, `java`."
        ),
        MAIN,
        "qualified_system",
    ),
    (
        API_004,
        0,
        (
            "`java.lang.Runtime.getRuntime().halt(1)` written in full "
            "is judged, at `java`."
        ),
        MAIN,
        "qualified_runtime",
    ),
    (
        API_004,
        0,
        (
            "A field initialiser of a local class inside `main` is in "
            "that class, not in `main`: the call fails."
        ),
        MAIN,
        "local_class_field_initialiser",
    ),
    (
        API_004,
        0,
        (
            "A field initialiser of an anonymous class inside `main` "
            "is in that class: the call fails."
        ),
        MAIN,
        "anonymous_field_initialiser",
    ),
    (
        API_004,
        0,
        (
            "A call in the constructor arguments of an anonymous class "
            "inside `main` is written in `main`: it passes."
        ),
        "anonymous_constructor_argument",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "A call in an annotation argument on a method other than "
            "`main` fails, at the call."
        ),
        MAIN,
        "annotation_argument",
    ),
    (
        API_004,
        0,
        (
            "`java.lang().System.exit(1)` has a call in its name and "
            "is not `System.exit`: not judged."
        ),
        "call_named_java_lang",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "`Runtime rt = Runtime.getRuntime();` with no `exit` or "
            "`halt` is not judged."
        ),
        "runtime_variable_only",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "Once for each fault: a `System.exit` call and a "
            "`Runtime.getRuntime().halt` call are two findings."
        ),
        MAIN,
        "two_findings",
    ),
    (
        API_004,
        0,
        (
            "Calls that only look like them are not judged: "
            "`System.out.println`, `availableProcessors()`, "
            "`addShutdownHook`, `exit` or `halt` on another receiver, "
            "and a method `exit` of the class itself."
        ),
        "lookalikes",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "`exit` and `halt` on a variable declared `Runtime` are not "
            "one of the three forms the text names: not judged."
        ),
        "variable_receiver",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        "A method reference, `System::exit`, is not a call.",
        "method_reference",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "`exit` and `halt` on a field or a local variable of a "
            "nested type, `Map.Vector` with `Map` imported, are not "
            "one of the three forms: not judged."
        ),
        "nested_type_variable",
        OTHER_METHOD,
    ),
    (
        API_004,
        0,
        (
            "A `System.exit(0)` in a lambda in the constructor "
            "arguments of an anonymous class belongs to the method "
            "that creates it: in `main` it passes, and in another "
            "method it fails, at `System`."
        ),
        "anonymous_argument_in_main",
        "anonymous_argument_other_method",
    ),
]
