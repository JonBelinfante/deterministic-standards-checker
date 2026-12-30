# python-kind: library
"""The clauses of LAMBDA-005, one for each statement.

A chain of calls that starts at a call of `stream()` or
`parallelStream()` with no arguments, `Stream.of(...)` or
`Arrays.stream(...)` has at most 6 calls after that call. A lambda or a
call inside an argument starts a chain of its own. `Stream` and
`Arrays` must be JDK names. The rule is judged in files of kind
application and library only (profiles A and L).

Position and count. The standard's position table gives LAMBDA-005 "the
first token of the chain": by the default for a call, that is the first
token of the receiver of the `stream()` call, so `values` in
`values.stream()`, `catalog` in `catalog.owner().items().stream()`,
`this` in `this.values.stream()`, `Stream` in `Stream.of(...)`,
`Arrays` in `Arrays.stream(...)` and `java` in a fully qualified
source. The standard's count table does not name LAMBDA-005, so the
default applies: once per fault, and the fault is a chain that is over
the limit. A chain of ten calls is one finding, and two chains are two
findings, even on one line. The source call itself is not counted, nor
are the calls before it or the calls inside arguments or lambdas; every
call after it on the chain is counted, the terminal one and the ones
after it as well (`.findFirst().orElse("")`).

An unqualified `stream()` is a call of `stream()` too, reported at the
`stream`.

Open readings (see the report; no sample depends on them): a second
source in the same chain; the chain broken by parentheses, a field
access or an array index.
"""

__all__ = ["CLAUSES"]

LAMBDA_005 = "LAMBDA-005"
SIX = "six_calls_after_stream"
SEVEN = "seven_calls_after_stream"
STREAM_OF_SEVEN = "stream_of_seven_calls"
ARRAYS_SIX = "arrays_stream_six_calls"
ARRAYS_SEVEN = "arrays_stream_seven_calls"

