# python-kind: library
"""The clauses of CONC-003, one for each statement.

A `static` field whose declared type is `SimpleDateFormat`, or whose
initialiser is `new SimpleDateFormat(...)`, is a finding, at the name
token of the field (the standard's position row for CONC-003). A field
of an interface counts as static, with no modifier. The count is once
for each fault: a declaration of several names (`static SimpleDateFormat
a, b;`) is one finding for each name, and the initialiser belongs to its
own name. The access modifier does not matter, nor does the kind of the
enclosing type (class, nested class, enum, record, interface).
`SimpleDateFormat` must be a JDK name (Definitions): a single-type
import of `java.text.SimpleDateFormat` or the name written fully
qualified as `java.text.SimpleDateFormat`. A name with no import, one
imported with a wildcard, one imported from another package, one that
the file declares and a qualified name of another package are not
judged. Not judged either: an instance field, a local variable, a
parameter, the return type of a method, a `SimpleDateFormat` that is
only a type argument (`ThreadLocal<SimpleDateFormat>`,
`List<SimpleDateFormat>`), an initialiser that is a call
(`ThreadLocal.withInitial(...)`, `DateFormat.getDateInstance()`) and a
field of a class that is nested in an interface and is not itself
declared `static`. The rule applies to the kinds application and
library: a file of kind test, and a file with no valid kind line, are
not judged.

Open points, not sampled (see the readings in the report): a field that
has both the type `SimpleDateFormat` and the initialiser `new
SimpleDateFormat( ...)` (one finding or two at the same token), and the
forms of the initialiser other than a plain `new` expression
(parenthesised, cast, conditional, anonymous subclass, assignment in a
`static { }` block), and an array type `SimpleDateFormat[]`. No sample
has a `static` field that is both of the type and initialised with the
`new` expression, except those that the JDK name definition turns into
no finding at all.
"""

__all__ = ["CLAUSES"]

CONC_003 = "CONC-003"
PLAIN = "date_time_formatter"
TYPE_ONLY = "static_type_only"
INIT_ONLY = "initialiser_only"

QUALIFIED_TYPE = "qualified_type"

