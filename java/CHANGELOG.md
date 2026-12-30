# Changelog: the Java checker

## Unreleased

- Three small guards of the checker's own code (design audit of 30 December 2026; no rule's result changed): the catalogue refuses a rule that cites no principle; the ban on Unicode-data string methods now also covers `names.py` and `javadoc.py`; and the old `judges_unparsed` shorthand is removed (JAV-LAY-001 says its states in `states`).

- Java decision 019 records that JAV-IMP-004 puts static imports after the others, where google-java-format puts them first, and the solution design's scope says so (Jon, 30 December 2026). No rule, text or result changed.

- Java decision 018 records why principle P7 has one rule and P8 nine (Jon, 30 December 2026). No rule, text or result changed.

- The principle links of seven rules are corrected (design audit of 30 December 2026; Jon, 30 December 2026): JAV-LAY-003 cites P3 and P4 (was P1 and P4); JAV-ANN-002 adds P4; JAV-SEC-003 and JAV-API-006 add P6; JAV-ERR-007 adds P8; JAV-CMT-003 and JAV-CMT-004 add P8. No rule's text, reason, fix, behaviour or golden result changed; the principles shown in the findings of these rules changed.

- The fix text of JAV-IDIOM-004, JAV-IDIOM-007 and JAV-CONC-004 is corrected (Jon, 30 December 2026), because the code it showed broke other rules if copied: one-letter pattern variables (NAME-009) and a statement on the line of an opening brace (LAY-008). No rule's text, behaviour or golden result changed.

- `--trail FILE` added to `check` (PRD F11 and AC22, Constitution P8; Java decision 016; Jon, 30 December 2026): an optional record of every rule on every file, in the format of Bash decision 017. No rule's result and no verdict byte changed without it.

- The reason (`why`) of 22 rules is rewritten, at Jon's approval of 30 December 2026, so that it says in plain words what goes wrong and no longer carries notes about how the standard was built (proxy tests, the source register, dates, "house rule"); none is over 63 words (the longest was 189). The rules are JAV-NAME-011, FLOW-008 to 010, IMM-006, CLS-008, DOC-006, DOC-007, API-007, API-008, API-010, API-011, ANN-001, ANN-002, SEC-001 to 004, TEST-001, TEST-002, LAMBDA-005 and IDIOM-011. No rule's text, fix, behaviour or golden result changed; the reasons shown in the text and JSON verdicts and in the generated standard changed.

- The verdict names the kind of each file (Java decision 002, item 4; Jon, 30 December 2026; no rule's result changed): the JSON field of each file is `kind` (it was `profile`, in the same place in the order), and the text form prints the kind after the path, as `PATH (KIND): conforms to the Java standard, version 1`, or `PATH (no kind): ...` for a file with no valid declaration.

- Two faults of the checker's own handling (design audit of 30 December 2026; no rule's result changed): a parser that raises an unexpected error now ends the run with exit 3, no verdict and the message `the parser failed on PATH (KIND)` (it was a traceback and exit 1), and a symbolic link loop is exit 2 (`NAME is outside the root`) on Python 3.12 as it was on 3.13 and 3.14.

- JAV-TYPE-004 (11 new samples, frozen again as GAPS) and JAV-STRUCT-007 (3 new samples, with entries in `paths.json`): added after `mutate` showed that the samples did not notice a wrong search for the brackets of a method or of a for-each variable, nor a wrong test of the name `package-info.java` (30 December 2026, Jon agreed). No rule's behaviour changed; the checker already gave these results.

