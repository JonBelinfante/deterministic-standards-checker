# Java standard

<!-- toc -->

- [What every Java file must do](#what-every-java-file-must-do)
- [Definitions](#definitions)
  - [Kind](#kind)
  - [JDK name](#jdk-name)
  - [Public API](#public-api)
  - [Method lines](#method-lines)
  - [Accessor](#accessor)
  - [Used import](#used-import)
  - [Complexity](#complexity)
  - [Types the class rules judge](#types-the-class-rules-judge)
  - [Pinned lists](#pinned-lists)
  - [Thresholds](#thresholds)
- [How findings are reported](#how-findings-are-reported)
- [1. What good looks like](#1-what-good-looks-like)
- [2. Structure (STRUCT rules)](#2-structure-struct-rules)
- [3. Layout (LAY rules)](#3-layout-lay-rules)
- [4. Naming (NAME rules)](#4-naming-name-rules)
- [5. Imports (IMP rules)](#5-imports-imp-rules)
- [6. Types (TYPE rules)](#6-types-type-rules)
- [7. Methods (FUNC rules)](#7-methods-func-rules)
- [8. Magic numbers (NUM rules)](#8-magic-numbers-num-rules)
- [9. Control flow (FLOW rules)](#9-control-flow-flow-rules)
- [10. Modern idioms (IDIOM rules)](#10-modern-idioms-idiom-rules)
- [11. Lambdas (LAMBDA rules)](#11-lambdas-lambda-rules)
- [12. Classes (CLS rules)](#12-classes-cls-rules)
- [13. Exceptions (ERR rules)](#13-exceptions-err-rules)
- [14. Immutability (IMM rules)](#14-immutability-imm-rules)
- [15. Null and Optional (OPT rules)](#15-null-and-optional-opt-rules)
- [16. Legacy and risky APIs (API rules)](#16-legacy-and-risky-apis-api-rules)
- [17. Concurrency (CONC rules)](#17-concurrency-conc-rules)
- [18. Documentation (DOC rules)](#18-documentation-doc-rules)
- [19. Comments (CMT rules)](#19-comments-cmt-rules)
- [The paired formatter](#the-paired-formatter)
- [Not tested on real code](#not-tested-on-real-code)
- [Known gaps](#known-gaps)
- [Open questions](#open-questions)
- [Principles](#principles)
- [Dropped rule IDs](#dropped-rule-ids)
- [Version history](#version-history)

<!-- tocstop -->

Status: **version 1**, approved by Jon Belinfante on 22 December 2026 after he read it. The first release of the checker is planned as 0.1.0. Jon Belinfante took every decision for it on 21 December 2026 (A1 to D17, recorded in `java/docs/design/java-standard-decisions.md` and `docs/flavour-builds/java-state.md`). There are 108 rules in 18 families. The checker, `javacheck`, is not built yet, and the PRD amendment for Java (decision A1) is a separate step: until it is applied, nothing here changes the PRD. Owner and approver: Jon Belinfante.

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Baseline: Java 21, without preview features (decision A1, and Jon's input that there is one baseline and no Java 17 version). The checker will be standard-library Python 3.12 or later with its own Java lexer and parser. It judges Java 21 source. Source that uses no syntax newer than Java 21 is accepted whatever release it was written for. Source that uses newer syntax fails under STRUCT-002, and judging it would be a tool release.

## What every Java file must do

If you read nothing else, read this. Each line is a requirement and the rules that check it.

| A Java file must | Rules |
| --- | --- |
| Parse as Java 21, with no newer or preview syntax | STRUCT-001, STRUCT-002 |
| Declare its kind on line 1 (`// java-kind: application`, `library` or `test`) and follow the kind: an application has one `main`, a library and a test have none | STRUCT-003 to STRUCT-005 |
| Declare a package that matches its folder, hold one top-level type named like the file, keep overloads together, and be at most 500 lines | STRUCT-006 to STRUCT-011 |
| Be UTF-8 with no byte order mark, LF line endings, no tabs, no trailing white space and one final newline, with lines of at most 100 characters | LAY-001 to LAY-005 |
| Contain no bidirectional-override or control character, and use a Unicode escape only inside a literal | LAY-006, LAY-007 |
| Have one statement and one variable declaration per line, an upper-case `L` on a `long`, and modifiers in the standard order | LAY-008 to LAY-011 |
| Name things in the one style for each kind, with ASCII identifiers and no single letters, name a test class for a test, and start a method name with a verb | NAME-001 to NAME-011 |
| Import by name, with no unused or redundant import, in sorted blocks, and never from an internal JDK package | IMP-001 to IMP-005 |
| Declare interface types, write no raw type, use the diamond, and put array brackets on the type | TYPE-001 to TYPE-004 |
| Keep methods short and simple: complexity 8, 40 lines, 5 parameters, nesting 3, 4 returns, no flag parameter, no unnamed number | FUNC-001 to FUNC-006, NUM-001 |
| Use plain control flow, with braces on every body | FLOW-001 to FLOW-007 |
| Use the Java 21 idioms: arrow `switch`, switch expressions, patterns, text blocks, records, streams, lambdas and method references | IDIOM-001 to IDIOM-010, LAMBDA-001, LAMBDA-002 |
| Keep classes small and plain | CLS-001, CLS-002, CLS-004 to CLS-006 |
| Raise and catch exceptions precisely, keep the cause, and use try-with-resources | ERR-001 to ERR-007 |
| Keep state immutable where it can be, and use `Optional` for a missing result, not null | IMM-001 to IMM-006, OPT-001 to OPT-005 |
| Avoid the legacy and risky APIs, and the raw thread | API-001 to API-006, CONC-001, CONC-002 |
| Document its public API in Javadoc | DOC-001 to DOC-005 |
| Contain no commented-out code, no tool-silencing comment or annotation, and ticketed to-dos | CMT-001 to CMT-004 |

**The rule tables hold the text of `java/docs/rules-approved.json`.** The checker's own `rules.json` must equal that file, row for row. Each rule has a full ID with the prefix `JAV-` (`JAV-STRUCT-001`). This document writes the ID without the prefix.

**Every rule runs on every file of the kind it names.** The caller cannot choose, skip or add rules, and a failure in one rule never stops another from being checked. The one exception is a file that does not parse: it is judged by STRUCT-001 only, and every other rule is not applicable to it, except that LAY-001 judges the bytes of every file, whether or not it parses (Jon's decisions Q117 and Q121). A file passes only if no rule has a finding.

**Applicability.** A rule applies only where the file has something for it to check, and only in the kinds it names. A rule with nothing to check, or one of another kind, is *not applicable*: it produces no finding and cannot fail the file. A file without a valid kind line is judged only by the rules for every kind (STRUCT-003). Nothing a file says can switch a rule off (F5): no comment and no annotation does it, and CMT-003 and CMT-004 forbid both.

**No dependence on the environment.** Every rule is decided from the one file alone, and from its path relative to the root the caller names (STRUCT-008, STRUCT-009). The file is parsed and never compiled, run or evaluated. No other file is opened, no class path is read and no import is followed. The checker's verdict does not depend on the Java installation of the machine or on the Unicode data of the interpreter (NAME-008).

## Definitions

### Kind

A file is judged as an `application`, a `library` or a `test`. A rule says where it applies: **A**, **L**, **T**, or **all**. A file states its kind in its first line, `// java-kind: application`, `// java-kind: library` or `// java-kind: test` (STRUCT-003; Jon's decision A2). The checker never infers it. A licence comment goes below that line. A file without a valid declaration fails STRUCT-003, and only the rules for all kinds are judged on it. The convention is the Python standard's `# python-kind:` line carried over, with the Java comment marker.

- **Application.** A file that is run: it has `public static void main` (STRUCT-004).
- **Library.** A file that is imported: it has no `main` (STRUCT-005). An interface file is a library (decision A2), and a fixture or helper that sits beside tests declares itself a library (decision C1).
- **Test.** A file that has test classes (decision C1). It has no `main`, and its first top-level type ends in `Test`, `Tests` or `IT` (NAME-010). A class that only supports tests, such as a fixture, declares itself a `library`.

The rules that do not apply to a test file (decision C7) are ERR-002, ERR-004, FUNC-006, IMM-001 to IMM-006, NUM-001, API-006, CONC-001, CONC-002, DOC-001, DOC-003, DOC-004, CLS-001, CLS-002, CLS-004, OPT-001 to OPT-005, IDIOM-008 and IDIOM-009. The Profiles column of each rule table says which kinds a rule applies to.

### JDK name

A simple name refers to a JDK type when the file has a single-type import of that type (`import java.util.List;`), or writes the type fully qualified, or the type is in `java.lang` and the file neither declares nor imports another type with that simple name. A name from any other package that is not imported by name is never taken to be a JDK type, because it may be a type of the same package, which one file cannot see (JLS 7.5, 7.6). IMP-001 bans wildcard imports, which makes this sound. Every rule that names a JDK type uses this definition and says "JDK name" (decision C2). A same-package class that shadows a `java.lang` name (a class called `Thread` in the file's own package) is a known gap: the checker takes the name as the JDK type.

### Public API

A type, method, constructor or field is public API when it is `public` or `protected` and every type that encloses it is `public` or `protected` (a top-level type must be `public`). A member of an interface or annotation type is public without the modifier, so an interface method with no modifier is public API, and DOC-001 covers it (decision A2). A method annotated `@Override` and an enum constant are exempt from DOC-001. Only a `/** ... */` comment counts as Javadoc: a `///` comment is an ordinary comment under Java 21 (decision B7).

### Method lines

From the first annotation or modifier of the declaration, or from its first token when it has neither, to its closing brace. Blank and comment lines count. A Javadoc comment before the declaration does not.

### Accessor

For CLS-001: a method named `getX`, `isX` or `setX` whose body is one statement.

### Used import

For IMP-002: an import is used when its simple name appears as an identifier token outside the import lines, or inside a Javadoc `{@link}`, `{@linkplain}`, `@see`, `@throws` or `@exception`.

### Complexity

FUNC-001 is counted as Checkstyle 14.5.0 counts cyclomatic complexity with its default settings (decision B1, and Jon's instruction to name the version). The count for a method, constructor or initialiser is 1, plus 1 for each of these in its body:

| Counts 1 | Counts 0 |
| --- | --- |
| `switch` (statement or expression) | a plain `default` label |
| each `case` label (a label that lists several constants counts once, and `case null, default` counts once) | `else`, `try`, `finally` |
| `when` guard | `break`, `continue` |
| `if` | `return`, `throw`, `yield` |
| `for` (plain or enhanced), `while`, `do` | |
| `catch` | |
| `?:` | |
| `&&`, `\|\|` | |

The decision points in the bodies of lambdas count in the method that holds them. The body of a class declared inside a method (a local class, an anonymous class, or a local record, enum or interface) is not counted in that method, and each such body is counted on its own. A compact constructor of a record is a constructor. For example, a method with one `switch` of three `case` labels and a `default` has complexity 1 + 1 + 3 = 5.

### Types the class rules judge

CLS-001 judges a class, an enum or a record. CLS-002 judges class declarations only, not an enum, a record, an interface or an annotation type (decision E1). Neither CLS-001 nor CLS-002 judges an interface or an annotation type (decision A2). CLS-004 judges every type, an interface included.

### Pinned lists

These lists belong to the checker and never come from the running interpreter or from any Java installation. They are fixed per version of the checker, so the output is the same on every supported interpreter.

- **The 43 interfaces of `java.util.function`** (LAMBDA-001): `BiConsumer`, `BiFunction`, `BinaryOperator`, `BiPredicate`, `BooleanSupplier`, `Consumer`, `DoubleBinaryOperator`, `DoubleConsumer`, `DoubleFunction`, `DoublePredicate`, `DoubleSupplier`, `DoubleToIntFunction`, `DoubleToLongFunction`, `DoubleUnaryOperator`, `Function`, `IntBinaryOperator`, `IntConsumer`, `IntFunction`, `IntPredicate`, `IntSupplier`, `IntToDoubleFunction`, `IntToLongFunction`, `IntUnaryOperator`, `LongBinaryOperator`, `LongConsumer`, `LongFunction`, `LongPredicate`, `LongSupplier`, `LongToDoubleFunction`, `LongToIntFunction`, `LongUnaryOperator`, `ObjDoubleConsumer`, `ObjIntConsumer`, `ObjLongConsumer`, `Predicate`, `Supplier`, `ToDoubleBiFunction`, `ToDoubleFunction`, `ToIntBiFunction`, `ToIntFunction`, `ToLongBiFunction`, `ToLongFunction` and `UnaryOperator`. LAMBDA-001 adds `Runnable`, `Callable` and `Comparator`.
- **Concrete JDK collections** (TYPE-001): `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`. IMM-004 uses the same eight and `ArrayDeque` (decision B2).
- **Raw types** (TYPE-002): `Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `Iterable`, `Iterator`, `Optional`, `Comparable`, `Comparator`, `Class`, `ArrayList`, `HashMap`, `HashSet`.
- **Legacy types** (API-001, decision B3): `Vector`, `Hashtable`, `Stack`, `Dictionary`, `StringBuffer`. **Date types** (API-002): `Date`, `Calendar`, `GregorianCalendar`.
- **Optional types** (IMM-006): `Optional`, `OptionalInt`, `OptionalLong`, `OptionalDouble`.
- **Immutable types of constant naming** (NAME-004, decision B8; the types other than the primitive types count only as JDK names): the primitive types, their boxed types, `String`, `BigInteger`, `BigDecimal`, `Duration`, `Instant`, `LocalDate`, `LocalTime`, `LocalDateTime`, `Pattern` and `Path`.
- **Exception types** (ERR-002, ERR-004, ERR-005): `Throwable`, `Exception` and `RuntimeException`.
- **Suppression markers** (CMT-003): `NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`, `@formatter:on`, `fmt:off`, `fmt:on`, in any letter case. **Suppression annotations** (CMT-004): `@SuppressWarnings`, `@SuppressFBWarnings`.
- **Internal packages** (IMP-005): `sun.`, `com.sun.`, `jdk.internal.`. **To-do words** (CMT-002): `TODO`, `FIXME`, `XXX`.
- **Verbs** (NAME-011, decision NAME-011 of 22 December 2026): `abort`, `accept`, `access`, `accumulate`, `acquire`, `activate`, `add`, `adjust`, `advance`, `aggregate`, `align`, `allocate`, `analyse`, `analyze`, `annotate`, `append`, `apply`, `approve`, `archive`, `arrange`, `as`, `assemble`, `assert`, `assign`, `assume`, `attach`, `authenticate`, `authorise`, `authorize`, `await`, `begin`, `bind`, `break`, `build`, `bypass`, `calculate`, `call`, `can`, `cancel`, `capture`, `cast`, `catch`, `change`, `chat`, `check`, `chomp`, `clean`, `cleanup`, `clear`, `clone`, `close`, `collect`, `combine`, `commit`, `compare`, `compile`, `complete`, `compose`, `compress`, `compute`, `configure`, `confirm`, `connect`, `construct`, `consume`, `contains`, `continue`, `convert`, `copy`, `count`, `create`, `customise`, `customize`, `cut`, `debug`, `decide`, `decode`, `decompress`, `decorate`, `decrement`, `decrypt`, `defer`, `define`, `delete`, `deliver`, `deny`, `deploy`, `deregister`, `derive`, `describe`, `deserialize`, `destroy`, `detach`, `detect`, `determine`, `digest`, `disable`, `discard`, `disconnect`, `dismiss`, `dispatch`, `display`, `divide`, `do`, `does`, `download`, `drain`, `drop`, `embed`, `emit`, `enable`, `encode`, `encrypt`, `end`, `ends`, `enforce`, `enqueue`, `enrich`, `ensure`, `enter`, `enumerate`, `erase`, `escalate`, `escape`, `establish`, `estimate`, `evaluate`, `evict`, `examine`, `exclude`, `execute`, `exists`, `exit`, `expand`, `expect`, `expire`, `export`, `expose`, `extend`, `extract`, `fail`, `fetch`, `fill`, `filter`, `finalise`, `finalize`, `find`, `finish`, `fire`, `fix`, `flatten`, `flush`, `fold`, `follow`, `forget`, `format`, `forward`, `free`, `freeze`, `from`, `gather`, `generate`, `get`, `grab`, `grant`, `group`, `guess`, `halt`, `handle`, `has`, `hash`, `help`, `hide`, `hold`, `identify`, `ignore`, `import`, `include`, `increment`, `index`, `inflate`, `ingest`, `inherit`, `init`, `initialise`, `initialize`, `initiate`, `inject`, `insert`, `inspect`, `install`, `interpret`, `interrupt`, `intern`, `introspect`, `invalidate`, `invert`, `invoke`, `is`, `iterate`, `join`, `keep`, `kill`, `launch`, `leave`, `let`, `lift`, `limit`, `link`, `list`, `listen`, `load`, `locate`, `lock`, `log`, `make`, `manage`, `map`, `mark`, `match`, `matches`, `measure`, `merge`, `migrate`, `mkdir`, `moderate`, `modify`, `monitor`, `mount`, `move`, `negate`, `negotiate`, `normalise`, `normalize`, `notify`, `obtain`, `of`, `offer`, `omit`, `open`, `optimise`, `optimize`, `order`, `organise`, `organize`, `override`, `overwrite`, `park`, `parse`, `pause`, `peek`, `perform`, `persist`, `pick`, `poll`, `pop`, `populate`, `post`, `prefer`, `prepare`, `prepend`, `preserve`, `prevent`, `print`, `probe`, `process`, `produce`, `promote`, `prompt`, `propagate`, `protect`, `provide`, `prune`, `publish`, `pull`, `purge`, `push`, `put`, `query`, `queue`, `raise`, `reach`, `read`, `rebase`, `rebind`, `rebuild`, `receive`, `reclaim`, `recognise`, `recognize`, `recompute`, `reconfigure`, `reconnect`, `record`, `recover`, `recreate`, `recycle`, `redirect`, `reduce`, `refer`, `reflect`, `refresh`, `refuse`, `regenerate`, `register`, `rehash`, `reinitialize`, `reject`, `relay`, `release`, `reload`, `remap`, `remember`, `remove`, `rename`, `render`, `repeat`, `replace`, `replicate`, `report`, `request`, `require`, `rerun`, `reschedule`, `reserve`, `reset`, `resize`, `resolve`, `respond`, `restart`, `restore`, `resume`, `retain`, `retrieve`, `retry`, `return`, `reuse`, `reverse`, `revert`, `revoke`, `rewrite`, `roll`, `rollback`, `rotate`, `round`, `route`, `run`, `sanitise`, `sanitize`, `save`, `scan`, `schedule`, `score`, `scrub`, `seal`, `search`, `seek`, `select`, `send`, `separate`, `serialise`, `serialize`, `set`, `setup`, `shift`, `should`, `show`, `shrink`, `shuffle`, `shutdown`, `sign`, `simplify`, `skip`, `sleep`, `slice`, `solve`, `sort`, `spawn`, `specify`, `split`, `spread`, `start`, `starts`, `stop`, `store`, `stream`, `strip`, `submit`, `subscribe`, `substitute`, `suggest`, `summarise`, `summarize`, `supply`, `suppress`, `suspend`, `swap`, `sync`, `synchronise`, `synchronize`, `take`, `tear`, `teardown`, `terminate`, `test`, `throw`, `to`, `toggle`, `tokenize`, `tolerate`, `trace`, `track`, `transfer`, `transform`, `transition`, `translate`, `traverse`, `trigger`, `trim`, `truncate`, `try`, `tune`, `unbind`, `unescape`, `uninstall`, `unlock`, `unmanage`, `unmark`, `unmount`, `unpack`, `unregister`, `unset`, `unsubscribe`, `unwind`, `unwrap`, `unzip`, `update`, `upgrade`, `upload`, `use`, `utilise`, `utilize`, `validate`, `verify`, `visit`, `vote`, `wait`, `wake`, `walk`, `wants`, `warn`, `watch`, `with`, `withdraw`, `wipe`, `wrap`, `write`, `zip`. It holds the verbs of the first draft, the verbs the third proxy test found missing, British spellings beside the American ones, and everyday verbs the drafter added. It also holds the prepositions and prefixes `as`, `can`, `from`, `has`, `is`, `of`, `should`, `to` and `with`. A noun is never on it, so a noun-named method that NAME-011 judges is a finding.
- **Modifier order** (LAY-011): `public protected private abstract default static sealed non-sealed final transient volatile synchronized native strictfp`.
- **Collection types** (OPT-001 and IMM-005, decision E2): the interfaces `Collection`, `List`, `Set`, `Map`, `Queue`, `Deque` and the nine concrete types `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque` (the nine of IMM-004).
- **Closeable types** (ERR-006, decision E2): a JDK name from `java.io` whose simple name ends in `InputStream`, `OutputStream`, `Reader` or `Writer`, and the JDK names `Scanner`, `Socket` and `ServerSocket`. The `java.io` members are fixed by that ending, not by an enumerated list, because no registered source lists the package.

Identifiers are ASCII only (NAME-008), so no list of Unicode letters is needed.

### Thresholds

These are the numbers the rules use. Three are tunable: the file length, the number of distinct method names in a class and the number of instance fields (decision A5, the Bash model). A tunable number has a default in the checker, and a configuration may change that number and nothing else (PRD section 12). It cannot enable, disable or reshape a rule. Every other number is fixed in the checker. Complexity 8 is fixed by Repository decision 003.

| Name | Default | Rule | Tunable |
| --- | --- | --- | --- |
| Cyclomatic complexity | 8 | FUNC-001 | no |
| File length | 500 lines | STRUCT-010 | yes |
| Method length | 40 lines | FUNC-002 | no |
| Parameters | 5 | FUNC-003 | no |
| Nesting | 3 | FUNC-004 | no |
| `return` statements | 4 | FUNC-005 | no |
| Distinct method names in a class | 15 | CLS-001 | yes |
| Instance fields in a class | 10 | CLS-002 | yes |
| Numeric literals allowed | -1, 0, 1 and 2 | NUM-001 | no |
| Line length | 100 characters | LAY-005 | no |
| Literal comparisons in an `if` chain | 4 | FLOW-007 | no |
| `instanceof` tests in an `if` chain | 3 | IDIOM-007 | no |

The configuration keys of the three tunable numbers are `max_file_lines` (STRUCT-010), `max_class_methods` (CLS-001) and `max_class_fields` (CLS-002) (decision E7).

## How findings are reported

These are choices (decision C5), written here as defaults so that the agents that write samples and code do not guess. A rule text alone does not settle them.

**Position.** A finding has a line and a column, both starting at 1. The column counts Unicode code points from the start of the line (a tab, which LAY-003 bans, would count as one). A line ends at each LF, CR or CR LF, as in the Java Language Specification (decision C8). The default position is:

- for a declaration (type, method, constructor, field, parameter, local variable, record component), its **name token**, not its first annotation or modifier;
- for a statement or an expression, its **first token** (for a call, the first token of the receiver);
- for a comment, the first character of the comment, except CMT-002, which is at the word `TODO`, `FIXME` or `XXX`;
- for a line-level fault, the first offending column.

Where a rule differs:

| Rule | Position |
| --- | --- |
| STRUCT-001, STRUCT-003, STRUCT-006, STRUCT-008, STRUCT-009, STRUCT-010, LAY-001 | Line 1, column 1 (STRUCT-001 is always there, and is the file's only finding except for LAY-001, which judges every file). |
| LAY-002 | The first column of each line end that is not LF (a CR, or the CR of a CR LF), once per offending line. |
| STRUCT-002 | Each form is reported at its own position. `_`: the `_` token. A string template: the processor token (`STR` in `STR."Hello \{name}"`). `import module`: the `import` keyword. A primitive type pattern or type test: the primitive type token. A statement before `super(...)` or `this(...)`: the first token of each misplaced statement, once per statement. A compact source file: the name token of the first top-level method or field. |
| STRUCT-004 | The name token of each `main` after the first, and the name token of each `main` with a wrong signature, once for each `main` (a later `main` with a wrong signature gives two findings at the same token); if there is no `main`, the name token of the first top-level type (line 1, column 1 if the file has no top-level type). |
| STRUCT-007 | A file with no top-level type: line 1, column 1. Otherwise the name token of each top-level type after the first. |
| STRUCT-011 | The name token of each overload that is not next to the one before it, once for each such overload. |
| LAY-004 | Trailing white space: its first column. A missing final newline: the last line, the column after its last character. Two or more final newlines: the last empty line, column 1. |
| LAY-005 | Column 101 of the line. |
| LAY-006 | Each offending character, at its own column. |
| LAY-007 | The backslash of the escape. |
| LAY-008 | The first token of the first offending statement on the line. |
| LAY-009 | The name token of the second variable. |
| LAY-011 | The first misplaced modifier, the first one that follows a modifier that belongs after it: the `static` of `final static`, the `public` of `static public`. |
| NAME-005 | The name token of the enum constant. |
| NAME-006 | The first token of the package name. |
| NAME-007, NAME-009 | The name token of the declaration: of the type variable (NAME-007), or of the declared name (NAME-009). |
| NAME-008 | The first character of each offending identifier token, once per token, whether the token declares the name or uses it. |
| NAME-010 | The name token of the first top-level type. |
| IMP-001, IMP-002, IMP-003, IMP-005 | The `import` keyword. IMP-003 reports each copy of a repeated import after the first, once each. |
| IMP-004 | The `import` keyword of the first import that is out of place, once per file. An ordering fault is reported at the first import that follows one that belongs after it (`B` then `A`: at `A`; a static import before an ordinary one: at the ordinary import). A blank-line fault (a missing blank line between the blocks, or a blank line inside a block) is reported at the import just after the faulty gap. |
| TYPE-001, TYPE-002, API-001, API-002, IMM-006, CONC-001 | The first token of the type name (a qualified name starts at its first part), never the name of the variable that has the type. For CONC-001 that is the `Thread` after `new` or `extends`. |
| TYPE-003 | The `new` keyword. TYPE-004: the first `[` after the name of the declarator (for `int m()[]`, the first `[` after the parameter list). |
| FUNC-001 to FUNC-005 | The name token of the method; FUNC-001 to FUNC-003 also judge a constructor, reported at its name token, and a compact constructor of a record, reported at its name (FUNC-001 and FUNC-002 judge it; FUNC-003 has no list to count). FUNC-001 also judges an initialiser block, reported at its opening brace. FUNC-004 and FUNC-005 judge methods only. |
| FUNC-006 | The name token of the parameter. |
| FLOW-007, IDIOM-007 | The first `if` of the chain. |
| IDIOM-001, IDIOM-002, IDIOM-003, IDIOM-006 | The `switch` keyword. |
| IDIOM-004 | The first token of the `x instanceof T` test (the `x`), once per test. |
| IDIOM-005 | The first string literal of the whole concatenation, once per concatenation. |
| IDIOM-008 | The name token of the class. IDIOM-009, IDIOM-010: the `for` keyword. |
| LAMBDA-001 | The `new` keyword of the anonymous class. |
| CLS-001, CLS-002, CLS-004 | The name token of the class (CLS-004: of the type). |
| CLS-005 | The name token of the method that is declared without its pair. |
| ERR-001, ERR-002 | The `catch` keyword. ERR-004: the name token of the method. ERR-005: the `throw` keyword. ERR-006: the name token of the variable's declaration. |
| FLOW-001 | The first token of the body that has no braces. |
| FLOW-002 | The first token of the outer conditional expression, the one that has a conditional expression as an operand, once per such conditional. |
| FLOW-003 | The `if` keyword. |
| FLOW-004 | The first token of the comparison. |
| FLOW-005 | The first token of the string literal or text block that is an operand. |
| FLOW-006 | The `return` keyword. |
| NUM-001 | The literal. |
| IMM-001 to IMM-004 | The name token of the field. IMM-005: the `return` keyword. |
| OPT-001, OPT-002 | The `return` keyword. |
| DOC-001 | The name token of the declaration. |
| DOC-002 to DOC-005 | The `/**` that starts the comment. |
| CMT-001 | The `//` or `/*` that starts the first line of the run. |
| CMT-004 | The `@` of the annotation. |
| NAME-011 | The name token of the method. |

**Count.** The default is **once per fault**: each offending occurrence is one finding, even when several share a line or a definition. A rule that reports **once per definition**, or once per file, line or run, is named here, and every other rule reports once per fault:

| Reported once per | Rules |
| --- | --- |
| method (or constructor, for FUNC-001 to FUNC-003), however many faults it has | FUNC-001 to FUNC-005 |
| parameter (however many times the body uses it as a condition) | FUNC-006 |
| class | CLS-001, CLS-002, IDIOM-008 |
| file | LAY-001, STRUCT-010, IMP-004 (the first import out of place), LAY-004 for the final newline |
| line | LAY-002, LAY-003, LAY-004 (trailing white space), LAY-005, LAY-008 |
| `switch`, chain or loop | IDIOM-001 (not each label), IDIOM-002, IDIOM-003, IDIOM-006, FLOW-007, IDIOM-007, IDIOM-009, IDIOM-010 |
| `instanceof` test | IDIOM-004 |
| concatenation | IDIOM-005 |
| conditional expression that has a conditional operand | FLOW-002 |
| Javadoc comment (whatever is wrong in it) | DOC-002, DOC-003, DOC-004 |
| run of adjacent comment lines | CMT-001 |
| `catch` clause | ERR-001, ERR-002 (not each caught name) |
| declaration (however many variables or modifiers are at fault) | LAY-009, LAY-011 |
| package declaration | NAME-006 |
| identifier token (however many offending characters it has) | NAME-008 |
| declarator (however many pairs of brackets it has) | TYPE-004 |

The detail of a finding names the construct, never the text of a value. Findings sort by stage, line, column, rule and detail, as in the other flavours.

## 1. What good looks like

This standard shows no example file yet. An example here must pass every rule that applies to its kind, and no Java checker exists to confirm that. The reference files are written with the golden samples, after the checker is built, and are held to the rules by a test. Until then, read each rule's "How to fix" column: each fix is written in a form that itself passes the standard.

## 2. Structure (STRUCT rules)

Make sure the file parses, declares its kind, has one entry point where it needs one, and is shaped like a file of one type.

<!-- rules:begin STRUCT -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| STRUCT-001 | The file parses as Java 21, as an ordinary compilation unit. A file that does not parse fails here and gets no other findings, other than LAY-001. | A file the parser cannot read cannot be judged, and a Java compiler would reject it too. | Find the syntax error and correct it. The finding is always at line 1, column 1, so it does not name the line; a Java 21 compiler run on the file does. | P1 | all |
| STRUCT-002 | No syntax newer than Java 21 and no preview syntax, judged the same on every supported interpreter. The checker rejects these forms by name: `_` as an unnamed variable or pattern, string templates, a file with no class declaration (a compact source file), `import module`, a statement before `super(...)` or `this(...)`, and a primitive type in a pattern, `instanceof` or `switch`. A primitive type is judged only as the whole pattern or type test (`o instanceof int i`, `x instanceof int`, `case int i ->`): a primitive that is a component of a record pattern (`o instanceof Point(int x, int y)`) is allowed, and a `switch` is judged by its `case` labels, not by its selector type. A compact source file is a top-level method or field outside any type declaration: an interface, enum, record or annotation file, an empty file and a `package-info.java` are not one. Each such form is a finding at its own position, so a file with several of them has several findings. A file that has one of these forms and also another syntax error is not parsed: it fails STRUCT-001 only, and STRUCT-002 reports nothing on it. | The same file must get the same verdict on every supported interpreter, and the baseline is Java 21 without preview features. Code written for a newer release does not build on 21. | Rewrite the construct in Java 21 syntax: give the variable a name, build the string with concatenation or `String.formatted`, declare a class, import the type by name, and move a statement that runs before `super(...)` into a static helper called from its arguments. | P1, P4 | all |
| STRUCT-003 | The first line of the file is `// java-kind: application`, `// java-kind: library` or `// java-kind: test`. The checker never infers the kind. A file with no valid declaration fails here, and only the rules for every kind are judged on it. | Which rules apply depends on the kind of file, and a declaration lets the file say so instead of the checker guessing. | Add the line as line 1, before any licence comment and the package line. | P2 | all |
| STRUCT-004 | An application declares exactly one method named `main`, and it is `public static void main(String[] args)` (or `String... args`), in the top-level type. A `main` is judged by its modifiers, its return type and its parameter type only: the parameter name, `final`, a `throws` clause and `String args[]` (TYPE-004 judges the brackets) do not matter, and `final`, `synchronized`, `strictfp` and annotations on it are allowed. Any other modifier on it (`abstract`, `native`, `private`, `protected` or `default`) is a wrong signature. Only the methods of the top-level type itself count, so a `main` in a nested type is ignored. A file with no `main` is a finding. Each `main` after the first is a finding, and a `main` with a wrong signature is a finding of its own, so a later `main` that is also wrong gives two findings. | One entry point means a reader knows where the application starts, and instance `main` methods are a preview feature in Java 21. | Keep one `public static void main(String[] args)` that does little but call the code that does the work. | P3, P5 | A |
| STRUCT-005 | A library or test declares no method named `main`, anywhere in the file, nested types included. | A file that is imported or run by a test runner has no entry point of its own, and a stray `main` hides the real one. | Move the `main` method into an application file. | P3, P5 | L, T |
| STRUCT-006 | The file declares a package. A file in the unnamed package fails. | The unnamed package cannot be imported from a named one, and it hides where a type belongs. | Add a `package` declaration after the kind line and any licence comment. | P2 | all |
| STRUCT-007 | The file declares exactly one top-level type (class, interface, enum, record or annotation). A file named `package-info.java`, which declares none, is exempt; any other file with no top-level type fails. Each top-level type after the first is a finding. This is a house convention: the language requires a file name only for a public type. | One type per file means a type is found by its file name, and a file has one subject. | Move each further top-level type into its own file, or nest it in the main type. | P3, P4 | all |
| STRUCT-008 | The file is named `Name.java`, where `Name` is its first top-level type, and only the first top-level type is compared. A file named `package-info.java` is exempt, and so is a file with no top-level type, which STRUCT-007 fails. | A reader and a build tool find a type by its file name, and the Java compiler requires the match for a public type. | Rename the file or the type so that they agree. | P1, P4 | all |
| STRUCT-009 | The directories of the file's path, relative to the root the caller names, end with the directories of the declared package, compared as whole names and with letter case (package `a.b` in a file under `.../a/b/`, not under `.../xa/b/` or `.../A/b/`). A file with no package declaration is not judged, which STRUCT-006 fails. A path with fewer directories than the package has parts fails. | A package that does not match its folder is found only by build configuration, and builds that rely on the folder break. | Move the file to the folder that matches its package, or correct the package declaration. | P1, P4 | all |
| STRUCT-010 | The file is at most 500 lines. | A long file hides what it holds, and is a sign that its type has more than one job. | Split the type by job into smaller types in their own files. | P3, P5 | all |
| STRUCT-011 | The methods in one body that share a name are declared next to each other, with no other member between them. A body is the body of a type (class, interface, enum or record, a local one included), of an anonymous class, or of an enum constant. Any other member (a field, a nested type, a constructor or an initialiser block) between two overloads separates them, and each overload that is not next to the one before it is a finding. Constructors are not overloads that must be together. | Overloads read as one idea, and a reader scanning for one of them finds the rest. | Move the overloads together. | P3, P4 | all |
<!-- rules:end STRUCT -->

## 3. Layout (LAY rules)

Bytes and tokens: encoding, line endings, white space, line length, escapes and the shape of a line. A formatter set to a column limit of 100 settles the rest (see [The paired formatter](#the-paired-formatter)).

<!-- rules:begin LAY -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| LAY-001 | The file is valid UTF-8 with no byte order mark. This is judged on the raw bytes of every file, whether or not the file parses, and a byte order mark or invalid UTF-8 is one finding. | A byte order mark or another encoding makes the same bytes read differently, and breaks byte-identical output. The Java compiler uses the platform encoding unless told otherwise. | Save the file as UTF-8 with no byte order mark. | P1, P4 | all |
| LAY-002 | Lines end in LF only. | Mixed line endings make diffs noisy, and CR, LF and CR LF are all line terminators to the compiler, so they change what counts as a line. | Convert the file to LF line endings. | P1, P4 | all |
| LAY-003 | The file contains no tab character. | A tab shows at different widths, and the only white space the style allows is the ASCII space. | Indent with spaces, and write `\t` in a string where a tab is meant. | P1, P4 | all |
| LAY-004 | No line has trailing white space, which is a space, a tab or a form feed before the line end (U+00A0 is not white space here). The file ends with exactly one newline: an empty file passes, and a final CR LF counts as a final newline (LAY-002 reports the CR). | Trailing white space is invisible noise in a diff, and a missing final newline breaks some tools. | Remove the white space and end the file with one newline. | P3, P4 | all |
| LAY-005 | No line is longer than 100 characters. A `package` or `import` line, a content line inside a text block (a line between its opening and closing delimiters; the delimiter lines are judged, and a content line that ends in the closing delimiter is a delimiter line), and a line whose only content is a URL are exempt. A URL begins `http://` or `https://` and ends at the next white space. A comment marker (`//`, `*` or `/**`), then optional blanks and one URL, counts as a line whose only content is a URL. | Long lines are cut off or wrapped by editors and review tools. | Break the line at an operator or after a comma, as the formatter does. | P3, P4 | all |
| LAY-006 | The file contains no bidirectional-override character (U+202A to U+202E, U+2066 to U+2069) and no control character other than LF, CR and tab (JAV-LAY-002 and JAV-LAY-003 judge those two). A control character is a character of Unicode category Cc: U+0000 to U+001F, U+007F and U+0080 to U+009F. Format characters are not control characters here. Each offending character is a finding. | These characters make code read differently from how it compiles (the Trojan Source attack). | Delete the character; write `\uXXXX` inside a string if it is data. | P1, P3 | all |
| LAY-007 | A Unicode escape (`\uXXXX`) appears only inside a string, character or text-block literal. | The compiler translates escapes before it reads tokens, so one outside a literal can end a comment, close a string or spell a keyword, and the file reads differently from how it compiles. | Write the character itself (ASCII) or restructure the code; keep escapes for literal data. | P1, P3 | all |
| LAY-008 | One statement per line: no statement begins on the line where another statement or a `{` ends. Only the statements in the body of a method, constructor, initialiser or lambda are judged, and a field or other member is not. `} else {`, `} catch (...) {` and `} finally {` are allowed. The body of an arrow `case` label is exempt as a whole, and when it is a block the statements inside it are judged as anywhere else. A line with several offending statements is one finding. | One statement per line makes each step visible, and gives each its own line in a stack trace. | Put each statement on its own line. | P3, P5 | all |
| LAY-009 | A declaration declares one variable: `int a, b;` fails. A declaration with several extra variables is one finding (`int a, b, c;` gives one). The header of a `for` statement is exempt. | One variable per declaration lets each carry its own comment, initialiser and place in a diff. | Write one declaration for each variable. | P3, P4 | all |
| LAY-010 | An integer literal of type `long` ends in an upper-case `L`. | A lower-case `l` looks like the digit 1. | Write `L`. | P3 | all |
| LAY-011 | Modifiers appear in the order the Java Language Specification recommends: `public protected private abstract default static sealed non-sealed final transient volatile synchronized native strictfp`. Annotations are ignored. A declaration whose modifiers are out of order is one finding, at the first misplaced modifier, which is the first modifier that follows one that belongs after it. | One order means a reader does not wonder whether a different order means something. | Reorder the modifiers. | P4 | all |
<!-- rules:end LAY -->

## 4. Naming (NAME rules)

One case style for each kind of name, and ASCII only.

<!-- rules:begin NAME -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| NAME-001 | Class, interface, enum, record and annotation names are UpperCamelCase: they match `[A-Z][a-zA-Z0-9]*`, with no underscore. | Types are written in a different case from values, so they stand out. | Rename the type in UpperCamelCase. | P3, P4 | all |
| NAME-002 | Method names are lowerCamelCase: they match `[a-z][a-zA-Z0-9]*`. In a file of kind test, a run of one or more underscores may separate parts, and each part matches `[a-z][a-zA-Z0-9]*`, so a leading or trailing underscore fails. An element of an annotation type is judged as a method. | One case style for methods means a reader can tell a method from a type at a glance. | Rename the method in lowerCamelCase. | P3, P4 | all |
| NAME-003 | Fields, parameters, local variables, record components, lambda parameters, pattern variables and catch parameters are lowerCamelCase, matching `[a-z][a-zA-Z0-9]*`. The variable of an enhanced `for` and a variable declared in the header of a try-with-resources are local variables; a resource that only names an existing variable declares none and is not judged. A `static final` field is judged by JAV-NAME-004 and may also be written in UPPER_SNAKE_CASE. A field of an interface or an annotation type counts as `static final`. | One case style for values means a reader can tell a variable from a constant or a type at a glance. | Rename in lowerCamelCase. | P3, P4 | all |
| NAME-004 | A `static final` field whose declared type is a primitive, or a JDK name (Definitions) of a boxed primitive, `String`, `BigInteger`, `BigDecimal`, `Duration`, `Instant`, `LocalDate`, `LocalTime`, `LocalDateTime`, `Pattern` or `Path`, is named in UPPER_SNAKE_CASE: `[A-Z][A-Z0-9]*(_[A-Z0-9]+)*`. A qualified name that is not a JDK name, such as `Other.String`, is not judged, and an array type, an array of a primitive included, is not judged. A field of an interface or an annotation type counts as `static final`. A field named `serialVersionUID` is exempt: serialisation fixes that name. | A constant in capitals tells the reader it is never rebound. The list holds the types whose values cannot change; one file cannot prove that of any other type. | Rename the constant in UPPER_SNAKE_CASE. | P3, P4 | all |
| NAME-005 | Enum constants are named in UPPER_SNAKE_CASE, as NAME-004 writes it: `[A-Z][A-Z0-9]*(_[A-Z0-9]+)*`. | Enum constants are constants, and the reader expects them to look like the other constants. | Rename the constant in UPPER_SNAKE_CASE. | P3, P4 | all |
| NAME-006 | A package name has lower-case ASCII letters and digits only in each part, with no underscore: it matches `[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)*`. | Package names that differ only in case, or by an underscore, are easy to confuse and break on case-insensitive file systems. | Rename the package in lower case with no underscore. | P1, P4 | all |
| NAME-007 | A type variable is a single capital letter with an optional digit (`T`, `K`, `T2`), or a class-style name ending in `T` (`RequestT`). A class-style name is NAME-001's pattern followed by a final `T`: `[A-Z][a-zA-Z0-9]*T`. | A type variable that looks like a type is mistaken for one. | Rename the type variable. | P3, P4 | all |
| NAME-008 | Every identifier uses only ASCII letters, digits and `_`. A `$` or a non-ASCII character in an identifier fails. Every identifier token is judged, a use as well as a declaration, and each offending token is a finding. A non-ASCII character in code, outside a comment or a literal, is part of an identifier, so it fails here and not under STRUCT-001 (a C1 control character, U+0080 to U+009F, is the exception: it is a parse error). A Unicode escape in an identifier is judged as the character it stands for. | Which characters are letters depends on the Unicode data of the running tool, so a non-ASCII identifier could give another verdict on another interpreter. Look-alike letters also hide what a name is. | Rename using ASCII letters and digits. | P1, P2 | all |
| NAME-009 | No declared name is a single letter, so a method, a type, an enum constant and a label are judged as well as a variable, a parameter and a field. A use of a name is not judged. Except: `i`, `j` and `k` as counters declared in the header of a basic `for` (not in an enhanced `for`, and not anywhere else), `e` as a catch parameter, a type variable, and a lambda parameter. | A one-letter name says nothing, and `l`, `O` and `I` look like digits. | Use a name that says what the value is. | P3 | all |
| NAME-010 | The first top-level type of a test ends in `Test`, `Tests` or `IT`. Only the first top-level type is judged. | Test runners and build tools find tests by name, so a test with another name may silently never run. | Rename the class, and the file with it, to end in `Test`. | P1, P4 | T |
| NAME-011 | A method name starts with a verb: its first word, the letters before the first upper-case letter, digit or underscore, is one of the verbs of the pinned list (Definitions). A name that does not start with a lower-case letter has an empty first word, which is not a verb, so it is a finding. Not judged: a constructor; a method annotated `@Override`; a method named `main`; `equals(Object)`, `hashCode()` and `toString()`, with or without `@Override`, and the exemptions for `equals(Object)` and `@Override` also apply when they are written `equals(java.lang.Object)` and `@java.lang.Override`; `builder(...)` with any parameters; a method declared in an annotation type (`@interface`), such as `String[] value()`; a method whose first word is `on` or `new` (`onResponse`, `newBuilder`); a method with no parameters that returns a value (its return type is not `void`), so that only a `void` method and a method with parameters are judged; a method with no parameters whose name is the name of a field or record component of its own class (a record's accessors); and every method of a type whose name ends in `Builder`, because a fluent builder names a method for what it sets, `name(String)`. | A method does something, so a name that starts with a verb says what, and a reader can tell a method from a field or a type at a glance. This is a house rule. The Java Language Specification (6.1) says method names should be verbs or verb phrases, the Java Tutorials say the same as a convention, and the Google guide says they are typically verbs. None of them makes it mandatory, and the compiler accepts any identifier: the standard hardens that "should" into a "must" so that one style holds across the code. A method with no parameters that returns a value is not judged, because it is named for what it returns (`name()`, `value()`): noun-named accessors of that kind were a large part of the plain-noun hits of the first proxy test. The verb list is a proxy: it cannot tell a good verb from a poor one. | Rename the method to start with a verb that says what it does: `setAccount(Account account)`, not `account(Account account)`; `addItem(Item item)`, not `item(Item item)`. | P3, P4 | A, L |
<!-- rules:end NAME -->

## 5. Imports (IMP rules)

Explicit, used, sorted and public.

<!-- rules:begin IMP -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IMP-001 | No wildcard import, static or not. | A wildcard hides where a name comes from, and a name may then be a type from the same package that one file cannot see. | Import each type or member by name. | P2, P6 | all |
| IMP-002 | No unused import. An import is used if its simple name appears as an identifier outside the import lines, or in a Javadoc `{@link}`, `{@linkplain}`, `@see`, `@throws` or `@exception`. A wildcard import is not judged here (IMP-001 bans it). | An unused import misleads a reader about what the file depends on. | Delete the import. | P3, P5 | all |
| IMP-003 | No redundant import: a repeated import (each copy after the first is a finding), a single-type import of a top-level type of `java.lang`, or an import of a top-level type of the file's own package. Not judged here: an import of a nested type of the own package, a static import of a member of the own package, and a wildcard import of the own package (IMP-001 bans it). | These imports change nothing, and suggest the file needs them. | Delete the import. | P3, P5 | all |
| IMP-004 | Imports are in two blocks, all other imports first and then all static imports, with one blank line between the blocks and none inside one. Each block is sorted in ASCII order of the full name. A comment line between two imports is allowed inside a block, and it is not the blank line between the blocks. | One order means a reader knows where to look for an import, and diffs do not shuffle them. | Sort the imports into the two blocks. The order of google-java-format differs (it puts the static imports first), so sort them by hand. | P3, P4 | all |
| IMP-005 | No import from `sun.`, `com.sun.` or `jdk.internal.`. | These are internal packages. They are not part of the platform's contract and can change or vanish between releases. | Use the supported API of `java.*` or `javax.*`. | P1, P6 | all |
<!-- rules:end IMP -->

## 6. Types (TYPE rules)

Interface types over concrete ones, and no raw types.

<!-- rules:begin TYPE -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| TYPE-001 | The declared type of a field, parameter, return value or record component is not a concrete JDK collection: `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet` or `TreeSet`. The name must be a JDK name from `java.util` (Definitions). An array is judged by its element type, as TYPE-002 does, so `ArrayList<String>[] f` is a finding. A concrete collection inside a type argument (`List<ArrayList<String>>`) is not judged. | A declared type that names an implementation ties every caller to it, and hides which behaviour the code depends on. | Declare the interface and create the object with `new ArrayList<>()` and so on: `List`, `Map` or `Set`; `NavigableMap` or `NavigableSet` for the tree types; `SequencedSet` or `SequencedMap` (Java 21) for the linked hash types where the order matters. | P3, P5 | all |
| TYPE-002 | No raw type: a JDK generic type (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `Iterable`, `Iterator`, `Optional`, `Comparable`, `Comparator`, `Class`, `ArrayList`, `HashMap`, `HashSet`) is written with type arguments, or `<?>`, in a declaration, a `new`, an `extends`, an `implements`, a `throws` clause, a `catch` parameter or an explicit type argument of a generic method call (`Collections.<List>emptyList()`). A raw type nested in a type argument (`List<List>`) and a raw type used as an array element type (`List[]`) are judged as well. The name must be a JDK name (Definitions). `instanceof`, class literals, a cast, a type pattern, a record pattern, a method reference and a name used as a qualifier (`Map.Entry`) are not judged. | A raw type switches off the compiler's type checks for every use of the value, and a wrong element type fails at run time. | Add the type arguments, or `<?>` where any element is acceptable. | P2, P1 | all |
| TYPE-003 | A `new` expression that initialises a variable, a field or a resource (a variable declared in the header of a try-with-resources) declared with type arguments has no explicit type arguments of its own, whatever they are: `new ArrayList<String>()` for a declared `List<String>` is `new ArrayList<>()`. A `new` of an anonymous class is not judged, and nor is a `new` in a plain assignment (`list = new ArrayList<String>();`), which is not an initialiser. | Repeated type arguments are noise that can drift from the declaration. | Write the diamond, `<>`. | P3, P5 | all |
| TYPE-004 | An array's brackets belong to the type: `String[] args`, not `String args[]`. Each declarator that has brackets after its name is one finding, at its first `[` (`int a[][]` is one finding, `int a[], b[];` is two). A method that has brackets after its parameter list, `int m()[]`, is judged the same way. | The brackets are part of the type, and one place for them means a reader finds the type in one place. | Move the brackets next to the type. | P3, P4 | all |
<!-- rules:end TYPE -->

## 7. Methods (FUNC rules)

Short, simple methods with few parameters.

<!-- rules:begin FUNC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| FUNC-001 | The cyclomatic complexity of a method, constructor or initialiser (static or instance) is at most 8 (Repository decision 003). It is counted as Checkstyle 14.5.0 counts it with its default settings: 1, plus 1 for each `switch` (statement or expression), each `case` label (a label that lists several constants counts once, and `case null, default` counts once; a plain `default` counts 0), each `when` guard, each `if`, `for` (plain or enhanced), `while`, `do`, `catch`, `?:`, `&&` and `\|\|` in its body. `else`, `try`, `finally`, `break` and `continue` count 0. The decision points in the bodies of its lambdas count in the method that holds them. The body of a class declared inside it (a local class, an anonymous class, or a local record, enum or interface) is not counted in it, and each such body is counted on its own. A compact constructor of a record is a constructor. | Each branch is another path a reader must hold in mind, and a method with many is hard to read and to test. | Split the method, or replace a chain of branches with a `switch` expression or a small method. | P3, P5 | all |
| FUNC-002 | A method or constructor (a compact constructor of a record included) is at most 40 lines, from its first annotation or modifier, or from the first token of the declaration when it has neither, to its closing brace. Blank and comment lines count. An initialiser block is not judged. | A long method cannot be read at once, and is a sign that it does more than one thing. | Extract part of the body into a method with a name that says what it does. | P3, P5 | all |
| FUNC-003 | A method or constructor has at most 5 parameters. A record's components are not parameters: an explicit canonical constructor of a record (one that declares the types and names of the record's components, in order) is exempt, and a compact constructor has no parameter list to count. | A long parameter list is hard to call correctly, and the order is easy to get wrong. | Group related parameters in a record, and pass the record. | P3, P5 | all |
| FUNC-004 | No more than 3 control statements are nested one inside another in a method: `if`, `for`, `while`, `do`, `switch`, `try` and `synchronized` count, and an `else if` is not a new level. A lambda body continues the count of its method. A method of a class declared inside it (a local class, an anonymous class, or a local record, enum or interface) starts again at 0, and each such class is counted on its own. The rule judges methods only, not constructors, compact constructors or initialiser blocks. | Deeply nested code needs the reader to remember every condition above it. | Return early, or move the inner block into its own method. | P3, P5 | all |
| FUNC-005 | A method has at most 4 `return` statements. The returns of its lambdas and of classes declared inside it are not counted. A method named `equals` or `compareTo` is exempt. The rule judges methods only, not constructors, compact constructors or initialiser blocks. | Many exits make it hard to see what a method gives back and when. | Replace a chain of returns with a `switch` expression, or split the method. | P3, P5 | all |
| FUNC-006 | A `boolean` parameter of a method or constructor is not used, on its own or negated with `!`, as the condition of an `if`, `?:`, `while`, `for` or `do` in that method's body. A method annotated `@Override` is not judged. | A flag that chooses between two behaviours makes every call site unreadable (`render(true)`), and a method that does two jobs is hard to name. | Split the method into two, one for each behaviour, or pass an enum whose constants name the behaviours. | P2, P3 | A, L |
<!-- rules:end FUNC -->

## 8. Magic numbers (NUM rules)

Name a number that means something.

<!-- rules:begin NUM -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| NUM-001 | A numeric literal whose value is not -1, 0, 1 or 2 appears only in the initialiser of a `static final` field or a `final` local variable, as an argument of an enum constant, in an annotation, as an array subscript, in the initialiser of an instance field, in the initialiser of a field of an interface, as a `case` label, as a hexadecimal or binary literal, or as a direct operand of `&`, `\|`, `^`, `<<`, `>>`, `>>>`, `&=`, `\|=`, `^=`, `<<=`, `>>=` or `>>>=`. A literal that is an array dimension (`new byte[13]`), and a literal in a table of rows such as `codes[17] = new Code(0xfffffee, 28)`, are judged like any other. | An unnamed number does not say what it means, and the same number repeated has to be changed in every place. | Give the number a name: `private static final int MAX_RETRIES = 3;`. | P2, P3 | A, L |
<!-- rules:end NUM -->

## 9. Control flow (FLOW rules)

Plain control flow.

<!-- rules:begin FLOW -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| FLOW-001 | The body of an `if`, `else`, `for`, `while` or `do` is a block in braces. An `else if` is allowed. | Without braces, a line added to the body silently falls outside it. | Put the body in braces. | P1, P3 | all |
| FLOW-002 | A conditional expression (`?:`) has no other conditional expression as an operand. | Nested conditional expressions are hard to read and to get right. | Use an `if` statement, a `switch` expression or a method. | P3, P5 | all |
| FLOW-003 | `if (c) { return true; }` followed by `return false;`, and its mirror image, with or without an `else`, is `return c;` or `return !c;`. | The test already is the answer, and the branches only repeat it. | Return the condition. | P3, P5 | all |
| FLOW-004 | A boolean value is not compared with `true` or `false` by `==` or `!=`. | The comparison adds nothing, and `x = true` mistyped compiles. | Use the value, or `!` and the value. | P3, P5 | all |
| FLOW-005 | `==` and `!=` never have a string literal or a text block as an operand. | `==` compares object identity, not text, so the result depends on how the string was made. | Use `"text".equals(value)`. | P1, P3 | all |
| FLOW-006 | A `void` method or a constructor does not end with `return;`. | The method ends there anyway, and the statement suggests something else was meant. | Delete the statement. | P3, P5 | all |
| FLOW-007 | An `if` / `else if` chain of 4 or more branches that each compare the same simple name with a string, `char` or integer literal (by `.equals` for a string, `==` for the others) is a `switch`. | A `switch` says at once that one value is being matched, and the compiler checks the labels for duplicates. | Write a `switch` expression or statement with arrow labels. | P3, P5 | all |
<!-- rules:end FLOW -->

## 10. Modern idioms (IDIOM rules)

The Java 21 forms, each narrowed to a shape the syntax tree settles.

<!-- rules:begin IDIOM -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IDIOM-001 | A `switch` statement or expression has no colon label (`case X:`, `default:`). | A colon label falls through to the next unless it ends with `break`, `return` or `yield`, and a forgotten `break` is a silent fault. An arrow label never falls through, and one label form lets a reader see at once that no arm does. This is a style rule: a colon switch with no fall-through is not wrong, only the other form. | Write `case X ->`, and list constants that share an arm in one label: `case A, B ->`. | P1, P3 | all |
| IDIOM-002 | A `switch` statement that is the last statement of its method, and whose every arm, `default` included, is one `return` with a value or one `throw`, is `return switch ... ;`. | A `switch` expression states that each arm produces the value, and the compiler checks that every case is covered. | Write `return switch (x) { case A -> a; default -> b; };`. | P3, P5 | all |
| IDIOM-003 | A `switch` statement with a `default` arm, whose every arm is one assignment to the same variable or field, or one `throw`, is an assignment of a `switch` expression. | A `switch` expression states that each arm produces the value, and the compiler checks that every case is covered. | Write `x = switch (y) { case A -> a; default -> b; };`. | P3, P5 | all |
| IDIOM-004 | A test `x instanceof T`, with no binding variable and `x` a simple name, whose true branch (the `if` body, or the right operand of `&&`) casts `x` to the same type `T`, is `x instanceof T t`. | A pattern tests and binds in one step, so the test and the cast cannot disagree. | Write `x instanceof T t` and use `t`. | P3, P5 | all |
| IDIOM-005 | A concatenation (`+`) of three or more string literals, of which at least two end in `\n`, is a text block. | A text block shows the shape of the text, and needs no escapes and no plus signs. | Write the text as a text block, `"""`, opening on its own line. | P3, P5 | all |
| IDIOM-006 | A `switch` whose case labels name every constant of an enum declared in the same file, or every permitted subtype of a sealed type declared in the same file, has no `default`. | A `default` there turns off the compiler's check that every case is covered, so adding a constant later is not reported. | Delete the `default` arm. | P1, P3 | all |
| IDIOM-007 | An `if` / `else if` chain of 3 or more branches that each test the same simple name with `instanceof` is a pattern `switch`. | A pattern `switch` states that one value is being classified, and the compiler checks the cases. | Write `switch (x) { case A a -> ...; case B b -> ...; }`. | P3, P5 | all |
| IDIOM-008 | A `final` class with no annotation and no `extends` clause, that declares only private final instance fields (at least one), one constructor that assigns each field from the parameter of the same name in the order declared, and for every field a method named like the field that returns it, and no other instance members except `equals`, `hashCode` and `toString`, is a record. | A record declares all of that in one line, and cannot get one of them wrong. | Declare `record Name(Type field, ...) { }`. | P3, P5 | A, L |
| IDIOM-009 | A local variable declared and initialised with `new ArrayList<>()` or `new LinkedList<>()` as one statement, followed at once by an enhanced `for` loop whose body is only `name.add(expression)`, or one `if` around it, is a stream. | The loop only maps or filters, and a stream says that directly instead of by its mechanics. | Write `source.stream().filter(...).map(...).toList()`, or collect with `Collectors.toCollection(ArrayList::new)` if the list is changed later. | P3, P5 | A, L |
| IDIOM-010 | A `for` loop of the form `for (int i = 0; i < a.length; i++)` or `i < list.size()` whose body uses `i` only to read `a[i]` or `list.get(i)`, and uses `list` or `a` only so, is an enhanced `for`. | An index that is only used to fetch each element is something to get wrong and nothing to learn from. | Write `for (Type item : list)`. | P3, P5 | all |
<!-- rules:end IDIOM -->

## 11. Lambdas (LAMBDA rules)

Anonymous classes to lambdas, and lambdas to method references.

<!-- rules:begin LAMBDA -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| LAMBDA-001 | An anonymous class that implements a functional interface and declares only that interface's one method is a lambda. The interface is a JDK name that is one of the 43 interfaces of `java.util.function`, `Runnable`, `Callable` or `Comparator`, or an interface declared in the same file with one abstract method. Not judged: a body that uses `this`, `super` or a call to its own method, or a parameter or local with the same name as a local or parameter of the enclosing method. | A lambda says what the code does without the boilerplate of a class around it. | Write the lambda: `(a, b) -> ...`. | P3, P5 | all |
| LAMBDA-002 | An expression lambda whose body is one call that passes the lambda's parameters, unchanged and in order, as its only arguments, is a method reference when the call is `Type.method(...)` with an upper-case `Type`, an unqualified `method(...)`, or `new Type(...)`. A call whose method name is declared more than once in the file is not judged. | A method reference names what is called and leaves out the plumbing. | Write `Type::method`, `this::method` or `Type::new`. | P3, P5 | all |
<!-- rules:end LAMBDA -->

## 12. Classes (CLS rules)

Size and name proxies for single responsibility, and the contracts of `equals` and `@Override`. The proxies in CLS-001, CLS-002 and CLS-004 detect signs that a class has more than one job. They do not prove it, and no rule says that a class has one job.

<!-- rules:begin CLS -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| CLS-001 | A class, enum or record has at most 15 distinct method names. Constructors, methods annotated `@Override`, and methods of one statement named `getX`, `isX` or `setX`, are not counted, and overloads of one name count once. An interface or annotation type is not judged. | A class with many methods is a sign that it does more than one job. The count is a proxy and proves nothing. | Split the class by job. | P3, P5 | A, L |
| CLS-002 | A class has at most 10 instance fields. Only a class declaration is judged: an enum, a record, an interface and an annotation type are not. | A class that holds much state is a sign that it does more than one job. The count is a proxy and proves nothing. | Group related fields into their own class or record. | P3, P5 | A, L |
| CLS-004 | A type is not named with a last word of `Util`, `Utils`, `Helper`, `Helpers` or `Misc`. | A name like that says nothing about what the type does, and such types collect unrelated code. The name is a proxy and proves nothing. | Name the type for its job: `OrderPricer`, not `OrderHelper`. | P3 | A, L |
| CLS-005 | A class that declares `equals(Object)` declares `hashCode()`, and a class that declares `hashCode()` declares `equals(Object)`. | Two equal objects must have the same hash code, or hashed collections lose them. | Declare both from the same fields. | P1, P3 | all |
| CLS-006 | A method carries `@Override` if it is `equals(Object)`, `hashCode()` or `toString()`, or has the name and parameter types of a method of an interface or class declared in the same file that its class extends or implements. A class that extends or implements a type declared elsewhere is judged only for the first part. | `@Override` makes the compiler reject a method that no longer overrides anything, for example after a rename or a typo. | Add `@Override`. | P2, P1 | all |
<!-- rules:end CLS -->

## 13. Exceptions (ERR rules)

Precise catches, a cause kept, and resources closed.

<!-- rules:begin ERR -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| ERR-001 | No `catch` clause has an empty body. A comment inside does not make it non-empty. A `catch` of a `try` whose body is only one call of `close()` is exempt. | An exception that is swallowed leaves no trace, and the program carries on in an unknown state. | Handle the exception, or rethrow it wrapped in another exception that has the caught one as its cause. | P1, P8 | all |
| ERR-002 | A `catch` clause does not name `Throwable` or `Exception`, alone or in a multi-catch, unless its body contains a `throw` statement, or passes the caught variable as an argument of a call (for example to a logger), or it is in the `main` method of an application. The name must be a JDK name (Definitions). | Catching everything also catches faults the code cannot handle, and hides them. | Catch the specific exceptions the code can handle, or catch the general one and rethrow it with a cause. | P1, P8 | A, L |
| ERR-003 | No call of `printStackTrace()` with no arguments. | It writes to the standard error stream with no context, and no one decides where the trace goes or whether it is kept. | Rethrow the exception wrapped with its cause, or log it through the file's logger with the exception as the last argument. | P8, P1 | all |
| ERR-004 | No method or constructor declares `throws Exception` or `throws Throwable`, except a method annotated `@Override`. The name must be a JDK name (Definitions). | A caller cannot tell what can fail, so it either catches everything or declares the same. | Declare the specific exceptions, or wrap them in an exception of your own. | P1, P2 | A, L |
| ERR-005 | A `throw new RuntimeException(...)` inside a `catch` clause passes the caught exception as an argument. The name `RuntimeException` must be a JDK name (Definitions). | Without the cause, the stack trace of the real fault is lost. | Pass the caught exception: `throw new RuntimeException("message", e);`. | P1, P8 | all |
| ERR-006 | A local variable that is assigned `new` of a JDK name from `java.io` that ends in `InputStream`, `OutputStream`, `Reader` or `Writer`, or of the JDK names `Scanner`, `Socket` or `ServerSocket`, in its declaration or in an assignment anywhere in the same method, and is closed by a `close()` call in a `finally` block of that method, is declared in a try-with-resources header instead. | Try-with-resources closes the resource on every path, including when the close fails, and a hand-written `finally` often does not. | Declare the resource in `try (Type name = new Type(...)) { ... }` and delete the `finally`. | P1, P5 | all |
| ERR-007 | A `finally` block contains no `return`, `break`, `continue` or `throw` that leaves it. | A jump out of `finally` discards any exception that is in flight. | Move the statement out of the `finally`. | P1 | all |
<!-- rules:end ERR -->

## 14. Immutability (IMM rules)

State that cannot change, and collections that are not handed out.

<!-- rules:begin IMM -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IMM-001 | A private instance field with no annotation, and with an initialiser or an assignment in a constructor or initialiser, is `final`, unless the file assigns or increments that name anywhere else (as `name`, `this.name` or `other.name`) outside constructors and initialisers. | A field that never changes after construction is easier to reason about, and is safe to share between threads. | Add `final`. | P1, P5 | A, L |
| IMM-002 | No `public` field is non-final, unless it has an annotation. | A public field that can be changed lets any caller change the state of the object, and no code of the class runs. | Make the field `private` and give it an accessor, or make it `final`. | P1, P2 | A, L |
| IMM-003 | No `static` field is non-final. | Mutable static state is shared by every caller and every thread, and makes the result depend on what ran before. | Make it an instance field, or make it `final` and immutable. | P1, P6 | A, L |
| IMM-004 | A `static final` field is not initialised with `new` of a JDK collection (`ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque`). The name must be a JDK name (Definitions). | The field is `final` but the collection can still be changed, so it is mutable static state. | Build it with `List.of`, `Set.of`, `Map.of` or `Map.ofEntries`, or build it in a method and return `List.copyOf` of it. | P1, P6 | A, L |
| IMM-005 | A non-private method whose return type is a JDK collection (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or `ArrayDeque`) does not return a field of its own class directly. A field initialised, or assigned in a constructor, with `List.of`, `Set.of`, `Map.of`, or with a call whose name begins with `copy`, `unmodifiable` or `immutable` (`List.copyOf(x)`, `Collections.unmodifiableList(x)`, `copy(x)`), is not judged. | A caller who gets the field itself can change the object's state from outside. | Return `List.copyOf(field)`, `Set.copyOf(field)` or `Map.copyOf(field)`, or `Collections.unmodifiableList(field)`. | P1, P2 | A, L |
| IMM-006 | No field, record component or parameter has the type `Optional`, `OptionalInt`, `OptionalLong` or `OptionalDouble`. The name must be a JDK name (Definitions). | The JDK documentation says `Optional` is meant mainly as the return type of a method, and says nothing about fields or parameters. Keeping it out of them is the house reading of that intent: a field or parameter of that type can itself be null, which defeats the point of the type, and every caller must wrap its argument. | Keep the field or parameter as the plain type, and return `Optional` from the method that can have no result. | P2, P3 | A, L |
<!-- rules:end IMM -->

## 15. Null and Optional (OPT rules)

Use `Optional` where a result may be missing, and do not return null.

<!-- rules:begin OPT -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| OPT-001 | A method whose return type is a JDK collection (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or `ArrayDeque`) or `Optional` has no `return null;`. A `return` in a lambda is not counted, and a method annotated `@Override` or `@Nullable` is exempt. | A caller of a collection or `Optional` method does not expect null, and a null reaches it as a failure far from the cause. | Return an empty collection (`List.of()`) or `Optional.empty()`. | P1, P2 | A, L |
| OPT-002 | A method whose return type is a reference type other than the ones JAV-OPT-001 judges has no `return null;`, unless it is annotated `@Override` or `@Nullable`. A `return` in a lambda is not counted. | A null return makes every caller remember to check, and the signature does not say so. | Return `Optional<T>` and `Optional.empty()` when there may be no result, or throw an exception when there must be one. | P1, P2 | A, L |
| OPT-003 | A conditional expression of the form `x != null ? x : d` or `x == null ? d : x`, with `x` a name or a field access, is `Objects.requireNonNullElse(x, d)`. | The JDK has a call for this, and the expression repeats `x` and the test for it. | Write `Objects.requireNonNullElse(x, d)` (or `Objects.requireNonNullElseGet(x, supplier)` if `d` is costly). The second form is `Optional.ofNullable(x).orElse(d)`. | P3, P5 | A, L |
| OPT-004 | A `&&` chain of two or more `!= null` tests in which a later tested expression is built from an earlier tested one (`a != null && a.b() != null`) is an `Optional` chain. | A chain of null checks repeats the path in each test, and a missed one is a null-pointer failure. | Write `Optional.ofNullable(a).map(A::b).map(B::c)` and finish with `orElse`, `orElseThrow` or `ifPresent`. | P3, P5 | A, L |
| OPT-005 | A `get` on a variable declared in the file as a JDK `Map` is not compared with `null` in the same expression (`map.get(k) != null`, `map.get(k) == null`). The name must be a JDK name (Definitions). | The expression looks the key up and then asks the map whether it holds it, which `containsKey` says directly. A value read into a variable and tested on the next line is one lookup and is not judged. | Use `containsKey`, `getOrDefault` or `computeIfAbsent`. | P3, P5 | A, L |
<!-- rules:end OPT -->

## 16. Legacy and risky APIs (API rules)

Where the JDK itself advises another type, and calls that skip a safeguard.

<!-- rules:begin API -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| API-001 | No use of the JDK types `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer`, as a declared type, in `new`, in `extends` or `implements`, or as a type argument. The name must be a JDK name (Definitions). A method annotated `@Override` is not judged. This is a house choice resting on the JDK's own advice. | The JDK documentation itself recommends `ArrayList`, `HashMap`, `ConcurrentHashMap` and `StringBuilder` over these, which lock every call whether or not it needs it. | Declare `List`, `Deque` or `Map` and create `new ArrayList<>()`, `new ArrayDeque<>()` or `new HashMap<>()`, or use `StringBuilder`; use `ConcurrentHashMap` for a map shared between threads. | P4, P5 | all |
| API-002 | No use of `java.util.Date`, `java.util.Calendar` or `java.util.GregorianCalendar`. The name must be a JDK name (Definitions). This is a house choice resting on the JDK's own advice. | The `java.time` package replaces them, and its types are immutable and say what they hold. | Use `Instant`, `LocalDate`, `LocalDateTime` or `ZonedDateTime` from `java.time`. | P4, P5 | all |
| API-003 | No method named `finalize` with no parameters is declared, and none is called. | `finalize` is deprecated for removal. It runs at a time no one controls, or never. | Implement `AutoCloseable` and use try-with-resources, or use `java.lang.ref.Cleaner`. | P1, P5 | all |
| API-004 | `System.exit`, `Runtime.getRuntime().exit` and `Runtime.getRuntime().halt` are called only in the `main` method of an application. | A call that ends the whole process from deep in the code cannot be caught, tested or cleaned up after, and skips the exit code logic of `main`. | Throw an exception, and let `main` choose the exit code. | P1, P3 | all |
| API-005 | No call of `exec` on `Runtime.getRuntime()` or on a variable declared `Runtime` in the file. | `Runtime.exec` is the older, less safe way to start a process: its string forms split the command on white space. | Use `new ProcessBuilder(list).start()` with the command and each argument as an item of the list. | P1, P6 | all |
| API-006 | No call of a method named `setAccessible` or `trySetAccessible`. | It skips the language's access checks, so code reaches into what its owner made private. | Use the public API, or `MethodHandles.privateLookupIn` where the owner opens the package. | P1, P2 | A, L |
<!-- rules:end API -->

## 17. Concurrency (CONC rules)

Basic concurrency only.

<!-- rules:begin CONC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| CONC-001 | No `new Thread(...)` and no class that `extends Thread`. `Thread.ofVirtual()`, `Thread.ofPlatform()` and `Thread.startVirtualThread` are not judged. Also not judged: a `new Thread(...)` in a method named `newThread`, and a thread passed to `Runtime.addShutdownHook`, whether written there or as a class of the file that extends `Thread`. The name must be a JDK name (Definitions). | A thread made by hand has no owner to wait for it, limit it or collect its failure. The JDK advises that most applications have no need to extend `Thread`. | Submit a `Runnable` to an `ExecutorService`, for example from `Executors.newVirtualThreadPerTaskExecutor()`. | P1, P5 | A, L |
| CONC-002 | A `public` method is not declared `synchronized`. | The lock is the object itself, which any caller can also lock, so outside code can stall or deadlock the class. | Lock a private final object in a `synchronized` block, or use a `java.util.concurrent` class. | P1, P2 | A, L |
<!-- rules:end CONC -->

## 18. Documentation (DOC rules)

Javadoc on the public API, and in the right place.

<!-- rules:begin DOC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| DOC-001 | A `public` or `protected` type, method, constructor or field that is a member of a public or protected type (or is a public top-level type) has a Javadoc comment (`/** ... */`). A member of an interface or annotation type is public without the modifier, so it is covered. A method annotated `@Override`, and an enum constant, are exempt. A `///` comment is an ordinary comment under Java 21 and does not count. | The public API is what other people read first, and Javadoc is where tools and editors show it. | Add a `/** ... */` comment with a one-sentence summary before the declaration. | P3 | A, L |
| DOC-002 | The first sentence of a Javadoc comment is not empty, and every `@param`, `@return` and `@throws` tag has a description. A first sentence that consists only of an inline tag such as `{@inheritDoc}` is not empty. | A comment with no summary, or a tag with no words, says nothing and looks as if it says something. | Write the summary and the descriptions, or delete the empty tag. | P3 | all |
| DOC-003 | The Javadoc of a method or constructor that DOC-001 covers has one `@param` for each parameter, in order, and no other `@param` for a value. A tag for a type parameter, written `@param <T>`, is not counted and is allowed. A method annotated `@Override`, and a comment that contains `{@inheritDoc}`, are exempt. | A reader of the documentation learns what each argument means without opening the code, and a stale `@param` is caught. | List the parameters with `@param name description`, in order. | P3, P4 | A, L |
| DOC-004 | The Javadoc of a method that DOC-001 covers and that returns a value has a `@return` tag. A method annotated `@Override`, and a comment that contains `{@inheritDoc}`, are exempt. | A reader of the documentation learns what the result is without opening the code. | Add `@return description`. | P3, P4 | A, L |
| DOC-005 | A `/** ... */` comment appears only directly before a declaration. A Javadoc comment anywhere else is dangling. A `package` declaration is a declaration, so a comment directly before it, as in `package-info.java`, is attached. | Javadoc tools ignore a doc comment that is not attached to a declaration, so the text is never published. | Move the comment to the declaration, or make it a `//` comment. | P1, P3 | all |
<!-- rules:end DOC -->

## 19. Comments (CMT rules)

No dead code, no silenced tool, and to-dos that can be closed.

<!-- rules:begin CMT -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| CMT-001 | No commented-out code. A comment is code when its text, after the comment marker, parses as one or more Java statements or declarations and ends in `;`, `{` or `}`. | Commented-out code is noise that goes stale, and version control keeps the old code. | Delete it. | P3, P5 | all |
| CMT-002 | `TODO`, `FIXME` and `XXX` in a comment take the form `// TODO(ABC-123): text`, naming a ticket and never a person. | A to-do with a ticket can be found and closed. One with a name goes stale when the person moves on. | Write `// TODO(ABC-123): what remains to do`. | P3, P4 | all |
| CMT-003 | No comment that silences a tool, in any letter case: `NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`, `@formatter:on`, `fmt:off`, `fmt:on`. | A comment that silences a tool lets a defect pass without a trace, and the standard has no waivers. | Remove the comment and fix the code it hid. | P1, P4 | all |
| CMT-004 | No `@SuppressWarnings` and no `@SuppressFBWarnings` annotation, with any value. | An annotation that silences the compiler or an analyser lets a defect pass without a trace, and the standard has no waivers. | Remove the annotation and fix the code it hid, for example by giving the type its arguments or by copying through a typed helper. | P1, P4 | all |
<!-- rules:end CMT -->

## The paired formatter

Layout is kept to what the verdict needs (decision A6). The checker judges encoding, line endings, tabs, white space, line length, one statement and one variable per line, and modifier order. Indentation, blank lines, spacing and wrapping are left to a formatter.

The formatter named for this standard is **google-java-format** (decisions A6 and C18). It is released under the Apache License 2.0; one helper script in its project, `google-java-format-diff.py`, is under the University of Illinois/NCSA licence. The standard names the tool and recommends it, and uses none of its code. Set it to its default Google style, whose column limit of 100 is the number in LAY-005. Run it with its option that skips the sorting of imports (Jon's decision Q136): its own order puts the static imports first, and IMP-004 puts them last, so a run that sorted the imports would break IMP-004. The imports are then sorted by hand, as IMP-004 says. The checker does not run it and never depends on it: what the formatter produces and what the standard accepts are two separate checks.

Checkstyle, PMD and Error Prone are cited by name for the ideas behind some rules. Checkstyle is under LGPL-2.1 and Error Prone under Apache 2.0. PMD's licence file holds a BSD-style licence and Apache 2.0, and its rule documents state no licence, so this standard names its rules and summarises them in its own words and quotes none. The Java Language Specification and the Oracle documentation are linked and summarised, never quoted.

## Not tested on real code

The proxy tests (`java/docs/design/java-standard-proxy-test.md` and `java-standard-proxy-test-2.md`) ran the rules marked there on 1,332 files of the proxy set: spring-petclinic, jsoup, langchain4j-core, and Tomcat `coyote` and `catalina` at commit b8eff30a. Helidon webserver and gson are held back until the checker is validated on them. These rules are untested or thinly tested on real code, so Jon and the checker's validation know what is unproven:

- **Not tested:** STRUCT-002 (the proxy set has no newer syntax by design), STRUCT-003 (no real file has a kind line), STRUCT-008 (needs the file name), STRUCT-009 (approved untested, decision D17), NAME-010, and every rule or exemption that applies to kind T (the proxy set has few or no test files).
- **No evidence (no hit, so the rule tested nothing):** TYPE-002, LAMBDA-001, IDIOM-008 and ERR-006. The cause may be the code or the detector.
- **Thin evidence (few hits read, or the proxy set has little code of that kind):** IDIOM-005, IDIOM-006, IDIOM-007, IDIOM-003, LAMBDA-002, CLS-001, CLS-002, CLS-004, IMM-005 (unconfirmed), IMP-002 (provisional) and API-006 (hits in two files).
- **NAME-011** was tested twice on the proxy set: before it was narrowed (proxy test 3, 1,949 hits in 576 files) and on its final text and verb list (proxy test 4, 1,411 hits in 404 of 1,332 files, almost all of them nouns and other non-verbs). The tidy-up that followed test 4 (eight verbs added, annotation-type elements and `builder(...)` with any parameters exempt) and the narrowing of 23 December 2026 (a method with no parameters that returns a value is not judged) were not re-run.
- **Narrowed and re-tested on a rough detector:** NUM-001 (about 1,176 hits in 194 files remain on the proxy set after the narrowing; Jon decides again if the count is mostly noise, decision D12) and the other rules narrowed on the evidence.

## Known gaps

These are limits of a check made from one file, stated so that no one reads more into a pass than it says.

- **A same-package class that shadows a `java.lang` name** is taken as the JDK type (decision C2).
- **A type forced by another API.** API-001 does not exempt a forced `StringBuffer` or `Hashtable` passed to or returned from a JDK or servlet call, because one file cannot see that the API needs it (decision D14). A file that must use such a type cannot conform.
- **Reflective containers cannot conform to API-006** (decision D9), and an unavoidable generic cast needs a typed helper because CMT-004 allows no `@SuppressWarnings` (decision D15).
- **OPT-002 flags the "null means not found" style.** On the proxy set it flags 381 hits in 130 files, mostly Tomcat.
- **Overrides in other files.** The rules cannot see a method that overrides one declared in another file, so CLS-006 is judged only for `equals`, `hashCode`, `toString` and same-file supertypes.
- **A real-code failure rate.** On the proxy set, LAY-005 fails 81 per cent of the files, IMP-004 53 per cent and STRUCT-010 11 per cent (decision D1). LAY-005 and STRUCT-010 are what google-java-format does mechanically, so they cost a formatter run, not a judgement. IMP-004 is not: the import order of google-java-format puts the static imports first, which this standard does not (Q114), so a formatter run does not fix IMP-004 and the imports are sorted by hand (Q130). The formatter is run with its option that skips the sorting of imports, so that it does not undo that order (Q136).
- **`module-info.java`** fails STRUCT-001 and is out of scope (decision C11).
- **NAME-011 flags noun-named methods** that take a parameter or return nothing, such as a fluent setter `name(String)` outside a `*Builder` type. A method with no parameters that returns a value (`name()`, `value()`) is not judged (Jon's decision Q113, option B). On the first draft the plain nouns were about half of 1,949 hits on the proxy set, before this narrowing, so library-style code may still have many findings. The verb list is closed: a verb that is not on it is a finding, and the list can grow only in a tool release. A noun that is also a verb (`list`, `map`, `record`, `order`, `index`, `clean`, `free`) is on the list, so a method that starts with one passes.
- **Four ideas seen in the sources and not drafted** are Jon's to add later: `System.out` and `System.err` in library code, a reassigned parameter, `@Override` on record accessors, and double-brace initialisation (decision C15). `var` has no rule (decision C3).

## Open questions

None. The readings the write-up raised (E1 to E7) are settled, and their outcomes are in `java/docs/design/java-standard-decisions.md`, section E. One note stays for the checker's validation: the Checkstyle page that FUNC-001 is built to carries the version 14.5.0 label and a publication date before the release date of that version, so its text may differ from the released behaviour.

## Principles

Each rule is grounded in one or more of the eight principles. The count is the number of rules that cite the principle.

| Principle | Rules |
| --- | --- |
| P1 | 43 |
| P2 | 16 |
| P3 | 68 |
| P4 | 30 |
| P5 | 40 |
| P6 | 5 |
| P7 | 0 |
| P8 | 4 |

- **P1:** Fail predictably.
- **P2:** Explicit over implicit.
- **P3:** Readable by the next person.
- **P4:** Consistent across the codebase.
- **P5:** Simple over clever.
- **P6:** Local and self-contained.
- **P7:** Separate configuration from code.
- **P8:** Observable.

No Java rule cites P7. P8 is cited by four rules (ERR-001, ERR-002, ERR-003 and ERR-005), and P6 by five.

## Dropped rule IDs

The draft held 110 rules. Jon dropped three on 21 December 2026 after the proxy tests: LAMBDA-003 (a one-method interface that has the shape of a `java.util.function` interface; decision D4), LAMBDA-004 (`@FunctionalInterface` on a one-method interface; decision D5) and CLS-003 (LCOM4 cohesion groups; decision D3). Their IDs are left as gaps and are not reused. OPT-004 was proposed for drop and Jon kept it (decision D2).

## Version history

- **Version 1** (21 December 2026): the initial standard, 107 rules in 18 families, written from the design documents in `java/docs/design/` and the decisions Jon took that day (A1 to D17). Changes from the draft of 110 rules: LAMBDA-003, LAMBDA-004 and CLS-003 dropped; `Manager` removed from CLS-004; FUNC-001 spells out the full count and names Checkstyle 14.5.0; NUM-001 exempts hexadecimal and binary literals, bit operands and `case` labels; OPT-001 exempts `@Override`; IMM-005 also exempts a constructor assignment from a call named `copy...`, `unmodifiable...` or `immutable...`; ERR-006 covers an assignment of `new` anywhere in the same method; OPT-003's fix names `Objects.requireNonNullElse` first and `Optional.ofNullable(x).orElse(d)` second; DOC-001, CLS-001 and CLS-002 say how they treat interfaces; and the rationale of IMM-006 says that the ban on `Optional` fields and parameters is the house reading of the JDK documentation.

  Amended on 22 December 2026, before any release, on Jon's answers E1 to E7 (no rule added or removed, 107 rules): CLS-002 judges class declarations only; the lists of ERR-006, OPT-001 and IMM-005 are pinned; NUM-001 also exempts an interface field and a compound bit assignment, and judges an array dimension; FLOW-001, FLOW-005, NUM-001 and ERR-006 have rows in the position table; FUNC-001 counts `case null, default` once; the tunable keys are named.

  Amended on 22 December 2026, before any release, on Jon's decision on NAME-011 (108 rules): CLS-001 is restored to judge a class, an enum or a record; NAME-011, a verb-first method name, is added. It was proxy-tested (`java/docs/design/java-standard-proxy-test-3.md`: 1,949 hits in 576 of 1,332 files on the first draft) and narrowed: the verb list is extended with the verbs the test found and British spellings; `equals(Object)`, `hashCode()` and `toString()` are not judged with or without `@Override`; `builder()` and a method whose first word is `on` or `new` are not judged; noun-named methods stay findings. It is a house rule that hardens the JLS 6.1 "should" into a "must".

  Amended again on 22 December 2026, before any release, on Jon's tidy-up of NAME-011 after the final proxy test (`java/docs/design/java-standard-proxy-test-4.md`; no rule added or removed, 108 rules): the verbs `chat`, `embed`, `score`, `deserialize`, `moderate`, `access`, `guess` and `ingest` are added to the pinned verb list; a method declared in an annotation type (an `@interface` element such as `String[] value()`) is not judged; and `builder(...)` is exempt with any parameters, not only `builder()`.

  Wording fix on 22 December 2026, before any release, on Jon's answer to the design question on newer syntax (no rule added, removed or changed, 108 rules): the preamble says that newer or preview syntax fails under STRUCT-002 only. STRUCT-001 is the rule for a file that does not parse, and it is that file's only finding.

  Amended on 23 December 2026, before any release, on Jon's decision (question 94; no rule added or removed, 108 rules): LAY-005 also exempts a comment line whose only other content is its comment marker (`//`, `*` or `/**`) and one URL. The rest of the rule is unchanged.

  Amended on 23 December 2026, before any release, on Jon's decisions Q95 and Q96 (no rule added or removed, 108 rules): DOC-005 treats a `package` declaration as a declaration, so a `/** ... */` comment directly before it (as in `package-info.java`) is attached, not dangling; DOC-003 allows a tag for a type parameter, written `@param <T>`, which is not counted among the value parameters. The rest of both rules is unchanged.

  Amended on 23 December 2026, before any release, on Jon's decisions Q98 and Q100 (no rule added or removed, 108 rules): DOC-002 does not count a first sentence that consists only of an inline tag such as `{@inheritDoc}` as empty; NAME-011 ends the first word of a method name at an underscore as well as at an upper-case letter or a digit, so the first word of `calculate_total` is `calculate`. The rest of both rules is unchanged.

  Amended on 23 December 2026, before any release, on Jon's decisions Q103 to Q106 (no rule added or removed, 108 rules): STRUCT-002 judges a primitive type only as a whole pattern or type test (`o instanceof int i`, `case int i ->`), allows a primitive that is a component of a record pattern, and judges a `switch` by its `case` labels, not its selector type; it says that a compact source file is a top-level method or field outside any type declaration, so an interface, enum, record or annotation file, an empty file and a `package-info.java` are not one. The position table gives STRUCT-002 a row for each form. The rest of the rule is unchanged.

  Amended on 23 December 2026, before any release, on Jon's decisions Q108 to Q110 (no rule added or removed, 108 rules): STRUCT-004 judges a `main` by its modifiers, return type and parameter type only (the parameter name, `final`, a `throws` clause and `String args[]` do not matter), counts only the methods of the top-level type itself, and makes each `main` after the first, and each `main` with a wrong signature, a finding; STRUCT-005 judges a `main` anywhere in the file, nested types included; STRUCT-007 fails a file with no top-level type other than `package-info.java`, and makes each top-level type after the first a finding; STRUCT-011 judges the body of a class, interface, enum or record, lets any other member between two overloads separate them, does not require constructors to be together, and makes each overload that is not next to the one before it a finding. The position table gives STRUCT-004, STRUCT-007 and STRUCT-011 new rows. The rest of each rule is unchanged.

  Amended on 23 December 2026, before any release, on Jon's decisions Q111 to Q124 and Q126 to Q128 (no rule added or removed, 108 rules, no rule's principle changed). The rewordings are:

  - **NAME-011** (Q113, option B): a method with no parameters that returns a value is not judged; only a `void` method and a method with parameters are. Every other exemption stays. The boolean-method rule of option C is not part of this amendment.
  - **IMP-004** (Q114): the order is reversed. All other imports come first, then all static imports, with one blank line between the blocks and none inside one; each block is in ASCII order of the full name.
  - **STRUCT-011** (Q110, Q112, Q120): the rule judges the body of a type (a local one included), of an anonymous class and of an enum constant.
  - **STRUCT-004** (Q112): `final`, `synchronized`, `strictfp` and annotations on `main` are allowed; no `main` is a finding at the first top-level type (position table); a later `main` that is also wrong gives two findings.
  - **STRUCT-002** (Q118, Q119): each newer form is reported at its own position; a file with a newer form and another syntax error is not parsed, and fails STRUCT-001 only.
  - **STRUCT-008 and STRUCT-009** (Q111): STRUCT-008 compares the first top-level type only and does not judge a file with no top-level type; STRUCT-009 compares directory names as whole names, with letter case, at the end of the path.
  - **LAY-001, LAY-004, LAY-005 and LAY-006** (Q117, Q121): LAY-001 judges the raw bytes of every file; LAY-004 white space is a space, a tab or a form feed (not U+00A0), an empty file passes, a final CR LF counts as a final newline, and two or more final newlines are reported at the last empty line, column 1; LAY-005 counts only `http://` and `https://` as URLs and exempts only the content lines of a text block; LAY-006 control characters are Unicode category Cc (C0, DEL and C1), not format characters, one finding for each.
  - **LAY-008, LAY-009 and LAY-011** (Q122): LAY-008 is once per line, judges statements in a method, constructor, initialiser or lambda body, allows `} else {`, `} catch (...) {` and `} finally {`, and exempts an arrow `case` body as a whole; LAY-009 is one finding for a declaration; LAY-011 is one finding for a declaration, at the later modifier, with annotations ignored.
  - **NAME-002 to NAME-006** (Q123, Q124, Q126 to Q128): NAME-002 "in a test" means a file of kind test, with underscore runs between parts, and judges an annotation-type element as a method; NAME-003 names the enhanced `for` variable and the try-with-resources variable, and counts an interface or annotation-type field as `static final`; NAME-004 counts its listed types only as JDK names, does not judge an array, and counts an interface or annotation-type field as `static final`; NAME-005 uses NAME-004's pattern; NAME-006 is one finding for each package declaration.

  The applicability paragraph says that LAY-001 also judges a file that does not parse. The position and count tables gain rows for STRUCT-002, STRUCT-004, LAY-004, LAY-006, LAY-008, LAY-009, LAY-011, NAME-005 and NAME-006. The known gap and the untested note on NAME-011 say what the narrowing changes.

  Amended on 23 December 2026, before any release, on Jon's decisions Q130 to Q132 (no rule added or removed, 108 rules, no rule's principle changed). The rewordings are:

  - **STRUCT-001** (Q130): the rule says a file that does not parse gets no other findings, other than LAY-001.
  - **STRUCT-004 and STRUCT-009** (Q130): any modifier on `main` other than `public`, `static`, `final`, `synchronized` and `strictfp` is a wrong signature; STRUCT-009 does not judge a file with no package declaration, and fails a path that has fewer directories than the package has parts.
  - **LAY-005 and LAY-011** (Q130): a URL ends at the next white space, and a content line that ends in the closing delimiter of a text block is a delimiter line, so it is judged; LAY-011 reports at the first misplaced modifier.
  - **NAME-004 and NAME-011** (Q130): NAME-004 says in its text that an array type is not judged (it already did); the fix of NAME-011 gives examples that are real findings.
  - **IMP-004** (Q130): the fix says to sort into the two blocks, and that the order of google-java-format differs, so the imports are sorted by hand. The known gap on the formatter says the same.
  - **FUNC-001 to FUNC-004** (Q131): an explicit canonical record constructor is exempt from FUNC-003 and a compact constructor has no parameter list; FUNC-002 counts from the first token of the declaration when it has no annotation or modifier, and judges only methods and constructors, so the position row for an initialiser block is narrowed to FUNC-001; "a class declared inside" in FUNC-001 and FUNC-004 covers a local class, an anonymous class, and a local record, enum or interface, each counted on its own; a compact record constructor is a constructor for FUNC-001 and FUNC-002, reported at its name.
  - **TYPE-001 to TYPE-004** (Q132): TYPE-001 judges only the outer declared type; TYPE-002 also judges a raw type nested in a type argument or used as an array element type, and does not judge a cast or a qualifier such as `Map.Entry`; TYPE-003 makes any explicit type arguments on a `new` that initialises a declared generic variable a finding, and does not judge an anonymous class or a plain assignment; TYPE-004 is one finding for each declarator with brackets after its name, at the first `[`, and judges `int m()[]`.

  Amended on 23 December 2026, before any release, on Jon's decisions Q133, Q134 and Q136 (no rule added or removed, 108 rules, no rule's principle changed). The rewordings are:

  - **TYPE-001** (Q133): an array is judged by its element type, as TYPE-002 does, so `ArrayList<String>[] f` is a finding; a concrete collection inside a type argument is still not judged.
  - **FUNC-004 and FUNC-005** (Q134): each says that it judges methods only, not constructors, compact constructors or initialiser blocks. The position row for FUNC-001 to FUNC-005 and the count row for FUNC-001 to FUNC-005 say the same.
  - **The paired formatter** (Q136): the standard recommends running google-java-format with its option that skips the sorting of imports, so that IMP-004 (static imports last) stays satisfied. The known gap on the formatter says the same. No rule's text changed.

  Amended on 23 December 2026, before any release, on Jon's decisions Q139 to Q141 (no rule added or removed, 108 rules, no rule's principle changed). The rewordings are:

  - **IMP-002, IMP-003 and IMP-004** (Q139): IMP-002 does not judge a wildcard import; IMP-003 makes each copy of a repeated import after the first a finding, and does not judge an import of a nested type of the own package, a static import of a member of the own package or a wildcard import of the own package (only an import of a top-level type of the own package is redundant); IMP-004 allows a comment line between two imports inside a block, and such a line is not the blank line between the blocks. The position table says where IMP-003 and IMP-004 report: IMP-004 once per file, at the first import that follows one that belongs after it (an ordering fault), or at the import just after the faulty gap (a blank-line fault). IMP-005 is unchanged: it bans every `com.sun` import.
  - **TYPE-002 and TYPE-003** (Q140): TYPE-002 does not judge a type pattern, a record pattern or a method reference; TYPE-003 also judges a resource declared in the header of a try-with-resources.
  - **NAME-007 to NAME-011** (Q141): NAME-007 gives the class-style name as NAME-001's pattern followed by a final `T`; NAME-008 judges every identifier token, uses included, once per token, treats a non-ASCII character in code outside comments and literals as part of an identifier (a C1 control character remains a parse error, Q84), and judges a Unicode escape as the character it stands for; NAME-009 judges every declared name (a method, a type, an enum constant and a label as well as a variable, a parameter and a field), not a use, and lets `i`, `j` and `k` pass only in the header of a basic `for`; NAME-010 judges the first top-level type only; NAME-011 makes a name that does not start with a lower-case letter a finding, because its first word is empty. The position table gains rows for NAME-007 to NAME-010, and the count table a row for NAME-008. The Kind definition says that the first top-level type of a test ends in `Test`, `Tests` or `IT`.

  Amended on 23 December 2026, before any release, on Jon's decision Q143 (no rule added or removed, 108 rules, no rule's principle changed): **NAME-011** applies its exemptions for `equals(Object)` and for `@Override` also when they are written `equals(java.lang.Object)` and `@java.lang.Override`. The rest of the rule is unchanged.

  Amended on 24 December 2026, before any release, on Jon's decision Q144 (no rule added or removed, 108 rules, no rule's principle changed): **TYPE-002** also judges a raw type in a `throws` clause, a `catch` parameter and an explicit type argument of a generic method call (`Collections.<List>emptyList()`). Everything it does not judge (`instanceof`, class literals, a cast, a type pattern, a record pattern, a method reference and a qualifier) is unchanged.

  Amended on 24 December 2026, before any release, on Jon's decisions Q145 and Q152 (no rule added or removed, 108 rules, no rule's text changed): the position table gains rows for FLOW-002 to FLOW-004, FLOW-006 and IDIOM-002 to IDIOM-006 and IDIOM-010, and the count table says that IDIOM-002, IDIOM-003, IDIOM-006 and IDIOM-010 report once per `switch` or loop, IDIOM-004 once per `instanceof` test, IDIOM-005 once per concatenation and FLOW-002 once per outer conditional expression.
