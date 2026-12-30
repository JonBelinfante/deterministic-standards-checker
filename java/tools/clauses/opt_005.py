# python-kind: library
"""The clauses of OPT-005, one for each statement.

A `get` on a variable declared in the file as a JDK `Map` that is
compared with `null` in the same expression (`map.get(k) != null`,
`map.get(k) == null`) is a finding. The name `Map` must be a JDK name
(Definitions). The standard's position table has no row for OPT-005, so
the default applies: the first token of the expression, which for a
call is the first token of the receiver (the `map` of `map.get(k)`),
once for each comparison. A value read into a variable and tested on
the next line is one lookup and is not judged. The rule applies to the
kinds application and library only: a test, and a file with no valid
kind line, are not judged.

Decided readings (Jon's decision Q175): only a variable declared with
the type `Map` is judged, so `HashMap`, `TreeMap` and `var` are not; a
receiver written `this.cache` is judged, reported at the `this`;
`null != map.get(k)` and `null == map.get(k)` are judged and reported
at the `null`, the first token of the comparison.

Decided (Jon's decision Q183): a name counts as a `Map` if any
declaration of that name in the file has the type `Map`, anywhere in
the file. A declaration is a field, a parameter, a local variable, a
for-each variable and a resource of `try`; `try (existing)` declares
nothing. A declarator with old array brackets (`Map<String, String>
m[]`) is an array, not a `Map`. `Map.Map` is not `Map`. The receiver
is the name itself, or `this.` and the name: `m.next.get(k)` and
`other.m.get(k)` are not judged. A comparison with `null` is needed:
`expected == map.get(k)` is not one.

Open points, not sampled: `LinkedHashMap` as the declared type;
`(v = map.get(k)) != null`.
"""

__all__ = ["CLAUSES"]

OPT_005 = "OPT-005"
FIX = "contains_key"
NOT_NULL = "map_get_not_null"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        OPT_005,
        0,
        (
            "`map.get(k) != null` on a parameter of type `Map` fails, "
            "at the first token of the comparison."
        ),
        FIX,
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        "`map.get(k) == null` fails too.",
        FIX,
        "map_get_equals_null",
    ),
    (
        OPT_005,
        0,
        "A field declared as `Map` is judged.",
        FIX,
        "field_map",
    ),
    (
        OPT_005,
        0,
        "A local variable declared as `Map` is judged.",
        FIX,
        "local_map",
    ),
    (
        OPT_005,
        0,
        (
            "The comparison is judged wherever it stands, here in "
            "the condition of an `if`, and is reported at its own "
            "first token."
        ),
        FIX,
        "in_if_condition",
    ),
    (
        OPT_005,
        0,
        "`java.util.Map` written fully qualified is a JDK name.",
        FIX,
        "qualified_map",
    ),
    (
        OPT_005,
        0,
        (
            "Once for each comparison: two in one expression are two "
            "findings."
        ),
        FIX,
        "two_comparisons",
    ),
    (
        OPT_005,
        0,
        (
            "A value read into a variable and tested on the next "
            "line is one lookup and is not judged."
        ),
        "value_read_first",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `get` that is not itself compared with `null` is not "
            "judged: a call on its value, a comparison with another "
            "value, a comparison of what a call on it returns."
        ),
        "not_compared_with_null",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A method of a `Map` that is not `get` (`getOrDefault`, "
            "`put`, `remove`) compared with `null` is not judged."
        ),
        "other_map_methods",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `get` on a `List`, and on a type of the file's own "
            "package, is not a `get` on a `Map`."
        ),
        "not_a_map",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `Map` that the file does not import is not a JDK name, "
            "so it is not judged."
        ),
        "map_not_imported",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `Map` imported from another package is not a JDK "
            "name, so it is not judged."
        ),
        "map_other_package",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `Map` that the file declares itself is not a JDK "
            "name, so it is not judged."
        ),
        "declared_map_class",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `get` on the result of a call is not a `get` on a "
            "variable, so it is not judged."
        ),
        "receiver_not_a_variable",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A receiver written `this.cache` is judged, and the "
            "finding is at the `this`."
        ),
        FIX,
        "this_field_map",
    ),
    (
        OPT_005,
        0,
        (
            "`null` on the left of the comparison, `null != "
            "map.get(k)` and `null == map.get(k)`, is judged, and the "
            "finding is at the `null`."
        ),
        FIX,
        "null_on_the_left",
    ),
    (
        OPT_005,
        0,
        (
            "A variable declared as `HashMap` or `TreeMap`, or with "
            "`var`, is not declared as `Map`, so it is not judged."
        ),
        "concrete_map_types",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A name counts as a `Map` if any declaration of it in "
            "the file has the type `Map`, even one in another method."
        ),
        FIX,
        "file_wide_declaration",
    ),
    (
        OPT_005,
        0,
        "The variable of a for-each loop declared as `Map` is judged.",
        FIX,
        "for_each_variable",
    ),
    (
        OPT_005,
        0,
        "A resource of `try` declared as `Map` is judged.",
        FIX,
        "try_resource",
    ),
    (
        OPT_005,
        0,
        (
            "`try (existing)` declares nothing, so it does not make "
            "`existing` a `Map`."
        ),
        "try_existing_resource",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A declarator with old array brackets, `Map<String, "
            "String> m[]`, is an array and not a `Map`."
        ),
        "old_array_brackets",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        "`Map.Map` is a type of another name than `Map`.",
        "map_dot_map",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A `get` on a member of the variable (`m.next.get(k)`) or "
            "on a member of another object (`other.m.get(k)`) is not "
            "a `get` on the variable."
        ),
        "qualified_receiver",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "`expected == map.get(k)` and `expected != map.get(k)` "
            "compare with a value and not with `null`."
        ),
        "value_on_the_left",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A variable of another type beside a `Map` (`int count`) "
            "does not make a comparison with it a finding."
        ),
        "int_beside_map",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        "A file of kind library is judged.",
        FIX,
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        "A file of kind application is judged.",
        FIX,
        "application_kind",
    ),
    (
        OPT_005,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NOT_NULL,
    ),
    (
        OPT_005,
        0,
        (
            "In a declaration of several names, `Map<String, String> "
            "first, second[], third;`, the array `second` is not a "
            "`Map` and the name after it still is."
        ),
        FIX,
        "after_array_declarator",
    ),
    (
        OPT_005,
        0,
        (
            "A declaration of another type between two `Map` "
            "declarations is not judged, and both names declared as "
            "`Map`, before it and after it, are."
        ),
        FIX,
        "after_concrete_map",
    ),
    (
        OPT_005,
        0,
        (
            "In `try (existing; Map<String, String> m = open())` the "
            "first resource declares nothing, and the one after it "
            "still makes `m` a `Map`."
        ),
        FIX,
        "after_existing_resource",
    ),
]
