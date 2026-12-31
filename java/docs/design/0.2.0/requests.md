# Java 0.2.0: requested rule changes

Status: input for the standard-drafter. Jon asked for these on 30 December 2026 and approved sending them to the drafter. No wording is approved yet.

The first 11 changes come from a trial of the released checker (0.1.0) on a real repository of 493 Java files. A prototype of each change cleared its findings; it has no tests. The prototype is in `prototype.diff` in this folder. It shows the behaviour that was tried. It is not release code and the wording below must not follow its shortcuts. The twelfth change is Jon's own.

Left out, on Jon's decision: JAV-ERR-001 (an empty `catch` whose variable is named `ignored`, which is an inline waiver, PRD F5), JAV-CONC-002 (public `synchronized` methods of a final class) and JAV-OPT-002 (`return null` from a method returning `Object`). The two limits `max_file_lines` and `max_class_fields` are a project setting and stay as they are.

## The 12 changes

| Rule | Do not report | Findings cleared | Risk |
| --- | --- | --- | --- |
| JAV-STRUCT-001 | a module declaration in a file named `module-info.java` | 6 | Medium: a broken module body also passes |
| JAV-ERR-004 | `throws Throwable` (never `Exception`) on a method that is not public or protected, or on the method of a `@FunctionalInterface` | 26 | Medium |
| JAV-IMP-005 | imports from `com.sun.net.httpserver` | 11 | Low: a supported JDK package |
| JAV-API-002 | date and calendar types in a test file, or in a file that imports from `java.time` | 8 | Medium: any file mixing old and new types passes |
| JAV-API-006 | access overrides in a file that calls `getRecordComponents` | 3 | Medium |
| JAV-ERR-002 | a `catch` around a `try` that only calls `close()`, as JAV-ERR-001 already allows | 1 | Low |
| JAV-TEST-002 | `Thread.sleep` of a literal 100 ms or less | 2 | Medium |
| JAV-API-007 | printing in a file whose type name ends in `Logger` | 1 | Medium |
| JAV-FUNC-003 | a record constructor whose whole body is `this(...)` | 1 | Low |
| JAV-IDIOM-008 | a public class with a private constructor, which a public record cannot have | 1 | Low |
| JAV-IMM-006 | a type written as `Optional<?>` | 1 | Low |
| JAV-NAME-011 | the exact method names `flatMap`, `andThen` and `orElse` (Jon: allow these; an exact-name exemption like `builder(...)`, not an addition to the verb list) | not counted | Low |

## What the drafter does

- For each rule, write the amended text, why and fix, following the same conventions as the approved rules, and keep each exemption as narrow as the evidence allows. Where a prototype shortcut is wider than its stated purpose, propose the narrower wording and say so. Examples: the `java.time` import test in JAV-API-002, the name test of JAV-API-007, the `getRecordComponents` test of JAV-API-006.
- Say for each change whether a principle link must change.
- List the decisions Jon must take, one question each, with a recommendation. Do not decide them.
- Say whether the standard's version must rise from 1 to 2, and why.
