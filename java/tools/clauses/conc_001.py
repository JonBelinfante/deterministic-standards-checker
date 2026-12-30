# python-kind: library
"""The clauses of CONC-001, one for each statement.

A `new Thread(...)` and a class that `extends Thread` are findings, at
the `Thread` after `new` or `extends` (the standard's position row for
CONC-001; a qualified name starts at its first part, so `new
java.lang.Thread(task)` is reported at `java`), once for each fault. The
name must be a JDK name (Definitions): a `Thread` that the file
declares, one imported by name from another package and a qualified name
of another package are not judged. Only the two forms the text names are
judged, so a use of `Thread` as a type, `Thread.currentThread()`, `new
Thread[4]`, a type bound `T extends Thread`, a wildcard `? extends
Thread`, `implements Thread.UncaughtExceptionHandler` and other names
that begin with `Thread` (`ThreadLocal`, `ThreadGroup`) are not judged.
The import line of the type is not a use.

Not judged, as the text says: `Thread.ofVirtual()`,
`Thread.ofPlatform()` and `Thread.startVirtualThread`; a `new
Thread(...)` in a method named `newThread`, which includes the method
`newThread` of an anonymous class; and a thread passed to
`Runtime.getRuntime().addShutdownHook(...)`, written there (`new
Thread(...)`, also an anonymous subclass) or as a class of the file that
extends `Thread` and is written there as `new CleanupHook()`. The
exemption covers the thread that is passed and nothing else: a `new
Thread(...)` inside the body of the hook thread, a second class that
extends `Thread` and a method with a near-miss name (`newThreads`,
`createThread`) are findings, and so is a `new Thread(...)` in a lambda
that is not in a method named `newThread`. The rule applies to the kinds
application and library: a file of kind test, and a file with no valid
kind line, are not judged.

Jon's readings (Q188, Q189): only the written hook forms are exempt,
`addShutdownHook(new Thread(...))` and `addShutdownHook(new C())` with
`C` declared in the file and extending `Thread`; a thread or a hook
class held in a variable and passed later is not exempt. The call is
judged by the method name `addShutdownHook` on the receiver
`Runtime.getRuntime()`: a receiver that is a variable, and another
method name such as `removeShutdownHook`, are not it; `Runtime` follows
the JDK-name definition (a `Runtime` that the file declares or imports
from another package is not the JDK type) and `java.lang.Runtime` is
accepted. A class that extends `Thread` is exempt when the file passes
`new C()` to `addShutdownHook`, even if the file also creates `C`
elsewhere (per class). In `newThread` the innermost method decides: a
lambda inside `newThread` is in `newThread` (exempt), a method of a
local or an anonymous class inside it is its own method (a `new
Thread(...)` there fails unless that method is
named `newThread`). `Thread::new` is not a `new Thread(...)` expression:
not judged.

Edges of those readings (Q195): the receiver must be exactly
`Runtime.getRuntime()` or `java.lang.Runtime.getRuntime()`, with no
argument to `getRuntime` and no other first part or call before it, so
`Runtime.other()`, `Runtime.getRuntime(1)`, `this.getRuntime()`,
`Runtime.make().getRuntime()`, `Other.getRuntime()` and
`foo.Runtime.getRuntime()` are not it. `java.lang.Runtime` is the JDK
type even when the file declares or imports another `Runtime`. A
two-part name `Other.Thread` is not the JDK `Thread`, and neither is
`outer.new Thread(task)`. A field initialiser of an anonymous class is
in no method, so it is not in `newThread`; the argument of `new
Wrapper(...) { }` is written in the enclosing method, so it is. A hook
class is exempt only for the exact written form `new C()`: an anonymous
subclass `new C() { }` and a qualified `new pkg.C()` do not exempt it.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

CONC_001 = "CONC-001"
NO_MANUAL = "no_manual_threads"
NEW_START = "new_thread_start"
NEW_NO_ARGS = "new_thread_no_arguments"
EXTENDS = "extends_thread"
QUALIFIED_NEW = "qualified_new"
QUALIFIED_EXTENDS = "qualified_extends"
HOOK_NEW_THREAD = "hook_new_thread"
HOOK_CLASS = "hook_class"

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
        QUALIFIED_NEW,
    ),
    (
        CONC_001,
        0,
        (
            "A class that `extends java.lang.Thread` fails, at `java`."
        ),
        NO_MANUAL,
        QUALIFIED_EXTENDS,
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
        HOOK_NEW_THREAD,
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
        HOOK_CLASS,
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
        QUALIFIED_NEW,
    ),
]
