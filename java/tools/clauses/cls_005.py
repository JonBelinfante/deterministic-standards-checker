# python-kind: library
"""The clauses of CLS-005, one for each statement.

A class that declares `equals(Object)` and not `hashCode()`, or
`hashCode()` and not `equals(Object)`, is a finding, at the name token
of the method that is declared without its pair, once for each such
method (the standard's table has the row for CLS-005; no row of the
count names it, so once per fault applies). A method is `equals(Object)` or `hashCode()` by its name
and parameters alone: the parameter name, `@Override`, the return type
and the body do not matter. The rule is judged in files of every kind.

Assumed, not in the text: a class declares only the methods of its own
body, so a method of a nested class or of a superclass is not a pair
for the method of another class.

Jon's readings (Q171): `equals(Object...)` and `equals(Object o[])` are
not `equals(Object)`; an anonymous class and the body of an enum
constant are classes that the rule judges; an interface is not judged.
"""

__all__ = ["CLAUSES"]

CLS_005 = "CLS-005"
BOTH = "both_declared"
EQUALS_ONLY = "equals_only"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CLS_005,
        0,
        (
            "A class that declares both passes; one that declares "
            "`equals(Object)` alone fails, at the name token of "
            "`equals`."
        ),
        BOTH,
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "A class that declares `hashCode()` alone fails, at the "
            "name token of `hashCode`."
        ),
        BOTH,
        "hash_code_only",
    ),
    (
        CLS_005,
        0,
        "The order of the two declarations does not matter.",
        "hash_code_first",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        "`@Override` is not needed: CLS-006 judges it, not this rule.",
        "no_override_pair",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Other)` is not `equals(Object)`: a class that "
            "declares only it is not judged."
        ),
        "equals_other_type",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Other)` is not the pair of `hashCode()`: the "
            "`hashCode()` is without its pair."
        ),
        BOTH,
        "false_partner_equals_other_type",
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object, Object)` is not `equals(Object)`: a class "
            "that declares only it is not judged."
        ),
        "equals_two_arguments",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object, Object)` is not the pair of `hashCode()`: "
            "the `hashCode()` is without its pair."
        ),
        BOTH,
        "false_partner_equals_two_arguments",
    ),
    (
        CLS_005,
        0,
        (
            "`hashCode(int)` is not `hashCode()`: a class that "
            "declares only it is not judged."
        ),
        "hash_code_with_parameter",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`hashCode(int)` is not the pair of `equals(Object)`: the "
            "`equals(Object)` is without its pair."
        ),
        BOTH,
        "false_partner_hash_code_int",
    ),
    (
        CLS_005,
        0,
        "An abstract declaration counts as a declaration.",
        "abstract_pair",
        "abstract_equals_only",
    ),
    (
        CLS_005,
        0,
        (
            "A pair in a nested class is not the pair of a method of "
            "the class that holds it, and the nested class that has "
            "its own pair passes."
        ),
        "pair_in_each_class",
        "pair_in_nested_class_only",
    ),
    (
        CLS_005,
        0,
        (
            "A pair declared by a superclass in the same file is not "
            "the pair of a method of the subclass."
        ),
        BOTH,
        "partner_in_superclass",
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object... o)` is not `equals(Object)`: a class "
            "that declares only it is not judged."
        ),
        "equals_varargs",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object... o)` is not the pair of `hashCode()`: "
            "the `hashCode()` is without its pair."
        ),
        BOTH,
        "false_partner_equals_varargs",
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object o[])` is an array parameter, not "
            "`equals(Object)`: a class that declares only it is not "
            "judged."
        ),
        "equals_array_declarator",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(Object o[])` is not the pair of `hashCode()`: "
            "the `hashCode()` is without its pair."
        ),
        BOTH,
        "false_partner_equals_array_declarator",
    ),
    (
        CLS_005,
        0,
        (
            "`equals(int x)` is not the pair of `hashCode()`: the "
            "`hashCode()` is without its pair."
        ),
        BOTH,
        "false_partner_equals_int",
    ),
    (
        CLS_005,
        0,
        (
            "An anonymous class is judged: `equals(Object)` alone in "
            "`new Object() {...}` fails, at the name token of "
            "`equals`."
        ),
        BOTH,
        "anonymous_equals_only",
    ),
    (
        CLS_005,
        0,
        (
            "The body of an enum constant is judged: `hashCode()` "
            "alone fails, at the name token of `hashCode`."
        ),
        BOTH,
        "enum_constant_hash_code_only",
    ),
    (
        CLS_005,
        0,
        (
            "An interface that declares `equals(Object)` alone is not "
            "judged."
        ),
        "interface_equals_declared",
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        "Once per fault: each class that lacks a pair is a finding.",
        BOTH,
        "two_classes",
    ),
    (
        CLS_005,
        0,
        "A file of kind application is judged.",
        BOTH,
        "application_kind",
    ),
    (
        CLS_005,
        0,
        "A file of kind test is judged.",
        BOTH,
        "test_kind",
    ),
    (
        CLS_005,
        0,
        "A file with no valid kind line is judged too.",
        BOTH,
        "no_kind_line",
    ),
    (
        CLS_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        EQUALS_ONLY,
    ),
    (
        CLS_005,
        0,
        (
            "`equals(java.lang.Object)` counts as `equals(Object)`: "
            "with `hashCode()` it passes, and alone it fails, at the "
            "name token of `equals`."
        ),
        "qualified_equals_pair",
        "qualified_equals_only",
    ),
    (
        CLS_005,
        0,
        (
            "A record is judged: one that declares both passes, and "
            "one that declares `equals(Object)` alone fails."
        ),
        "record_pair",
        "record_equals_only",
    ),
    (
        CLS_005,
        0,
        (
            "A local class is judged: one that declares both passes, "
            "and one that declares `hashCode()` alone fails."
        ),
        "local_class_pair",
        "local_class_hash_code_only",
    ),
    (
        CLS_005,
        0,
        (
            "The body of an enum itself is judged: one that declares "
            "both passes, and one that declares `equals(Object)` "
            "alone fails."
        ),
        "enum_pair",
        "enum_equals_only",
    ),
]