CLAUSES = [
    (
        CONC_003,
        0,
        (
            "A `static` field of the type `SimpleDateFormat` fails, at the "
            "name token of the field."
        ),
        PLAIN,
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `static final` field of the type `SimpleDateFormat` fails "
            "whatever its initialiser is; a `new SimpleDateFormat(...)` in "
            "a method is not a field initialiser."
        ),
        PLAIN,
        "static_final_type",
    ),
    (
        CONC_003,
        0,
        (
            "A `static` field of another type that is initialised with "
            "`new SimpleDateFormat(...)` fails."
        ),
        PLAIN,
        INIT_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "`new SimpleDateFormat()` with no arguments, as the "
            "initialiser, fails."
        ),
        PLAIN,
        "initialiser_no_arguments",
    ),
    (
        CONC_003,
        0,
        (
            "The access does not matter: a `public`, a package-private, a "
            "`protected` and a `private` `static` field each fail."
        ),
        PLAIN,
        "any_access",
    ),
    (
        CONC_003,
        0,
        (
            "A field of an interface counts as static: one of the type "
            "`SimpleDateFormat` fails."
        ),
        PLAIN,
        "interface_type_only",
    ),
    (
        CONC_003,
        0,
        (
            "A field of an interface counts as static: one initialised "
            "with `new SimpleDateFormat(...)` fails."
        ),
        PLAIN,
        "interface_initialiser_only",
    ),
    (
        CONC_003,
        0,
        (
            "The type written fully qualified, `java.text.SimpleDateFormat`, "
            "is a JDK name: the field fails, at its name token."
        ),
        PLAIN,
        QUALIFIED_TYPE,
    ),
    (
        CONC_003,
        0,
        (
            "`new java.text.SimpleDateFormat(...)`, written fully qualified, "
            "is a JDK name: the field fails."
        ),
        PLAIN,
        "qualified_new",
    ),
    (
        CONC_003,
        0,
        (
            "The fully qualified `java.text.SimpleDateFormat` is the JDK "
            "type even when the file imports another `SimpleDateFormat` by "
            "name."
        ),
        "other_package_import",
        "qualified_other_import",
    ),
    (
        CONC_003,
        0,
        "A `static` field of a nested class fails.",
        PLAIN,
        "nested_class",
    ),
    (
        CONC_003,
        0,
        "A `static` field of an enum fails.",
        PLAIN,
        "enum_field",
    ),
    (
        CONC_003,
        0,
        "A `static` field of a record fails.",
        PLAIN,
        "record_field",
    ),
    (
        CONC_003,
        0,
        (
            "Once for each fault: `static SimpleDateFormat first, second;` "
            "is two findings, each at its own name."
        ),
        PLAIN,
        "multiple_names",
    ),
    (
        CONC_003,
        0,
        (
            "Once for each fault: two fields on two lines are two findings."
        ),
        PLAIN,
        "two_fields",
    ),
    (
        CONC_003,
        0,
        (
            "The initialiser belongs to its own name: in `DateFormat "
            "first = new SimpleDateFormat(...), second = null;` only "
            "`first` fails."
        ),
        PLAIN,
        "mixed_declarators",
    ),
    (
        CONC_003,
        0,
        "A file of kind application is judged.",
        PLAIN,
        "application_kind",
    ),
    (
        CONC_003,
        0,
        "A `static` field of the type `DateTimeFormatter` is not judged.",
        PLAIN,
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "An instance field of the type `SimpleDateFormat` that is "
            "initialised with `new SimpleDateFormat(...)` is not judged."
        ),
        "instance_field",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A local variable of the type `SimpleDateFormat` is not a "
            "field: not judged."
        ),
        "local_variable",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A parameter and the return type of a `static` method are not "
            "fields: not judged."
        ),
        "static_method",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "`ThreadLocal<SimpleDateFormat>` initialised with "
            "`ThreadLocal.withInitial(...)` is not of the type "
            "`SimpleDateFormat` and is not initialised with `new`: not "
            "judged."
        ),
        "thread_local",
        INIT_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "`SimpleDateFormat` as a type argument, `List<SimpleDateFormat>` "
            "or `Map<String, SimpleDateFormat>`, is not the type of the "
            "field: not judged."
        ),
        "generic_argument",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `static` `DateFormat` field initialised with a factory call, "
            "`DateFormat.getDateInstance()`, is not judged."
        ),
        "factory_call",
        INIT_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A field of a class nested in an interface is static only when "
            "it says so: an instance field there is not judged."
        ),
        "nested_in_interface",
        "interface_type_only",
    ),
    (
        CONC_003,
        0,
        (
            "Fields of an interface of other types, a `String` and a "
            "`DateTimeFormatter`, are not judged."
        ),
        "interface_other_fields",
        "interface_initialiser_only",
    ),
    (
        CONC_003,
        0,
        (
            "A `SimpleDateFormat` with no import is not a JDK name: not "
            "judged."
        ),
        "no_import",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `SimpleDateFormat` that is only imported with `import "
            "java.text.*;` is not a JDK name: not judged."
        ),
        "wildcard_import",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `SimpleDateFormat` imported by name from another package is "
            "not a JDK name: not judged."
        ),
        "other_package_import",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `SimpleDateFormat` that the file declares is not a JDK "
            "name: not judged."
        ),
        "declared_in_file",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "`com.example.text.SimpleDateFormat` and `Other."
            "SimpleDateFormat`, qualified names of another package, are "
            "not judged."
        ),
        "qualified_other_package",
        QUALIFIED_TYPE,
    ),
    (
        CONC_003,
        0,
        (
            "Names that only resemble it, `DateFormatSymbols`, "
            "`SimpleDateFormatter` and `MySimpleDateFormat`, are not "
            "judged."
        ),
        "similar_names",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "The text of a `static SimpleDateFormat` field in a comment or "
            "in a string literal is not a declaration."
        ),
        "comment_and_string",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A `static` field whose type is not a class type, `int` or the "
            "array `String[]`, is not of the type `SimpleDateFormat`: not "
            "judged, even when the file imports `java.text."
            "SimpleDateFormat`."
        ),
        "non_class_type_fields",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A qualified name of another package, `Other.SimpleDateFormat`, "
            "is not a JDK name even when the file imports `java.text."
            "SimpleDateFormat`: not judged."
        ),
        "qualified_other_with_import",
        QUALIFIED_TYPE,
    ),
    (
        CONC_003,
        0,
        (
            "Only a plain `new SimpleDateFormat(...)` is an initialiser "
            "that counts: a parenthesised one, `(new SimpleDateFormat())`, "
            "is not judged (approved reading 19)."
        ),
        "parenthesised_initialiser",
        INIT_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A field with no modifier in a class is an instance field: "
            "`SimpleDateFormat format;` and `int count;` are not judged."
        ),
        "no_modifier_fields",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        TYPE_ONLY,
    ),
    (
        CONC_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        TYPE_ONLY,
    ),
]
