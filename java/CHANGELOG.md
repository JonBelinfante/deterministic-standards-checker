# Changelog: the Java checker

## Unreleased

- The skeleton of the checker, with no rules.
- JAV-STRUCT-001 to JAV-STRUCT-003: a file that does not parse, syntax newer than Java 21, and the kind line. A newer form is reported once for each fault, at its own position (Java decision 005, amended).
- JAV-STRUCT-008 to JAV-STRUCT-010: the file is named after its first top-level type, its path ends with the package, and it is at most 500 lines (`max_file_lines`).
- JAV-NAME-001 to JAV-NAME-006: names of types, methods, variables, constants, enum constants and packages follow the house case (UpperCamelCase, lowerCamelCase, UPPER_SNAKE_CASE, lower-case packages).
