# python-kind: library
"""The clauses of ANN-001, one for each statement.

The annotations that stand before the modifiers of a type, a method or a
constructor are each on a line of their own: nothing but white space or
a comment is on the line before the annotation's first token, and
nothing but a comment is after its last token. The finding is at the `@`
of each annotation that shares a line (the standard's position row for
ANN-001), once for each such annotation: two annotations on one line
give two findings, and an annotation on its own line beside one that
shares its line is not reported. A type or a constructor that has no
modifier is judged too. Not judged: an annotation that follows a
modifier; a leading annotation of a method that has no modifier; an
annotation on a parameter, a local variable, a record component, an enum
constant or a field; an annotation inside a type. The rule is for every
kind: a file of kind application, library or test is judged, and so is a
file with no valid kind line. A file that does not parse is judged by
STRUCT-001 only.

Read as the text says: a type is a class, an interface, an enum, a
record or an annotation type, member or local; the `@` of `@interface`
is a keyword and not an annotation; a compact constructor of a record is
a constructor.
"""

__all__ = ["CLAUSES"]

ANN_001 = "ANN-001"
OWN_LINES = "own_lines"
TYPES_OWN_LINE = "types_own_line"
CONSTRUCTORS_OWN_LINE = "constructors_own_line"
METHOD_SAME_LINE = "method_same_line"
NOT_PARSED = "not_parsed"

MULTILINE_ARGUMENTS = "multiline_arguments"

