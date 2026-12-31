# python-kind: library
"""The clauses of ERR-002, one for each statement.

A `catch` clause that names `Throwable` or `Exception`, alone or in a
multi-catch, is a finding, at the `catch` keyword, once for each
`catch` clause and not for each caught name (the standard's position
and count tables). It is exempt when its body contains a `throw`
statement, or passes the caught variable as an argument of a call, or
when it is in the `main` method of an application. The name must be a
JDK name (Definitions): `Exception` and `Throwable` are in `java.lang`,
so they count unless the file declares or imports another type of that
name; a name written fully qualified counts when it is `java.lang`'s.
The rule applies to the kinds application and library only: a test, and
a file with no valid kind line, are not judged.

Jon's readings (Q173, Q174): only a method call with the bare caught
variable as an argument counts as passing it (`new Wrapper(e)` and
`"x" + e` do not); a `throw` or a pass that sits only in a lambda or a
nested class in the body does not exempt; only `public static void
main(String[])` of the top-level type is the exempt method, with the
`catch` in its own body (a `main` of a nested type, an overload of
`main` and a catch in a lambda inside `main` are findings); a `throw` in
an inner `catch` exempts the outer one (the body contains it), and the
inner `catch` is judged on its own body.

A `catch` of a `try` whose body is only one call of `close()` with no
arguments is not judged; its clauses are in the second part,
`err_002_b.py`.
"""

__all__ = ["CLAUSES"]

ERR_002 = "ERR-002"
RETHROWN = "rethrown"
CATCHES_EXCEPTION = "catches_exception"
NOT_PARSED = "not_parsed"
ARRAY_DECLARATOR_MAIN = "array_declarator_main"

SPECIFIC_CATCHES = "specific_catches"
PASSED_TO_CALL = "passed_to_call"
MAIN_IN_APPLICATION = "main_in_application"

