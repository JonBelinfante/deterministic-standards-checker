# Java standard: draft rule families

Status: superseded on 21 December 2026 by the approved standard `java/docs/java-standard.md` (107 rules). This is the draft 2 grouping, kept as design history. Jon dropped LAMBDA-003, LAMBDA-004 and CLS-003 and kept OPT-004; the "proposed for drop" marks below are history, and the lists below that name the three dropped rules, `Manager` in CLS-004 or the old test-exemption list are out of date. The 110 candidate rules are in `java-standard-candidates.json` (full text, reason, fix, principles and sources for each); this document groups them, says how each is decided, and marks the ones to test on real code. Choices that are Jon's are in `java-standard-decisions.md`, and a rule that depends on one says so ("depends on B3"). IDs may still change.

## Ground rules for every rule

A rule is admitted only if all four hold. There are no waivers and no warning tier, so a rule with common legitimate exceptions is narrowed until it has none, or dropped.

1. **Decidable from one file.** Its tree, its tokens or its bytes settle it. Nothing is run, imported, compiled or followed. No other file is read. The one fact about the file's place that a rule uses is its path relative to the root the caller names (STRUCT-008, STRUCT-009).
2. **A bright line.** A fixed number, a named shape or a closed list.
3. **One named fix**, written in a form that itself passes the standard.
4. **No common legitimate use** of the thing it forbids.

