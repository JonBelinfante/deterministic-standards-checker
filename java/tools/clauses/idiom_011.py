# python-kind: library
"""The clauses of IDIOM-011, one for each statement.

A `+=` statement in the body of a `for`, enhanced `for`, `while` or `do`
loop, whose target is a simple name or `this.name` that is declared
outside the innermost such loop, and every declaration of which in the
file has the type `String`, is a finding. A lambda body or a class body
is a boundary. The finding is at the first token of the statement (the
standard's row for IDIOM-011: the `this` of `this.text += part;`), once
for each statement, by the default of one finding for each fault. The
rule is judged in files of kind application and library only, as the
Profiles column says (A, L).

Read from the text and from the precedent of FLOW-011 and API-010: a
name with no declaration in the file is not judged, and a name that is
declared with another type in some place is not judged, because not every
declaration of it has the type `String`. A target that is a longer name
(`holder.text`) is not a simple name. Only a `+=` statement is judged,
so `text = text + part;` and a `+=` used as an expression,
`emit(text += part);`, are not. A `+=` in the update part of a `for`
header is not in the body, and is sampled as a pass. The variable of an
enhanced `for` is declared by the loop, not outside it, and is sampled
as a pass. A target is the declaration it names: a local declared in
the loop that shadows a field passes, and `this.text` names the field.

Open points, raised as readings and not sampled: a variable declared in
the initialiser of a `for`; a name declared with `var` (FLOW-011 holds
that it is not judged), and an untyped lambda parameter of the same
name; a `+=` that is the body of a `case ... ->` of a `switch`
statement in a loop; a bracketed target, `(text) += part;` (FLOW-011
holds that a bracketed operand is not a simple name); and what "the type
`String`" means for `java.lang.String` written in full or a `String`
that the file declares itself (the standard's JDK name definition does
not name this rule).
"""

__all__ = ["CLAUSES"]

IDIOM_011 = "IDIOM-011"
BUILDER = "builder_append"
FOR_LOOP = "for_loop"

