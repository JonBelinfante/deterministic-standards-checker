# python-kind: library
"""The clauses of LAMBDA-002, one for each statement.

An expression lambda whose body is one call that passes the lambda's
parameters, unchanged and in order, as its only arguments, is a finding
when the call is `Type.method(...)` with an upper-case `Type`, an
unqualified `method(...)`, or `new Type(...)`. A call whose method name
is declared more than once in the file is not judged.

The standard's table has no row for LAMBDA-002, so the default position
applies: the first token of the expression, which is the first token of
the lambda (the parameter `x` of `x -> ...`, or the `(` of `(a, b) ->
...`), not the arrow and not the call (reading: the recommendation is
the lambda, since the rule judges the lambda). Once for each lambda.
The count is of method names declared in the whole file, in any class,
whatever the receiver of the call (so `Integer.parseInt(x)` is not
judged in a file that declares two methods called `parseInt`).

Jon's readings (Q162): the position is the first token of the lambda;
a lambda with no parameters is a finding; any upper-case receiver
counts (`LOGGER.info(x)`); the exemption counts methods only, so two
constructors are still a finding and `new Box<>(x)` counts; `this.
method(x)` is not judged; the count is by name anywhere in the file.

Jon's reading (Q165): a qualified receiver such as `Outer.Inner.
method(x)` is judged whenever its first name is upper case; one that
starts with a lower-case name (`java.lang.Integer.parseInt(x)`) is not.

Jon's readings (Q170, Q172): every name before the method of a
qualified receiver must start with a capital (`Outer.Inner.make(x)` is
judged, `Outer.inner.make(x)` and `java.lang.Integer.parseInt(x)` are
not); `new Type(...)` is judged only when the first name of the type
starts with a capital (`new Outer.Inner(x)` is; `new
java.util.ArrayList<>(x)` and `new box(x)` are not); a body that ends
in a field, or in a creation qualified by an expression, is not a call
of the three forms.
"""

__all__ = ["CLAUSES"]

LAMBDA_002 = "LAMBDA-002"
METHOD_REFERENCE = "already_method_reference"
TYPE_METHOD = "type_method_one_param"
TYPE_METHOD_TWO = "type_method_two_params"
UNQUALIFIED = "unqualified_method"
NEW_TYPE = "new_type"
NOT_PARSED = "not_parsed"

NO_PARAMETERS_METHOD = "no_parameters_method"

