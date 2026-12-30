# python-kind: library
"""The clauses of CLS-006, one for each statement.

A method without `@Override` that is `equals(Object)`, `hashCode()` or
`toString()`, or that has the name and parameter types of a method of
an interface or class declared in the same file that its class extends
or implements, is a finding, at the name token of the method, once for
each such method (the standard's table has no row for CLS-006: the
default of the name token of a declaration, once per fault, applies).
The return type, the parameter names, the modifiers and the body do
not matter. A class that extends or implements a type declared
elsewhere is judged only for the first part. The rule is judged in
files of every kind.

Jon's readings (Q171): an anonymous class, the body of an enum
constant, an enum and a record are judged like a class; the interfaces
that a same-file interface extends are supertypes of the class too
(and one finding for a method that two paths reach); a class that
extends itself has no supertype; primitive and array parameter types
are compared as written, with their dimensions; a private or static
method of the supertype is not overridden, and a field is not a
method.

Open points, not sampled: an indirect superclass (a class that extends a
class that extends a class); parameter types that are type variables,
varargs against a single array (`f(String...)` and `f(String[])`), or a
qualified name against a simple one; an interface that declares
`equals(Object)`, `hashCode()` or `toString()`.
"""

__all__ = ["CLAUSES"]

CLS_006 = "CLS-006"
ANNOTATED = "annotated_object_methods"
INTERFACE_OVERRIDDEN = "interface_overridden"
INTERFACE_MISSING = "interface_without_override"
NOT_PARSED = "not_parsed"

SUPERCLASS_WITHOUT_OVERRIDE = "superclass_without_override"

