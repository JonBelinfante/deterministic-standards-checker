# python-kind: library
"""The clauses of FLOW-008, one for each statement.

No empty statement and no stray semicolon. A `;` that is a statement by
itself in a block or after a label, a `;` between the members of a type,
a `;` after an import (a static import too) and a `;` after a top-level
type are findings, at the `;`, once for each `;` (the position table of
the standard: "The `;`"). `x = 1;;` has one finding, at the second `;`.
Not judged: the `;` that ends the constant list of an enum, the `;` that
separates or ends the resources of a `try`, the `;` of a `for` header,
and a body that is only `;` after `if`, `else`, `for`, `while` or `do`,
which FLOW-001 reports. A double report with LAY-008 on `x;;` is
accepted (Jon). The samples that name a `;` between two members put a
member after it, and the samples of an import put the `;` after the
last import.
"""

__all__ = ["CLAUSES"]

FLOW_008 = "FLOW-008"
CLEAN = "no_stray_semicolon"
IN_BLOCK = "empty_in_block"
MEMBER = "member_after_method"

CLAUSES = [
    (
        FLOW_008,
        0,
        (
            "A `;` that is a statement by itself in a block, `x = 1;;`, "
            "fails, at the second `;`; a block with no stray `;` "
            "passes."
        ),
        CLEAN,
        IN_BLOCK,
    ),
    (
        FLOW_008,
        0,
        "A `;` alone in a block, as its only statement, fails.",
        CLEAN,
        "lone_in_method_body",
    ),
    (
        FLOW_008,
        0,
        "A `;` after the block of a statement, `};`, fails.",
        CLEAN,
        "empty_after_block",
    ),
    (
        FLOW_008,
        0,
        "A `;` after a label, `done: ;`, fails, at the `;`.",
        CLEAN,
        "empty_after_label",
    ),
    (
        FLOW_008,
        0,
        (
            "Once per fault: `step();;;` has two stray semicolons, so "
            "two findings."
        ),
        CLEAN,
        "several_in_a_row",
    ),
    (
        FLOW_008,
        0,
        (
            "A `;` between the members of a type, after a method, "
            "`void run() { };`, fails, at the `;`."
        ),
        CLEAN,
        MEMBER,
    ),
    (
        FLOW_008,
        0,
        (
            "A `;` between the members of a type, after a field, "
            "`int count;;`, fails, at the second `;`."
        ),
        CLEAN,
        "member_after_field",
    ),
    (
        FLOW_008,
        0,
        "A `;` after an import fails, at the second `;`.",
        CLEAN,
        "after_import",
    ),
    (
        FLOW_008,
        0,
        "A `;` after a static import fails too.",
        CLEAN,
        "after_static_import",
    ),
    (
        FLOW_008,
        0,
        "A `;` after a top-level type, `};`, fails, at the `;`.",
        CLEAN,
        "after_top_level_type",
    ),
    (
        FLOW_008,
        0,
        (
            "A `;` after each of two top-level types is two findings, "
            "one at each `;`."
        ),
        CLEAN,
        "after_each_top_level_type",
    ),
    (
        FLOW_008,
        0,
        (
            "The `;` that ends the constant list of an enum is not "
            "judged, with or without members after it."
        ),
        "enum_constant_list",
        MEMBER,
    ),
    (
        FLOW_008,
        0,
        (
            "The `;` that separates the resources of a `try`, and the "
            "one that ends them, are not judged."
        ),
        "try_resources",
        IN_BLOCK,
    ),
    (
        FLOW_008,
        0,
        "The `;` of a `for` header, `for (;;)`, is not judged.",
        "for_header",
        IN_BLOCK,
    ),
    (
        FLOW_008,
        0,
        (
            "A body that is only `;` after `if` or `else` is not "
            "judged: FLOW-001 reports it."
        ),
        "empty_body_after_if_else",
        IN_BLOCK,
    ),
    (
        FLOW_008,
        0,
        (
            "A body that is only `;` after `for`, `while` or `do` is "
            "not judged: FLOW-001 reports it."
        ),
        "empty_body_after_loops",
        IN_BLOCK,
    ),
    (
        FLOW_008,
        0,
        (
            "A `;` that the syntax needs is not a stray one: after an "
            "array initialiser, a lambda, an anonymous class, a "
            "`switch` expression, `do ... while (x);`, an abstract "
            "method, and inside a string, a character or a comment."
        ),
        "required_semicolons",
        "member_after_field",
    ),
    (
        FLOW_008,
        0,
        "A file of kind application is judged.",
        CLEAN,
        "application_kind",
    ),
    (
        FLOW_008,
        0,
        "A file of kind test is judged.",
        CLEAN,
        "test_kind",
    ),
    (
        FLOW_008,
        0,
        "A file with no valid kind line is judged too.",
        CLEAN,
        "no_kind_line",
    ),
    (
        FLOW_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        IN_BLOCK,
    ),
]
