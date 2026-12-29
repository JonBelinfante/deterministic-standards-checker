# python-kind: library
"""The clauses of CONC-004, one for each statement.

A call named `wait` with no argument, one argument or two arguments is a
finding unless it is inside the body of a `while` or a `do` loop of the
same method. The finding is at the first token of the call (the
standard's position row for CONC-004): the first token of the receiver
(`lock` in `lock.wait()`, `this` in `this.lock.wait(5)`, `getLock` in a
call whose receiver is a call), and the `wait` itself when the call has
no receiver. Once for each fault: every such call is a finding. The rule
reads the name and the number of arguments and does not look at the
receiver, so a call of a method of the file that is named `wait` and
takes one argument is judged like `Object.wait(long)`. A `wait` call
with three or more arguments is not one of the three forms. A
declaration of a method named `wait`, a method reference `lock::wait`, a
variable named `wait`, and the names `await`, `waitFor`, `notify` and
`notifyAll` are not calls of `wait`.

Only the body of the loop counts: a `for` loop and an enhanced `for`
loop do not, an `if` does not, a loop that is closed before the call or
opens after it does not, and the condition of the loop is not the body.
A call nested in any statement inside the body counts (an `if`, a `try`,
a `synchronized` block, a `for` loop), and so does one in a loop nested
in a `for` loop. A lambda body (a block or an expression) and a class
body (an anonymous class, a local class) are boundaries: a loop outside
them does not count, and a loop inside them counts for a call inside
that loop. The rule applies to the kinds application and library: a file
of kind test, and a file with no valid kind line, are not judged.

Open points, not sampled (see the readings in the report): a `wait` call
in a constructor, in an initialiser block or in a field initialiser (the
text says "of the same method").
"""

__all__ = ["CLAUSES"]

CONC_004 = "CONC-004"
LOOP_OK = "while_loop"
NO_LOOP = "wait_no_arguments"

WAIT_IN_FOR = "wait_in_for"
WAIT_IN_ANONYMOUS_CLASS = "wait_in_anonymous_class"

