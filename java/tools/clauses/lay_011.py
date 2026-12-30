# python-kind: library
"""The clauses of LAY-011, one for each statement.

The order is `public protected private abstract default static sealed
non-sealed final transient volatile synchronized native strictfp`. A
modifier is out of order when it follows one that belongs after it.
The finding is at the first such modifier, once for each declaration.
Annotations are not in the order and are ignored.
"""

__all__ = ["CLAUSES"]

LAY_011 = "LAY-011"
IN_ORDER = "in_order"
FINAL_BEFORE_STATIC = "final_before_static"

CLAUSES = [
    (
        LAY_011,
        0,
        (
            "`static` after `final` fails, at the later modifier "
            "`static`."
        ),
        IN_ORDER,
        FINAL_BEFORE_STATIC,
    ),
    (
        LAY_011,
        0,
        "`public` after `static` fails, at `public`.",
        IN_ORDER,
        "static_before_public",
    ),
    (
        LAY_011,
        0,
        "`public` after `abstract` fails, at `public`.",
        IN_ORDER,
        "abstract_before_public",
    ),
    (
        LAY_011,
        0,
        "`transient` after `volatile` fails, at `transient`.",
        IN_ORDER,
        "volatile_before_transient",
    ),
    (
        LAY_011,
        0,
        "`synchronized` after `native` fails, at `synchronized`.",
        IN_ORDER,
        "native_before_synchronized",
    ),
    (
        LAY_011,
        0,
        "`abstract` after `sealed` fails, at `abstract`.",
        "sealed_modifiers_in_order",
        "sealed_before_abstract",
    ),
    (
        LAY_011,
        0,
        (
            "`abstract` after `non-sealed` fails, at `abstract`; "
            "`non-sealed` stands after `abstract`, as the list has it."
        ),
        "sealed_modifiers_in_order",
        "non_sealed_before_abstract",
    ),
    (
        LAY_011,
        0,
        "`abstract` after `final` fails, on a class.",
        IN_ORDER,
        "final_before_abstract",
    ),
    (
        LAY_011,
        0,
        (
            "`public` after the `default` of an interface method "
            "fails; `public default` passes."
        ),
        "default_method_in_order",
        "default_before_public",
    ),
    (
        LAY_011,
        0,
        "A member class is judged, as a field or a method is.",
        IN_ORDER,
        "member_class_out_of_order",
    ),
    (
        LAY_011,
        0,
        "Annotations are ignored: they pass at any place.",
        "annotations_are_ignored",
        "static_before_public",
    ),
    (
        LAY_011,
        0,
        (
            "An annotation between two modifiers does not hide a "
            "fault: `static @Deprecated public` fails, at `public`."
        ),
        "annotations_are_ignored",
        "annotation_between_modifiers",
    ),
    (
        LAY_011,
        0,
        (
            "Once for each declaration: `final static public` gives "
            "one finding, at the first modifier that is out of order."
        ),
        IN_ORDER,
        "three_out_of_order_one_finding",
    ),
    (
        LAY_011,
        0,
        "Each declaration is judged: two give two findings.",
        IN_ORDER,
        "two_declarations_two_findings",
    ),
    (
        LAY_011,
        0,
        "The `default` label of a `switch` is not a modifier.",
        "default_label_is_not_a_modifier",
        FINAL_BEFORE_STATIC,
    ),
    (
        LAY_011,
        0,
        "A `synchronized` block is not a modifier.",
        "synchronized_block_is_not_a_modifier",
        FINAL_BEFORE_STATIC,
    ),
    (
        LAY_011,
        0,
        "A file with no valid kind line is judged too.",
        IN_ORDER,
        "no_kind_line_final_before_static",
    ),
    (
        LAY_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        FINAL_BEFORE_STATIC,
    ),
]