CLAUSES = [
    (
        ERR_002,
        0,
        (
            "A `catch` of `Exception` with no `throw` and no pass of "
            "the variable fails, at the `catch` keyword."
        ),
        RETHROWN,
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        "A `catch` of `Throwable` fails in the same way.",
        RETHROWN,
        "catches_throwable",
    ),
    (
        ERR_002,
        0,
        "A multi-catch that names `Exception` fails.",
        SPECIFIC_CATCHES,
        "multi_catch",
    ),
    (
        ERR_002,
        0,
        (
            "A multi-catch that names both is one finding: once for "
            "each `catch` clause, not for each caught name."
        ),
        SPECIFIC_CATCHES,
        "two_names_one_clause",
    ),
    (
        ERR_002,
        0,
        (
            "A modifier on the parameter, `catch (final Exception e)`, "
            "does not change the finding."
        ),
        RETHROWN,
        "final_modifier",
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` statement anywhere in the body exempts the "
            "clause, nested in an `if` as well."
        ),
        "throw_nested_in_if",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` in another `catch` clause of the same `try` "
            "does not exempt this one."
        ),
        RETHROWN,
        "throw_only_in_other_catch",
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` in the `try` body and not in the `catch` does "
            "not exempt the clause."
        ),
        RETHROWN,
        "throw_in_try_only",
    ),
    (
        ERR_002,
        0,
        (
            "Passing the caught variable as an argument of a call "
            "exempts the clause, whatever the other arguments and "
            "whatever the name of the variable."
        ),
        PASSED_TO_CALL,
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        "The same holds for a `Throwable` variable.",
        "throwable_passed",
        "catches_throwable",
    ),
    (
        ERR_002,
        0,
        (
            "A call on the caught variable, `e.getMessage()`, does not "
            "pass the variable as an argument."
        ),
        PASSED_TO_CALL,
        "message_only",
    ),
    (
        ERR_002,
        0,
        (
            "A call with the caught variable as its receiver, "
            "`e.printStackTrace()`, does not pass it as an argument."
        ),
        PASSED_TO_CALL,
        "print_stack_trace_only",
    ),
    (
        ERR_002,
        0,
        (
            "Passing another variable does not exempt the clause."
        ),
        PASSED_TO_CALL,
        "other_variable_passed",
    ),
    (
        ERR_002,
        0,
        (
            "A `catch` in the `main` method of an application is "
            "exempt; the same `main` in a library is not."
        ),
        MAIN_IN_APPLICATION,
        "main_in_library",
    ),
    (
        ERR_002,
        0,
        (
            "A `catch` in another method of an application is "
            "judged: only `main` is exempt. A file of kind "
            "application is judged."
        ),
        MAIN_IN_APPLICATION,
        "other_method_in_application",
    ),
    (
        ERR_002,
        0,
        (
            "A `catch` of a specific exception, or of a name that only "
            "contains `Exception`, is not judged."
        ),
        SPECIFIC_CATCHES,
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "A type named `Exception` that the file declares is not a "
            "JDK name: not judged."
        ),
        "declared_exception_class",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "An `Exception` imported from another package is not a "
            "JDK name: not judged."
        ),
        "other_package_import",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "An `Exception` written with the name of another package "
            "is not a JDK name: not judged."
        ),
        "qualified_other_package",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        "`java.lang.Exception` written fully qualified is judged.",
        "qualified_other_package",
        "qualified_exception",
    ),
    (
        ERR_002,
        0,
        (
            "`Exception` imported by name from `java.lang` is the JDK "
            "type: judged."
        ),
        "other_package_import",
        "explicit_jdk_import",
    ),
    (
        ERR_002,
        0,
        "Once for each `catch` clause: two clauses are two findings.",
        RETHROWN,
        "two_findings",
    ),
    (
        ERR_002,
        0,
        "A file of kind library is judged.",
        RETHROWN,
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "A creation that takes the variable, `new Wrapper(e)`, "
            "is not a call that passes it: the clause is judged."
        ),
        PASSED_TO_CALL,
        "new_wrapper_passed",
    ),
    (
        ERR_002,
        0,
        (
            "A concatenation, `\"failed: \" + e`, is not the bare "
            "variable as an argument: the clause is judged."
        ),
        PASSED_TO_CALL,
        "concatenation_passed",
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` that sits only in a lambda in the body does "
            "not exempt the clause."
        ),
        RETHROWN,
        "throw_only_in_lambda",
    ),
    (
        ERR_002,
        0,
        (
            "A pass of the variable that sits only in a lambda in the "
            "body does not exempt the clause."
        ),
        PASSED_TO_CALL,
        "pass_only_in_lambda",
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` that sits only in a method of an anonymous "
            "class in the body does not exempt the clause."
        ),
        RETHROWN,
        "throw_only_in_anonymous_class",
    ),
    (
        ERR_002,
        0,
        (
            "The `main` of a nested type of an application is not "
            "exempt: only the `main` of the top-level type is."
        ),
        MAIN_IN_APPLICATION,
        "main_in_nested_type",
    ),
    (
        ERR_002,
        0,
        (
            "An overload of `main`, `main(String name)`, is not "
            "`public static void main(String[])` and is not exempt."
        ),
        MAIN_IN_APPLICATION,
        "main_overload",
    ),
    (
        ERR_002,
        0,
        (
            "A `catch` in a lambda inside `main` is not in the body "
            "of `main` itself and is not exempt."
        ),
        MAIN_IN_APPLICATION,
        "catch_in_lambda_in_main",
    ),
    (
        ERR_002,
        0,
        (
            "A `throw` in an inner `catch` is contained in the body "
            "of the outer clause, which is exempt, and exempts the "
            "inner clause itself."
        ),
        "inner_throw_exempts_outer",
        CATCHES_EXCEPTION,
    ),
    (
        ERR_002,
        0,
        (
            "An inner `catch` is judged on its own body: the `throw` "
            "of the outer clause, outside it, does not exempt it."
        ),
        "inner_throw_exempts_outer",
        "inner_judged_on_own_body",
    ),
    (
        ERR_002,
        0,
        (
            "`public static void main(String... args)`, with varargs, "
            "is the exempt `main` as well."
        ),
        "varargs_main",
        "main_in_library",
    ),
    (
        ERR_002,
        0,
        (
            "A method of an application that is not named `main`, "
            "`public static void run(String[] a)`, is not exempt."
        ),
        MAIN_IN_APPLICATION,
        "run_not_main",
    ),
    (
        ERR_002,
        0,
        (
            "A method `void main(String[] args)` with no modifiers is "
            "not the exempt `main`."
        ),
        MAIN_IN_APPLICATION,
        "main_without_modifiers",
    ),
    (
        ERR_002,
        0,
        (
            "`public static void main(int[] args)` has the wrong "
            "parameter type and is not exempt."
        ),
        MAIN_IN_APPLICATION,
        "main_int_array",
    ),
    (
        ERR_002,
        0,
        "A swallowing `catch` in a constructor of an application fails.",
        MAIN_IN_APPLICATION,
        "catch_in_constructor",
    ),
    (
        ERR_002,
        0,
        (
            "A swallowing `catch` in a static initialiser of an "
            "application fails."
        ),
        MAIN_IN_APPLICATION,
        "catch_in_static_initialiser",
    ),
    (
        ERR_002,
        0,
        (
            "A two-part name whose first part resolves to `java.lang`, "
            "`String.Exception`, is not `java.lang.Exception`: not "
            "judged."
        ),
        "qualified_first_part",
        "qualified_exception",
    ),
    (
        ERR_002,
        0,
        (
            "`public static void main(String args[])`, with the "
            "brackets after the name, is the exempt `main` as well; "
            "`main(int args[])` is not."
        ),
        ARRAY_DECLARATOR_MAIN,
        "main_int_array_declarator",
    ),
    (
        ERR_002,
        0,
        (
            "`main(String args[][])` has two dimensions, is none of "
            "the three forms and is not exempt."
        ),
        ARRAY_DECLARATOR_MAIN,
        "main_two_dimensions_declarator",
    ),
]
