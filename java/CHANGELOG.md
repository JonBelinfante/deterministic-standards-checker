# Changelog: the Java checker

## Unreleased

- The skeleton of the checker, with no rules.
- JAV-STRUCT-001 to JAV-STRUCT-003: a file that does not parse, syntax newer than Java 21, and the kind line. A newer form is reported once for each fault, at its own position (Java decision 005, amended).
- JAV-STRUCT-008 to JAV-STRUCT-010: the file is named after its first top-level type, its path ends with the package, and it is at most 500 lines (`max_file_lines`).
- JAV-NAME-001 to JAV-NAME-006: types in UpperCamelCase, methods and variables in lowerCamelCase (underscores allowed in a test method), constants and enum constants in UPPER_SNAKE_CASE, and packages in lower-case letters and digits.
- JAV-LAY-007 to JAV-LAY-011: a Unicode escape only inside a literal, one statement per line, one variable per declaration, an upper-case `L` on a `long` literal, and modifiers in the order of the Java Language Specification.
- JAV-LAY-001 to JAV-LAY-006: a file is UTF-8 with no byte order mark, ends its lines with LF, has no tab and no trailing white space, ends with exactly one newline, has no line over 100 characters, and holds no bidirectional-override or control character.
- JAV-STRUCT-004 to JAV-STRUCT-007 and JAV-STRUCT-011: an application has exactly one `public static void main(String[] args)`, a library or test has no `main`, every file declares a package and one top-level type, and the overloads of one method name stand together.
