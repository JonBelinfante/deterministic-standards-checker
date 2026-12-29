# python-kind: library
"""The clauses of CONC-001, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `conc_001.py`.
"""

__all__ = ["CLAUSES"]

CONC_001 = "CONC-001"
NO_MANUAL = "no_manual_threads"
NEW_START = "new_thread_start"
NOT_PARSED = "not_parsed"
QUALIFIED_NEW = "qualified_new"
QUALIFIED_EXTENDS = "qualified_extends"
HOOK_NEW_THREAD = "hook_new_thread"
HOOK_CLASS = "hook_class"

CLAUSES = [
    (
        CONC_001,
        0,
        (
            "`extends com.example.concurrent.Thread`, a qualified name "
            "of another package, is not judged."
        ),
        "qualified_other_package",
        QUALIFIED_EXTENDS,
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
        HOOK_NEW_THREAD,
        "hook_variable",
    ),
    (
        CONC_001,
        0,
        (
            "A hook class held in a variable and passed later is not "
            "exempt: its `extends Thread` fails."
        ),
        HOOK_CLASS,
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
        HOOK_NEW_THREAD,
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
        HOOK_NEW_THREAD,
        "other_hook_method",
    ),
    (
        CONC_001,
        0,
        (
            "A `Runtime` that the file declares is not a JDK name: the "
            "`new Thread(...)` in its `addShutdownHook` call fails."
        ),
        HOOK_NEW_THREAD,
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
        HOOK_NEW_THREAD,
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
        QUALIFIED_NEW,
    ),
    (
        CONC_001,
        0,
        (
            "`extends Other.Thread`, a two-part qualified name, is not "
            "the JDK `Thread`: not judged."
        ),
        "two_part_qualified",
        QUALIFIED_EXTENDS,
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
        HOOK_NEW_THREAD,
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
        HOOK_NEW_THREAD,
        "get_runtime_argument",
    ),
    (
        CONC_001,
        0,
        (
            "`this.getRuntime().addShutdownHook(...)` is not the exempt "
            "call: the `new Thread(...)` fails."
        ),
        HOOK_NEW_THREAD,
        "this_get_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`Runtime.make().getRuntime().addShutdownHook(...)` is not "
            "the exempt call: the `new Thread(...)` fails."
        ),
        HOOK_NEW_THREAD,
        "chained_get_runtime",
    ),
    (
        CONC_001,
        0,
        (
            "`Other.getRuntime().addShutdownHook(...)` is not the "
            "exempt call: the `new Thread(...)` fails."
        ),
        HOOK_NEW_THREAD,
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
        HOOK_NEW_THREAD,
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
        HOOK_CLASS,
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
        HOOK_CLASS,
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
