# python-kind: library
"""The clauses of OPT-004, one for each statement.

A `&&` chain of two or more `!= null` tests in which a later tested
expression is built from an earlier tested one (`a != null &&
a.b() != null`) is a finding. The standard's position table has no row
for OPT-004, so the default applies: the first token of the expression.
Jon's decision Q175 reads it as the run of `!= null` tests anywhere in
the `&&` chain, reported at the first token of the first `!= null`
test of the run, so a leading operand (`open && a != null && ...`)
does not move the position, and a trailing operand does not matter.
The default count is once for each fault, and the sampled reading is
that the whole run is the fault: a run of three tests is one finding,
not one for each pair. A later test is built from an earlier one when
it starts with the path of the earlier (`a`, then `a.b()` or `a.b`);
`find(a) != null` after `a != null` is not built from it. The rule
applies to the kinds application and library only: a test, and a file
with no valid kind line, are not judged.

Decided (Jon's decision Q183): a test is `a != null` with `null` on
the right and no brackets, so `null != a` and a bracketed `(a != null)`
are not tests. Other operands may stand between the tests (`a != null
&& x && a.b() != null`, `a != null && a.isOpen() && a.b() != null`), and
the finding is at the first `a != null`. The same path tested twice
(`a != null && a != null`) is not built from an earlier test.
"""

__all__ = ["CLAUSES"]

OPT_004 = "OPT-004"
FIX = "optional_chain"
TWO_STEP = "two_step_chain"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        OPT_004,
        0,
        (
            "`a != null && a.b() != null` fails, at the first token "
            "of the chain."
        ),
        FIX,
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A chain of three tests, each built from the one before, "
            "is one finding, at the first token of the chain."
        ),
        FIX,
        "three_step_chain",
    ),
    (
        OPT_004,
        0,
        (
            "A later test may read a field of the earlier one, "
            "`a != null && a.b != null`."
        ),
        FIX,
        "field_chain",
    ),
    (
        OPT_004,
        0,
        (
            "The built-from test need not follow the first test "
            "directly: `a != null && b != null && b.c() != null` is "
            "reported at the `a`."
        ),
        FIX,
        "unrelated_head",
    ),
    (
        OPT_004,
        0,
        "A chain in the condition of an `if` is judged too.",
        FIX,
        "in_if_condition",
    ),
    (
        OPT_004,
        0,
        "Once for each chain: two chains are two findings.",
        FIX,
        "two_chains",
    ),
    (
        OPT_004,
        0,
        (
            "Two `!= null` tests of unrelated names, and a later test "
            "built from a name other than the earlier one, are not "
            "the form."
        ),
        "unrelated_tests",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "The later test is the one built from the earlier: the "
            "same two tests in the reverse order are not the form."
        ),
        "reversed_order",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A name that only starts with the earlier name is not "
            "built from it."
        ),
        "name_prefix",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A chain needs two `!= null` tests: one test beside "
            "another kind of operand, and a later `== null` test, "
            "are not the form."
        ),
        "single_null_test",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        "A chain of `== null` tests joined by `||` is not the form.",
        "or_form",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        "Tests in nested `if` statements are not one chain.",
        "nested_ifs",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "An operand before the run, `open && a != null && "
            "a.b() != null`, does not move the position: the finding "
            "is at the first `!= null` test."
        ),
        FIX,
        "operand_before",
    ),
    (
        OPT_004,
        0,
        (
            "An operand after the run, `a != null && a.b() != null "
            "&& open`, does not stop it being a chain."
        ),
        FIX,
        "operand_after",
    ),
    (
        OPT_004,
        0,
        (
            "A later test that uses the earlier name as an argument, "
            "`a != null && find(a) != null`, is not built from it."
        ),
        "argument_use",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "Another operand between the tests, `a != null && x && "
            "a.b() != null` or `a != null && a.isOpen() && a.b() != "
            "null`, does not stop it being a chain: the finding is at "
            "the first `a != null`."
        ),
        FIX,
        "operand_between",
    ),
    (
        OPT_004,
        0,
        (
            "The same path tested twice, `a != null && a != null`, "
            "is not a later test built from an earlier one."
        ),
        "same_path_twice",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A bracketed operand, `(a != null) && a.b() != null` or "
            "`a != null && (a.b() != null)`, is not a test, so the "
            "chain has one test only."
        ),
        "bracketed_operands",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "`null != a` with `null` on the left is not a test, so "
            "`null != a && null != a.b()` has no test and `null != a "
            "&& a.b() != null` has one."
        ),
        "null_on_the_left",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        "A file of kind library is judged.",
        FIX,
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        "A file of kind application is judged.",
        FIX,
        "application_kind",
    ),
    (
        OPT_004,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        TWO_STEP,
    ),
    (
        OPT_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        TWO_STEP,
    ),
]