CLAUSES = [
    (
        LAMBDA_005,
        0,
        (
            "A chain with 6 calls after `stream()` passes (the source "
            "call is not one of them); with 7 it fails, at the first "
            "token of the receiver."
        ),
        SIX,
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        "The same limit holds for `parallelStream()`.",
        "parallel_six_calls",
        "parallel_seven_calls",
    ),
    (
        LAMBDA_005,
        0,
        (
            "The same limit holds for `Stream.of(...)`, reported at "
            "`Stream`."
        ),
        "stream_of_six_calls",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "The same limit holds for `Arrays.stream(...)`, reported "
            "at `Arrays`."
        ),
        ARRAYS_SIX,
        ARRAYS_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays.stream(values, 0, 3)`, with a range, is a source "
            "too: any arguments are allowed."
        ),
        ARRAYS_SIX,
        "arrays_stream_range",
    ),
    (
        LAMBDA_005,
        0,
        "A chain with fewer calls, or none, after the source passes.",
        "short_chains",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "Once per chain: a chain of ten calls is one finding, at "
            "the first token of the chain."
        ),
        SIX,
        "ten_calls_one_finding",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A call with explicit type arguments, `.<String>map(...)`, "
            "is a call and counts."
        ),
        SIX,
        "explicit_type_argument",
    ),
    (
        LAMBDA_005,
        0,
        (
            "The calls after the terminal operation count too: "
            "`.findFirst().orElse(\"\")` are two calls."
        ),
        SIX,
        "call_after_terminal",
    ),
    (
        LAMBDA_005,
        0,
        (
            "The calls before the source, `catalog.owner().items()`, "
            "are not counted; the finding is at the first token of "
            "the receiver, `catalog`."
        ),
        "calls_before_source_not_counted",
        "calls_before_source",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A receiver that starts with `this` is reported at the "
            "`this`."
        ),
        SIX,
        "this_receiver",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A chain that is assigned, `List<String> names = "
            "values.stream()...`, is reported at `values`, not at the "
            "type or the name."
        ),
        SIX,
        "assigned_chain",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A chain that is the argument of a call, `consume("
            "values.stream()...)`, is reported at its own first token."
        ),
        SIX,
        "argument_chain",
    ),
    (
        LAMBDA_005,
        0,
        (
            "Once per fault: two chains over the limit on one line are "
            "two findings."
        ),
        SIX,
        "two_chains_one_line",
    ),
    (
        LAMBDA_005,
        0,
        (
            "`stream(10)`, a call with an argument, is not a source "
            "and is not judged."
        ),
        "stream_with_argument",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`parallelStream(4)`, a call with an argument, is not a "
            "source."
        ),
        "parallel_stream_with_argument",
        "parallel_seven_calls",
    ),
    (
        LAMBDA_005,
        0,
        (
            "`streams()` and `upstream()` are not sources: only the "
            "names `stream` and `parallelStream` are."
        ),
        "similar_names",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A chain that starts at another call, `Stream.iterate`, "
            "`IntStream.range`, `Stream.concat` or `Optional.of`, is "
            "not judged."
        ),
        "other_sources",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A chain that starts at a variable of type `Stream` is "
            "not judged: it starts at no source call."
        ),
        "stream_variable_chain",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        "A long chain that has nothing to do with a stream passes.",
        "long_plain_chain",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A pipeline split over two statements by a variable is "
            "two chains: the one that starts at the variable is not "
            "judged, and the first is short."
        ),
        "split_in_variable",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "The calls inside the arguments of a chain are not "
            "counted in it: 6 calls whose arguments hold many more "
            "pass."
        ),
        "calls_in_arguments_not_counted",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A lambda starts a chain of its own: an outer chain and a "
            "chain in a lambda, each within the limit, pass although "
            "they are over it added together."
        ),
        "nested_chains_each_short",
        "lambda_long_chain",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A chain inside an expression lambda is judged on its own: "
            "over the limit it fails, at its own first token, and the "
            "short outer chain does not."
        ),
        SIX,
        "lambda_long_chain",
    ),
    (
        LAMBDA_005,
        0,
        "A chain in the body of a block lambda is judged on its own.",
        SIX,
        "lambda_block_chain",
    ),
    (
        LAMBDA_005,
        0,
        (
            "An outer chain over the limit with a short chain in a "
            "lambda is one finding, at the outer chain."
        ),
        SIX,
        "long_chain_short_lambda",
    ),
    (
        LAMBDA_005,
        0,
        (
            "An outer chain and a chain in its lambda that are both "
            "over the limit are two findings, in the order of their "
            "positions."
        ),
        SIX,
        "both_long",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A call inside an argument starts a chain of its own: a "
            "long chain among the arguments of `Stream.concat(...)`, "
            "which is not a source, is reported at its own first "
            "token."
        ),
        SIX,
        "chain_in_argument",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A long chain in the argument of the source call, "
            "`Stream.of(values.stream()...)`, is reported at its own "
            "first token, and the outer chain, short, is not."
        ),
        SIX,
        "chain_in_source_argument",
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` must be a JDK name: with no import it is not "
            "one, and a chain from `Stream.of(...)` is not judged."
        ),
        "stream_not_imported",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` must be a JDK name: a type of that name "
            "declared in the file is not."
        ),
        "stream_declared_here",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` must be a JDK name: one imported from another "
            "package is not."
        ),
        "stream_other_package",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` must be a JDK name: a wildcard import does not "
            "make it one."
        ),
        "stream_wildcard_import",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` written fully qualified with another package, "
            "`com.example.util.Stream.of(...)`, is not a JDK name."
        ),
        "stream_qualified_other",
        STREAM_OF_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Stream` written fully qualified, `java.util.stream."
            "Stream.of(...)`, is a JDK name: it is judged, at the "
            "`java`."
        ),
        "stream_of_six_calls",
        "stream_fully_qualified",
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays` must be a JDK name: with no import it is not "
            "one."
        ),
        "arrays_not_imported",
        ARRAYS_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays` must be a JDK name: a type of that name "
            "declared in the file is not."
        ),
        "arrays_declared_here",
        ARRAYS_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays` must be a JDK name: one imported from another "
            "package is not."
        ),
        "arrays_other_package",
        ARRAYS_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays` must be a JDK name: a wildcard import, "
            "`java.util.*`, does not make it one."
        ),
        "arrays_wildcard_import",
        ARRAYS_SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "`Arrays` written fully qualified, `java.util.Arrays."
            "stream(...)`, is a JDK name: it is judged, at the `java`."
        ),
        ARRAYS_SIX,
        "arrays_fully_qualified",
    ),
    (
        LAMBDA_005,
        0,
        (
            "A call of `stream()` with no receiver is a source too, "
            "reported at the `stream`."
        ),
        SIX,
        "unqualified_stream",
    ),
    (
        LAMBDA_005,
        0,
        "A file of kind application is judged.",
        SIX,
        "application_kind",
    ),
    (
        LAMBDA_005,
        0,
        "A test is not judged.",
        "test_not_judged",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        SEVEN,
    ),
    (
        LAMBDA_005,
        0,
        (
            "A bracketed chain that is the receiver of another call, "
            "`(values.stream()...).size()`, with 7 calls after the "
            "source inside the brackets, is one finding, at the first "
            "token of the receiver of `stream()`, `values`."
        ),
        SIX,
        "bracketed_chain_receiver",
    ),
]