CLAUSES = [
    (
        ANN_001,
        0,
        (
            "An annotation that shares its line with the modifiers of a "
            "method fails, at its `@`."
        ),
        OWN_LINES,
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation with arguments is judged as one without: "
            "`@Named(\"run\") public void run()` fails."
        ),
        "arguments_own_line",
        "annotation_with_arguments",
    ),
    (
        ANN_001,
        0,
        (
            "Two annotations on one line, above the declaration, are two "
            "findings, each at its own `@`."
        ),
        OWN_LINES,
        "two_on_one_line",
    ),
    (
        ANN_001,
        0,
        (
            "Only the annotation that shares its line is reported: an "
            "annotation on its own line, above one that shares, is not."
        ),
        OWN_LINES,
        "one_of_two_shares",
    ),
    (
        ANN_001,
        0,
        "An annotation that shares its line with a class fails.",
        TYPES_OWN_LINE,
        "class_same_line",
    ),
    (
        ANN_001,
        0,
        "An annotation that shares its line with an interface fails.",
        TYPES_OWN_LINE,
        "interface_same_line",
    ),
    (
        ANN_001,
        0,
        "An annotation that shares its line with an enum fails.",
        TYPES_OWN_LINE,
        "enum_same_line",
    ),
    (
        ANN_001,
        0,
        "An annotation that shares its line with a record fails.",
        TYPES_OWN_LINE,
        "record_same_line",
    ),
    (
        ANN_001,
        0,
        (
            "An annotation that shares its line with an annotation type "
            "fails, at the `@` of the annotation and not at the `@` of "
            "`@interface`."
        ),
        TYPES_OWN_LINE,
        "annotation_type_same_line",
    ),
    (
        ANN_001,
        0,
        (
            "The `@` of the keyword `@interface` is not an annotation: "
            "`public @interface Name` is not judged."
        ),
        "at_interface_keyword",
        "annotation_type_same_line",
    ),
    (
        ANN_001,
        0,
        (
            "A type that has no modifier is judged too: "
            "`@Entity class Order {` fails."
        ),
        TYPES_OWN_LINE,
        "type_no_modifier",
    ),
    (
        ANN_001,
        0,
        "A nested type is judged too.",
        TYPES_OWN_LINE,
        "nested_type",
    ),
    (
        ANN_001,
        0,
        (
            "A type declared inside a method (a local type) is judged "
            "too, though it has no modifier."
        ),
        "local_type_own_line",
        "local_type",
    ),
    (
        ANN_001,
        0,
        (
            "An annotation that shares its line with the modifiers of a "
            "constructor fails."
        ),
        CONSTRUCTORS_OWN_LINE,
        "constructor_same_line",
    ),
    (
        ANN_001,
        0,
        (
            "A constructor that has no modifier is judged too: "
            "`@Inject Service(Dep dep) {` fails."
        ),
        CONSTRUCTORS_OWN_LINE,
        "constructor_no_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "A generic constructor that has no modifier is judged too: "
            "`@Inject <T> Service(T dep) {` fails."
        ),
        CONSTRUCTORS_OWN_LINE,
        "generic_constructor_no_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "A compact constructor of a record is a constructor: an "
            "annotation that shares its line with its modifier fails."
        ),
        CONSTRUCTORS_OWN_LINE,
        "compact_constructor_same_line",
    ),
    (
        ANN_001,
        0,
        "A compact constructor that has no modifier is judged too.",
        CONSTRUCTORS_OWN_LINE,
        "compact_constructor_no_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "A default method of an interface has the modifier `default` "
            "and is judged: an annotation on its line fails."
        ),
        "default_method_own_line",
        "interface_default_method",
    ),
    (
        ANN_001,
        0,
        (
            "An annotation that follows a modifier is not judged: "
            "`public @Nullable String name()` passes."
        ),
        "annotation_after_modifier",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "In `@A public @B String m()` only the leading `@A` is "
            "reported, at its `@`; `@B` follows a modifier."
        ),
        "annotation_after_modifier",
        "leading_judged_trailing_not",
    ),
    (
        ANN_001,
        0,
        (
            "A leading annotation of a method that has no modifier is "
            "not judged (`@Nullable String find(String key);` in an "
            "interface), with one annotation, with two, and before type "
            "parameters."
        ),
        "method_without_modifier",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "A leading annotation of a package-private method of a class "
            "is not judged either."
        ),
        "package_private_method",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation on a parameter is not judged, though it "
            "shares its line."
        ),
        "parameter_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation on a local variable is not judged, though it "
            "shares its line."
        ),
        "local_variable_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation on a record component is not judged, though "
            "it shares its line."
        ),
        "record_component_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation on an enum constant is not judged, though it "
            "shares its line."
        ),
        "enum_constant_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation on a field is not judged, though it shares "
            "its line, also before the modifiers."
        ),
        "field_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation inside a type (`List<@Nullable String>`) is "
            "not judged."
        ),
        "type_use_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "A comment before the annotation on its line is allowed: "
            "a block comment and a Javadoc comment."
        ),
        "comment_before_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "A comment after the annotation on its line is allowed: a "
            "line comment and a block comment."
        ),
        "comment_after_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "A comment between the annotation and a modifier on the "
            "same line does not help: the modifier is not a comment."
        ),
        OWN_LINES,
        "comment_then_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "Code before the annotation on its line fails, at its `@`: "
            "an opening brace."
        ),
        OWN_LINES,
        "after_open_brace",
    ),
    (
        ANN_001,
        0,
        (
            "Code before the annotation on its line fails, at its `@`: "
            "a member that ends on the same line."
        ),
        OWN_LINES,
        "after_previous_member",
    ),
    (
        ANN_001,
        0,
        (
            "An annotation whose arguments run over several lines "
            "passes when nothing follows its closing parenthesis."
        ),
        MULTILINE_ARGUMENTS,
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation whose arguments run over several lines fails "
            "when a modifier follows its closing parenthesis, at its "
            "`@` on the first line."
        ),
        MULTILINE_ARGUMENTS,
        "multiline_then_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "Text in a comment or a string that looks like an "
            "annotation before a modifier is not an annotation."
        ),
        "text_not_annotation",
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        "A file of kind application is judged.",
        OWN_LINES,
        "application_kind",
    ),
    (
        ANN_001,
        0,
        "A file of kind test is judged.",
        OWN_LINES,
        "test_kind_judged",
    ),
    (
        ANN_001,
        0,
        (
            "A file with no valid kind line is judged: the rule is for "
            "all kinds."
        ),
        OWN_LINES,
        "no_kind_line",
    ),
    (
        ANN_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        METHOD_SAME_LINE,
    ),
    (
        ANN_001,
        0,
        (
            "An annotation that is the first token of the file, with "
            "nothing before it and a line break after it, passes."
        ),
        "first_token_annotation",
        "type_no_modifier",
    ),
    (
        ANN_001,
        0,
        (
            "Code before the annotation on its line fails, at its `@`: "
            "a stray `;` that is the token before it."
        ),
        TYPES_OWN_LINE,
        "stray_semicolon_before",
    ),
    (
        ANN_001,
        0,
        (
            "Code before the annotation on its line fails, at its `@`: "
            "an opening brace that is on a line of its own after the "
            "head of the class."
        ),
        OWN_LINES,
        "after_brace_on_own_line",
    ),
    (
        ANN_001,
        0,
        (
            "Code before the annotation on its line fails, at its `@`: "
            "a closing brace at the start of the line."
        ),
        TYPES_OWN_LINE,
        "after_closing_brace_column_zero",
    ),
    (
        ANN_001,
        0,
        (
            "An annotation whose arguments run over several lines fails "
            "when code follows its closing parenthesis on that line, at "
            "its `@` on the first line, even when the parenthesis is at "
            "the start of its line."
        ),
        MULTILINE_ARGUMENTS,
        "closing_parenthesis_then_code",
    ),
    (
        ANN_001,
        0,
        (
            "Code after the annotation on its line fails, at its `@`, "
            "even when it is a single token: `@Entity public` and then "
            "a line break."
        ),
        TYPES_OWN_LINE,
        "one_token_after",
    ),
]
