# python-kind: library
"""The clauses of LAMBDA-001, part 3.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `lambda_001.py`.
"""

__all__ = ["CLAUSES"]

LAMBDA_001 = "LAMBDA-001"
ALREADY_LAMBDA = "already_lambda"
FILE_INTERFACE = "file_interface"
IFACE_FUNCTION = "iface_function"
IFACE_RUNNABLE = "iface_runnable"
DIFFERENT_LOCAL = "different_local"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        LAMBDA_001,
        0,
        (
            "A name qualified by a JDK name, `new Function.Supplier()`, "
            "is not one of the 46 names and is not judged."
        ),
        "qualified_by_jdk_name",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A creation with no class body, `new Runnable()`, is not "
            "an anonymous class and is not judged."
        ),
        "creation_without_body",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "The names come from the nearest enclosing method only: "
            "a parameter of the method outside a class in between "
            "does not exempt (fails), and one of the nearest method "
            "does (passes)."
        ),
        "nearest_method_param",
        "intervening_class_param",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A pattern variable of an `instanceof` that is in scope "
            "counts as a local of the enclosing method: the body is "
            "not judged."
        ),
        "pattern_variable_instanceof",
        "pattern_variable_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A pattern variable of a `case` label that is in scope "
            "counts as a local of the enclosing method: the body is "
            "not judged."
        ),
        "pattern_variable_case",
        "pattern_variable_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A catch parameter in scope counts as a local of the "
            "enclosing method; one whose `catch` has closed does not "
            "(fails)."
        ),
        "catch_parameter",
        "catch_parameter_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "The variable of an enhanced `for` in scope counts as a "
            "local; after the loop it does not (fails)."
        ),
        "foreach_variable",
        "foreach_variable_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A resource of a `try` in scope counts as a local; after "
            "the `try` it does not (fails)."
        ),
        "resource_variable",
        "resource_variable_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "The variable of a plain `for` in scope counts as a "
            "local; after the loop it does not (fails)."
        ),
        "for_variable",
        "for_variable_closed",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A local declared under an earlier colon `case` is in "
            "scope in the later ones, and counts; under an arrow "
            "`case` block it is not in scope in the next case "
            "(fails)."
        ),
        "switch_colon_local",
        "switch_arrow_local",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A qualified name of an interface nested in another "
            "same-file interface, `new Outer.Handler() {...}`, is not "
            "judged."
        ),
        "qualified_nested_interface",
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A body whose only member is another method, `stop()`, "
            "does not declare the interface's one method: not judged."
        ),
        "other_method_only",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        "A body whose only member is a field is not judged.",
        "field_only_body",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A catch parameter declared inside the one method, with "
            "the name of a parameter of the enclosing method, clashes: "
            "not judged."
        ),
        "inner_catch_clash",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A pattern variable declared inside the one method, with "
            "the name of a parameter of the enclosing method, clashes: "
            "not judged."
        ),
        "inner_pattern_clash",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A lambda parameter declared inside the one method, with "
            "the name of a parameter of the enclosing method, clashes: "
            "not judged."
        ),
        "inner_lambda_clash",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "The variable of an enhanced `for` declared inside the one "
            "method, with the name of a parameter of the enclosing "
            "method, clashes: not judged."
        ),
        "inner_foreach_clash",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A resource of a `try` declared inside the one method, "
            "with the name of a parameter of the enclosing method, "
            "clashes: not judged."
        ),
        "inner_resource_clash",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A pattern variable on the left of `&&` is in scope on "
            "the right, where the creation is: its name clashes, and "
            "the body is not judged."
        ),
        "pattern_left_of_and",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A resource declared after the creation, which sits in "
            "the initialiser of an earlier resource, is not in scope "
            "there: the name does not clash and the creation fails."
        ),
        "resource_variable",
        "resource_later_name",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A creation in the arguments of a creation without a "
            "body, in a method that has a clashing name, is judged "
            "against that method: not judged."
        ),
        "bodyless_new_arguments",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A creation in the arguments of another anonymous "
            "creation belongs to the method outside it, so a clash "
            "with that method's parameter exempts it."
        ),
        "nested_anonymous_arguments",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A creation inside a lambda that is an argument of an "
            "anonymous creation clashes with the lambda's parameter: "
            "not judged."
        ),
        "lambda_in_anonymous_arguments",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A creation qualified by an object, `holder.new "
            "Runnable() {...}`, is not judged."
        ),
        "qualified_inner_creation",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        "A method without `@Override` is judged all the same.",
        ALREADY_LAMBDA,
        "no_override",
    ),
    (
        LAMBDA_001,
        0,
        (
            "An anonymous class in a field initialiser is judged, at "
            "its `new` keyword."
        ),
        ALREADY_LAMBDA,
        "field_initialiser",
    ),
    (
        LAMBDA_001,
        0,
        (
            "An anonymous class that is an argument of a call is "
            "reported at its own `new`, not at the receiver."
        ),
        ALREADY_LAMBDA,
        "argument_position",
    ),
    (
        LAMBDA_001,
        0,
        (
            "Once per fault: two anonymous classes are two findings."
        ),
        ALREADY_LAMBDA,
        "two_anonymous",
    ),
    (
        LAMBDA_001,
        0,
        "A file of kind application is judged.",
        ALREADY_LAMBDA,
        "application_kind",
    ),
    (
        LAMBDA_001,
        0,
        "A file of kind test is judged.",
        ALREADY_LAMBDA,
        "test_kind",
    ),
    (
        LAMBDA_001,
        0,
        "A file with no valid kind line is judged too.",
        ALREADY_LAMBDA,
        "no_kind_line",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        IFACE_FUNCTION,
    ),
]
