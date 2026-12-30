# python-kind: library
"""The clauses of API-002, one for each statement.

A use of `java.util.Date`, `java.util.Calendar` or
`java.util.GregorianCalendar` is a finding, at the first token of the
type name (a qualified name starts at its first part; the standard's
position row for API-002), once for each fault. The name must be a JDK
name (Definitions) and must be the `java.util` type: a type of the same
simple name from another package (`java.sql.Date`), a wildcard import, a
type the file declares, and a name with no import are not judged.

The import line of the type is not a use and is not a finding (Jon's
reading Q177). Any other occurrence of the name is a use, in a type
position or not: `Calendar.getInstance()`, `Date.class`, `Date::new`, an
array of the type, a type variable bound and a pattern variable are
findings, at the first token of the name.

A two-part type name, `Calendar.Date`, is a nested type and is not the
type `Calendar` or `Date`: not judged. A call is judged by the root of
its chain. The root must be a name of one of the types, so `new
Foo().run()` and `"s".length()` are not judged, nor is a root that names
another type (`java.util.List.of()`, `java.sql.Date.valueOf(s)`) or that
has a call in its name (`java.util().Date.from(x)`).
`java.util.Date.from(x)` in a field and `java.util.Calendar.
getInstance()` are findings, at `java`.

The rule applies to the kinds application and library only: a test, and
a file with no valid kind line, are not judged. A use in a method or
constructor that itself converts to or from `java.time` is not judged;
its clauses are in the second part, `api_002_b.py`.

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_002 = "API-002"
JAVA_TIME = "java_time_types"
FIELD_DATE = "field_date"
NOT_PARSED = "not_parsed"

GET_INSTANCE = "get_instance"
QUALIFIED_FROM_CALL = "qualified_from_call"

CLAUSES = [
    (
        API_002,
        0,
        (
            "A field declared `java.util.Date` fails, at the first "
            "token of the type name, `java`."
        ),
        JAVA_TIME,
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        "A field declared `java.util.Calendar` fails.",
        JAVA_TIME,
        "field_calendar",
    ),
    (
        API_002,
        0,
        "A field declared `java.util.GregorianCalendar` fails.",
        JAVA_TIME,
        "field_gregorian_calendar",
    ),
    (
        API_002,
        0,
        "A local variable of the type fails.",
        JAVA_TIME,
        "local_variable",
    ),
    (
        API_002,
        0,
        "A parameter of the type fails.",
        JAVA_TIME,
        "parameter",
    ),
    (
        API_002,
        0,
        "The return type of a method that is the type fails.",
        JAVA_TIME,
        "return_type",
    ),
    (
        API_002,
        0,
        "`new java.util.Date()` fails, at the type name after `new`.",
        JAVA_TIME,
        "new_date",
    ),
    (
        API_002,
        0,
        "A class that extends the type fails, at the type name.",
        JAVA_TIME,
        "extends_class",
    ),
    (
        API_002,
        0,
        "The type as a type argument fails, at the type name.",
        JAVA_TIME,
        "type_argument",
    ),
    (
        API_002,
        0,
        "The type in a cast fails, at the type name.",
        JAVA_TIME,
        "cast",
    ),
    (
        API_002,
        0,
        "The type in an `instanceof` test fails, at the type name.",
        JAVA_TIME,
        "instance_of",
    ),
    (
        API_002,
        0,
        (
            "A method annotated `@Override` is judged too: unlike "
            "API-001, there is no exemption."
        ),
        JAVA_TIME,
        "override_method",
    ),
    (
        API_002,
        0,
        (
            "Once for each fault: a declared type and a `new` of the "
            "type on one line are two findings."
        ),
        JAVA_TIME,
        "two_findings",
    ),
    (
        API_002,
        0,
        (
            "A field declared `Date`, with `import java.util.Date;`, "
            "fails at the type name in the declaration."
        ),
        JAVA_TIME,
        "import_date",
    ),
    (
        API_002,
        0,
        "A field declared `Calendar`, with the import, fails.",
        JAVA_TIME,
        "import_calendar",
    ),
    (
        API_002,
        0,
        "A field declared `GregorianCalendar`, with the import, fails.",
        JAVA_TIME,
        "import_gregorian_calendar",
    ),
    (
        API_002,
        0,
        "`new Date()`, with the import, fails, at `Date` after `new`.",
        JAVA_TIME,
        "import_new",
    ),
    (
        API_002,
        0,
        (
            "Once for each fault: `Date start = new Date();` is two "
            "findings, and the import line is none."
        ),
        JAVA_TIME,
        "import_two_findings",
    ),
    (
        API_002,
        0,
        (
            "The import lines of the three types, with no use, are not "
            "findings."
        ),
        "import_line_only",
        "import_date",
    ),
    (
        API_002,
        0,
        (
            "A static call, `Calendar.getInstance()`, is a use: it "
            "fails, at `Calendar`."
        ),
        JAVA_TIME,
        GET_INSTANCE,
    ),
    (
        API_002,
        0,
        "A class literal, `Date.class`, is a use: it fails, at `Date`.",
        JAVA_TIME,
        "class_literal",
    ),
    (
        API_002,
        0,
        (
            "A constructor reference, `Date::new`, is a use: it fails, "
            "at `Date`."
        ),
        JAVA_TIME,
        "constructor_reference",
    ),
    (
        API_002,
        0,
        "An array of the type, `Date[]`, fails, at `Date`.",
        JAVA_TIME,
        "array_field",
    ),
    (
        API_002,
        0,
        (
            "A type variable bound, `T extends Date`, fails, at "
            "`Date`."
        ),
        JAVA_TIME,
        "type_bound",
    ),
    (
        API_002,
        0,
        (
            "The type of a pattern variable, `other instanceof Date "
            "day`, fails, at `Date`."
        ),
        JAVA_TIME,
        "pattern_variable",
    ),
    (
        API_002,
        0,
        (
            "A static call on the fully qualified name in a field, "
            "`java.util.Date.from(x)`, fails, at `java`."
        ),
        JAVA_TIME,
        QUALIFIED_FROM_CALL,
    ),
    (
        API_002,
        0,
        (
            "`java.util.Calendar.getInstance()` fails, at `java`."
        ),
        JAVA_TIME,
        "qualified_get_instance",
    ),
    (
        API_002,
        0,
        (
            "A two-part type name, `Calendar.Date`, with `import "
            "java.util.Calendar;` is not judged."
        ),
        "calendar_nested_date",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A call chain whose root is not a name, `new Foo().run()` "
            "and `\"s\".length()`, is not judged."
        ),
        "non_name_chain",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A root that is a call, `java.util().Date.from(x)`, is not "
            "a qualified name `java.util`: not judged."
        ),
        "call_on_call_name",
        QUALIFIED_FROM_CALL,
    ),
    (
        API_002,
        0,
        (
            "`java.util.List.of()` is a call on another type of "
            "`java.util`: not judged."
        ),
        "qualified_list_call",
        QUALIFIED_FROM_CALL,
    ),
    (
        API_002,
        0,
        (
            "`java.sql.Date.valueOf(s)` is a call on another type "
            "named `Date`: not judged."
        ),
        "qualified_sql_date_call",
        QUALIFIED_FROM_CALL,
    ),
    (
        API_002,
        0,
        (
            "With `import java.util.List;`, `List.of(1)` is not "
            "judged."
        ),
        "list_static_call",
        GET_INSTANCE,
    ),
    (
        API_002,
        0,
        (
            "A `Date` that the file declares, with `Date.valueOf(s)`, "
            "is not judged."
        ),
        "declared_date_call",
        GET_INSTANCE,
    ),
    (
        API_002,
        0,
        (
            "A `Date` imported from `java.sql`, with `Date.valueOf(s)`, "
            "is not judged."
        ),
        "sql_date_call",
        GET_INSTANCE,
    ),
    (
        API_002,
        0,
        (
            "A name from a wildcard import, `import java.util.*;`, is "
            "not a JDK name: not judged."
        ),
        "wildcard_import",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "`java.sql.Date` imported by name is a JDK name but not "
            "`java.util.Date`: not judged."
        ),
        "sql_date",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A `Calendar` imported by name from another package is "
            "not a JDK name: not judged."
        ),
        "other_package_import",
        "field_calendar",
    ),
    (
        API_002,
        0,
        (
            "`Date`, `Calendar` and `GregorianCalendar` with no import "
            "are not JDK names: not judged."
        ),
        "no_import",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A `Date` or `Calendar` that the file declares is not a "
            "JDK name: not judged."
        ),
        "declared_in_file",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A qualified name of another package, `com.example.time.Date` "
            "or `java.sql.Date`, is not judged."
        ),
        "qualified_other_package",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "Names that only look like one of the types, such as "
            "`LocalDate`, `DateTimeFormatter`, `Dates`, `CalendarView` "
            "and a variable `date`, are not judged."
        ),
        "similar_names",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "The text of a type in a comment or in a string literal is "
            "not a use."
        ),
        "comment_and_string",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        "A file of kind application is judged.",
        JAVA_TIME,
        "application_kind",
    ),
    (
        API_002,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line_not_judged",
        FIELD_DATE,
    ),
    (
        API_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_DATE,
    ),
]
