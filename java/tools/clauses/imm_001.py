# python-kind: library
"""The clauses of IMM-001, one for each statement.

A private instance field with no annotation, and with an initialiser or
an assignment in a constructor or in an instance initialiser, that is
not `final` is a finding, unless the file assigns or increments that
name anywhere else, as `name`, `this.name` or `other.name`, outside
constructors and initialisers. The finding is at the name token of the
field (the standard's table has the row for IMM-001 to IMM-004), once
for each fault. The rule is judged in files of kind application and
library only.

Assumed, not in the text: a compound assignment (`count += 1`) is an
assignment, and the exemption is by name for the whole file, so an
assignment in a nested class counts.

Decided by Jon (Q178): `--` counts like `++`; the match is by name only,
so a same-named local variable or parameter assigned elsewhere exempts
the field, and so does the same name assigned in another class of the
file; an assignment inside a lambda in a constructor counts as in the
constructor, so it does not exempt; a field assigned twice in one
constructor, or given an initialiser and also assigned in a constructor,
is flagged.
"""

__all__ = ["CLAUSES"]

IMM_001 = "IMM-001"
INITIALISER = "initialiser"
READS_ONLY = "reads_only"
ALREADY_FINAL = "already_final"
NOT_PARSED = "not_parsed"

ASSIGNED_ELSEWHERE_BARE = "assigned_elsewhere_bare"

CLAUSES = [
    (
        IMM_001,
        0,
        (
            "A private instance field with no annotation and an "
            "initialiser fails unless it is `final`, at the name token "
            "of the field."
        ),
        ALREADY_FINAL,
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A private field assigned as `this.name` in a constructor "
            "fails unless it is `final`."
        ),
        ALREADY_FINAL,
        "constructor_assignment",
    ),
    (
        IMM_001,
        0,
        (
            "A private field assigned as `name` in a constructor fails "
            "unless it is `final`."
        ),
        ALREADY_FINAL,
        "constructor_assignment_bare",
    ),
    (
        IMM_001,
        0,
        (
            "A private field assigned in an instance initialiser block "
            "fails unless it is `final`."
        ),
        ALREADY_FINAL,
        "initialiser_block",
    ),
    (
        IMM_001,
        0,
        (
            "A field with no initialiser and no assignment in a "
            "constructor or initialiser is not judged."
        ),
        "neither_initialised_nor_assigned",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A field with no initialiser that is assigned only in a "
            "method is not judged."
        ),
        "assigned_only_in_method",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        "A field with an annotation is not judged.",
        "annotated",
        "annotated_neighbour",
    ),
    (
        IMM_001,
        0,
        "A static field is not judged.",
        "static_field",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A field that is not private (package-private, protected "
            "or public) is not judged."
        ),
        "not_private",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A field assigned as `name` in a method outside "
            "constructors and initialisers is exempt."
        ),
        ASSIGNED_ELSEWHERE_BARE,
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field assigned as `this.name` in a method is exempt.",
        "assigned_elsewhere_this",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field assigned as `other.name` in a method is exempt.",
        "assigned_elsewhere_other",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field incremented as `name++` in a method is exempt.",
        "incremented_postfix",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field incremented as `++name` in a method is exempt.",
        "incremented_prefix",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field incremented as `this.name++` in a method is exempt.",
        "incremented_this",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field incremented as `other.name++` in a method is exempt.",
        "incremented_other",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field assigned with a compound assignment in a method is exempt.",
        "compound_assignment",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "An assignment anywhere else in the file, as `other.name` "
            "in a nested class, exempts the field."
        ),
        "assigned_in_nested_class",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "A field that is only read or compared elsewhere is not "
            "exempt."
        ),
        ASSIGNED_ELSEWHERE_BARE,
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "A field is not exempt because a different name is "
            "assigned elsewhere."
        ),
        ASSIGNED_ELSEWHERE_BARE,
        "other_name_assigned",
    ),
    (
        IMM_001,
        0,
        (
            "A field with one annotated neighbour is judged on its "
            "own: the annotation exempts only its own field."
        ),
        "annotated",
        "annotated_neighbour",
    ),
    (
        IMM_001,
        0,
        (
            "The field of a nested class is judged, at its own name "
            "token."
        ),
        ALREADY_FINAL,
        "nested_class",
    ),
    (
        IMM_001,
        0,
        (
            "The name token is after a generic type, so the finding "
            "is not at the type or the modifier."
        ),
        ALREADY_FINAL,
        "generic_type",
    ),
    (
        IMM_001,
        0,
        "Once for each fault: two such fields are two findings.",
        ALREADY_FINAL,
        "two_faults",
    ),
    (
        IMM_001,
        0,
        (
            "Once for each fault, even when two fields share one "
            "declaration: each name token is a finding."
        ),
        ALREADY_FINAL,
        "two_declarators",
    ),
    (
        IMM_001,
        0,
        "A field decremented as `name--` in a method is exempt.",
        "decremented_postfix",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        "A field decremented as `--name` in a method is exempt.",
        "decremented_prefix",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "The match is by name only: a local variable of the same "
            "name assigned in a method exempts the field."
        ),
        "assigned_local_elsewhere",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "The match is by name only: a parameter of the same name "
            "assigned in a method exempts the field."
        ),
        "assigned_parameter_elsewhere",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "The same name assigned in another class of the file "
            "exempts the field, by name for the whole file."
        ),
        "same_name_two_classes",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "An assignment inside a lambda in a constructor counts as "
            "in the constructor and does not exempt the field."
        ),
        ASSIGNED_ELSEWHERE_BARE,
        "lambda_in_constructor",
    ),
    (
        IMM_001,
        0,
        (
            "A field assigned twice in a constructor is still flagged: "
            "assignments in constructors never exempt."
        ),
        ALREADY_FINAL,
        "assigned_twice_in_constructor",
    ),
    (
        IMM_001,
        0,
        (
            "A field with an initialiser that is also assigned in a "
            "constructor is flagged."
        ),
        ALREADY_FINAL,
        "initialiser_and_constructor",
    ),
    (
        IMM_001,
        0,
        (
            "A parenthesised assignment target, `(name) = 1;`, in a "
            "method is an assignment of that name and exempts the "
            "field."
        ),
        "parenthesised_assignment_target",
        READS_ONLY,
    ),
    (
        IMM_001,
        0,
        (
            "The constructor of a nested class that assigns its own "
            "`this.x` is not an assignment elsewhere: it does not "
            "exempt the outer field `x`, and the nested field is "
            "flagged too, each at its own name token."
        ),
        ALREADY_FINAL,
        "nested_constructor_not_elsewhere",
    ),
    (
        IMM_001,
        0,
        (
            "An outer field with no initialiser and no assignment in "
            "its own constructors is not judged, although a nested "
            "class constructor assigns its own `this.x` of the same "
            "name: that assignment does not count for the outer "
            "class."
        ),
        "nested_constructor_not_outer",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        "A file of kind application is judged.",
        ALREADY_FINAL,
        "application_kind",
    ),
    (
        IMM_001,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        INITIALISER,
    ),
    (
        IMM_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        INITIALISER,
    ),
]
