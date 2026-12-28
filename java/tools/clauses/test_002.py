# python-kind: library
"""The clauses of TEST-002, one for each statement.

A call of `Thread.sleep` is not made in a file of kind test. Every call
whose receiver is `Thread` and whose method is named `sleep` is a finding,
whatever its arguments (`sleep(long)`, `sleep(long, int)`,
`sleep(Duration)`), and wherever it stands: in a method, a constructor, a
static initialiser, a lambda body or a nested class. The finding is at the
first token of the call (the standard's position row for TEST-002): `Thread`
of `Thread.sleep(100)`, and `java` of `java.lang.Thread.sleep(100)`. The
count is once for each fault: each call is a finding. The rule is for a file
of kind test only (the Profiles column): a file of kind application, a file
of kind library and a file with no valid kind line are not judged. A file
that does not parse is judged by STRUCT-001 only.

`Thread` must be a JDK name (Definitions): `java.lang.Thread` written in
full, or `Thread` with no other `Thread` declared or imported by name, is
the JDK type. A `Thread` that the file declares, or imports by name from
another package, or that is written in full from another package, is not.

Not judged: the other methods of `Thread` (`yield`, `onSpinWait`,
`currentThread`, `interrupted`, `join`); a `sleep` on another receiver
(`TimeUnit.MILLISECONDS.sleep`, `clock.sleep`, `this.sleep`, and `sleep` with
no receiver that the file declares); the method reference `Thread::sleep`,
which is not a call; the text of a call in a comment or a string.

Open points, not sampled (see the readings in the report):
`import static java.lang.Thread.sleep;` followed by `sleep(10)`.
"""

__all__ = ["CLAUSES"]

TEST_002 = "TEST-002"
NO_SLEEP = "no_sleep"
SLEEP_CALL = "sleep_call"

CLAUSES = [
    (
        TEST_002,
        0,
        (
            "In a file of kind test, `Thread.sleep(100)` fails, at the "
            "first token of the call, `Thread`."
        ),
        NO_SLEEP,
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "Every argument form fails: `Thread.sleep(Duration.ofMillis("
            "10))`, `Thread.sleep(10, 500)` and `Thread.sleep(delay)`."
        ),
        NO_SLEEP,
        "sleep_argument_forms",
    ),
    (
        TEST_002,
        0,
        (
            "`java.lang.Thread.sleep(100)` written in full fails, at its "
            "first token, `java`."
        ),
        NO_SLEEP,
        "qualified_thread",
    ),
    (
        TEST_002,
        0,
        (
            "`Thread` imported by name from `java.lang` is still the JDK "
            "type: `Thread.sleep(100)` fails."
        ),
        NO_SLEEP,
        "imported_jdk_thread",
    ),
    (
        TEST_002,
        0,
        (
            "The call is judged anywhere in the file: in a static "
            "initialiser, a constructor, a helper method, a lambda body "
            "and a nested class each fail."
        ),
        NO_SLEEP,
        "anywhere",
    ),
    (
        TEST_002,
        0,
        "Once for each fault: two calls are two findings.",
        NO_SLEEP,
        "two_findings",
    ),
    (
        TEST_002,
        0,
        (
            "A call split over lines, `Thread` and then `.sleep(100)` on "
            "the next line, fails at `Thread`, on its own line."
        ),
        NO_SLEEP,
        "split_call",
    ),
    (
        TEST_002,
        0,
        "A file of kind application is not judged.",
        "application_kind",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        "A file of kind library is not judged.",
        "library_kind",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "The other methods of `Thread`, `yield`, `onSpinWait`, "
            "`currentThread`, `interrupted` and `join`, are not "
            "judged."
        ),
        "other_thread_methods",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `sleep` on another receiver, `TimeUnit.MILLISECONDS."
            "sleep(5)`, `clock.sleep(1)` and `this.sleep(2)`, and a "
            "`sleep(3)` with no receiver that the file declares, are not "
            "judged."
        ),
        "other_sleeps",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        "A method reference, `Thread::sleep`, is not a call.",
        "method_reference",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `Thread` that the file declares is not the JDK type: "
            "`Thread.sleep(100)` is not judged."
        ),
        "declared_thread",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `Thread` imported by name from another package is not the "
            "JDK type: `Thread.sleep(100)` is not judged."
        ),
        "imported_other_thread",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `Thread` written in full from another package, "
            "`com.example.concurrent.Thread.sleep(100)`, is not the JDK "
            "type and is not judged."
        ),
        "qualified_other_thread",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "`Foo.Thread.sleep(100)`, where `Thread` is the last part of "
            "a longer name that does not begin `java.lang`, is not the JDK "
            "type and is not judged, with no import."
        ),
        "nested_thread_name",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "`lang.Thread.sleep(100)`, a name that stops short of "
            "`java.lang`, is not the JDK type and is not judged, with no "
            "import."
        ),
        "partial_java_lang",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A call whose receiver chain begins with something other than "
            "a name, `threads[0].sleep(1)` with a field `Thread[] "
            "threads`, is not a call of `Thread.sleep` and is not judged."
        ),
        "array_element_receiver",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        SLEEP_CALL,
    ),
]
