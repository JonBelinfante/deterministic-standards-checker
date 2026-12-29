# python-kind: library
"""The clauses of API-001, one for each statement.

A use of one of the JDK types `Vector`, `Hashtable`, `Stack`,
`Dictionary` or `StringBuffer` is a finding, at the first token of the
type name (a qualified name starts at its first part), as a declared
type (a field, a local variable, a parameter, the return type of a
method, a record component), in `new`, in `extends` or `implements`, or
as a type argument (the standard's position row for API-001). The count
is the default, once for each fault: `Vector<String> a = new
Vector<>();` is two findings. The name must be a JDK name (Definitions):
a single-type import of the `java.util` type, or the name written fully
qualified, or, for `StringBuffer`, a name in `java.lang` that the file
neither declares nor imports from elsewhere. A name from another package
that is not imported by name, a wildcard import and an import of another
package's type are not JDK names. The import line is not one of the
listed uses. A method annotated `@Override` is exempt in its signature
only: a legacy type in its body is a finding. An array is judged by its
element type, and the type of a pattern variable is a declared type, and
so is a type variable bound (`<T extends Vector<String>>`, Jon's reading
Q182). A method with no modifier and no annotation is judged like any
other. A two-part name such as `Stack.Vector` is not the type `Vector`.
A cast, `instanceof` with no pattern variable, a class literal, a static
member access and a constructor reference such as `Vector::new` are not
judged (Jon's reading Q177). The rule is judged in files of every kind.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_001 = "API-001"
MODERN = "modern_types"
FIELD_VECTOR = "field_vector"
OVERRIDE_SIGNATURE = "override_signature"
NOT_PARSED = "not_parsed"

FIELD_STRING_BUFFER = "field_string_buffer"

CLAUSES = [
    (
        API_001,
        0,
        (
            "A field declared `Vector` fails, at the first token of the "
            "type name."
        ),
        MODERN,
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A field declared `Hashtable` fails.",
        MODERN,
        "field_hashtable",
    ),
    (
        API_001,
        0,
        "A field declared `Stack` fails.",
        MODERN,
        "field_stack",
    ),
    (
        API_001,
        0,
        "A field declared `Dictionary` fails.",
        MODERN,
        "field_dictionary",
    ),
    (
        API_001,
        0,
        (
            "A field declared `StringBuffer` fails: the name is in "
            "`java.lang`, so it is a JDK name with no import."
        ),
        MODERN,
        FIELD_STRING_BUFFER,
    ),
    (
        API_001,
        0,
        "A local variable declared with one of the types fails.",
        MODERN,
        "local_variable",
    ),
    (
        API_001,
        0,
        "A parameter declared with one of the types fails.",
        MODERN,
        "parameter",
    ),
    (
        API_001,
        0,
        "The return type of a method that is one of the types fails.",
        MODERN,
        "return_type",
    ),
    (
        API_001,
        0,
        "A record component declared with one of the types fails.",
        MODERN,
        "record_component",
    ),
    (
        API_001,
        0,
        (
            "`new Vector<>()` fails, at the type name after `new`, "
            "whatever the declared type."
        ),
        MODERN,
        "new_vector",
    ),
    (
        API_001,
        0,
        "`new StringBuffer()` fails, with no import.",
        MODERN,
        "new_string_buffer",
    ),
    (
        API_001,
        0,
        "A class that extends one of the types fails, at the type name.",
        MODERN,
        "extends_class",
    ),
    (
        API_001,
        0,
        "A class that implements one of the types fails, at the type name.",
        MODERN,
        "implements_clause",
    ),
    (
        API_001,
        0,
        "One of the types as a type argument, `List<Vector<String>>`, fails.",
        MODERN,
        "type_argument",
    ),
    (
        API_001,
        0,
        (
            "`StringBuffer` as a type argument, `Map<String, "
            "StringBuffer>`, fails."
        ),
        MODERN,
        "type_argument_map",
    ),
    (
        API_001,
        0,
        (
            "A fully qualified `java.util.Vector` fails, at its first "
            "part, `java`."
        ),
        MODERN,
        "qualified_name",
    ),
    (
        API_001,
        0,
        "A fully qualified `java.lang.StringBuffer` fails, at `java`.",
        MODERN,
        "qualified_string_buffer",
    ),
    (
        API_001,
        0,
        (
            "Once for each fault: a declared type and a `new` of the "
            "same type on one line are two findings."
        ),
        MODERN,
        "two_findings",
    ),
    (
        API_001,
        0,
        (
            "A legacy type that is a type argument of another legacy "
            "type is a second finding, at its own name."
        ),
        MODERN,
        "nested_type_argument",
    ),
    (
        API_001,
        0,
        (
            "A method annotated `@Override` is not judged: a legacy "
            "type in its return type or parameter passes."
        ),
        OVERRIDE_SIGNATURE,
        "parameter",
    ),
    (
        API_001,
        0,
        (
            "Only the annotated method is exempt: a legacy type in "
            "another method of the same class fails."
        ),
        OVERRIDE_SIGNATURE,
        "override_other_method",
    ),
    (
        API_001,
        0,
        (
            "The exemption covers the signature only: a legacy type "
            "declared in the body of an `@Override` method fails."
        ),
        OVERRIDE_SIGNATURE,
        "override_body",
    ),
    (
        API_001,
        0,
        (
            "An array is judged by its element type: `Vector<String>[]` "
            "fails, at `Vector`."
        ),
        MODERN,
        "array_field",
    ),
    (
        API_001,
        0,
        (
            "The type of a pattern variable is a declared type: "
            "`other instanceof Vector<?> items` fails, at `Vector`."
        ),
        MODERN,
        "pattern_variable",
    ),
    (
        API_001,
        0,
        (
            "A type variable bound, `<T extends Vector<String>>`, "
            "fails, at `Vector`."
        ),
        MODERN,
        "type_bound",
    ),
    (
        API_001,
        0,
        (
            "A method with no modifier and no annotation, "
            "`Vector make()`, is judged: its return type fails."
        ),
        MODERN,
        "no_modifier_method",
    ),
    (
        API_001,
        0,
        (
            "A two-part name, `Stack.Vector`, with `import "
            "java.util.Stack;` is not the type `Vector`: not judged."
        ),
        "two_part_name",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A cast, `(Vector) other`, is not judged.",
        "cast_not_judged",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "An `instanceof` test with no pattern variable is not "
            "judged."
        ),
        "instance_of_not_judged",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A class literal, `Vector.class`, is not judged.",
        "class_literal_not_judged",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A static member access, `Stack.something()`, is not judged.",
        "static_access_not_judged",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A constructor reference, `Vector::new`, is not judged.",
        "constructor_reference_not_judged",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "A name from a wildcard import, `import java.util.*;`, is "
            "not a JDK name: not judged."
        ),
        "wildcard_import",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "A `Stack` imported by name from another package is not a "
            "JDK name: not judged."
        ),
        "other_package_import",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "A name from `java.util` that the file does not import is "
            "not a JDK name: not judged."
        ),
        "no_import",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "A `StringBuffer` that the file declares is not a JDK "
            "name: not judged."
        ),
        "declared_string_buffer",
        FIELD_STRING_BUFFER,
    ),
    (
        API_001,
        0,
        (
            "A `StringBuffer` imported from another package is not a "
            "JDK name: not judged."
        ),
        "imported_string_buffer",
        FIELD_STRING_BUFFER,
    ),
    (
        API_001,
        0,
        (
            "The import line of a legacy type is not a use, and is "
            "not a finding."
        ),
        "import_line_only",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "A qualified name of another package, "
            "`com.example.legacy.Vector` or `com.example.text.StringBuffer`, "
            "is not a JDK name: not judged."
        ),
        "qualified_other_package",
        "qualified_name",
    ),
    (
        API_001,
        0,
        (
            "Names that only look like one of the types, such as "
            "`StackTraceElement`, `Vectors`, `HashtableOwner`, a "
            "variable `stack` or `vector`, and `StringBuilder`, are "
            "not judged."
        ),
        "similar_names",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        (
            "The text of a type in a comment or in a string literal is "
            "not a use."
        ),
        "comment_and_string",
        FIELD_VECTOR,
    ),
    (
        API_001,
        0,
        "A file of kind application is judged.",
        MODERN,
        "application_kind",
    ),
    (
        API_001,
        0,
        "A file of kind test is judged.",
        MODERN,
        "test_kind",
    ),
    (
        API_001,
        0,
        "A file with no valid kind line is judged too.",
        MODERN,
        "no_kind_line",
    ),
    (
        API_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_VECTOR,
    ),
]