CLAUSES = [
    (
        IDIOM_011,
        0,
        (
            "A `+=` on a `String` local declared before a `for` loop, "
            "in its body, fails, at the first token of the statement; "
            "appending to a `StringBuilder` passes."
        ),
        BUILDER,
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        "The loop may be an enhanced `for`.",
        BUILDER,
        "enhanced_for",
    ),
    (
        IDIOM_011,
        0,
        "The loop may be a `while`.",
        BUILDER,
        "while_loop",
    ),
    (
        IDIOM_011,
        0,
        "The loop may be a `do`.",
        BUILDER,
        "do_loop",
    ),
    (
        IDIOM_011,
        0,
        (
            "The `+=` is in the body of a loop: one before a loop and "
            "one after it, with none inside, pass."
        ),
        "outside_loop",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "The body is not the update part: a `+=` in the update "
            "of a `for` header passes."
        ),
        "for_update",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A `+=` statement is judged: `+=` as an operand inside a "
            "call, `emit(text += part);`, is not a `+=` statement."
        ),
        "inside_expression",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        "Only `+=` is judged: `text = text + part;` in a loop is not.",
        "concatenation_assignment",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "Once for each statement: two `+=` statements in one loop "
            "are two findings, each at its own first token."
        ),
        BUILDER,
        "two_statements",
    ),
    (
        IDIOM_011,
        0,
        (
            "Once for each statement: one `+=` in a loop inside a "
            "loop is one finding, not one for each loop."
        ),
        BUILDER,
        "nested_loops_once",
    ),
    (
        IDIOM_011,
        0,
        (
            "A loop body that is not a block is the body: the finding "
            "is at the statement."
        ),
        BUILDER,
        "unbraced_body",
    ),
    (
        IDIOM_011,
        0,
        "A `+=` nested in an `if` in the body of the loop is in the body.",
        BUILDER,
        "nested_in_if",
    ),
    (
        IDIOM_011,
        0,
        "The target may be a simple name that is a field: it fails.",
        BUILDER,
        "field_target",
    ),
    (
        IDIOM_011,
        0,
        "The target may be `this.name`: it fails, at the `this`.",
        BUILDER,
        "this_target",
    ),
    (
        IDIOM_011,
        0,
        "The target may be a simple name that is a parameter.",
        BUILDER,
        "parameter_target",
    ),
    (
        IDIOM_011,
        0,
        (
            "The target is a simple name or `this.name`: `holder.text` "
            "is not, though `text` is a `String` field of the file."
        ),
        "qualified_target",
        "field_target",
    ),
    (
        IDIOM_011,
        0,
        (
            "The target is declared outside the loop: a `String` "
            "declared in the body of the loop passes."
        ),
        "declared_in_loop",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A variable that the enhanced `for` itself declares is "
            "declared in the loop, not outside it: `part += \"x\";` "
            "passes."
        ),
        "loop_variable",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "The target is the declaration it names: a local declared "
            "in the loop that shadows a field passes, and `this.text` "
            "names the field and fails, at the `this`."
        ),
        "shadowed_field",
        "this_shadowed_field",
    ),
    (
        IDIOM_011,
        0,
        (
            "Outside the innermost loop: a `String` declared in the "
            "body of the outer loop and extended in the inner loop "
            "fails."
        ),
        "declared_in_inner_loop",
        "declared_between_loops",
    ),
    (
        IDIOM_011,
        0,
        (
            "Outside the innermost loop only: a `String` declared in "
            "the body of the outer loop and extended in that body, "
            "after the inner loop, passes."
        ),
        "declared_in_outer_loop",
        "declared_between_loops",
    ),
    (
        IDIOM_011,
        0,
        "The target has the type `String`: an `int` passes.",
        "int_target",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "Every declaration of the name in the file has the type "
            "`String`: a name that is an `int` in another method "
            "passes, and one that is a `String` in both methods fails, "
            "once for each statement."
        ),
        "mixed_declarations",
        "two_string_declarations",
    ),
    (
        IDIOM_011,
        0,
        (
            "The name is declared in the file: a name with no "
            "declaration in the file passes."
        ),
        "undeclared_target",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "The second name of one declaration, `String first = \"\", "
            "second = \"\";`, is a `String` declaration too."
        ),
        BUILDER,
        "two_declarators",
    ),
    (
        IDIOM_011,
        0,
        (
            "A lambda body is a boundary: a `+=` in a lambda in the "
            "body of a loop passes."
        ),
        "lambda_boundary",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A class body is a boundary: a `+=` in a method of an "
            "anonymous class in the body of a loop passes."
        ),
        "class_boundary",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        "A loop inside a lambda body is judged.",
        "lambda_boundary",
        "loop_in_lambda",
    ),
    (
        IDIOM_011,
        0,
        "A loop inside a method of a class body is judged.",
        "class_boundary",
        "loop_in_class",
    ),
    (
        IDIOM_011,
        0,
        "A file of kind application is judged.",
        BUILDER,
        "application_kind",
    ),
    (
        IDIOM_011,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "The type `String` may be written in full: a local declared "
            "`java.lang.String text = \"\";` is a `String` and fails."
        ),
        BUILDER,
        "java_lang_string",
    ),
    (
        IDIOM_011,
        0,
        (
            "The target is a simple name or `this.name`: an array "
            "element, `parts[0] += part;`, is not."
        ),
        "array_element_target",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "The target is a simple name or `this.name`: a field of a "
            "call result, `next().text += part;`, is not, though "
            "`text` is a `String` field of the file."
        ),
        "call_target",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A variable declared in the header of a `for` is declared "
            "by the loop, not outside it, though another `String` of "
            "the same name is declared elsewhere in the file."
        ),
        "for_header_variable",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A name declared in a `switch` case inside the loop is "
            "declared in the loop, though another `String` of the "
            "same name is declared outside it."
        ),
        "switch_case_declaration",
        FOR_LOOP,
    ),
    (
        IDIOM_011,
        0,
        (
            "A pattern variable of the condition of a `while`, "
            "`o instanceof String text`, is declared by the loop; a "
            "pattern of another name, `o instanceof Integer n`, does "
            "not hide a `String` declared outside the loop, which "
            "fails."
        ),
        "pattern_variable",
        "other_pattern",
    ),
    (
        IDIOM_011,
        0,
        (
            "The body of an enhanced `for` may be the statement itself, "
            "with no braces: it fails, at the target, on the line of "
            "the `for`."
        ),
        BUILDER,
        "enhanced_for_unbraced",
    ),
    (
        IDIOM_011,
        0,
        (
            "A `+=` in the block of a `try` with a `finally` is in the "
            "body of the loop, whether the `try` is the body itself or "
            "stands in the block of the loop."
        ),
        BUILDER,
        "in_try_finally",
    ),
    (
        IDIOM_011,
        0,
        (
            "A `+=` in the block of a `try` whose resource is an "
            "existing variable, `try (lock)`, is in the body of the "
            "loop."
        ),
        BUILDER,
        "in_try_existing",
    ),
    (
        IDIOM_011,
        0,
        (
            "A pattern variable that an `if (!(value instanceof String "
            "text)) { continue; }` brings into scope for the rest of "
            "the body is declared in the loop, though a `String` field "
            "of the same name is declared outside it."
        ),
        "pattern_after_continue",
        "other_pattern",
    ),
]