CLAUSES = [
    (
        LAMBDA_002,
        0,
        (
            "`x -> Integer.parseInt(x)` fails, at the first token of "
            "the lambda; a method reference passes."
        ),
        METHOD_REFERENCE,
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A parenthesised parameter, `(x) -> ...`, is reported at "
            "the `(`."
        ),
        METHOD_REFERENCE,
        "type_method_parenthesised",
    ),
    (
        LAMBDA_002,
        0,
        "A parameter with a type, `(String s) -> ...`, is judged too.",
        METHOD_REFERENCE,
        "type_method_typed_parameter",
    ),
    (
        LAMBDA_002,
        0,
        (
            "Two parameters passed in order, `(a, b) -> Math.max(a, "
            "b)`, fail, at the `(`."
        ),
        METHOD_REFERENCE,
        TYPE_METHOD_TWO,
    ),
    (
        LAMBDA_002,
        0,
        "Three parameters passed in order fail.",
        METHOD_REFERENCE,
        "type_method_three_params",
    ),
    (
        LAMBDA_002,
        0,
        (
            "An unqualified call whose method is declared once in the "
            "file fails; declared twice, as overloads, it is not "
            "judged."
        ),
        "overloaded_method",
        UNQUALIFIED,
    ),
    (
        LAMBDA_002,
        0,
        (
            "An unqualified call whose method is not declared in the "
            "file fails: only a name declared more than once is "
            "exempt."
        ),
        "overloaded_method",
        "unqualified_not_declared",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A method name declared once in each of two classes of "
            "the file is declared more than once, and is not judged."
        ),
        "declared_in_two_classes",
        UNQUALIFIED,
    ),
    (
        LAMBDA_002,
        0,
        (
            "The count is of the name, whatever the receiver: "
            "`Integer.parseInt(x)` in a file that declares two "
            "methods called `parseInt` is not judged."
        ),
        "jdk_name_declared_twice",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "`s -> new Item(s)` fails, at the first token of the "
            "lambda."
        ),
        METHOD_REFERENCE,
        NEW_TYPE,
    ),
    (
        LAMBDA_002,
        0,
        "`(a, b) -> new Pair(a, b)` fails.",
        METHOD_REFERENCE,
        "new_type_two_params",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A lambda with no parameters and a call with no arguments, "
            "`() -> step()`, is a finding, at the `(`."
        ),
        METHOD_REFERENCE,
        NO_PARAMETERS_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        "`() -> new Item()` is a finding too.",
        METHOD_REFERENCE,
        "no_parameters_new",
    ),
    (
        LAMBDA_002,
        0,
        (
            "Any upper-case receiver counts, a constant as well as a "
            "type: `LOGGER.info(x)` fails."
        ),
        METHOD_REFERENCE,
        "constant_receiver",
    ),
    (
        LAMBDA_002,
        0,
        (
            "The exemption counts methods only: a type with two "
            "constructors, `new Item(s)`, is still a finding."
        ),
        METHOD_REFERENCE,
        "two_constructors",
    ),
    (
        LAMBDA_002,
        0,
        "`new Box<>(x)`, with a diamond, counts as `new Type(...)`.",
        METHOD_REFERENCE,
        "diamond_new",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A qualified receiver in which every name before the "
            "method starts with a capital, `Outer.Inner.make(x)`, is "
            "judged."
        ),
        METHOD_REFERENCE,
        "qualified_type",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A qualified receiver with a name that starts with a "
            "lower-case letter among the names, as in "
            "`Outer.inner.make(x)`, is not judged."
        ),
        "mixed_case_qualifier",
        "qualified_type",
    ),
    (
        LAMBDA_002,
        0,
        (
            "`new Type(...)` is judged when the first name of the "
            "type starts with a capital: `new Outer.Inner(x)` fails."
        ),
        METHOD_REFERENCE,
        "new_qualified_type",
    ),
    (
        LAMBDA_002,
        0,
        (
            "`new java.util.ArrayList<>(x)`, whose first name starts "
            "with a lower-case letter, is not judged."
        ),
        "new_qualified_lower_case",
        "new_qualified_type",
    ),
    (
        LAMBDA_002,
        0,
        (
            "`new box(x)`, a type that starts with a lower-case "
            "letter, is not judged."
        ),
        "new_lower_case_type",
        NEW_TYPE,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A body that ends in a field, `Config.VALUE`, is not a "
            "call and is not judged."
        ),
        "field_chain",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A body that is a creation qualified by a name, `Outer.new "
            "Inner(x)`, is not `new Type(...)` and is not judged."
        ),
        "qualified_creation_chain",
        NEW_TYPE,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A qualified receiver whose first name is lower case, "
            "`java.lang.Integer.parseInt(x)`, is not judged."
        ),
        "package_qualified",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A lambda with no parameters whose call passes an "
            "argument is not judged."
        ),
        "no_parameters_argument",
        NO_PARAMETERS_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A lambda with a parameter whose call passes no argument "
            "is not judged."
        ),
        "parameter_unused",
        NO_PARAMETERS_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "`new Item(s) { }`, which has a class body, is not "
            "`new Type(...)` and is not judged."
        ),
        "anonymous_subclass",
        NEW_TYPE,
    ),
    (
        LAMBDA_002,
        0,
        (
            "`n -> new int[n]` is an array creation, not `new "
            "Type(...)`, and is not judged."
        ),
        "array_creation",
        NEW_TYPE,
    ),
    (
        LAMBDA_002,
        0,
        "Arguments in another order are not judged.",
        "args_reordered",
        TYPE_METHOD_TWO,
    ),
    (
        LAMBDA_002,
        0,
        "An argument that is changed, `x.trim()`, is not judged.",
        "args_changed",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        "An extra argument is not judged.",
        "args_extra",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        "A missing argument is not judged.",
        "args_missing",
        TYPE_METHOD_TWO,
    ),
    (
        LAMBDA_002,
        0,
        "A parameter passed twice is not judged.",
        "args_duplicated",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "An argument that is not the lambda's parameter is not "
            "judged."
        ),
        "args_other_name",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        "A block lambda is not an expression lambda.",
        "block_lambda",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A call on a lower-case receiver, `values.add(x)`, is "
            "not one of the three forms."
        ),
        "receiver_lower_case",
        UNQUALIFIED,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A call on the parameter itself, `x.trim()`, passes no "
            "argument and is not judged."
        ),
        "receiver_is_parameter",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "`this.check(x)` is qualified, not an unqualified call, "
            "and is not judged."
        ),
        "receiver_this",
        UNQUALIFIED,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A receiver that is a field, `System.out.println(x)`, is "
            "not `Type.method` and is not judged."
        ),
        "system_out_println",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A chain, `Optional.of(x).get()`, is a call that does not "
            "pass the parameter: not judged."
        ),
        "chained_call",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        "A body that is not one call is not judged.",
        "body_not_call",
        TYPE_METHOD,
    ),
    (
        LAMBDA_002,
        0,
        (
            "A lambda as an argument of a call is reported at its own "
            "first token."
        ),
        METHOD_REFERENCE,
        "argument_position",
    ),
    (
        LAMBDA_002,
        0,
        (
            "Once for each lambda: two on one line are two findings."
        ),
        METHOD_REFERENCE,
        "two_lambdas_one_line",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A lambda inside the body of another lambda is judged on "
            "its own; the outer one, whose body is a chain, is not."
        ),
        METHOD_REFERENCE,
        "nested_lambda",
    ),
    (
        LAMBDA_002,
        0,
        "A file of kind application is judged.",
        METHOD_REFERENCE,
        "application_kind",
    ),
    (
        LAMBDA_002,
        0,
        "A file of kind test is judged.",
        METHOD_REFERENCE,
        "test_kind",
    ),
    (
        LAMBDA_002,
        0,
        "A file with no valid kind line is judged too.",
        METHOD_REFERENCE,
        "no_kind_line",
    ),
    (
        LAMBDA_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        TYPE_METHOD,
    ),
]