CLAUSES = [
    (
        CONC_004,
        0,
        (
            "`lock.wait()` outside a loop fails, at the first token of the "
            "call, `lock`."
        ),
        LOOP_OK,
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        "`lock.wait(timeout)` outside a loop fails.",
        "while_timeout",
        "wait_timeout",
    ),
    (
        CONC_004,
        0,
        "`lock.wait(timeout, nanos)` outside a loop fails.",
        "while_timeout_nanos",
        "wait_timeout_nanos",
    ),
    (
        CONC_004,
        0,
        (
            "`wait()` with no receiver fails, at the `wait` token."
        ),
        LOOP_OK,
        "wait_no_receiver",
    ),
    (
        CONC_004,
        0,
        "`this.wait()` fails, at `this`.",
        LOOP_OK,
        "wait_this_receiver",
    ),
    (
        CONC_004,
        0,
        (
            "`this.lock.wait(100)` fails, at the first token of the "
            "receiver, `this`."
        ),
        LOOP_OK,
        "wait_field_receiver",
    ),
    (
        CONC_004,
        0,
        (
            "A call written over two lines, `getLock()` and `.wait()`, "
            "fails at its first token, `getLock`."
        ),
        LOOP_OK,
        "wait_multiline_call",
    ),
    (
        CONC_004,
        0,
        "A `wait()` in an `if` with no loop fails.",
        LOOP_OK,
        "wait_in_if",
    ),
    (
        CONC_004,
        0,
        "A `wait()` in the body of a `for` loop fails.",
        LOOP_OK,
        WAIT_IN_FOR,
    ),
    (
        CONC_004,
        0,
        "A `wait()` in the body of an enhanced `for` loop fails.",
        LOOP_OK,
        "wait_in_enhanced_for",
    ),
    (
        CONC_004,
        0,
        "A `wait()` before a `while` loop of the method fails.",
        LOOP_OK,
        "wait_before_loop",
    ),
    (
        CONC_004,
        0,
        "A `wait()` after a `while` loop has closed fails.",
        LOOP_OK,
        "wait_after_loop",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait(...)` in the condition of a `while` loop and in the "
            "condition of a `do` loop is not in the body: each fails."
        ),
        LOOP_OK,
        "wait_in_condition",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` in a block lambda is not in the loop outside the "
            "lambda: it fails, at its first token."
        ),
        LOOP_OK,
        "wait_in_block_lambda",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` in an expression lambda is not in the loop outside "
            "the lambda: it fails."
        ),
        LOOP_OK,
        "wait_in_expression_lambda",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` in a method of an anonymous class is not in the "
            "loop outside the class: it fails."
        ),
        LOOP_OK,
        WAIT_IN_ANONYMOUS_CLASS,
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` in a method of a local class is not in the loop "
            "outside the class: it fails."
        ),
        LOOP_OK,
        "wait_in_local_class",
    ),
    (
        CONC_004,
        0,
        (
            "A loop in another method does not count: the `wait()` of the "
            "method that has no loop fails."
        ),
        LOOP_OK,
        "loop_in_other_method",
    ),
    (
        CONC_004,
        0,
        (
            "The receiver is not looked at: `client.wait(5)`, on a type "
            "that is not `Object`, fails."
        ),
        LOOP_OK,
        "unrelated_receiver",
    ),
    (
        CONC_004,
        0,
        (
            "A call of a method of the file that is named `wait` and takes "
            "one argument is judged by name and count: it fails, and the "
            "declaration of the method is not a finding."
        ),
        "declaration_not_call",
        "declared_wait_method",
    ),
    (
        CONC_004,
        0,
        (
            "Once for each fault: two `wait` calls on two lines are two "
            "findings."
        ),
        LOOP_OK,
        "two_findings",
    ),
    (
        CONC_004,
        0,
        (
            "Once for each fault: two `wait` calls on one line are two "
            "findings, each at its own first token."
        ),
        LOOP_OK,
        "same_line",
    ),
    (
        CONC_004,
        0,
        "A file of kind application is judged.",
        LOOP_OK,
        "application_kind",
    ),
    (
        CONC_004,
        0,
        (
            "`lock.wait()` in the body of a `while` loop is not judged, "
            "and the `synchronized` block round the loop changes nothing."
        ),
        LOOP_OK,
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "`lock.wait(timeout)` in the body of a `while` loop is not "
            "judged."
        ),
        "while_timeout",
        "wait_timeout",
    ),
    (
        CONC_004,
        0,
        (
            "`lock.wait(timeout, nanos)` in the body of a `while` loop is "
            "not judged."
        ),
        "while_timeout_nanos",
        "wait_timeout_nanos",
    ),
    (
        CONC_004,
        0,
        (
            "`wait()`, `wait(timeout)` and `wait(timeout, nanos)` in the "
            "body of a `do` loop are not judged."
        ),
        "do_loop",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A loop body with no braces, `while (!ready) lock.wait();` and "
            "`do lock.wait(); while (!ready);`, is a body: not judged."
        ),
        "unbraced_body",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` nested in an `if`, a `synchronized` block and a "
            "`try` inside the body of a `while` loop is inside the body: "
            "not judged."
        ),
        "nested_in_loop",
        "wait_in_if",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait()` in a `for` loop that is inside the body of a "
            "`while` loop is inside the body of the `while`: not judged."
        ),
        "for_inside_while",
        WAIT_IN_FOR,
    ),
    (
        CONC_004,
        0,
        (
            "A `while` loop inside a `for` loop counts: the `wait()` in "
            "its body is not judged."
        ),
        "while_inside_for",
        WAIT_IN_FOR,
    ),
    (
        CONC_004,
        0,
        (
            "A loop inside a lambda body counts for a `wait()` inside that "
            "loop: not judged."
        ),
        "loop_in_lambda",
        "wait_in_block_lambda",
    ),
    (
        CONC_004,
        0,
        (
            "A loop inside a method of an anonymous class and one inside a "
            "method of a local class count for a `wait` inside them: not "
            "judged."
        ),
        "loop_in_class_body",
        WAIT_IN_ANONYMOUS_CLASS,
    ),
    (
        CONC_004,
        0,
        (
            "A call with three or four arguments is not one of the three "
            "forms of `wait`: not judged."
        ),
        "other_argument_counts",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "`await()`, `waitFor(...)`, `notify()`, `notifyAll()`, "
            "`Thread.sleep(...)` and `join()` are not `wait`: not judged."
        ),
        "similar_names",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        "The method reference `lock::wait` is not a call: not judged.",
        "method_reference",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A field or a variable named `wait` is not a call: not "
            "judged."
        ),
        "identifier_wait",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "The declaration of a method named `wait`, with one or two "
            "parameters, is not a call: not judged."
        ),
        "declaration_not_call",
        "declared_wait_method",
    ),
    (
        CONC_004,
        0,
        (
            "The text of a `wait` call in a comment or in a string "
            "literal is not a call."
        ),
        "comment_and_string",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A `wait` in a field initialiser of an anonymous class is "
            "judged like one in a method, and the class body is the "
            "innermost body: a loop outside the class does not count, so "
            "it fails, at the `wait` token (approved reading 21)."
        ),
        LOOP_OK,
        "wait_in_field_initialiser",
    ),
    (
        CONC_004,
        0,
        (
            "A `wait` in the arguments of a class creation that has a "
            "class body, inside a loop, is outside the class body and "
            "inside the loop: not judged."
        ),
        "wait_in_creation_arguments",
        WAIT_IN_ANONYMOUS_CLASS,
    ),
    (
        CONC_004,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        NO_LOOP,
    ),
    (
        CONC_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        NO_LOOP,
    ),
]
