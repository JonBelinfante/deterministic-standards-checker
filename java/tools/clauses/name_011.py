# python-kind: library
"""The clauses of NAME-011, one for each statement.

A judged method whose first word (the letters before the first
upper-case letter, digit or underscore) is not on the pinned verb list
is a finding, at the name token of the method, once for each method.
Only a `void` method and a method with parameters are judged, in a
file of kind application or library. The exemptions are the ones the
text lists; each has a pass sample and a fail sample beside it that
the exemption does not reach. A name that does not start with a
lower-case letter has an empty first word, which is not a verb, so it
is a finding (`Item(String)`, `_item(String)`). A method of an
anonymous class or of an enum constant body is judged like any other.
"""

__all__ = ["CLAUSES"]

NAME_011 = "NAME-011"
VERB_FIRST = "verb_first"
FIRST_WORD_ENDS = "first_word_ends"
VERB_LIST_WORDS = "verb_list_words"
NOUN_WITH_PARAMETER = "noun_with_parameter"
NO_PARAMETERS_RETURNS_VALUE = "no_parameters_returns_value"
VOID_NO_PARAMETERS = "void_no_parameters"
VOID_NAMED_FOR_FIELD = "void_named_for_field"
BUILDER_PREFIX_TYPE = "builder_prefix_type"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_011,
        0,
        (
            "A method whose first word is a verb of the list passes; one "
            "whose first word is not on the list fails, at its name "
            "token."
        ),
        VERB_FIRST,
        NOUN_WITH_PARAMETER,
    ),
    (
        NAME_011,
        0,
        "The first word ends before the first upper-case letter.",
        FIRST_WORD_ENDS,
        "noun_before_capital",
    ),
    (
        NAME_011,
        0,
        "The first word ends before the first digit.",
        FIRST_WORD_ENDS,
        "noun_before_digit",
    ),
    (
        NAME_011,
        0,
        "The first word ends before the first underscore.",
        FIRST_WORD_ENDS,
        "noun_before_underscore",
    ),
    (
        NAME_011,
        0,
        (
            "The whole first word must be on the list: a word that only "
            "begins with a listed verb fails."
        ),
        VERB_LIST_WORDS,
        "verb_prefix_word",
    ),
    (
        NAME_011,
        0,
        (
            "A name that is one listed word passes, the prepositions and "
            "prefixes of the list included."
        ),
        VERB_LIST_WORDS,
        NOUN_WITH_PARAMETER,
    ),
    (
        NAME_011,
        0,
        "A constructor is not judged.",
        "constructor_not_judged",
        NOUN_WITH_PARAMETER,
    ),
    (
        NAME_011,
        0,
        (
            "A method annotated `@Override` is not judged; the same "
            "method without it is."
        ),
        "override_not_judged",
        "override_missing",
    ),
    (
        NAME_011,
        0,
        (
            "A method named `main` is not judged; another method of an "
            "application is."
        ),
        "main_not_judged",
        "application_judged",
    ),
    (
        NAME_011,
        0,
        (
            "`equals(Object)`, `hashCode()` and `toString()` are not "
            "judged, without `@Override` too."
        ),
        "equals_hash_code_to_string",
        "equals_other_type",
    ),
    (
        NAME_011,
        0,
        (
            "`equals` with a primitive parameter is not `equals(Object)`, "
            "and is judged."
        ),
        "equals_hash_code_to_string",
        "equals_primitive",
    ),
    (
        NAME_011,
        0,
        (
            "`equals(java.lang.Object)` written in full and "
            "`@java.lang.Override` are exempt like the short forms."
        ),
        "qualified_object_and_override",
        "override_missing",
    ),
    (
        NAME_011,
        0,
        (
            "A method in the body of an anonymous class is judged like "
            "any other."
        ),
        VERB_FIRST,
        "anonymous_class_method",
    ),
    (
        NAME_011,
        0,
        (
            "A method of an anonymous class annotated `@Override` is not "
            "judged; the same method without it is."
        ),
        "anonymous_class_override",
        "anonymous_class_method",
    ),
    (
        NAME_011,
        0,
        (
            "A method in the body of an enum constant is judged like any "
            "other."
        ),
        "enum_constant_body_method",
        "enum_constant_body_method",
    ),
    (
        NAME_011,
        0,
        (
            "A name that starts with an upper-case letter has an empty "
            "first word, which is not a verb, and is a finding."
        ),
        VERB_FIRST,
        "name_starts_upper",
    ),
    (
        NAME_011,
        0,
        (
            "A name that starts with an underscore has an empty first "
            "word, which is not a verb, and is a finding."
        ),
        VERB_FIRST,
        "name_starts_underscore",
    ),
    (
        NAME_011,
        0,
        (
            "`builder(...)` with a parameter is not judged; another name "
            "that starts with `builder` is."
        ),
        "builder_any_parameters",
        "builder_for",
    ),
    (
        NAME_011,
        0,
        (
            "`flatMap`, `andThen` and `orElse` are not judged, with any "
            "parameters; `orElseGet` and `orElseThrow` are."
        ),
        "chaining_names",
        "or_else_get",
    ),
    (
        NAME_011,
        0,
        (
            "The name is exactly one of the three, letter case included: "
            "`flatMapToInt`, `flatmap`, `andThenRun` and `and` are "
            "judged."
        ),
        "chaining_names",
        "chaining_look_alikes",
    ),
    (
        NAME_011,
        0,
        (
            "A method declared in an annotation type is not judged; a "
            "method of an interface is."
        ),
        "annotation_element",
        "interface_method",
    ),
    (
        NAME_011,
        0,
        (
            "A `void` method with no parameters is not judged in an "
            "annotation type; in a class it is."
        ),
        "annotation_void_element",
        VOID_NO_PARAMETERS,
    ),
    (
        NAME_011,
        0,
        "A method whose first word is `on` or `new` is not judged.",
        "on_and_new",
        "once_not_on",
    ),
    (
        NAME_011,
        0,
        (
            "A first word that only begins with `new` is another word, "
            "and is judged."
        ),
        "on_and_new",
        "newline_not_new",
    ),
    (
        NAME_011,
        0,
        (
            "A method with no parameters that returns a value is not "
            "judged; a `void` method with no parameters is."
        ),
        NO_PARAMETERS_RETURNS_VALUE,
        VOID_NO_PARAMETERS,
    ),
    (
        NAME_011,
        0,
        "A method that returns a value and has a parameter is judged.",
        NO_PARAMETERS_RETURNS_VALUE,
        "value_with_parameter",
    ),
    (
        NAME_011,
        0,
        (
            "A method with no parameters named like a field of its own "
            "class is not judged."
        ),
        VOID_NAMED_FOR_FIELD,
        VOID_NO_PARAMETERS,
    ),
    (
        NAME_011,
        0,
        (
            "A method with no parameters named like a record component "
            "of its own record is not judged."
        ),
        "void_named_for_record_component",
        VOID_NO_PARAMETERS,
    ),
    (
        NAME_011,
        0,
        "A method with a parameter named like a field is judged.",
        VOID_NAMED_FOR_FIELD,
        "field_name_with_parameter",
    ),
    (
        NAME_011,
        0,
        (
            "A field of another class, here the enclosing one, does not "
            "exempt the method."
        ),
        VOID_NAMED_FOR_FIELD,
        "field_of_other_class",
    ),
    (
        NAME_011,
        0,
        (
            "No method of a type whose name ends in `Builder` is judged; "
            "a type whose name starts with `Builder` gets no exemption."
        ),
        "widget_builder",
        BUILDER_PREFIX_TYPE,
    ),
    (
        NAME_011,
        0,
        "A nested type named `Builder` ends in `Builder`.",
        "builder_nested_type",
        BUILDER_PREFIX_TYPE,
    ),
    (
        NAME_011,
        0,
        (
            "A method of a `PizzaBuilder` that is named for no field, "
            "`cheese(String)`, is not judged."
        ),
        "pizza_builder",
        BUILDER_PREFIX_TYPE,
    ),
    (
        NAME_011,
        0,
        "A static method is judged.",
        VERB_FIRST,
        "static_method",
    ),
    (
        NAME_011,
        0,
        "Once per fault: each badly named method is a finding.",
        VERB_FIRST,
        "two_bad_methods",
    ),
    (
        NAME_011,
        0,
        "A test is not judged.",
        "test_not_judged",
        NOUN_WITH_PARAMETER,
    ),
    (
        NAME_011,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        NOUN_WITH_PARAMETER,
    ),
    (
        NAME_011,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NOUN_WITH_PARAMETER,
    ),
]