**Baseline.** The files judged are Java 21, without preview features (Jon's decision: one baseline, no Java 17 version). The checker is standard-library Python 3.12 or later, with its own Java lexer and parser. Its output is the same on every supported interpreter.

**Kinds (depends on A2).** A file declares its kind on line 1 (STRUCT-003): `application`, `library` or `test`. The Profiles column uses **A**, **L** and **T**. The checker never infers the kind (F7).

**Layout (depends on A6).** Layout rules are kept to what the verdict needs. A formatter owns indentation, blank lines, spacing and wrapping. A formatter used with this standard must be set to a column limit of 100 (the Google style); google-java-format is the natural choice.

**Thresholds (depends on A5).** Every number is shown in the rule text. Which are tunable is decided in A5.

**Citations.** A bare letter and number (A5, B3, C4) is a decision in `java-standard-decisions.md`. "F7" is a PRD requirement.

**Proxy rules.** A proxy rule detects a recognisable form of a weaker choice, and is kept only if it flags no acceptable code. The proxy-tester is to try the rules marked **proxy** below.

## Definitions

- **JDK name (the rule of one file).** A simple name refers to a JDK type when the file has a single-type import of that type (`import java.util.List;`), or writes the type fully qualified, or the type is in `java.lang` and the file neither declares nor imports another type with that simple name. A name from any other package that is not imported by name is never taken to be a JDK type, because it may be a type of the same package, which one file cannot see (JLS 7.5, 7.6). IMP-001 bans wildcard imports, which makes this sound. Every rule that names a JDK type uses this definition and says "JDK name". A same-package class that shadows a `java.lang` name (a class called `Thread` in the file's own package) is a known gap: the checker takes the name as the JDK type. Depends on C2.
- **Public API.** A type, method, constructor or field is public API when it is `public` or `protected` and every type that encloses it is `public` or `protected` (a top-level type must be `public`). A method annotated `@Override` and an enum constant are exempt from DOC-001. Depends on B7.
- **Method lines.** From the first annotation or modifier of the declaration to its closing brace. Blank and comment lines count. A Javadoc comment before the declaration does not.
- **Accessor (for CLS-001).** A method named `getX`, `isX` or `setX` whose body is one statement.
- **Used import (IMP-002).** An import is used when its simple name appears as an identifier token outside the import lines, or inside a Javadoc `{@link}`, `{@linkplain}`, `@see`, `@throws` or `@exception`.
- **Pinned lists.** Four lists belong to the checker and never come from the running interpreter: the 43 interfaces of `java.util.function` with their shapes (LAMBDA-001, LAMBDA-003), the JDK types named in TYPE-001, TYPE-002, API-001, API-002 and IMM-004, the immutable types of NAME-004, and the markers of CMT-003. The pinned lists are fixed per version of the checker.
- **Complexity.** 1 plus one for each decision point named in FUNC-001. A `case` label counts once however many constants it lists; `default` does not count; a lambda's decisions count in its method; a class declared inside a method is counted on its own.

## Summary

| # | Family | Prefix | Judges | Rules | Source of the decision |
| --- | --- | --- | --- | --- | --- |
| 1 | Structure | STRUCT | Parse, baseline syntax, kind, entry point, file shape, file size | 11 | tree, bytes, path |
| 2 | Layout | LAY | Encoding, line endings, tabs, trailing white space, line length, escapes, statements and declarations per line, modifier order | 11 | bytes, tokens |
| 3 | Naming | NAME | Case styles, ASCII identifiers, single letters, test names | 10 | tree |
| 4 | Imports | IMP | Wildcards, unused, redundant, order, internal packages | 5 | tree |
| 5 | Types | TYPE | Interfaces over concrete types, raw types, diamond, array style | 4 | tree |
| 6 | Methods | FUNC | Complexity, length, parameters, nesting, returns, flag parameters | 6 | tree |
| 7 | Magic numbers | NUM | Unnamed numbers | 1 | tree |
| 8 | Control flow | FLOW | Braces, nested conditionals, boolean returns, literal comparisons | 7 | tree |
| 9 | Modern idioms | IDIOM | Arrow switch, switch expressions, patterns, text blocks, records, streams | 10 | tree |
| 10 | Lambdas | LAMBDA | Anonymous classes, method references, functional interfaces | 4 | tree |
| 11 | Classes | CLS | Size, cohesion and name proxies for single responsibility, `equals`, `@Override` | 6 | tree |
| 12 | Exceptions | ERR | Empty and broad catches, stack traces, `throws`, cause, resources, `finally` | 7 | tree |
| 13 | Immutability | IMM | Final fields, public fields, static state, returned collections, `Optional` fields | 6 | tree |
| 14 | Null and Optional | OPT | Null returns, null-check shapes | 5 | tree |
| 15 | Legacy and risky APIs | API | Legacy types, `Date`, `finalize`, `System.exit`, `Runtime.exec`, `setAccessible` | 6 | tree |
| 16 | Concurrency | CONC | Raw `Thread`, `synchronized` public methods | 2 | tree |
| 17 | Documentation | DOC | Javadoc presence, shape and placement | 5 | tree, comments |
| 18 | Comments | CMT | Commented-out code, to-dos, suppression comments and annotations | 4 | tokens, tree |

110 rules in 18 families. For comparison: Bash has 177 rules in 30 families, Python 189 in 23, Compose 43 in 9 and Dockerfile 52 in 15.

In the tables, **proxy** means the proxy-tester should try the rule, and **NT** means it is likely to be "not tested on real code" because the proxy set has little or no code of that kind. Full texts are in the candidates file.

## 1. Structure (STRUCT)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| STRUCT-001 | The file parses as Java 21. A file that does not parse gets no other findings. | all | |
| STRUCT-002 | No newer or preview syntax, by name: `_` unnamed variables and patterns, string templates, compact source files, `import module`, statements before `super(...)`, primitive patterns. | all | NT (the proxy set has none by design) |
| STRUCT-003 | Line 1 is `// java-kind: application`, `library` or `test`. | all | NT (no real file has the line; do not judge it on real files) |
| STRUCT-004 | An application has exactly one `public static void main(String[])`. | A | |
| STRUCT-005 | A library or test has no `main`. | L, T | |
| STRUCT-006 | The file declares a package. | all | |
| STRUCT-007 | Exactly one top-level type per file (a house convention, B6); `package-info.java` exempt. | all | narrowed on the proxy test |
| STRUCT-008 | The file is named after its top-level type; `package-info.java` exempt. | all | narrowed with STRUCT-007 |
| STRUCT-009 | The file's folder path ends with the package's folders (B10). | all | NT: not tested (a detector gets no path) |
| STRUCT-010 | At most 500 lines. | all | proxy |
| STRUCT-011 | Overloads are declared together. | all | |

## 2. Layout (LAY)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| LAY-001 | Valid UTF-8, no byte order mark. | all | |
| LAY-002 | LF line endings only. | all | |
| LAY-003 | No tab character. | all | |
| LAY-004 | No trailing white space; exactly one final newline. | all | |
| LAY-005 | No line over 100 characters (package, import, text-block and URL-only lines exempt). | all | proxy |
| LAY-006 | No bidirectional-override or control character. | all | |
| LAY-007 | A `\u` escape only inside a string, character or text-block literal (A4). | all | |
| LAY-008 | One statement per line. | all | |
| LAY-009 | One variable per declaration (a `for` header is exempt). | all | |
| LAY-010 | A `long` literal ends in `L`. | all | |
| LAY-011 | Modifiers in the JLS order. | all | |

## 3. Naming (NAME)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| NAME-001 | Types are UpperCamelCase. | all | |
| NAME-002 | Methods are lowerCamelCase (a test may use underscores between parts). | all | |
| NAME-003 | Fields, parameters, locals, components, lambda and pattern variables, catch parameters are lowerCamelCase. | all | |
| NAME-004 | A `static final` field of a primitive, boxed, `String` or other listed immutable type is UPPER_SNAKE_CASE (B8); `serialVersionUID` exempt. | all | narrowed on the proxy test |
| NAME-005 | Enum constants are UPPER_SNAKE_CASE. | all | |
| NAME-006 | Packages are lower-case ASCII with no underscore. | all | |
| NAME-007 | Type variables are one capital (and a digit) or end in `T`. | all | |
| NAME-008 | Identifiers use ASCII letters, digits and `_` only (A3). | all | |
| NAME-009 | No single-letter name except `i`, `j`, `k` in a `for` header, `e` in a catch, type variables and lambda parameters. | all | proxy |
| NAME-010 | A test's top-level type ends in `Test`, `Tests` or `IT`. | T | NT |

## 4. Imports (IMP)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| IMP-001 | No wildcard import. | all | |
| IMP-002 | No unused import (see Definitions). | all | proxy |
| IMP-003 | No repeated import, no `java.lang` import, no import of the file's own package. | all | |
| IMP-004 | Static imports, a blank line, other imports; each block in ASCII order. | all | proxy |
| IMP-005 | No import from `sun.`, `com.sun.` or `jdk.internal.`. | all | |

## 5. Types (TYPE)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| TYPE-001 | The declared type of a field, parameter, return or record component is not one of `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` (B2; Jon's input B). The fix names `SequencedSet` and `SequencedMap` (D11). | all | narrowed on the proxy test |
| TYPE-002 | No raw type from a closed list of JDK generic types. | all | no evidence: 0 hits, so untested |
| TYPE-003 | `new` does not repeat the declared type arguments (diamond). | all | |
| TYPE-004 | Array brackets belong to the type. | all | |

## 6. Methods (FUNC)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| FUNC-001 | Complexity at most 8 (Repository decision 003; counting is B1). | all | |
| FUNC-002 | At most 40 lines. | all | proxy |
| FUNC-003 | At most 5 parameters. | all | proxy |
| FUNC-004 | At most 3 nested control statements. | all | proxy |
| FUNC-005 | At most 4 `return` statements; `equals` and `compareTo` exempt. | all | narrowed on the proxy test |
| FUNC-006 | No `boolean` parameter that is used as a condition. | A, L | proxy |

## 7. Magic numbers (NUM)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| NUM-001 | A number other than -1, 0, 1, 2 appears only in a `static final` or `final` initialiser, an enum argument, an annotation, an array subscript or an instance-field initialiser. | A, L | narrowed on the proxy test; not re-run (D12) |

## 8. Control flow (FLOW)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| FLOW-001 | Every `if`, `else`, `for`, `while`, `do` body has braces. | all | |
| FLOW-002 | No nested conditional expression. | all | |
| FLOW-003 | `if (c) return true; return false;` is `return c;`. | all | |
| FLOW-004 | No comparison of a boolean with `true` or `false`. | all | |
| FLOW-005 | No `==` or `!=` with a string literal. | all | |
| FLOW-006 | No `return;` as the last statement of a void method. | all | |
| FLOW-007 | An `if` chain of 4 or more literal comparisons of one name is a `switch`. | all | proxy |

## 9. Modern idioms (IDIOM)

Jon's input C. Each is narrowed to a shape that the tree settles.

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| IDIOM-001 | No colon labels in a `switch`. | all | proxy |
| IDIOM-002 | A last-statement `switch` whose arms all return is `return switch`. | all | proxy |
| IDIOM-003 | A `switch` statement whose arms all assign one variable is a `switch` expression. | all | proxy |
| IDIOM-004 | `x instanceof T` then `(T) x` is a pattern. | all | proxy |
| IDIOM-005 | Three or more string literals joined by `+`, two or more ending in `\n`, is a text block. | all | NT |
| IDIOM-006 | A `switch` that covers every constant of a same-file enum, or every subtype of a same-file sealed type, has no `default`. | all | NT |
| IDIOM-007 | An `if` chain of 3 or more `instanceof` tests of one name is a pattern `switch`. | all | NT |
| IDIOM-008 | A plain value class (final, private final fields, constructor, accessors named like the fields) is a record. | A, L | thin evidence: 3 hits, the one read was a detector artefact |
| IDIOM-009 | A list built by one `add` in an enhanced `for` is a stream (C; narrow shape first, B9). | A, L | proxy |
| IDIOM-010 | An index loop that only reads `a[i]` or `list.get(i)` is an enhanced `for`. | all | proxy |

## 10. Lambdas (LAMBDA)

Jon's input D.

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| LAMBDA-001 | An anonymous class with one method of a known functional interface is a lambda (`this`, recursion and shadowing excluded). | all | no evidence: 0 hits, so untested |
| LAMBDA-002 | A lambda that only passes its parameters to `Type.method`, `method` or `new Type` is a method reference (C9). | all | thin evidence: 1 hit |
| LAMBDA-003 | A one-method interface that has the shape of a `java.util.function` interface is not declared (C10). | A, L | **proposed for drop** (D4) |
| LAMBDA-004 | A one-method interface is annotated `@FunctionalInterface`. | A, L | **proposed for drop** (D5); thin evidence |

## 11. Classes (CLS)

Jon's input E: single responsibility by proxies only. The rationale in each rule says the measure is a proxy and proves nothing.

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| CLS-001 | At most 15 distinct method names (constructors, `@Override` methods and one-statement accessors not counted; overloads count once). | A, L | narrowed on the proxy test; thin evidence |
| CLS-002 | At most 10 instance fields. | A, L | thin evidence (D7) |
| CLS-003 | A class with 6 or more measured methods has at most 2 groups of connected methods (LCOM4, defined in the rule). | A, L | **proposed for drop** (D3); thin evidence |
| CLS-004 | No type named for `Manager`, `Util`, `Utils`, `Helper`, `Helpers` or `Misc`. | A, L | thin evidence; list is D6 |
| CLS-005 | `equals(Object)` and `hashCode()` come as a pair. | all | |
| CLS-006 | `@Override` on `equals`, `hashCode`, `toString`, and on methods that override a same-file supertype. | all | proxy |

## 12. Exceptions (ERR)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| ERR-001 | No empty `catch` body (a comment does not count); a `try` whose body is only `close()` exempt (D13). | all | narrowed on the proxy test |
| ERR-002 | No catch of `Throwable` or `Exception`, unless the handler throws or passes the caught variable to a call, or it is in an application's `main`. | A, L | narrowed on the proxy test |
| ERR-003 | No `printStackTrace()`. | all | |
| ERR-004 | No `throws Exception` or `throws Throwable` except on an `@Override` method. | A, L | proxy |
| ERR-005 | A `throw new RuntimeException(...)` in a `catch` passes the caught exception (B4). | all | proxy |
| ERR-006 | A listed JDK resource closed in `finally` is a try-with-resources. | all | thin evidence: 7 hits, the detector was wider than the text |
| ERR-007 | No `return`, `break`, `continue` or `throw` leaving a `finally`. | all | |

## 13. Immutability (IMM)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| IMM-001 | A private, unannotated field assigned only in constructors and initialisers is `final`. | A, L | proxy |
| IMM-002 | No non-final `public` field (an annotated field is exempt). | A, L | proxy |
| IMM-003 | No non-final `static` field. | A, L | proxy |
| IMM-004 | No `static final` field initialised with `new` of a mutable JDK collection. | A, L | proxy |
| IMM-005 | A non-private method does not return a collection field directly, unless the field is copied or made unmodifiable where it is initialised or in a constructor. | A, L | narrowed on the proxy test; unconfirmed |
| IMM-006 | No `Optional` as a field, record component or parameter. | A, L | |

## 14. Null and Optional (OPT)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| OPT-001 | No `return null;` from a method that returns a collection or `Optional` (a `@Nullable` method exempt). | A, L | narrowed on the proxy test |
| OPT-002 | No `return null;` from a method that returns another reference type (an `@Override` or `@Nullable` method is exempt). | A, L | narrowed on the proxy test (D8) |
| OPT-003 | `x != null ? x : d` is `Objects.requireNonNullElse(x, d)` (C13). | A, L | |
| OPT-004 | A `&&` chain of dependent `!= null` tests is an `Optional` chain. | A, L | **proposed for drop** (D2) |
| OPT-005 | `map.get(k)` is not compared with `null` in the same expression. | A, L | narrowed on the proxy test |

## 15. Legacy and risky APIs (API)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| API-001 | No `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer` (B3); an `@Override` method is not judged (D14). | all | narrowed on the proxy test |
| API-002 | No `java.util.Date`, `Calendar` or `GregorianCalendar`. | all | thin evidence: 68 hits, none read |
| API-003 | No `finalize`. | all | |
| API-004 | `System.exit` and `Runtime.exit`/`halt` only in an application's `main`. | all | proxy |
| API-005 | No `Runtime.exec`. | all | |
| API-006 | No `setAccessible` or `trySetAccessible`. | A, L | thin evidence: 23 hits in 2 files; text unchanged (D9) |

## 16. Concurrency (CONC)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| CONC-001 | No `new Thread` and no `extends Thread` (B5); `newThread` and shutdown-hook threads exempt. | A, L | narrowed on the proxy test |
| CONC-002 | No `synchronized` public method. | A, L | proxy |

## 17. Documentation (DOC)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| DOC-001 | Javadoc (`/** */`) on public API (B7). | A, L | proxy |
| DOC-002 | A non-empty first sentence, and a description on every `@param`, `@return`, `@throws`. | all | |
| DOC-003 | One `@param` for each parameter, in order, on the methods DOC-001 covers; `@Override` and `{@inheritDoc}` exempt. | A, L | narrowed on the proxy test (D10) |
| DOC-004 | `@return` on a method that DOC-001 covers and that returns a value; `@Override` and `{@inheritDoc}` exempt. | A, L | narrowed on the proxy test (D10) |
| DOC-005 | A `/** */` comment only before a declaration. | all | |

## 18. Comments (CMT)

| ID | Draft rule (short) | Profiles | Flag |
| --- | --- | --- | --- |
| CMT-001 | No commented-out code (text that parses as statements and ends in `;`, `{` or `}`). | all | proxy |
| CMT-002 | `TODO(ABC-123): text`; a ticket, never a person. | all | |
| CMT-003 | No suppression comments (`NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `noinspection`, `@formatter:off`, `fmt:off`). | all | |
| CMT-004 | No `@SuppressWarnings` or `@SuppressFBWarnings` (C4). | all | proxy |

## How findings are reported

These are choices (C5), written here as defaults so that the agents that write samples and code do not guess. A rule text alone does not settle them.

**Position.** A finding has a line and a column, both starting at 1. The column counts Unicode code points from the start of the line (a tab, which LAY-003 bans, would count as one). A line ends at each LF, CR or CR LF, as in the Java Language Specification. The default position is:

- for a declaration (type, method, constructor, field, parameter, local variable, record component), its **name token**, not its first annotation or modifier;
- for a statement or an expression, its **first token** (for a call, the first token of the receiver);
- for a comment, the first character of the comment, except CMT-002, which is at the word `TODO`, `FIXME` or `XXX`;
- for a line-level fault, the first offending column.

Where a rule differs:

| Rule | Position |
| --- | --- |
| STRUCT-001, STRUCT-003, STRUCT-006, STRUCT-008, STRUCT-009, STRUCT-010, LAY-001 | Line 1, column 1 (STRUCT-001 is always there, and is the file's only finding). |
| LAY-002 | The first column of each line end that is not LF (a CR, or the CR of a CR LF), once per offending line. |
| STRUCT-004 | The name token of the second `main`, or of the wrong one; if there is none, the name token of the top-level type. |
| STRUCT-007 | The name token of the second top-level type. |
| STRUCT-011 | The name token of the first overload that is separated from the earlier one. |
| LAY-004 | Trailing white space: its first column. A missing or doubled final newline: the last line, the column after its last character. |
| LAY-005 | Column 101 of the line. |
| LAY-007 | The backslash of the escape. |
| LAY-009 | The name token of the second variable. |
| LAY-011 | The first modifier that is out of order. |
| IMP-001, IMP-002, IMP-003, IMP-005 | The `import` keyword. |
| IMP-004 | The `import` keyword of the first import that is out of place. |
| TYPE-001, TYPE-002, API-001, API-002, IMM-006, CONC-001 | The first token of the type name (a qualified name starts at its first part), never the name of the variable that has the type. For CONC-001 that is the `Thread` after `new` or `extends`. |
| TYPE-003 | The `new` keyword. TYPE-004: the opening bracket. |
| FUNC-001 to FUNC-005 | The name token of the method or constructor; for an initialiser block, its opening brace. |
| FUNC-006 | The name token of the parameter. |
| FLOW-007, IDIOM-007 | The first `if` of the chain. |
| IDIOM-001 | The `switch` keyword. |
| IDIOM-008 | The name token of the class. IDIOM-009: the `for` keyword. |
| LAMBDA-001 | The `new` keyword of the anonymous class. LAMBDA-003, LAMBDA-004: the name token of the interface. |
| CLS-001 to CLS-004 | The name token of the class (CLS-004: of the type). |
| CLS-005 | The name token of the method that is declared without its pair. |
| ERR-001, ERR-002 | The `catch` keyword. ERR-004: the name token of the method. ERR-005: the `throw` keyword. ERR-006: the name token of the variable. |
| IMM-001 to IMM-004 | The name token of the field. IMM-005: the `return` keyword. |
| OPT-001, OPT-002 | The `return` keyword. |
| DOC-001 | The name token of the declaration. |
| DOC-002 to DOC-005 | The `/**` that starts the comment. |
| CMT-001 | The `//` or `/*` that starts the first line of the run. |
| CMT-004 | The `@` of the annotation. |

**Count.** The default is **once per fault**: each offending occurrence is one finding, even when several share a line or a definition. A rule that reports **once per definition**, or once per file, line or run, is named here, and every other rule reports once per fault:

| Reported once per | Rules |
| --- | --- |
| method or constructor (however many faults it has) | FUNC-001 to FUNC-005 |
| parameter (however many times the body uses it as a condition) | FUNC-006 |
| class | CLS-001, CLS-002, CLS-003, IDIOM-008 |
| file | LAY-001, STRUCT-010, IMP-004 (the first import out of place), LAY-004 for the final newline |
| line | LAY-002, LAY-003, LAY-004 (trailing white space), LAY-005, LAY-008 |
| `switch`, chain or loop | IDIOM-001 (not each label), FLOW-007, IDIOM-007, IDIOM-009 |
| Javadoc comment (whatever is wrong in it) | DOC-002, DOC-003, DOC-004 |
| run of adjacent comment lines | CMT-001 |
| `catch` clause | ERR-001, ERR-002 (not each caught name) |

The detail of a finding names the construct, never the text of a value. Findings sort by stage, line, column, rule and detail, as in the other flavours.

## Narrowed from Jon's wording

Jon's firm additions and inputs are kept. Where a rule has had to be narrowed so that an everyday file can comply, the reason is here. None is dropped.

- **No catch of `Throwable` or `Exception` (ERR-002).** Narrowed: allowed if the handler throws, or in an application's `main`; not applied to tests. A handler that rethrows is the Python rule's own exemption (ERR-002 there), and a top-level `main` handler that turns a failure into an exit code is everyday.
- **No `throws Exception` (ERR-004).** Narrowed: not on an `@Override` method (`AutoCloseable.close`, `Callable.call` are declared so by the JDK), and not applied to tests (JUnit tests routinely declare it).
- **No bare `RuntimeException` without a cause (ERR-005).** Read as B4 recommends.
- **No `printStackTrace` (ERR-003).** No narrowing needed. The fix does not mention `System.out`.
- **No public non-final fields (IMM-002).** Narrowed: an annotated field is exempt, because annotation-driven frameworks (JUnit 4 `@Rule`) need public fields.
- **Private fields `final` (IMM-001).** Narrowed to unannotated fields, because injection and persistence frameworks assign annotated fields by reflection.
- **No mutable static state (IMM-003, IMM-004).** Not applied to tests. IMM-004 is limited to a direct `new` of a listed JDK collection.
- **No `Optional` as a field or parameter (IMM-006).** Applies to records' components too, which are fields.
- **No null returns (OPT-001, OPT-002).** OPT-001 is Jon's collection and `Optional` rule. OPT-002 is Jon's "`return null` in a reference-returning method"; it is narrowed only by exempting `@Override` methods (the supertype fixes the contract) and returns inside lambdas. It is the rule most likely to flag acceptable code, and is first on the proxy list. If the proxy test shows it flags code a person would accept, the narrowing or dropping is Jon's call (C19).
- **Optional where null is used (OPT-003 to OPT-005).** OPT-003's fix is `Objects.requireNonNullElse`, not `Optional.ofNullable(x).orElse(d)`: it is the JDK call for exactly this shape and says it in fewer words (C13).
- **No boolean flag parameters (FUNC-006).** Narrowed from "any boolean parameter" to one that the body uses as a condition, so that setters (`setEnabled(boolean)`), pass-throughs and constructors that store a flag are not flagged. `@Override` methods are exempt because the supertype fixes the signature. Not applied to tests.
- **No magic numbers (NUM-001).** Not applied to tests. Allowed values and contexts follow Checkstyle's default (-1, 0, 1, 2; a `final` initialiser; annotations), plus enum arguments.
- **Banned legacy APIs (API-001 to API-006).** Jon's list kept. `Stack` and `Dictionary` added (B3); `Enumeration` not added. `setAccessible` is not applied to tests (a test may open a private member).
- **Interfaces over concrete types (TYPE-001).** Fields, parameters, returns and record components, as Jon said; locals are not judged.
- **Functional interfaces (LAMBDA-001 to LAMBDA-004).** Narrowed by a list of conditions that keep every finding convertible (no `this`, no recursion, no shadowing, no checked exception, no bounds). See C10 for the public-API question.
- **Single responsibility (CLS-001 to CLS-004).** Proxies only. No rule says a class has one job.
- **Method shape (FUNC-002 to FUNC-005, NUM-001).** Numbers are Python's, carried over; the Java numbers are proposals to test (C6).

## Candidates considered and not admitted

Each fails an admission test, or is not Jon's. They are listed so that nothing is lost silently.

| Idea | Why not |
| --- | --- |
| Acronyms as words in names (Google 5.3, `HttpUrl` not `HTTPURL`) | Flags names that are everyday (`IOException`-style names in the file's own types, `HTMLElement`); the line between an acronym and a word is not bright. |
| Exception types end in `Exception` | No source in the register supports it, and it needs the class's supertype, which is another file unless it is a listed JDK exception. |
| `assert` only in tests | No source in the register; `assert` is off by default at run time, which is a correctness argument. |
| Repeated string literals become a constant (Python NUM-002) | Not in Jon's inputs, and tests and log messages repeat strings legitimately. |
| No `else` after `return` or `throw` (Python FLOW-006) | Not in Jon's inputs; the formatter does not touch it and many accepted styles use it. |
| `var` | Whether to require it, ban it or leave it is Jon's (C3). |
| A non-public `sealed` hierarchy suggestion | Decidable only for a private nested type, which is rare. |
| `///` Markdown doc comments | Under Java 21 these are ordinary comments and cannot be told apart from other line comments. |
| `TCC` (tight class cohesion) | It is a ratio. LCOM4 is a whole number and fits the ban on floats. |
| Locals under TYPE-001 | Jon's B names fields, parameters and returns. |
| Seen in the sources, not in Jon's inputs: `System.out` and `System.err` in a library; no reassigned parameter; `@Override` on record accessors; no double-brace initialisation | Raised for Jon only (C15). None is drafted. |
| `module-info.java` | It is a modular compilation unit, so it fails STRUCT-001 by design. `package-info.java` is now exempt from STRUCT-007 and STRUCT-008 after the proxy test. See C11. |

## Proxy test result (21 December 2026)

The proxy-tester ran 57 rules on the 1,332 proxy files with detectors made of regular expressions and brace counting, and read 0 to 8 hits per rule (`java-standard-proxy-test.md`). The evidence is real but rough: hits were read in file order, Tomcat dominates the samples, and the detectors cannot see overrides or other files. Every rule I changed below is **not re-run**: a narrowing is a reading of the evidence, not a second test. No rule has been dropped. Four rules are **proposed for drop**; each comes from Jon's inputs or firm additions, so each is a decision for Jon (D2 to D5) and stays in the candidate list, marked in its `reason` field.

| Outcome | Rules |
| --- | --- |
| Kept as drafted | STRUCT-010, LAY-005, NAME-009, IMP-002 (provisional), IMP-004, FUNC-002, FUNC-003, FUNC-004, FUNC-006, FLOW-007, IDIOM-001 (the `why` now says it is a style rule), IDIOM-002, IDIOM-003, IDIOM-004, IDIOM-008, IDIOM-009, IDIOM-010, LAMBDA-001, LAMBDA-002, CLS-002, CLS-006, ERR-004, ERR-005, ERR-006, IMM-001, IMM-002, IMM-003, IMM-004, API-002, API-004, API-006, CONC-002, DOC-001, CMT-001, CMT-004, TYPE-002 |
| Narrowed on the evidence | STRUCT-007 and STRUCT-008 (`package-info.java` exempt: 18 of the 20 sampled STRUCT-007 hits), NAME-004 (`serialVersionUID`), TYPE-001 (the fix names `SequencedSet` and `SequencedMap`), FUNC-005 (`equals` and `compareTo`), NUM-001 (array subscripts and instance-field initialisers), ERR-001 (a `try` of only `close()`), ERR-002 (a handler that passes the caught variable to a call), IMM-005 (a field copied or made unmodifiable in the constructor), OPT-001 and OPT-002 (`@Nullable`), OPT-005 (only the same-expression form), API-001 (`@Override` methods), CONC-001 (`newThread` and shutdown hooks), DOC-003 and DOC-004 (limited to DOC-001's set; `@Override` and `{@inheritDoc}` exempt), CLS-001 (distinct names; `@Override` not counted) |
| Proposed for drop (Jon's rules; kept in the list) | OPT-004 (D2), CLS-003 (D3), LAMBDA-003 (D4), LAMBDA-004 (D5, or narrowing to a lambda target) |
| Unchanged, though the report suggested narrowing | API-006 (D9: the suggested exemption would leave the rule with nothing to flag), CLS-004 (D6: the suggested change removes a word Jon named) |

### Not tested on real code, or thin evidence

For Jon to see before approving the standard.

- **Not tested:** STRUCT-009 (a detector gets only the text, not the path; `proxy_run` would need to pass it), STRUCT-002, STRUCT-003, NAME-010, and every rule or exemption that applies to kind T (the proxy set has few or no test files).
- **No evidence (0 hits, so the rule tested nothing):** TYPE-002 and LAMBDA-001. The cause may be the code or the detector.
- **Thin evidence (two or three hits read, or an unread or doubtful count):** CLS-001, CLS-002, CLS-003, CLS-004, LAMBDA-004, ERR-006 (the detector was wider than the text), IDIOM-008 (3 hits, the one read an artefact), LAMBDA-002 (1 hit), IMP-002 (provisional), IMM-005 (unconfirmed), API-002 (68 hits, none read), API-006 (2 files), IDIOM-003 (1 hit).
- **Not exercised by the proxy set (little modern syntax):** IDIOM-005, IDIOM-006, IDIOM-007. The proxy set has no `var` and one text block, and it is mostly written in the Java 17 style (Tomcat supplies most hits).
- **Narrowed and not re-run:** every rule in the "Narrowed on the evidence" row above, NUM-001 most of all (D12).

### Before the proxy test

The proxy set (petclinic, jsoup, langchain4j-core and Tomcat `coyote` and `catalina`) has little of the newest syntax: of 1,332 proxy files, the journal's regex count finds records in 23 files, arrow labels in 32, switch expressions in 17, one text block, no `var` and only three `case` type patterns, and nothing from petclinic or jsoup. Likely "not tested on real code", so Jon sees the list before approving:

- **IDIOM-005** (text blocks), **IDIOM-006** (exhaustive switch without `default`), **IDIOM-007** (`instanceof` chain to pattern `switch`): too few cases to see false findings.
- **STRUCT-002** (newer or preview syntax): the proxy set is by design Java 21 or older.
- **NAME-010** (test class names): the manifest holds main sources; there may be no test files.
- **Every rule whose profile is T**, and the test exemptions (ERR-002, ERR-004, FUNC-006, IMM-003, NUM-001, API-006): tested only if test files are in the proxy set.
- **LAMBDA-001, LAMBDA-004** and **IDIOM-008**: tested, but the modern-Java code may be too thin to prove the rule has no false finding.

## Note for the proxy tester

No real file has a `// java-kind:` line, and under STRUCT-003 a file without one is judged only by the rules that apply to every kind. That would leave about 35 of the proxy rules, those limited to A and L, not applicable. So the proxy tester judges each proxy file as a **`library`**, or as an **`application`** if it declares `public static void main`, and does not judge STRUCT-003 on a real file. Whether the proxy set holds any test files is not known; if it does, those files are judged as `test`.

## Size

110 candidate rules in 18 families, all decidable from one file. None is dropped; 4 are proposed for drop (D2 to D5); 17 are narrowed on the proxy evidence.

## Next steps

1. Jon's answers to `java-standard-decisions.md`. A2, A3, B2 and B3 change what the proxy test should run; the proxy tester can start on the draft and the answers narrow the rules afterwards.
2. The proxy tester runs the rules marked proxy on the proxy set. The drafter narrows or drops on its evidence.
3. The standard document, the PRD amendment and the repository decision for Java, after Jon's answers to A1.
