# python-kind: library
"""The clauses of OPT-003, one for each statement.

A conditional expression of the form `x != null ? x : d` or
`x == null ? d : x`, with `x` a name or a field access, is a finding.
The standard's position table has no row for OPT-003, so the default
applies: the first token of the expression, which is the first token of
the conditional (the `x`, or the `this` of `this.x`), once for each
such conditional. A conditional nested in the else branch of another is
a finding of its own. The rule applies to the kinds application and
library only: a test, and a file with no valid kind line, are not
judged.

Decided readings (Jon's decision Q175): only the two forms as written
are judged, so `null != x ? x : d`, `null == x ? d : x` and
`(x != null) ? x : d` are not.

Decided (Jon's decision Q183): `x` may be a chain of field accesses
from a name or from `this` (`a.b.c != null ? a.b.c : d` is judged).

Open points, not sampled: `this.x != null ? x : d` (the same field
written two ways); `d` being `null`.
"""

__all__ = ["CLAUSES"]

OPT_003 = "OPT-003"
FIX = "require_non_null_else"
NOT_NULL_FIRST = "not_null_first"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        OPT_003,
        0,
        (
            "`x != null ? x : d` with `x` a name fails, at the first "
            "token of the conditional."
        ),
        FIX,
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        "`x == null ? d : x` with `x` a name fails.",
        FIX,
        "null_first",
    ),
    (
        OPT_003,
        0,
        (
            "`x` may be a field access, `this.name` or `other.name`, "
            "in either form."
        ),
        FIX,
        "field_access",
    ),
    (
        OPT_003,
        0,
        (
            "`x` may be a chain of field accesses from a name or from "
            "`this`, `a.b.c` or `this.a.b`."
        ),
        FIX,
        "field_access_chain",
    ),
    (
        OPT_003,
        0,
        (
            "The conditional is judged wherever it stands, here in "
            "the initialiser of a variable, and is reported at its "
            "own first token."
        ),
        FIX,
        "conditional_in_declaration",
    ),
    (
        OPT_003,
        0,
        (
            "Once for each conditional: one in the else branch of "
            "another is a finding of its own."
        ),
        FIX,
        "nested_conditional",
    ),
    (
        OPT_003,
        0,
        (
            "A conditional whose branches are not `x` and `d` in "
            "that order is not the form: the branches swapped, "
            "another value, a test of another name, a test of a "
            "number."
        ),
        "not_the_form",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        (
            "A call or an array element is not a name or a field "
            "access."
        ),
        "not_name_or_field",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        (
            "A branch that uses `x` in a larger expression, and a "
            "condition that is more than the null test, are not the "
            "form."
        ),
        "other_branches",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        (
            "`null` on the left of the test, and a parenthesised "
            "test, are not the form."
        ),
        "null_on_the_left",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        "A file of kind library is judged.",
        FIX,
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        "A file of kind application is judged.",
        FIX,
        "application_kind",
    ),
    (
        OPT_003,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        NOT_NULL_FIRST,
    ),
    (
        OPT_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NOT_NULL_FIRST,
    ),
]
