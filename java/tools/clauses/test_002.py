# python-kind: library
"""The clauses of TEST-002, one for each statement.

A call of `Thread.sleep` is not made in a file of kind test. Every call
whose receiver is `Thread` and whose method is named `sleep` is a
finding, wherever it stands: in a method, a constructor, a static
initialiser, a lambda body or a nested class. The one exception is a
call with one argument that is a decimal integer literal from 0 to 100,
digits only: no underscore, no suffix and no leading zero other than the
literal `0` itself. Any other argument (a longer pause, `100L`, a name,
a sum, `sleep(50, 0)`, `sleep(Duration)`) is a finding. The finding is
at the first token of the call (the standard's position row for
TEST-002): `Thread` of `Thread.sleep(500)`, and `java` of
`java.lang.Thread.sleep(500)`. The count is once for each fault: each
call is a finding. The rule is for a file of kind test only (the
Profiles column): a file of kind application, a file of kind library and
a file with no valid kind line are not judged. A file that does not
parse is judged by STRUCT-001 only.

`Thread` must be a JDK name (Definitions): `java.lang.Thread` written in
full, or `Thread` with no other `Thread` declared or imported by name,
is the JDK type. A `Thread` that the file declares, or imports by name
from another package, or that is written in full from another package,
is not.

Not judged: the other methods of `Thread` (`yield`, `onSpinWait`,
`currentThread`, `interrupted`, `join`); a `sleep` on another receiver
(`TimeUnit.MILLISECONDS.sleep`, `clock.sleep`, `this.sleep`, and `sleep`
with no receiver that the file declares); the method reference
`Thread::sleep`, which is not a call; the text of a call in a comment or
a string.

Open points, not sampled (see the readings in the report):
`import static java.lang.Thread.sleep;` followed by `sleep(10)`.
"""

__all__ = ["CLAUSES"]

TEST_002 = "TEST-002"
NO_SLEEP = "no_sleep"
SLEEP_CALL = "sleep_call"
SHORT_SLEEP = "short_sleep"

CLAUSES = [
    (
        TEST_002,
        0,
        (
            "In a file of kind test, `Thread.sleep(500)` fails, at the "
            "first token of the call, `Thread`."
        ),
        NO_SLEEP,
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "An argument that is not a literal fails, however short the "
            "pause: `Thread.sleep(Duration.ofMillis(10))`, "
            "`Thread.sleep(10, 500)` and `Thread.sleep(delay)`."
        ),
        NO_SLEEP,
        "sleep_argument_forms",
    ),
    (
        TEST_002,
        0,
        (
            "One decimal integer literal from 0 to 100 is not judged, "
            "`Thread.sleep(0)` and `Thread.sleep(100)` included; "
            "`Thread.sleep(101)` fails."
        ),
        SHORT_SLEEP,
        "sleep_101",
    ),
    (
        TEST_002,
        0,
        (
            "The literal is digits only: a suffix (`100L`), an underscore "
            "(`1_0`), a leading zero (`050`, `00`), and a hexadecimal or "
            "binary literal each fail."
        ),
        SHORT_SLEEP,
        "other_literal_forms",
    ),
    (
        TEST_002,
        0,
        (
            "The call has one argument and it is the literal itself: "
            "`Thread.sleep(50, 0)`, a constant, `25 + 25`, `-1` and a "
            "cast each fail."
        ),
        SHORT_SLEEP,
        "not_one_literal",
    ),
    (
        TEST_002,
        0,
        (
            "`java.lang.Thread.sleep(500)` written in full fails, at its "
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
            "type: `Thread.sleep(500)` fails."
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
            "A call split over lines, `Thread` and then `.sleep(500)` on "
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
            "A file of kind application is not judged, a pause over 100 "
            "included."
        ),
        "application_kind_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        "A file of kind library is not judged, a pause over 100 included.",
        "library_kind_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A file with no valid kind line is not judged by this rule, a "
            "pause over 100 included."
        ),
        "no_kind_line_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `Thread` that the file declares is not judged, a pause over "
            "100 included."
        ),
        "declared_thread_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `Thread` imported by name from another package is not "
            "judged, a pause over 100 included."
        ),
        "imported_other_thread_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A `sleep(500)` whose receiver is not the JDK `Thread` is not "
            "judged: a `Thread` of another package, `Foo.Thread`, "
            "`lang.Thread`, an array element, another variable, `this`, "
            "or no receiver."
        ),
        "other_receivers_long",
        SLEEP_CALL,
    ),
    (
        TEST_002,
        0,
        (
            "A file that does not parse gets no finding here, a pause "
            "over 100 included."
        ),
        "not_parsed_long",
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
