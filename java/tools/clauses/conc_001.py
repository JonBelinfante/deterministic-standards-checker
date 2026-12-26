# python-kind: library
"""The clauses of CONC-001, one for each statement.

A `new Thread(...)` and a class that `extends Thread` are findings, at the
`Thread` after `new` or `extends` (the standard's position row for
CONC-001; a qualified name starts at its first part, so `new
java.lang.Thread(task)` is reported at `java`), once for each fault. The
name must be a JDK name (Definitions): a `Thread` that the file declares,
one imported by name from another package and a qualified name of another
package are not judged. Only the two forms the text names are judged, so a
use of `Thread` as a type, `Thread.currentThread()`, `new Thread[4]`, a
type bound `T extends Thread`, a wildcard `? extends Thread`,
`implements Thread.UncaughtExceptionHandler` and other names that begin
with `Thread` (`ThreadLocal`, `ThreadGroup`) are not judged. The import line
of the type is not a use.

Not judged, as the text says: `Thread.ofVirtual()`, `Thread.ofPlatform()`
and `Thread.startVirtualThread`; a `new Thread(...)` in a method named
`newThread`, which includes the method `newThread` of an anonymous class;
and a thread passed to `Runtime.getRuntime().addShutdownHook(...)`, written
there (`new Thread(...)`, also an anonymous subclass) or as a class of the
file that extends `Thread` and is written there as `new CleanupHook()`.
The exemption covers the thread that is passed and nothing else: a `new
Thread(...)` inside the body of the hook thread, a second class that
extends `Thread` and a method with a near-miss name (`newThreads`,
`createThread`) are findings, and so is a `new Thread(...)` in a lambda
that is not in a method named `newThread`. The rule applies to the kinds
application and library: a file of kind test, and a file with no valid
kind line, are not judged.

Jon's readings (Q188, Q189): only the written hook forms are exempt,
`addShutdownHook(new Thread(...))` and `addShutdownHook(new C())` with `C`
declared in the file and extending `Thread`; a thread or a hook class held
in a variable and passed later is not exempt. The call is judged by the
method name `addShutdownHook` on the receiver `Runtime.getRuntime()`: a
receiver that is a variable, and another method name such as
`removeShutdownHook`, are not it; `Runtime` follows the JDK-name definition
(a `Runtime` that the file declares or imports from another package is not
the JDK type) and `java.lang.Runtime` is accepted. A class that extends
`Thread` is exempt when the file passes `new C()` to `addShutdownHook`,
even if the file also creates `C` elsewhere (per class). In `newThread`
the innermost method decides: a lambda inside `newThread` is in
`newThread` (exempt), a method of a local or an anonymous class inside it
is its own method (a `new Thread(...)` there fails unless that method is
named `newThread`). `Thread::new` is not a `new Thread(...)` expression:
not judged.

Edges of those readings (Q195): the receiver must be exactly
`Runtime.getRuntime()` or `java.lang.Runtime.getRuntime()`, with no
argument to `getRuntime` and no other first part or call before it, so
`Runtime.other()`, `Runtime.getRuntime(1)`, `this.getRuntime()`,
`Runtime.make().getRuntime()`, `Other.getRuntime()` and
`foo.Runtime.getRuntime()` are not it. `java.lang.Runtime` is the JDK type
even when the file declares or imports another `Runtime`. A two-part name
`Other.Thread` is not the JDK `Thread`, and neither is `outer.new
Thread(task)`. A field initialiser of an anonymous class is in no method,
so it is not in `newThread`; the argument of `new Wrapper(...) { }` is
written in the enclosing method, so it is. A hook class is exempt only for
the exact written form `new C()`: an anonymous subclass `new C() { }` and a
qualified `new pkg.C()` do not exempt it.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

CONC_001 = "CONC-001"
NO_MANUAL = "no_manual_threads"
NEW_START = "new_thread_start"
NEW_NO_ARGS = "new_thread_no_arguments"
EXTENDS = "extends_thread"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CONC_001,
        0,
        (
            "`new Thread(task)` fails, at the `Thread` after `new`, not "
            "at `new`."
        ),
        NO_MANUAL,
        NEW_START,
    ),
    (
        CONC_001,
        0,
        "`new Thread()` with no arguments fails.",
        NO_MANUAL,
        NEW_NO_ARGS,
    ),
    (
        CONC_001,
        0,
        "`new Thread(task, \"worker\")` with two arguments fails.",
        NO_MANUAL,
        "new_thread_two_arguments",
    ),
    (
        CONC_001,
        0,
        (
            "`Thread worker = new Thread(task);` is one finding, at the "
            "`Thread` after `new`, not at the declared type."
        ),
        NO_MANUAL,
        "local_variable",
    ),
    (
        CONC_001,
        0,
        (
            "An anonymous subclass, `new Thread() { ... }`, is one "
            "finding, at the `Thread` after `new`."
        ),
        NO_MANUAL,
        "anonymous_thread",
    ),
    (
        CONC_001,
        0,
        (
            "A class that `extends Thread` fails, at the `Thread` after "
            "`extends`."
        ),
        NO_MANUAL,
        EXTENDS,
    ),
    (
        CONC_001,
        0,
        "A nested class that `extends Thread` fails.",
        NO_MANUAL,
        "nested_extends_thread",
    ),
    (
        CONC_001,
        0,
        (
            "`new java.lang.Thread(task)` fails, at the first part of the "
            "qualified name, `java`."
        ),
        NO_MANUAL,
        "qualified_new",
    ),
    (
        CONC_001,
        0,
        (
            "A class that `extends java.lang.Thread` fails, at `java`."
        ),
        NO_MANUAL,
        "qualified_extends",
    ),
    (
        CONC_001,
        0,
        (
            "`new Thread(task)` with `import java.lang.Thread;` fails at "
            "the use, and the import line is not a finding."
        ),
        NO_MANUAL,
        "import_thread",
    ),
    (
        CONC_001,
        0,
        (
            "Once for each fault: two `new Thread(...)` on two lines "
            "are two findings."
        ),
        NO_MANUAL,
        "two_findings",
    ),
    (
        CONC_001,
        0,
        (
            "Once for each fault: two `new Thread(...)` on one line are "
            "two findings, each at its own `Thread`."
        ),
        NO_MANUAL,
        "same_line",
    ),
    (
        CONC_001,
        0,
        (
            "A class that `extends Thread` and a `new Thread(...)` in "
            "one file are two findings."
        ),
        NO_MANUAL,
        "extends_and_new",
    ),
    (
        CONC_001,
        0,
        "`Thread.ofVirtual()` is not judged.",
        "of_virtual",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        "`Thread.ofPlatform()` is not judged.",
        "of_platform",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        "`Thread.startVirtualThread` is not judged.",
        "start_virtual_thread",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in a method named `newThread` is not "
            "judged."
        ),
        "new_thread_method",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in the method `newThread` of an "
            "anonymous class, written inside another method, is not "
            "judged."
        ),
        "anonymous_factory",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A method with a near-miss name, `createThread` or "
            "`newThreads`, is not `newThread`: each `new Thread(...)` in "
            "it fails."
        ),
        NO_MANUAL,
        "near_miss_method_name",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in a lambda of a method that is not "
            "named `newThread` fails."
        ),
        NO_MANUAL,
        "factory_lambda",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` written as the argument of "
            "`Runtime.getRuntime().addShutdownHook` is not judged."
        ),
        "hook_new_thread",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "An anonymous `new Thread() { ... }` written as the argument "
            "of `addShutdownHook` is not judged."
        ),
        "hook_anonymous_thread",
        "anonymous_thread",
    ),
    (
        CONC_001,
        0,
        (
            "A class of the file that `extends Thread`, passed to "
            "`addShutdownHook` as `new CleanupHook()`, is not judged."
        ),
        "hook_class",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "The hook exemption covers the passed class only: a second "
            "class that `extends Thread` fails."
        ),
        NO_MANUAL,
        "hook_and_other_class",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` inside the body of the hook thread is "
            "not the thread that is passed: it fails."
        ),
        NO_MANUAL,
        "hook_inner_thread",
    ),
    (
        CONC_001,
        0,
        (
            "`Thread` as a field, parameter or return type, "
            "`Thread.currentThread()` and `Thread.sleep(...)` are not "
            "judged."
        ),
        "thread_type_uses",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        "`new Thread[4]`, an array, is not `new Thread(...)`: not judged.",
        "thread_array",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A type bound `T extends Thread` and a wildcard `? extends "
            "Thread` are not a class that extends `Thread`: not judged."
        ),
        "thread_bounds",
        EXTENDS,
    ),
    (
        CONC_001,
        0,
        (
            "`implements Runnable` and `implements "
            "Thread.UncaughtExceptionHandler` are not judged."
        ),
        "implements_runnable",
        EXTENDS,
    ),
    (
        CONC_001,
        0,
        (
            "Names that only begin like it, such as `ThreadLocal` and "
            "`ThreadGroup`, with `new` and `extends`, are not judged."
        ),
        "similar_names",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A `Thread` that the file declares is not a JDK name: "
            "`new Thread()` is not judged."
        ),
        "declared_thread",
        NEW_NO_ARGS,
    ),
    (
        CONC_001,
        0,
        (
            "A `Thread` that the file declares is not a JDK name: "
            "`extends Thread` is not judged."
        ),
        "declared_thread",
        EXTENDS,
    ),
    (
        CONC_001,
        0,
        (
            "A `Thread` imported by name from another package is not a "
            "JDK name: `new Thread()` is not judged."
        ),
        "other_package_import",
        NEW_NO_ARGS,
    ),
    (
        CONC_001,
        0,
        (
            "A `Thread` imported by name from another package is not a "
            "JDK name: `extends Thread` is not judged."
        ),
        "other_package_import",
        EXTENDS,
    ),
    (
        CONC_001,
        0,
        (
            "`new com.example.concurrent.Thread()`, a qualified name of "
            "another package, is not judged."
        ),
        "qualified_other_package",
        "qualified_new",
    ),
    (
        CONC_001,
        0,
        (
            "`extends com.example.concurrent.Thread`, a qualified name "
            "of another package, is not judged."
        ),
        "qualified_other_package",
        "qualified_extends",
    ),
    (
        CONC_001,
        0,
        (
            "The text of `new Thread(...)` or `extends Thread` in a "
            "comment or in a string literal is not a use."
        ),
        "comment_and_string",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A thread held in a variable and passed to `addShutdownHook` "
            "later is not exempt: the `new Thread(...)` fails."
        ),
        "hook_new_thread",
        "hook_variable",
    ),
    (
        CONC_001,
        0,
        (
            "A hook class held in a variable and passed later is not "
            "exempt: its `extends Thread` fails."
        ),
        "hook_class",
        "hook_class_variable",
    ),
    (
        CONC_001,
        0,
        (
            "`addShutdownHook` on a receiver that is a variable, "
            "`rt.addShutdownHook(...)`, is not the exempt call: the "
            "`new Thread(...)` fails."
        ),
        "hook_new_thread",
        "hook_runtime_variable",
    ),
    (
        CONC_001,
        0,
        (
            "Another method of `Runtime.getRuntime()`, such as "
            "`removeShutdownHook`, is not the exempt call: the "
            "`new Thread(...)` fails."
        ),
        "hook_new_thread",
        "other_hook_method",
    ),
    (
        CONC_001,
        0,
        (
            "A `Runtime` that the file declares is not a JDK name: the "
            "`new Thread(...)` in its `addShutdownHook` call fails."
        ),
        "hook_new_thread",
        "declared_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "A `Runtime` imported by name from another package is not a "
            "JDK name: the `new Thread(...)` in its `addShutdownHook` "
            "call fails."
        ),
        "hook_new_thread",
        "other_package_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`java.lang.Runtime.getRuntime().addShutdownHook(new "
            "Thread(...))` is the exempt call: not judged."
        ),
        "hook_qualified_runtime",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A hook class that the file also creates elsewhere, "
            "`new CleanupHook().start()`, is still exempt, and the "
            "creation is no `new Thread(...)`."
        ),
        "hook_class_also_created",
        "hook_and_other_class",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in a lambda inside `newThread` is in "
            "`newThread`: not judged."
        ),
        "lambda_in_new_thread",
        "factory_lambda",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in a method of a local class inside "
            "`newThread` is in that method, not in `newThread`: it "
            "fails."
        ),
        NO_MANUAL,
        "local_class_in_new_thread",
    ),
    (
        CONC_001,
        0,
        (
            "A `new Thread(...)` in a method of an anonymous class "
            "inside `newThread`, with the method named `get`, is in "
            "that method, not in `newThread`: it fails."
        ),
        NO_MANUAL,
        "anonymous_class_in_new_thread",
    ),
    (
        CONC_001,
        0,
        (
            "`Thread::new`, a constructor reference, is not a "
            "`new Thread(...)` expression: not judged."
        ),
        "thread_constructor_reference",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "`new Other.Thread(task)`, a two-part qualified name, is not "
            "the JDK `Thread`: not judged."
        ),
        "two_part_qualified",
        "qualified_new",
    ),
    (
        CONC_001,
        0,
        (
            "`extends Other.Thread`, a two-part qualified name, is not "
            "the JDK `Thread`: not judged."
        ),
        "two_part_qualified",
        "qualified_extends",
    ),
    (
        CONC_001,
        0,
        (
            "`outer.new Thread(task)`, an inner class creation, is not "
            "judged."
        ),
        "qualified_inner_creation",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "`Runtime.other().addShutdownHook(...)` is not the exempt "
            "call: the `new Thread(...)` fails."
        ),
        "hook_new_thread",
        "other_runtime_method",
    ),
    (
        CONC_001,
        0,
        (
            "`Runtime.getRuntime(1).addShutdownHook(...)`, with an "
            "argument, is not the exempt call: the `new Thread(...)` "
            "fails."
        ),
        "hook_new_thread",
        "get_runtime_argument",
    ),
    (
        CONC_001,
        0,
        (
            "`this.getRuntime().addShutdownHook(...)` is not the exempt "
            "call: the `new Thread(...)` fails."
        ),
        "hook_new_thread",
        "this_get_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`Runtime.make().getRuntime().addShutdownHook(...)` is not "
            "the exempt call: the `new Thread(...)` fails."
        ),
        "hook_new_thread",
        "chained_get_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`Other.getRuntime().addShutdownHook(...)` is not the "
            "exempt call: the `new Thread(...)` fails."
        ),
        "hook_new_thread",
        "other_get_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`foo.Runtime.getRuntime().addShutdownHook(...)`, a "
            "two-part name, is not the exempt call: the "
            "`new Thread(...)` fails."
        ),
        "hook_new_thread",
        "foo_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`java.lang.Runtime.getRuntime().addShutdownHook(...)` is "
            "the exempt call even when the file imports another "
            "`Runtime` by name."
        ),
        "qualified_runtime_other_import",
        "other_package_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`java.lang.Runtime.getRuntime().addShutdownHook(...)` is "
            "the exempt call even when the file declares its own "
            "`Runtime`."
        ),
        "qualified_runtime_declared",
        "declared_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "A field of an anonymous class inside `newThread`, "
            "initialised with `new Thread(task)`, is in no method: it "
            "fails."
        ),
        NO_MANUAL,
        "field_in_anonymous_class",
    ),
    (
        CONC_001,
        0,
        (
            "In `newThread`, `new Wrapper(new Thread(task)) { }` has "
            "the creation in the argument, written in `newThread`: not "
            "judged."
        ),
        "wrapper_argument",
        "field_in_anonymous_class",
    ),
    (
        CONC_001,
        0,
        (
            "`addShutdownHook(new Runner() { })` is not the written "
            "form `new Runner()`: the class `Runner` that extends "
            "`Thread` fails."
        ),
        "hook_class",
        "anonymous_hook_subclass",
    ),
    (
        CONC_001,
        0,
        (
            "`addShutdownHook(new pkg.Hook())` is not the written form "
            "`new Hook()`: the class `Hook` that extends `Thread` "
            "fails."
        ),
        "hook_class",
        "qualified_hook_class",
    ),
    (
        CONC_001,
        0,
        "A file of kind application is judged.",
        NO_MANUAL,
        "application_kind",
    ),
    (
        CONC_001,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        NEW_START,
    ),
    (
        CONC_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NEW_START,
    ),
]
