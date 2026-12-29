# python-kind: library
"""The clauses of IDIOM-010, one for each statement.

A `for` loop of the form `for (int i = 0; i < a.length; i++)` or
`i < list.size()`, whose body uses `i` only to read `a[i]` or
`list.get(i)`, and uses `a` or `list` only so, is a finding. The
standard has no row for IDIOM-010 in "How findings are reported", so
the default holds: the finding is at the first token of the statement,
the `for` keyword, once for each loop. Jon's answer to the reading
(Q158): the body must read at least one element, so a loop whose body
never uses the index is not judged.
"""

__all__ = ["CLAUSES"]

IDIOM_010 = "IDIOM-010"
ENHANCED = "enhanced_for"
ARRAY_LOOP = "array_loop"

LIST_LOOP = "list_loop"

CLAUSES = [
    (
        IDIOM_010,
        0,
        (
            "An enhanced `for` passes; `for (int index = 0; index < "
            "values.length; index++)` whose body only reads "
            "`values[index]` fails, at the `for` keyword."
        ),
        ENHANCED,
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The list form, `index < values.size()` with "
            "`values.get(index)`, fails too."
        ),
        ENHANCED,
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The loop starts at 0: a loop that starts at 1 is not judged.",
        "start_not_zero",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The condition is `<`, at the limit: `<=` is not the "
            "form."
        ),
        "less_or_equal_bound",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The bound is `a.length` itself: `a.length - 1` is not "
            "the form."
        ),
        "bound_not_length",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The step is `i++`: a step of 2 is not the form.",
        "step_not_one",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "A loop that counts down is not the form.",
        "counts_down",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The index is used only to read the element: a body that "
            "also adds the index to a sum is not judged."
        ),
        "index_used_otherwise",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "A read of another element, `values[index + 1]`, uses the "
            "index otherwise, and is not judged."
        ),
        "neighbour_element",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The body reads at least one element: a loop whose body "
            "never uses the index is not judged."
        ),
        "index_not_used",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The index only reads: a write, `values[index] = 0`, is "
            "not judged."
        ),
        "array_written",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The index only reads: `values.set(index, 0)` is not "
            "judged."
        ),
        "list_set",
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The array is used only so: a body that also reads "
            "`values.length` is not judged."
        ),
        "array_used_otherwise",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The list is used only so: a body that also calls "
            "`values.size()` is not judged."
        ),
        "list_used_otherwise",
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The element is read once or more: a body that reads "
            "`values[index]` twice is judged."
        ),
        ENHANCED,
        "element_read_twice",
    ),
    (
        IDIOM_010,
        0,
        (
            "The body reads the array of the condition: a read of "
            "another array with the index is not judged."
        ),
        "reads_other_array",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The body reads the list of the condition: a read of "
            "another list with the index is not judged."
        ),
        "reads_other_list",
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "Once for each loop: two such loops are two findings, "
            "each at its own `for`."
        ),
        ENHANCED,
        "two_loops",
    ),
    (
        IDIOM_010,
        0,
        (
            "Brackets round the index in the condition, `(index) < "
            "values.length`, do not hide the form: the loop fails, at "
            "the `for`."
        ),
        ENHANCED,
        "bracketed_condition",
    ),
    (
        IDIOM_010,
        0,
        (
            "The bound is `list.size()`: a call with explicit method "
            "type arguments, `values.<String>size()`, is not judged."
        ),
        "method_type_arguments_bound",
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The update is only `i++`: a second update, `index++, "
            "other++`, is not the form."
        ),
        "two_updates",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The update is `i++`: `++index` is not the form.",
        "prefix_update",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The update is `i++`: `index--` is not the form.",
        "decrement_update",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The update is of the index: `other++` is not the form.",
        "other_variable_update",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The index is an `int`: a `long` index is not the form.",
        "long_index",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The loop declares its index: `for (index = 0; ...)` with "
            "an assignment is not the form."
        ),
        "assignment_init",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "A loop with no initialiser, `for (; ...)`, is not the form.",
        "no_init",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The loop declares one variable: `int index = 0, limit = "
            "5` is not the form."
        ),
        "two_variables_init",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The bound is `a.length`: `values.count` is not the form.",
        "bound_is_field",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The condition is `i < a.length`: `i != a.length` is not the form.",
        "not_equal_condition",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The condition is only `i < a.length`: `index < "
            "values.length < limit` is not the form."
        ),
        "chained_comparison",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The condition tests the index: `other < values.length` "
            "is not the form."
        ),
        "condition_on_other_variable",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The bound is `list.size()` with no argument: "
            "`values.size(1)` is not the form."
        ),
        "size_with_argument",
        LIST_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "The bound is `a.length`: an element, `values[0]`, is not "
            "the form."
        ),
        "array_element_bound",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The element is only read: `++values[index];` writes it.",
        "prefix_increment_element",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "The element is only read: `values[index]++;` writes it.",
        "postfix_increment_element",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        (
            "A read in an operand with a sign, `total += "
            "-values[index];`, is a read: the loop fails."
        ),
        ENHANCED,
        "negated_element_read",
    ),
    (
        IDIOM_010,
        0,
        (
            "The array is used only so: a body that passes the array "
            "to a call, `emit(values, other[index]);`, is not judged."
        ),
        "array_passed_to_call",
        ARRAY_LOOP,
    ),
    (
        IDIOM_010,
        0,
        "A file of kind application is judged.",
        ENHANCED,
        "application_kind",
    ),
    (
        IDIOM_010,
        0,
        "A file of kind test is judged.",
        ENHANCED,
        "test_kind",
    ),
    (
        IDIOM_010,
        0,
        "A file with no valid kind line is judged too.",
        ENHANCED,
        "no_kind_line",
    ),
    (
        IDIOM_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        ARRAY_LOOP,
    ),
]
