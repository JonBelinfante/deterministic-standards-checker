# python-kind: library
"""The clauses of FLOW-011, one for each statement.

`==` and `!=` do not compare two boxed values. Both operands are simple
names (or `this.name`), and every declaration of each of them in the
file has the type `Integer`, `Long`, `Short`, `Byte`, `Character`,
`Boolean`, `Float` or `Double`, as a JDK name (the definition of a JDK
name in the standard: `java.lang` and not shadowed in the file, or
written fully qualified). A comparison with `null`, a literal or a
primitive is not judged, nor is an operand that is a call. A finding is
at the first token of the comparison (the position table of the
standard), once for each comparison. A name with no declaration in the
file is not judged: the standard says the rule judges declared names
only. A name declared with `var` is not judged (Jon), and no sample
depends on it; the sample file named `var_declarations` holds a type
variable and not `var`. A parenthesised operand, `(a) == b`, is not a
simple name and is not judged (Jon). The `!(a == b)` form is judged at
the `a`.
"""

__all__ = ["CLAUSES"]

FLOW_011 = "FLOW-011"
CLEAN = "equals_and_unboxing"
BOXED = "integer_parameters"

CLAUSES = [
    (
        FLOW_011,
        0,
        (
            "`==` between two simple names declared `Integer` fails, "
            "at the first token of the comparison; `equals`, "
            "`Objects.equals` and unboxing pass."
        ),
        CLEAN,
        BOXED,
    ),
    (
        FLOW_011,
        0,
        "`!=` between two boxed names fails too.",
        CLEAN,
        "integer_not_equal",
    ),
    (
        FLOW_011,
        0,
        (
            "Each of `Integer`, `Long`, `Short`, `Byte`, `Character`, "
            "`Boolean`, `Float` and `Double` is a boxed type."
        ),
        CLEAN,
        "each_boxed_type",
    ),
    (
        FLOW_011,
        0,
        (
            "An operand written `this.name` is a simple name: the "
            "comparison fails, at the `this`."
        ),
        CLEAN,
        "boxed_fields_this",
    ),
    (
        FLOW_011,
        0,
        "A boxed field compared with another by its simple name fails.",
        CLEAN,
        "boxed_fields",
    ),
    (
        FLOW_011,
        0,
        "Two boxed local variables compared fail.",
        CLEAN,
        "boxed_locals",
    ),
    (
        FLOW_011,
        0,
        "A type written fully qualified, `java.lang.Integer`, counts.",
        CLEAN,
        "fully_qualified_type",
    ),
    (
        FLOW_011,
        0,
        (
            "A name declared more than once in the file, every time "
            "with a boxed type, is judged."
        ),
        CLEAN,
        "name_declared_twice_boxed",
    ),
    (
        FLOW_011,
        0,
        (
            "The position is the first token of the comparison, "
            "after another operand: `ready && a == b` is at the `a`."
        ),
        CLEAN,
        "after_another_operand",
    ),
    (
        FLOW_011,
        0,
        (
            "Once per fault: two comparisons on one line are two "
            "findings."
        ),
        CLEAN,
        "two_comparisons_on_a_line",
    ),
    (
        FLOW_011,
        0,
        (
            "A comparison inside `!( ... )` is judged, at the first "
            "token of the comparison and not at the `!`."
        ),
        CLEAN,
        "negated_comparison",
    ),
    (
        FLOW_011,
        0,
        "A comparison with `null` is not judged.",
        "with_null",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        "A comparison with a literal is not judged.",
        "with_literal",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        "A comparison with a primitive is not judged.",
        "with_primitive",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        "An operand that is a call is not judged.",
        "with_call_operand",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A name that is also declared with a primitive type "
            "elsewhere in the file is not judged: not every "
            "declaration has a boxed type."
        ),
        "same_name_also_primitive",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A name with no declaration in the file is not judged: "
            "the rule judges declared names only."
        ),
        "undeclared_names",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "`Integer` must be a JDK name: a type of that name "
            "declared in the file is not."
        ),
        "declared_own_integer",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "`Integer` must be a JDK name: a type of that name "
            "imported from another package is not."
        ),
        "imported_own_integer",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A name declared with a type variable, `<T> ... (T a, T "
            "b)`, does not have a boxed type: not judged."
        ),
        "var_declarations",
        "boxed_locals",
    ),
    (
        FLOW_011,
        0,
        (
            "An array of a boxed type is not a boxed type, and an "
            "array element is not a simple name: not judged."
        ),
        "arrays_not_boxed_names",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "An operand that is a qualified name other than "
            "`this.name`, `other.value`, is not judged."
        ),
        "qualified_operand",
        "boxed_fields_this",
    ),
    (
        FLOW_011,
        0,
        "Only `==` and `!=` are judged: `<` and `>=` pass.",
        "ordering_comparison",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A type that is not boxed, `String`, `Object`, `Number` "
            "or a generic collection, is not judged."
        ),
        "non_boxed_types",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A comparison with one operand that is not boxed is not "
            "judged: both operands must be."
        ),
        "one_side_not_boxed",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        "A file of kind application is judged.",
        CLEAN,
        "application_kind",
    ),
    (
        FLOW_011,
        0,
        "A file of kind test is judged.",
        CLEAN,
        "test_kind",
    ),
    (
        FLOW_011,
        0,
        "A file with no valid kind line is judged too.",
        CLEAN,
        "no_kind_line",
    ),
    (
        FLOW_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A parenthesised operand, `(a) == b` or `a == (b)`, is not "
            "a simple name: the comparison is not judged."
        ),
        "parenthesised_operand_unjudged",
        BOXED,
    ),
    (
        FLOW_011,
        0,
        (
            "A comparison in its own parentheses on the right of "
            "`&&`, `ready && (a == b)`, is judged, at the first token "
            "of the comparison and not at the bracket."
        ),
        CLEAN,
        "parenthesised_comparison_right",
    ),
    (
        FLOW_011,
        0,
        (
            "A comparison in its own parentheses on the left of "
            "`&&`, `(a == b) && ready`, is judged, at the first token "
            "of the comparison and not at the bracket."
        ),
        CLEAN,
        "parenthesised_comparison_left",
    ),
]
