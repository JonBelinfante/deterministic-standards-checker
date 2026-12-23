# Changelog: the Java checker

## Unreleased

- The skeleton of the checker, with no rules.
- JAV-STRUCT-001 to JAV-STRUCT-003: a file that does not parse, syntax newer than Java 21, and the kind line. A newer form is reported once for each fault, at its own position (Java decision 005, amended).
- JAV-STRUCT-008 to JAV-STRUCT-010: the file is named after its first top-level type, its path ends with the package, and it is at most 500 lines (`max_file_lines`).
