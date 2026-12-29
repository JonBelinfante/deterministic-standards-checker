# python-kind: library
"""The clauses of NUM-001, one for each statement.

A numeric literal whose value is not -1, 0, 1 or 2 appears only in the
places the text lists. A finding is at the literal, once for each
offending literal, so two on one line are two findings. The rule is
judged in files of kind application and library only. Every other
literal in a sample is -1, 0, 1 or 2, or sits in an allowed place.

Jon's answers to the readings (Q148, Q149): a unary minus is part of
the value, and the finding is at the `-`; `2.0` and `0.0` have the
values 2 and 0; an argument of an enum constant, an array subscript
and a `case` label are allowed only when the literal is the whole of
it; and the default value of an element of an annotation type is not
in an annotation, so it is judged. A negative literal is allowed in
the same places as any other (Jon, Q154). A method body inside an
initialiser, such as a method of an anonymous class, is judged as a
method, not as part of the initialiser.
"""

__all__ = ["CLAUSES"]

NUM_001 = "NUM-001"
ALLOWED = "allowed_values"
MAGIC = "magic_in_method"

STATIC_FINAL_FIELD = "static_final_field"
FINAL_LOCAL = "final_local"

CLAUSES = [
    (
        NUM_001,
        0,
        (
            "The values -1, 0, 1 and 2 pass anywhere; 3 in a method "
            "body fails, at the literal."
        ),
        ALLOWED,
        MAGIC,
    ),
    (
        NUM_001,
        0,
        (
            "A `long` literal is judged by its value: `2L` passes, "
            "`3L` fails."
        ),
        ALLOWED,
        "long_literal_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A floating-point literal is a numeric literal: `1.5` in a "
            "method body fails."
        ),
        ALLOWED,
        "float_literal_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A floating-point literal is judged by its value: `2.0` and "
            "`0.0` pass."
        ),
        "allowed_floats",
        "float_literal_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A unary minus is part of the value: `-1` passes, `-2` "
            "fails, at the `-`."
        ),
        ALLOWED,
        "negative_two_judged",
    ),
    (
        NUM_001,
        0,
        "A negative literal such as `-7` fails at the `-`.",
        ALLOWED,
        "negative_seven_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A binary minus is not a sign: in `value - 7` the finding "
            "is at the 7."
        ),
        ALLOWED,
        "binary_minus_not_sign",
    ),
    (
        NUM_001,
        0,
        (
            "A negative fraction in a method fails, at the `-`: "
            "`use(-1.5)`."
        ),
        "allowed_floats",
        "negative_fraction_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A negative literal in the initialiser of a `static final` "
            "field passes: `LOWEST = -40`."
        ),
        "negative_static_final",
        "negative_seven_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A negative literal that is the whole subscript passes: "
            "`values[-5]`."
        ),
        "negative_subscript",
        "subscript_expression_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A negative literal that is the whole `case` label passes: "
            "`case -5:`."
        ),
        "negative_case_label",
        "case_label_expression_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A negative literal as a direct operand of `&` passes: "
            "`value & -5`; as an operand of `*` it fails."
        ),
        "negative_bit_operand",
        "negative_two_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A method of an anonymous class inside the initialiser of a "
            "`static final` field is judged as a method: the 7 in "
            "`use(7)` fails."
        ),
        STATIC_FINAL_FIELD,
        "anonymous_class_in_constant",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in the initialiser of a `static final` field "
            "passes, also inside a call there; in a `static` field that "
            "is not `final` it fails."
        ),
        STATIC_FINAL_FIELD,
        "static_field_not_final",
    ),
    (
        NUM_001,
        0,
        (
            "Only the initialiser counts: a `static final` field "
            "assigned in a static block is judged there."
        ),
        STATIC_FINAL_FIELD,
        "static_block_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in the initialiser of a `final` local variable "
            "passes; in a local that is not `final` it fails."
        ),
        FINAL_LOCAL,
        "local_not_final",
    ),
    (
        NUM_001,
        0,
        (
            "Only the initialiser counts: a `final` local assigned "
            "after its declaration is judged there."
        ),
        FINAL_LOCAL,
        "final_local_assigned_later",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in the header of a loop is judged: the bound of "
            "a `for` is not an initialiser."
        ),
        FINAL_LOCAL,
        "loop_bound_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal as an argument of an enum constant passes; one "
            "in a method of the enum fails."
        ),
        "enum_constant_argument",
        "enum_method_judged",
    ),
    (
        NUM_001,
        0,
        (
            "Only a literal that is the whole argument of an enum "
            "constant passes: the 7 in `LOW(scale(7))` fails."
        ),
        "enum_constant_argument",
        "enum_argument_expression_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in an annotation passes, on a method and on a "
            "parameter."
        ),
        "annotation_value",
        MAGIC,
    ),
    (
        NUM_001,
        0,
        (
            "The default value of an element of an annotation type is "
            "not in an annotation, and fails."
        ),
        "annotation_value",
        "annotation_default_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal as an array subscript passes; an array "
            "dimension (`new byte[13]`) is not a subscript, and fails "
            "in a method."
        ),
        "array_subscript",
        "array_dimension",
    ),
    (
        NUM_001,
        0,
        (
            "Only a literal that is the whole subscript passes: the 7 "
            "in `values[index + 7]` fails."
        ),
        "array_subscript",
        "subscript_expression_judged",
    ),
    (
        NUM_001,
        0,
        (
            "An array dimension is judged like any other literal, so in "
            "the initialiser of a `static final` field it passes."
        ),
        "array_dimension_in_constant",
        "array_dimension",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in the initialiser of an instance field passes, "
            "`final` or not; one assigned to the field in a constructor "
            "fails."
        ),
        "instance_field",
        "constructor_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in the initialiser of a field of an interface "
            "passes; one in a default method of the interface fails."
        ),
        "interface_field",
        "interface_method_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A field of an interface declared `static` passes; a "
            "`static` field of a class nested in an interface is not a "
            "field of the interface, and fails when it is not `final`."
        ),
        "interface_static_field",
        "interface_nested_class_field",
    ),
    (
        NUM_001,
        0,
        (
            "A literal as a `case` label passes, each constant of a "
            "label that lists several included; the result of a `case` "
            "is not a label, and fails."
        ),
        "case_label",
        "case_result_judged",
    ),
    (
        NUM_001,
        0,
        (
            "Only a literal that is the whole `case` label passes: the "
            "7 in `case 7 + 1` fails."
        ),
        "case_label",
        "case_label_expression_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A hexadecimal or binary literal passes, with an `L` "
            "suffix too; an octal literal is neither, and fails."
        ),
        "hex_and_binary",
        "octal_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal as a direct operand of `&`, `|`, `^`, `<<`, "
            "`>>` or `>>>` passes, on either side; an operand of `*` "
            "or `+` fails."
        ),
        "bit_operators",
        "arithmetic_operands",
    ),
    (
        NUM_001,
        0,
        (
            "Only a direct operand passes: literals inside a "
            "parenthesised sum that is the operand of `&` fail."
        ),
        "bit_operators",
        "not_direct_operand",
    ),
    (
        NUM_001,
        0,
        (
            "A literal as the operand of `&=`, `|=`, `^=`, `<<=`, "
            "`>>=` or `>>>=` passes; the operand of `+=` fails."
        ),
        "bit_assignments",
        "compound_arithmetic_judged",
    ),
    (
        NUM_001,
        0,
        (
            "A literal in a table of rows is judged like any other: in "
            "`codes[17] = new Code(0xfffffee, 28)` only the 28 fails; "
            "with the 28 named, the row passes."
        ),
        "table_row_named",
        "table_of_rows",
    ),
    (
        NUM_001,
        0,
        (
            "Digits in a comment, a character literal or a string "
            "literal are not numeric literals."
        ),
        "not_numeric_literals",
        MAGIC,
    ),
    (
        NUM_001,
        0,
        (
            "Once per fault: two literals in one expression give two "
            "findings."
        ),
        ALLOWED,
        "arithmetic_operands",
    ),
    (
        NUM_001,
        0,
        "A file of kind application is judged.",
        ALLOWED,
        "application_kind_judged",
    ),
    (
        NUM_001,
        0,
        "A test is not judged.",
        "test_not_judged",
        MAGIC,
    ),
    (
        NUM_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MAGIC,
    ),
    (
        NUM_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        MAGIC,
    ),
]