- Golden results changed or added for the amended texts (R-23 to R-25 and R-36, 28 December 2026, under Jon's standing approval 4; each family is frozen again with its new samples, and no rule's behaviour changed, because the code already gave these results):
  - JAV-TYPE-001 (frozen as TYPE-A): `ArrayDeque` and `PriorityQueue` are concrete collections. New failing samples for each as a field, a parameter, a return type, a record component and an array element; new passing samples for each inside a type argument, as a class of that name declared in the same file, and for `Deque` and `Queue`. The one golden result that changed is the passing sample `not_on_the_list`, which named `ArrayDeque` and `PriorityQueue` and now names `Stack` and `Vector`, because the first two are on the list.
  - JAV-IMP-003 (frozen as IMP-A): a repeated `import java.lang.String;` is two findings, each at its own `import` keyword; a line that is both is one finding; a repeated `import java.util.*;` is a finding at the later copy; `import java.lang.*;` is not this rule's finding. New samples for each.
  - JAV-IMP-004 (frozen as IMP-A): a blank line inside a block comment between two imports is a blank line, and a comment with no blank line is not. New samples for each, and for a line of spaces or a tab, which is a blank line (Jon's reading, 28 December 2026).
  - JAV-NAME-011 (frozen as NAME-B): a name that does not start with a lower-case letter (`Item`, `_item`) is a finding; a method of an enum constant body is judged like any other; a method of an anonymous class with `@Override` passes. New samples for each.
  - JAV-CLS-005, JAV-CLS-006 and JAV-ERR-002: new samples for the four gaps the check of the amended texts found: `equals(java.lang.Object)` and a record, a local class and an enum body for CLS-005; a class that extends a class, or implements an interface, declared elsewhere, judged only against the supertype of the file, for CLS-006; and `main(String args[])` (exempt), `main(int args[])` and `main(String args[][])` (not exempt) for ERR-002.

- Part 2 of the standard (approved by Jon on 28 December 2026, before any release): 27 new rules and 62 amended texts, so the standard has 135 rules in 21 families (108 in 18 before). The 27 new rules are JAV-FLOW-008 to 011, JAV-CLS-007 and 008, JAV-API-007 to 011, JAV-CONC-003 and 004, JAV-DOC-006 and 007, JAV-IDIOM-011, JAV-LAMBDA-005, JAV-ANN-001 to 004, JAV-SEC-001 to 004 and JAV-TEST-001 and 002 (each has its own entry here); ANN, SEC and TEST are new families. The 62 amended texts (the text, why and fix are in `docs/rules-approved.json`, and what changed in each is in `docs/design/java-part2-amended-texts.md`) are:
  - Imports, names and types: IMP-003 and IMP-004 (the edge cases above), NAME-011 and TYPE-001 (the two names above).
  - Methods and numbers: FUNC-004 (a `switch` is a level, a `catch` or `finally` is nested in its `try`), FUNC-005 (the exemption is by name alone), FUNC-006 (what counts as a use) and NUM-001 (more places where a literal is allowed, and a negative literal is reported at its minus sign).
  - Control flow: FLOW-002 to FLOW-007 (a parenthesised conditional counts, a `Boolean` operand is judged, and what clears a chain of equality branches).
  - Idioms and lambdas: IDIOM-002 to IDIOM-010 and LAMBDA-001 and 002 (the arrow form only, what ends a chain, and what each rule does not judge).
  - Classes: CLS-001 (a nested class counts for itself only, and what an accessor name is), CLS-002 (each declarator is one field), CLS-004 to CLS-006.
  - Exceptions and immutability: ERR-001, ERR-002 and ERR-004 to ERR-007 (positions and counts, `throws` clauses, and the keyword of the jump statement), IMM-001 to IMM-006 (`--` counts like `++`, implicit modifiers count, `Map.ofEntries` is exempt in IMM-005, one finding for a declaration in IMM-006).
  - Null and Optional, and legacy APIs: OPT-001 to OPT-005 (positions, and a chain cut by another operand is still a chain), API-001, API-002, API-004 and API-005.
  - Concurrency, documentation and comments: CONC-001 and 002, DOC-001 to DOC-005 and CMT-001 to CMT-004.

- Speed (A-7, reading 30; no rule reports anything different): the rules share one walk of the tree (`javacheck/nodes.py`), so a file of more than 20,000 lines, an `else if` chain of 5,000 branches, a concatenation of 10,000 terms and a member chain of 10,000 calls are each judged inside the time limit of 5 seconds with all 135 rules. JAV-OPT-003 to 005 read the token texts once for each file, not once for each node.

- JAV-SEC-001 to 004: the key, password or initialisation vector of a cipher is not written in the file (the first argument of `new SecretKeySpec(...)`, `new PBEKeySpec(...)` and `new IvParameterSpec(...)` is not a string literal, a text block, a `getBytes` or `toCharArray` call on a literal, or an array creation with an initialiser), `MessageDigest.getInstance` is not called with a literal that is exactly `MD2`, `MD4`, `MD5`, `SHA-1` or `SHA1` in any letter case, no `new ObjectInputStream(...)` (a named subclass is not judged, an anonymous one is), and the query given to `executeQuery`, `executeUpdate`, `executeLargeUpdate`, `prepareStatement`, `prepareCall`, `createQuery` or `createNativeQuery` is not built by `+`, `String.format` or `formatted` from a value that is not a string literal or a constant (a name in UPPER_SNAKE_CASE; a name written with `this.` is not a constant).

- JAV-API-007 to 011: a library does not print to `System.out` or `System.err` (a call of `print`, `println`, `printf`, `format`, `write` or `append` on either, or `printStackTrace(System.out)`; other uses of the two streams are not judged), no `new` of a boxed primitive class (`new Integer(...)` and the other seven), a call of `toLowerCase` or `toUpperCase` has a locale argument, a character set is named where text and bytes meet (`getBytes()` with no arguments on a `String` literal or name, `new FileReader(x)` and `new FileWriter(x)` without a charset, `new String(x)` of a `byte[]` name), and the format of `String.format` and `formatted` is not built by `+` from a value that is not a string literal or an UPPER_SNAKE_CASE constant (a format held in a variable is not followed).

- JAV-CONC-001 and 002: no `new Thread(...)` and no class that `extends Thread` (`Thread.ofVirtual()`, `Thread.ofPlatform()`, `Thread.startVirtualThread`, a `new Thread(...)` in a method named `newThread` and a thread passed to `Runtime.addShutdownHook` are not judged), and no `public` method declared `synchronized`.

- JAV-CONC-003 and 004: a `static` field (a field of an interface counts) is not of the type `SimpleDateFormat` and is not initialised with `new SimpleDateFormat(...)` (a JDK name from `java.text`), and a call of `wait()`, `wait(timeout)` or `wait(timeout, nanos)` is inside the body of a `while` or `do` loop of the same method (a lambda body or a class body is a boundary; the receiver is not looked at).

- JAV-CMT-001 to 004: no commented-out code (a run of adjacent comment lines whose text parses as Java statements or declarations; Javadoc and `///` comments and comments after code are not judged), `TODO`, `FIXME` and `XXX` in a comment take the form `// TODO(ABC-123): text` naming a ticket, no comment that silences a tool (`NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`, `@formatter:on`, `fmt:off`, `fmt:on`, in any letter case), and no `@SuppressWarnings` or `@SuppressFBWarnings` annotation, with any value.

- JAV-DOC-001 to 005: a `public` or `protected` type, method, constructor or field of a public or protected type has a Javadoc comment (a method annotated `@Override` and an enum constant are exempt, and a `///` comment does not count), the first sentence of a Javadoc comment is not empty and every `@param`, `@return` and `@throws` tag has a description, the Javadoc of a covered method or constructor has one `@param` for each parameter in order, the Javadoc of a covered method that returns a value has a `@return` tag, and a `/** ... */` comment appears only directly before a declaration. A comment between an annotation and the modifiers still belongs to the declaration, and `javadoc.attach` now says so.

- JAV-DOC-006 and 007: no Javadoc comment contains an `@author` tag, and the Javadoc of a method or constructor that DOC-001 covers has a `@throws` (or `@exception`) tag for each type named in its `throws` clause, by simple name or qualified (a method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt; a type named twice needs one tag).

- JAV-OPT-001 to 005: no `return null;` from a method that returns a JDK collection or `Optional`, no `return null;` from a method that returns another reference type, `x != null ? x : d` is `Objects.requireNonNullElse(x, d)`, a `&&` chain of `!= null` tests that each build on the one before is an `Optional` chain, and a `get` on a `Map` is not compared with `null` in the same expression.

- JAV-IMM-001 to 006: a private field that is set in a constructor or initialiser and not changed elsewhere is `final`, no non-final `public` field, no non-final `static` field, no `static final` field initialised with `new` of a JDK collection, a non-private method does not return a collection field directly, and no `Optional` as a field, record component or parameter. IMM-005 also exempts `Map.ofEntries` (amendment agreed in Q178, approved text still to amend).

- JAV-API-001 to 006: no `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer`, no `java.util.Date`, `Calendar` or `GregorianCalendar`, no method `finalize` declared or called, `System.exit` and `Runtime.getRuntime().exit` and `.halt` only in the `main` method of an application, no `exec` on a `Runtime`, and no call of `setAccessible` or `trySetAccessible`.

- JAV-ERR-001 to 007: no empty `catch`, no `catch` of `Throwable` or `Exception` that neither rethrows nor passes the exception on, no `printStackTrace()`, no `throws Exception` or `throws Throwable`, a `throw new RuntimeException` in a `catch` passes the cause, a closeable `java.io` or `java.util.Scanner` or `java.net` socket local is not closed by hand in a `finally` (use try-with-resources), and no `return`, `break`, `continue` or `throw` that leaves a `finally`.

- JAV-LAMBDA-001 and 002: an anonymous class that implements a one-method functional interface is a lambda, and a lambda that only passes its parameters to a method or constructor is a method reference.

- JAV-LAMBDA-005: a chain of calls that starts at a call of `stream()` or `parallelStream()` with no arguments, `Stream.of(...)` or `Arrays.stream(...)` has at most 6 calls after that call (a lambda or a call inside an argument starts a chain of its own, and `Stream` and `Arrays` must be JDK names).

- JAV-CLS-001, 002, 004, 005 and 006: at most 15 distinct method names and 10 instance fields in a class, no type named with a last word of `Util`, `Helper` or `Misc`, `equals` and `hashCode` declared together, and `@Override` on `equals`, `hashCode`, `toString` and every method that overrides a method of a same-file supertype.

- JAV-CLS-007 and 008: a `private` field or method of a type is used somewhere in the file (its name appears as an identifier outside its own declaration; all overloads of a method name count together, a member with an annotation, `serialVersionUID`, the `readObject` family and constructors are not judged, and a field that is assigned but never read is not judged), and a class whose own `implements` clause names `Serializable` declares `static final long serialVersionUID` (an enum, a record, an interface, an anonymous class and a class serialisable only through a supertype are not judged).

- JAV-IDIOM-004, 005, 008, 009 and 010: an `instanceof` test followed by a cast uses a pattern, a concatenation of three or more string literals is a text block, a class that only holds private final fields and accessors is a record, a loop that only adds to a new list is a stream, and an index loop that only reads elements is an enhanced `for`.

- JAV-IDIOM-001, 002, 003, 006 and 007: no colon labels in a `switch`; a final `switch` statement whose arms all return or throw, and a `switch` whose arms all assign one variable, are written as a `switch` expression; a `switch` over every enum constant or permitted subtype has no `default`; and an `if` / `else if` chain of `instanceof` tests on one name is a pattern `switch`.

- JAV-IDIOM-011: a `String` is not extended with `+=` in a loop (a `+=` statement in the body of a `for`, enhanced `for`, `while` or `do` loop, whose target is a simple name or `this.name` declared outside the innermost such loop and every declaration of which in the file has the type `String`; a lambda body or a class body is a boundary).

- JAV-ANN-001 to 004: the annotations before the modifiers of a type, method or constructor are each on a line of their own (a type or constructor with no modifier is judged too, and the rule is stricter than the Google style and Checkstyle's `AnnotationLocation` defaults), a marker annotation is written without parentheses, an annotation whose only argument is `value` is written without the name, and an array argument with exactly one element is written without braces (so is the default value of an element in an annotation type).

- JAV-TEST-001 and 002: an annotation named `Disabled` or `Ignore` has an argument that is a string literal (a text block counts, a named argument counts) with at least one character that is not white space, and no call of `Thread.sleep` is made in a file of kind test.

- JAV-FUNC-004 to JAV-FUNC-006 and JAV-NUM-001: at most 3 nested control statements in a method, at most 4 `return` statements in a method, no boolean parameter used as a condition, and a numeric literal other than -1, 0, 1 and 2 only where the rule lists (constants, annotations, enum arguments, subscripts, case labels, bit operands and similar).

- JAV-FLOW-001 to JAV-FLOW-007: braces on every branch and loop body, no nested conditional expression, no redundant `if` that returns a boolean, no comparison of a boolean with `true` or `false`, no `==` on a string literal, no trailing `return;`, and no chain of four or more equality branches that a `switch` replaces.

- JAV-FLOW-008 to 011: no empty statement and no stray semicolon (a `;` by itself in a block or after a label, in the body of a type wherever it stands among the members (including before the first member and in a body with no member), after the last import or after a top-level type; the `;` ending an enum's constant list and a `;` after the package declaration or between two imports are not judged), a `switch` statement over string literals or over the constants of one enum declared in the file has a `default` unless it names every constant, the condition of an `if`, `while`, `do`, `?:` or `for` contains no assignment (the `while ((line = reader.readLine()) != null)` read idiom is exempt), and `==` and `!=` do not compare two names whose every declaration has a boxed type such as `Integer`.

- Standard text amended (24 December 2026, Q145 and Q152), before any release: the position and count tables gain rows for FLOW-002, FLOW-003, FLOW-004, FLOW-006, IDIOM-002 to IDIOM-006 and IDIOM-010. No rule text changed.

- JAV-NAME-007 to JAV-NAME-011: type variables in the class style, every identifier token in ASCII with a few exceptions, every declared name, the first top-level type, and no empty first word.

- Standard text amended (23 and 24 December 2026, Q143 and Q144), before any release: NAME-011 also exempts `equals(java.lang.Object)` and `@java.lang.Override`; TYPE-002 also judges a raw type in a `throws` clause, a `catch` parameter and an explicit generic-method type argument.

- Added TYPE-001 to TYPE-004 (no concrete JDK collection in a signature, no raw generic type, a diamond instead of repeated type arguments, array brackets on the type), in `rules/typeuse.py`. The parser now accepts brackets after a for-each variable name (Q138).

- Added IMP-001 to IMP-005 (no wildcard imports, no unused imports, no redundant or repeated imports, other imports first then static imports each sorted, no `sun`, `com.sun` or `jdk.internal` imports), in `rules/imports.py`.

- Standard text amended (23 December 2026, Q139 to Q141), before any release: IMP-002 to IMP-004 (wildcards, repeated and own-package imports, order and comment lines), TYPE-002 and TYPE-003 (patterns and method references; resources), NAME-007 to NAME-011 (class-style type variables, every identifier token, every declared name, first top-level type, empty first word). The NAME-008 exception for C1 control characters was confirmed (Q142).

- Added FUNC-001 to FUNC-003 (cyclomatic complexity of 8 at most; 40 lines at most; 5 parameters at most), in `rules/methods.py`.

- Standard text amended (23 December 2026, Q133, Q134, Q136), before any release: TYPE-001 judges an array by its element type; FUNC-004 and FUNC-005 judge methods only; the formatter section recommends the option that skips import sorting.

- Standard text amended (23 December 2026, Q130 to Q132), before any release: STRUCT-001 ("other than LAY-001"), STRUCT-004 and STRUCT-009 (other modifiers; no package; too few directories), LAY-005 (a URL ends at white space; delimiter lines), LAY-011 (reported at the first misplaced modifier), NAME-004 (an array type is not judged), NAME-011 examples, IMP-004 fix, FUNC-001 to FUNC-004 (classes declared inside; compact and canonical record constructors; where a count starts) and TYPE-001 to TYPE-004 (what is judged inside a declared type, `new` with type arguments, brackets).

- The skeleton of the checker, with no rules.
- JAV-STRUCT-001 to JAV-STRUCT-003: a file that does not parse, syntax newer than Java 21, and the kind line. A newer form is reported once for each fault, at its own position (Java decision 005, amended).
- JAV-STRUCT-008 to JAV-STRUCT-010: the file is named after its first top-level type, its path ends with the package, and it is at most 500 lines (`max_file_lines`).
- JAV-NAME-001 to JAV-NAME-006: types in UpperCamelCase, methods and variables in lowerCamelCase (underscores allowed in a test method), constants and enum constants in UPPER_SNAKE_CASE, and packages in lower-case letters and digits.
- JAV-LAY-007 to JAV-LAY-011: a Unicode escape only inside a literal, one statement per line, one variable per declaration, an upper-case `L` on a `long` literal, and modifiers in the order of the Java Language Specification.
- JAV-LAY-001 to JAV-LAY-006: a file is UTF-8 with no byte order mark, ends its lines with LF, has no tab and no trailing white space, ends with exactly one newline, has no line over 100 characters, and holds no bidirectional-override or control character.
- JAV-STRUCT-004 to JAV-STRUCT-007 and JAV-STRUCT-011: an application has exactly one `public static void main(String[] args)`, a library or test has no `main`, every file declares a package and one top-level type, and the overloads of one method name stand together.
- Standard version 1, amended on 23 December 2026 before any release: the texts of STRUCT-002, 004, 008, 009, 011, LAY-001, 004, 005, 006, 008, 009, 011, NAME-002 to NAME-005 and IMP-004 (static imports after the others) and NAME-011 (a method with no parameters that returns a value is not judged) follow Jon's decisions Q111 to Q128.
