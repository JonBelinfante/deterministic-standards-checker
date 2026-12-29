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
IFACE_FUNCTION = "iface_function"
IFACE_RUNNABLE = "iface_runnable"
IFACE_COMPARATOR = "iface_comparator"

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
        IFACE_COMPARATOR,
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
]
