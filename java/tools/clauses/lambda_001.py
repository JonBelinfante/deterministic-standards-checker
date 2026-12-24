# python-kind: library
"""The clauses of LAMBDA-001, one for each statement.

An anonymous class that implements a functional interface and declares
only that interface's one method is a finding, at the `new` keyword of
the anonymous class, once for each anonymous class (the standard's
table has the row for LAMBDA-001). The interface is a JDK name that is
one of the 43 interfaces of `java.util.function`, `Runnable`,
`Callable` or `Comparator`, or an interface declared in the same file
with one abstract method. Not judged: a body that uses `this`, `super`
or a call to its own method, or a parameter or local with the same name
as a local or parameter of the enclosing method.

Each of the 46 pinned names has a fail sample of its own, so that a
name missing from the checker's list shows. A file of kind application,
library or test, and a file with no kind line, are all judged.

Jon's readings (Q164): only an unqualified call or a call on `this` is
a call to its own method (`delegate.run()` and `strip(a)` are findings);
any `this` token in the body counts, `Outer.this` and a `this` of a
class nested in the body included; a same-file interface counts only
the abstract methods of its own body; only the parameters and the
earlier, in-scope locals of the enclosing method clash.

Jon's readings (Q165): a same-file interface written qualified
(`new Outer.Handler() {...}`) is not judged; the names come from the
nearest enclosing method of the anonymous class only, not from a method
outside a class in between; the pattern variables of `instanceof` and
of `case` labels, a catch parameter, the variable of a `for` or an
enhanced `for` and a resource of a `try` clash while they are in
scope, and not after their statement has closed; a local of an earlier
colon `case` is in scope in the later ones, a local of an arrow `case`
block is not. A clashing name exempts the anonymous class, so those
samples are in `pass/` (the brief said "fail samples": see the report).

Jon's round-2 readings (Q172): a qualified name of a same-file
interface (`new Outer.Handler()`), a creation qualified by an object
(`holder.new Runnable() {...}`) and a body with another member only
are not judged; a name declared inside the one method (a catch
parameter, a pattern variable, a lambda parameter, the variable of an
enhanced `for`, a resource) that has the name of an enclosing
parameter or local clashes; a pattern variable on the left of `&&`
reaches the right; a resource is in scope only for the resources after
it and the block; a creation in the arguments of another creation
belongs to the enclosing method, and one inside a lambda clashes with
the lambda's parameter.

Open points, not sampled: an interface that redeclares an `Object`
method or whose abstract method is generic; constructors, initialisers
and lambda parameters as "enclosing method".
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
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        LAMBDA_001,
        0,
        (
            "An anonymous `Runnable` fails, at the `new` keyword; "
            "java.lang needs no import."
        ),
        ALREADY_LAMBDA,
        IFACE_RUNNABLE,
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Callable` fails.",
        ALREADY_LAMBDA,
        "iface_callable",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Comparator` fails.",
        ALREADY_LAMBDA,
        "iface_comparator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `BiConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_bi_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `BiFunction` fails.",
        ALREADY_LAMBDA,
        "iface_bi_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `BinaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_binary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `BiPredicate` fails.",
        ALREADY_LAMBDA,
        "iface_bi_predicate",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `BooleanSupplier` fails.",
        ALREADY_LAMBDA,
        "iface_boolean_supplier",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Consumer` fails.",
        ALREADY_LAMBDA,
        "iface_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleBinaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_double_binary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_double_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleFunction` fails.",
        ALREADY_LAMBDA,
        "iface_double_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoublePredicate` fails.",
        ALREADY_LAMBDA,
        "iface_double_predicate",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleSupplier` fails.",
        ALREADY_LAMBDA,
        "iface_double_supplier",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleToIntFunction` fails.",
        ALREADY_LAMBDA,
        "iface_double_to_int_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleToLongFunction` fails.",
        ALREADY_LAMBDA,
        "iface_double_to_long_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `DoubleUnaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_double_unary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Function` fails.",
        ALREADY_LAMBDA,
        IFACE_FUNCTION,
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntBinaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_int_binary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_int_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntFunction` fails.",
        ALREADY_LAMBDA,
        "iface_int_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntPredicate` fails.",
        ALREADY_LAMBDA,
        "iface_int_predicate",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntSupplier` fails.",
        ALREADY_LAMBDA,
        "iface_int_supplier",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntToDoubleFunction` fails.",
        ALREADY_LAMBDA,
        "iface_int_to_double_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntToLongFunction` fails.",
        ALREADY_LAMBDA,
        "iface_int_to_long_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `IntUnaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_int_unary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongBinaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_long_binary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_long_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongFunction` fails.",
        ALREADY_LAMBDA,
        "iface_long_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongPredicate` fails.",
        ALREADY_LAMBDA,
        "iface_long_predicate",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongSupplier` fails.",
        ALREADY_LAMBDA,
        "iface_long_supplier",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongToDoubleFunction` fails.",
        ALREADY_LAMBDA,
        "iface_long_to_double_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongToIntFunction` fails.",
        ALREADY_LAMBDA,
        "iface_long_to_int_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `LongUnaryOperator` fails.",
        ALREADY_LAMBDA,
        "iface_long_unary_operator",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ObjDoubleConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_obj_double_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ObjIntConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_obj_int_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ObjLongConsumer` fails.",
        ALREADY_LAMBDA,
        "iface_obj_long_consumer",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Predicate` fails.",
        ALREADY_LAMBDA,
        "iface_predicate",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `Supplier` fails.",
        ALREADY_LAMBDA,
        "iface_supplier",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToDoubleBiFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_double_bi_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToDoubleFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_double_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToIntBiFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_int_bi_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToIntFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_int_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToLongBiFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_long_bi_function",
    ),
    (
        LAMBDA_001,
        0,
        "An anonymous `ToLongFunction` fails.",
        ALREADY_LAMBDA,
        "iface_to_long_function",
    ),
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
        "iface_comparator",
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
        "iface_comparator",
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
        "shadow_local_by_local",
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
        "shadow_local_by_local",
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
        "shadow_local_by_local",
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
