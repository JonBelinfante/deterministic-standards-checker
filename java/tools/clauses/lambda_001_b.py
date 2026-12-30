# python-kind: library
"""The clauses of LAMBDA-001, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `lambda_001.py`.
"""

__all__ = ["CLAUSES"]

LAMBDA_001 = "LAMBDA-001"
ALREADY_LAMBDA = "already_lambda"
FILE_INTERFACE = "file_interface"
IFACE_FUNCTION = "iface_function"
IFACE_RUNNABLE = "iface_runnable"
INTERFACE_TWO_METHODS = "interface_two_methods"
CAPTURES_PARAMETER = "captures_parameter"
DIFFERENT_LOCAL = "different_local"
IFACE_COMPARATOR = "iface_comparator"
SHADOW_LOCAL_BY_LOCAL = "shadow_local_by_local"

CLAUSES = [
    (
        LAMBDA_001,
        0,
        "An anonymous `UnaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_unary_operator",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A name written in full, `new java.util.function.Supplier`, "
            "is a JDK name, and the finding is at the `new`."
        ),
        "not_imported",
        "fully_qualified",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A `java.util` name that is not imported is not a JDK name "
            "and is not judged."
        ),
        "not_imported",
        IFACE_COMPARATOR,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A wildcard import does not make a simple name a JDK "
            "name, since only a single-type import does."
        ),
        "wildcard_import",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A name imported from another package is not a JDK name."
        ),
        "other_package",
        "iface_callable",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A java.lang name that the file imports from another "
            "package is not a JDK name."
        ),
        "java_lang_name_imported",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A java.lang name that the file declares itself, as a "
            "class and not as a one-method interface, is not a JDK "
            "name."
        ),
        "declared_here",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A JDK functional interface that is not one of the 46 "
            "names, as `Comparable`, is not judged."
        ),
        "not_on_the_list",
        IFACE_COMPARATOR,
    ),
    (
        LAMBDA_001,
        0,
        (
            "An interface that is neither a JDK name nor declared in "
            "the file is not judged."
        ),
        "unknown_interface",
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "An interface declared in the same file with one abstract "
            "method fails, at the `new` keyword."
        ),
        ALREADY_LAMBDA,
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A default or a static method does not count as an "
            "abstract method: the interface still has one."
        ),
        INTERFACE_TWO_METHODS,
        "file_interface_default_static",
    ),
    (
        LAMBDA_001,
        0,
        (
            "An interface declared after the anonymous class in the "
            "file is seen all the same."
        ),
        INTERFACE_TWO_METHODS,
        "file_interface_declared_later",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A same-file interface with two abstract methods is not a "
            "functional interface."
        ),
        INTERFACE_TWO_METHODS,
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A same-file interface with no abstract method is not a "
            "functional interface."
        ),
        "interface_no_abstract",
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A class declared in the file, though it has one abstract "
            "method, is not an interface and is not judged."
        ),
        "abstract_class",
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "An anonymous class that declares a method beside the "
            "interface's one method is not judged."
        ),
        "extra_method",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        (
            "An anonymous class that declares a field beside the "
            "interface's one method is not judged."
        ),
        "extra_field",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        "A body that uses `this` is not judged.",
        "uses_this",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        "A body that uses `super` is not judged.",
        "uses_super",
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A body that calls its own method, unqualified, is not "
            "judged; a call of a method of the enclosing class is not "
            "a call to its own method, and fails."
        ),
        "own_method_call",
        "calls_enclosing_method",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A call of the same name on another object is not a call "
            "to its own method, and the anonymous class fails."
        ),
        "own_method_call",
        "other_object_run",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A parameter with the name of a parameter of the "
            "enclosing method is not judged."
        ),
        "shadow_param_by_param",
        CAPTURES_PARAMETER,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A parameter with the name of a local of the enclosing "
            "method is not judged."
        ),
        "shadow_local_by_param",
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A local with the name of a parameter of the enclosing "
            "method is not judged."
        ),
        "shadow_param_by_local",
        CAPTURES_PARAMETER,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A local with the name of a local of the enclosing method "
            "is not judged."
        ),
        SHADOW_LOCAL_BY_LOCAL,
        DIFFERENT_LOCAL,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A parameter with the name of a field, and not of a local "
            "or a parameter, does not exempt: it fails."
        ),
        "shadow_param_by_param",
        "field_same_name",
    ),
    (
        LAMBDA_001,
        0,
        (
            "`Outer.this` is a use of `this`: a body that has it is "
            "not judged."
        ),
        "outer_this",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A `this` that belongs to a class nested in the body "
            "still counts as a use of `this`, and the body is not "
            "judged."
        ),
        "nested_class_this",
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A same-file interface counts the abstract methods of its "
            "own body only: one that extends another and declares "
            "none is not judged."
        ),
        "interface_extends",
        FILE_INTERFACE,
    ),
    (
        LAMBDA_001,
        0,
        (
            "A local of the enclosing method that is declared after "
            "the anonymous class is not in scope there, and does not "
            "exempt a local of the same name: it fails."
        ),
        SHADOW_LOCAL_BY_LOCAL,
        "later_local",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A local of the enclosing method in a block that has "
            "closed is not in scope, and does not exempt a local of "
            "the same name: it fails."
        ),
        SHADOW_LOCAL_BY_LOCAL,
        "closed_block_local",
    ),
    (
        LAMBDA_001,
        0,
        (
            "A same-file interface written qualified, `new "
            "Outer.Handler() {...}`, is not judged."
        ),
        "qualified_interface",
        FILE_INTERFACE,
    ),
]