CLAUSES = [
    (
        CLS_006,
        0,
        (
            "`equals(Object)` without `@Override` fails, at the name "
            "token of the method."
        ),
        ANNOTATED,
        "equals_without_override",
    ),
    (
        CLS_006,
        0,
        "`hashCode()` without `@Override` fails.",
        ANNOTATED,
        "hash_code_without_override",
    ),
    (
        CLS_006,
        0,
        "`toString()` without `@Override` fails.",
        ANNOTATED,
        "to_string_without_override",
    ),
    (
        CLS_006,
        0,
        (
            "A method with the name of one of the three but other "
            "parameters is not that method, and needs nothing."
        ),
        "object_method_lookalikes",
        "equals_without_override",
    ),
    (
        CLS_006,
        0,
        "Once per fault: each of the three is a finding of its own.",
        ANNOTATED,
        "all_three_without_override",
    ),
    (
        CLS_006,
        0,
        (
            "A method with the name and parameter types of a method "
            "of an interface in the same file that the class "
            "implements fails without `@Override`."
        ),
        INTERFACE_OVERRIDDEN,
        INTERFACE_MISSING,
    ),
    (
        CLS_006,
        0,
        "An interface declared after the class is seen all the same.",
        INTERFACE_OVERRIDDEN,
        "interface_declared_later",
    ),
    (
        CLS_006,
        0,
        (
            "A method of a class in the same file that the class "
            "extends is judged in the same way."
        ),
        "superclass_overridden",
        SUPERCLASS_WITHOUT_OVERRIDE,
    ),
    (
        CLS_006,
        0,
        "A default method of the interface counts as a method of it.",
        INTERFACE_OVERRIDDEN,
        "default_method_without_override",
    ),
    (
        CLS_006,
        0,
        "An abstract method of the superclass counts as a method of it.",
        "superclass_overridden",
        "abstract_superclass_method",
    ),
    (
        CLS_006,
        0,
        (
            "An interface nested in a class is declared in the same "
            "file, and its implementer is judged."
        ),
        INTERFACE_OVERRIDDEN,
        "nested_interface_without_override",
    ),
    (
        CLS_006,
        0,
        (
            "A method with the same name but another parameter type is "
            "an overload, not an override, and needs nothing."
        ),
        "different_parameter_type",
        INTERFACE_MISSING,
    ),
    (
        CLS_006,
        0,
        (
            "A method with the same name but another number of "
            "parameters needs nothing."
        ),
        "different_parameter_count",
        INTERFACE_MISSING,
    ),
    (
        CLS_006,
        0,
        "A method with another name needs nothing.",
        "different_name",
        INTERFACE_MISSING,
    ),
    (
        CLS_006,
        0,
        (
            "The parameter names do not matter: the same name and "
            "parameter types with other parameter names still fails."
        ),
        INTERFACE_OVERRIDDEN,
        "different_parameter_name",
    ),
    (
        CLS_006,
        0,
        (
            "A class that implements a type declared elsewhere is "
            "judged only for the first part: `run()` needs nothing, "
            "and `toString()` still fails."
        ),
        "external_supertype",
        "external_supertype_to_string",
    ),
    (
        CLS_006,
        0,
        (
            "A class that does not extend or implement the type in "
            "the file is not judged by that type's methods."
        ),
        "unrelated_type",
        INTERFACE_MISSING,
    ),
    (
        CLS_006,
        0,
        (
            "A method that matches two interfaces of the class is one "
            "finding, not two."
        ),
        INTERFACE_OVERRIDDEN,
        "two_interfaces",
    ),
    (
        CLS_006,
        0,
        "An annotation other than `@Override` does not satisfy the rule.",
        "override_with_other_annotation",
        "other_annotation",
    ),
    (
        CLS_006,
        0,
        (
            "An anonymous class that overrides a method of a class in "
            "the file is judged, at the name token of the method."
        ),
        "anonymous_subclass_overridden",
        "anonymous_subclass",
    ),
    (
        CLS_006,
        0,
        (
            "The body of an enum constant is judged: `toString()` "
            "without `@Override` fails."
        ),
        ANNOTATED,
        "enum_constant_to_string",
    ),
    (
        CLS_006,
        0,
        (
            "An enum that implements an interface of the file is "
            "judged: its method without `@Override` fails."
        ),
        INTERFACE_OVERRIDDEN,
        "enum_implements_interface",
    ),
    (
        CLS_006,
        0,
        (
            "A record that implements an interface of the file is "
            "judged: its method without `@Override` fails."
        ),
        INTERFACE_OVERRIDDEN,
        "record_implements_interface",
    ),
    (
        CLS_006,
        0,
        (
            "A method of an interface that the interface of the class "
            "extends, both in the file, is judged: it fails without "
            "`@Override`."
        ),
        INTERFACE_OVERRIDDEN,
        "indirect_interface",
    ),
    (
        CLS_006,
        0,
        (
            "A class that extends itself has no supertype to judge "
            "against: its method needs nothing."
        ),
        "self_extends",
        SUPERCLASS_WITHOUT_OVERRIDE,
    ),
    (
        CLS_006,
        0,
        (
            "A method that two interfaces reach through one "
            "interface they both extend is one finding, not two."
        ),
        INTERFACE_OVERRIDDEN,
        "diamond_interfaces",
    ),
    (
        CLS_006,
        0,
        (
            "Primitive parameter types are compared exactly: "
            "`f(long a)` beside `f(int a)` is an overload and needs "
            "nothing."
        ),
        "primitive_overload",
        "primitive_same",
    ),
    (
        CLS_006,
        0,
        (
            "Array types are compared with their dimensions: "
            "`f(String...)` is not `f(String[][])` (passes), and "
            "`f(String[] b)` for `f(String[] a)` fails."
        ),
        "varargs_vs_nested_array",
        "array_same",
    ),
    (
        CLS_006,
        0,
        (
            "A private method of the superclass is not overridden, "
            "and a method of the same name needs nothing."
        ),
        "private_supertype_method",
        SUPERCLASS_WITHOUT_OVERRIDE,
    ),
    (
        CLS_006,
        0,
        (
            "A static method of the superclass is not overridden, "
            "and a method of the same name needs nothing."
        ),
        "static_supertype_method",
        SUPERCLASS_WITHOUT_OVERRIDE,
    ),
    (
        CLS_006,
        0,
        (
            "A field of the supertype with the name of a method is "
            "not a method: the method needs nothing."
        ),
        "supertype_field",
        SUPERCLASS_WITHOUT_OVERRIDE,
    ),
    (
        CLS_006,
        0,
        "Once per fault: each method without `@Override` is a finding.",
        INTERFACE_OVERRIDDEN,
        "two_missing",
    ),
    (
        CLS_006,
        0,
        "A file of kind application is judged.",
        ANNOTATED,
        "application_kind",
    ),
    (
        CLS_006,
        0,
        "A file of kind test is judged.",
        ANNOTATED,
        "test_kind",
    ),
    (
        CLS_006,
        0,
        "A file with no valid kind line is judged too.",
        ANNOTATED,
        "no_kind_line",
    ),
    (
        CLS_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        "to_string_without_override",
    ),
    (
        CLS_006,
        0,
        (
            "A class that extends a class declared elsewhere and "
            "implements an interface of the file is judged against the "
            "interface: `area()` needs `@Override`, and `run()` of the "
            "class elsewhere needs nothing."
        ),
        "external_superclass_overridden",
        "external_superclass_without_override",
    ),
    (
        CLS_006,
        0,
        (
            "A class that extends a class of the file and implements "
            "an interface declared elsewhere is judged against the "
            "class: `stop()` needs `@Override`, and `run()` of the "
            "interface elsewhere needs nothing."
        ),
        "external_interface_overridden",
        "external_interface_without_override",
    ),
]
