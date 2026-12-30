# python-kind: library
"""The clauses of IDIOM-009, one for each statement.

A local variable declared and initialised with `new ArrayList<>()` or
`new LinkedList<>()` as one statement, followed at once by an enhanced
`for` loop whose body is only `name.add(expression)` or one `if` around
it, is a finding at the `for` keyword of the loop, once for each loop.
The rule is judged in files of kind application and library only.

Jon's answers to the readings (Q158): the `if` has no `else`, so an
`if` with an `else` around the add is not judged; and `new
ArrayList<String>()` or `new LinkedList<String>()` with the type
argument written out and no constructor argument is judged like the
diamond (TYPE-003 reports it on its own).
"""

__all__ = ["CLAUSES"]

IDIOM_009 = "IDIOM-009"
STREAM = "stream_used"
LIST_LOOP = "list_loop"

FILTERING_LOOP = "filtering_loop"

CLAUSES = [
    (
        IDIOM_009,
        0,
        (
            "A stream passes; a list declared with `new ArrayList<>()` "
            "and filled by an enhanced `for` that only adds fails, at "
            "the `for` keyword."
        ),
        STREAM,
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "`new LinkedList<>()` is judged like `new ArrayList<>()`.",
        STREAM,
        "linked_list_loop",
    ),
    (
        IDIOM_009,
        0,
        (
            "The body may be one `if` around the `add`, a filter: the "
            "finding is at the `for`."
        ),
        STREAM,
        FILTERING_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "A body with no braces is the body too.",
        STREAM,
        "braceless_body",
    ),
    (
        IDIOM_009,
        0,
        "An `if` with no braces around the `add` is the `if` too.",
        STREAM,
        "braceless_if",
    ),
    (
        IDIOM_009,
        0,
        "Only those two collections: a `HashSet` is not judged.",
        "other_collection",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "`new ArrayList<String>()`, with the type argument written "
            "out and no constructor argument, is judged like the "
            "diamond."
        ),
        STREAM,
        "explicit_array_list",
    ),
    (
        IDIOM_009,
        0,
        (
            "`new LinkedList<String>()`, with the type argument "
            "written out and no constructor argument, is judged like "
            "the diamond."
        ),
        STREAM,
        "explicit_linked_list",
    ),
    (
        IDIOM_009,
        0,
        (
            "The initialiser is `new ArrayList<>()` with no argument: "
            "`new ArrayList<>(seed)` starts with elements and is not "
            "judged."
        ),
        "constructor_with_argument",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "Declared and initialised as one statement: a declaration "
            "followed by a separate assignment is not judged."
        ),
        "declared_then_assigned",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "Followed at once by the loop: another statement between "
            "the declaration and the loop is not judged."
        ),
        "statement_between",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "The loop is an enhanced `for`: a plain `for` is not judged.",
        "plain_for_loop",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The body is only the `add`: a body with another "
            "statement is not judged."
        ),
        "extra_statement_in_body",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "The `add` is to the declared variable: another list is not judged.",
        "adds_to_other_list",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The call is `name.add(expression)`: `addAll` is not "
            "judged."
        ),
        "other_method_call",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The call has one argument: `add(0, item)`, with an "
            "index, is not judged."
        ),
        "add_with_index",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "One `if` around the `add`: two nested `if` statements are "
            "not judged."
        ),
        "two_ifs_nested",
        FILTERING_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The `if` has no `else`: an `if` with an `else` around "
            "the `add` is not judged."
        ),
        "if_with_else",
        FILTERING_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The `if` holds only the `add`: an `if` with another "
            "statement is not judged."
        ),
        "if_with_extra_statement",
        FILTERING_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "Once for each loop: two such loops are two findings, each "
            "at its own `for`."
        ),
        STREAM,
        "two_loops",
    ),
    (
        IDIOM_009,
        0,
        (
            "Brackets round the name do not hide it: `(names).add(item);` "
            "is the `add` of the declared variable."
        ),
        STREAM,
        "bracketed_receiver",
    ),
    (
        IDIOM_009,
        0,
        (
            "The `add` is on the declared variable: `this.add(item);` "
            "is a call on the object, and is not judged."
        ),
        "this_add_call",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The declaration must be a list: an `int` followed by the "
            "loop passes."
        ),
        "declaration_not_a_list",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "A body of `count++;` is not an `add`.",
        "increment_body",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "A body of `total += item;` is not an `add`.",
        "compound_assignment_body",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "A body of `names.add(item).toString();` is not only the "
            "`add`: its value is used."
        ),
        "chained_call_body",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "A call with explicit method type arguments, "
            "`names.<String>add(item);`, is not judged."
        ),
        "explicit_method_type_arguments",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "The declaration and the loop are next to each other in a "
            "colon `case`: the loop is judged, at its `for`."
        ),
        STREAM,
        "colon_case",
    ),
    (
        IDIOM_009,
        0,
        (
            "The declaration and the loop are next to each other in "
            "the block of an arrow `case`: the loop is judged too."
        ),
        STREAM,
        "arrow_case_block",
    ),
    (
        IDIOM_009,
        0,
        (
            "A declaration in one arrow `case` and the loop in the "
            "next one are not next to each other, and are not judged."
        ),
        "cases_apart",
        "arrow_case_block",
    ),
    (
        IDIOM_009,
        0,
        (
            "One statement that declares two lists is not the form: a "
            "loop that follows and adds to the first is not judged."
        ),
        "two_declarators",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "`new ArrayList<String>.Inner<>()` creates another class, "
            "and is not judged."
        ),
        "inner_class_creation",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        "A file of kind application is judged.",
        STREAM,
        "application_kind",
    ),
    (
        IDIOM_009,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        LIST_LOOP,
    ),
    (
        IDIOM_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        LIST_LOOP,
    ),
]
