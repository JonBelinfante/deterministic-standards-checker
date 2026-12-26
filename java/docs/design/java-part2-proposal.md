# Java standard: the Part 2 proposal

Status: **a proposal, not approved.** Written on 26 December 2026 by the standard-drafter for Jon Belinfante to approve in one pass. Nothing here changes `java/docs/java-standard.md` or `java/docs/rules-approved.json`. The order after Jon has marked the table below is: (1) the researcher registers the missing sources (section 6); (2) the drafter writes the approved changes into both files and adds a changelog entry; (3) the proxy tester runs the new rules on the 1,332 proxy files, and only a rule whose text or number must change after that comes back to Jon (decision 5.4); (4) the build continues family by family (clause author, freeze, implementer, verifier, merge), under the standing freeze approval of 26 December (approval 4).

Where this document says "as built", it means what the merged code in `java/javacheck/` does today, read by the drafter. The readings are Jon's, taken from `docs/flavour-builds/java-state.md` (Q-numbers); nothing of the drafter's own is added to a Part 1 text. Source IDs are those of `java/docs/design/sources.json`; where no registered source supports a rule, the rule says **source needed** and a researcher task is listed in section 6.

## How to mark it

Each numbered item has one row in the table below. Write **keep**, **narrow**, **drop** or **change** in the last column. The recommendation is the drafter's. Items marked "no decision" are information.

## 0. The decision table

### Part 1: amendments to the existing 108 rules (no new rules)

| # | Item | Recommendation | Jon |
| --- | --- | --- | --- |
| 1.1 | Position and count rows still missing from the standard (ERR-003, ERR-004, ERR-007, OPT-003 to 005, API-003 to 006, LAMBDA-002, CLS-006, CONC-002, IMM-006, CMT-003, OPT-004). The six IDIOM rows of Q152 are already in the standard: no decision | Keep, as the tables in 1.1 | |
| 1.2 | IMM-005 exempts `Map.ofEntries` (Q178) | Keep | |
| 1.3 | CMT-001: drop the `{`, state the run, trailing-comment, Javadoc and `///` readings (Q190) | Keep | |
| 1.4 | CMT-002 as read in Q191 | Keep | |
| 1.5 | CMT-003 as read in Q192 | Keep | |
| 1.6 | CMT-004 as read in Q192 | Keep | |
| 1.7 | CONC-001 as read in Q188 and Q189 | Keep | |
| 1.8 | CONC-002 as read in Q189 | Keep | |
| 1.9 | DOC-001 as read in Q185 and Q187 | Keep | |
| 1.10 | DOC-002 as read in Q185 and Q186 | Keep | |
| 1.11 | DOC-003 as read in Q186 | Keep | |
| 1.12 | DOC-004 as read in Q186 | Keep | |
| 1.13 | DOC-005 as read in Q185 to Q187 | Keep | |
| 1.14 | IDIOM-008 narrower reading (Q158) | Keep | |
| 1.15 | IDIOM-009 narrower reading (Q158) | Keep | |
| 1.16 | IDIOM-010 narrower reading (Q157) | Keep | |
| 1.17 | Other agreed readings that are in `java-state.md` but not in the rule texts (10 families, listed in 1.17). The brief did not list them | Include them in this batch: the drafter drafts each text from the reading as worded, and Jon sees it before the write-up | |

### Part 2: the three edge cases and the formatter flag

| # | Item | Recommendation | Jon |
| --- | --- | --- | --- |
| 2.1 | IMP-004: a block comment between imports | Keep as built: comments are transparent, a blank line is a blank line wherever it is. No code change | |
| 2.2 | NAME-011 inside an anonymous class | Judge like any method (as built); `@Override` is the exemption and the fix. No code change | |
| 2.3 | IMP-003: a repeated `java.lang` import | One finding per import line: the first copy as a `java.lang` import, each later copy as a repeat (as built). No code change | |
| 2.4 | IMP-003: wildcard imports | A repeated wildcard is an IMP-003 finding on the later copy, beside IMP-001 on each; `import java.lang.*;` is IMP-001 only (as built). No code change | |
| 2.5 | Formatter flag (Q136): `--skip-sorting-imports` | Cannot be confirmed from a pinned source. Keep the standard's wording (no flag named) until a researcher registers the project's usage page; then name the flag | |

### Part 3: new rules approved in principle

| # | Rule (final ID if kept) | Recommendation | Jon |
| --- | --- | --- | --- |
| 3.1 | ANN-001 annotations of a type, method or constructor on their own lines | Keep, narrowed (an annotation after a modifier is not judged) | |
| 3.2 | ANN-001 clause for fields | Drop the field clause (it fights the paired formatter, unverified) | |
| 3.3 | ANN-002 no `()` on a marker annotation | Keep | |
| 3.4 | ANN-003 short form for a single `value` | Keep | |
| 3.5 | ANN-004 no braces round one array element | Keep | |
| 3.6 | ANN-005 (label) arguments in declared order | Drop | |
| 3.7 | FLOW-008 no empty statement | Keep | |
| 3.8 | FLOW-009 `switch` statement over string or same-file enum has `default` | Keep, narrowed | |
| 3.9 | FLOW-010 no assignment inside a condition | Keep, narrowed (the `while` read idiom is exempt) | |
| 3.10 | Modifier order | Not added: LAY-011 is this rule. No decision | none needed |
| 3.11 | CLS-007 no unused private field or method | Keep, narrowed | |
| 3.12 | FLOW-011 no empty block other than `catch` | Keep, narrowed | |
| 3.13 | `equals` without `hashCode` | Not added: CLS-005 is this rule. No decision | none needed |
| 3.14 | API-007 no `System.out` or `System.err` in a library | Keep | |
| 3.15 | SEC-001 no literal key or initialisation vector | Keep, narrowed from "hard-coded secret" | |
| 3.16 | SEC-002 no weak digest | Keep | |
| 3.17 | SEC-003 no `new ObjectInputStream` | Keep, as a known gap for files that must deserialise | |
| 3.18 | SEC-004 no SQL built by concatenation | Keep, narrowed | |
| 3.19 | "Random for tokens" (label SEC-X) | Drop (it guesses intent) | |
| 3.20 | NAME-012 a boolean method starts with a question word (`is`, `has`, `can`, `should`) or `try` | Narrow to methods with no parameters, with prefix list (b): `is`, `has`, `can`, `should`, `try` | |
| 3.21 | TYPE-005 no `...Impl` type in a field, parameter or return (Jon's "DI-002") | Keep, as TYPE-005 | |
| 3.22 | API-009 `toLowerCase` and `toUpperCase` take a `Locale` | Keep | |
| 3.23 | API-010 a charset is named (`getBytes`, `FileReader`, `FileWriter`, `new String(bytes)`) | Narrow, with a reworded reason (Java 21 default is UTF-8) | |
| 3.24 | API-008 no deprecated boxing constructor | Keep | |
| 3.25 | FLOW-012 no `==` or `!=` between two boxed variables | Keep, narrowed to declared names | |
| 3.26 | TEST-001 `@Disabled` and `@Ignore` carry a reason | Keep | |
| 3.27 | TEST-002 no `Thread.sleep` in a test | Keep | |
| 3.28 | A test method has an assertion (label TEST-X) | Drop | |
| 3.29 | CONC-003 `SimpleDateFormat` is not a static field | Keep | |
| 3.30 | CONC-004 `wait` only in a loop | Keep | |
| 3.31 | No `Thread.sleep` outside tests (label CONC-X) | Do not build | |
| 3.32 | IDIOM-011 no `+=` on a string in a loop | Keep, narrowed | |
| 3.33 | API-011 `String.format` with a constant format | Keep, narrowed | |
| 3.34 | CLS-008 `serialVersionUID` in a class that names `Serializable` | Keep | |
| 3.35 | DOC-006 no `@author` | Keep | |
| 3.36 | DOC-007 `@throws` for each exception in the `throws` clause | Keep, as the clause is written | |
| 3.37 | No lambda inside a lambda (label LAMBDA-X) | Drop (nested lambdas are everyday in `flatMap` and `CompletableFuture` code, so the rule has common legitimate cases) | |
| 3.38 | LAMBDA-005 a stream chain of at most 6 calls after the source (a new fixed threshold) | Keep at 6, provisional until the proxy test; fixed, not tunable | |

### Part 4: the open TYPE-001 question

| # | Item | Recommendation | Jon |
| --- | --- | --- | --- |
| 4.1 | Add `ArrayDeque` and `PriorityQueue` to TYPE-001's list (reopens B2; TYPE-A re-freeze) | Add both | |
| 4.2 | Add the File streams (`FileInputStream` and the like) to TYPE-001's list | Do not add | |

### Part 5: numbering and counts

| # | Item | Recommendation | Jon |
| --- | --- | --- | --- |
| 5.1 | IDs and families as in section 5: two new families beyond ANN (SEC for security, TEST for tests), `DI-002` becomes TYPE-005, no ID reuse of CLS-003, LAMBDA-003 or LAMBDA-004 | Keep | |
| 5.2 | Totals: all recommendations accepted, 138 rules in 21 families; everything proposed kept, 143 | Accept 138 | |
| 5.3 | Researcher adds the missing sources (section 6) before the write-up | Yes | |
| 5.4 | After the proxy test, only a rule whose text or number must change comes back to Jon; the rest go to clause work as approved here (this also covers the provisional 6 of LAMBDA-005) | Yes | |

## 1. Amendments to the existing rules

The texts below are the proposed whole text of each rule's "Rule" cell after the change. The "Why" and "How to fix" cells change only where this document says so. A text amendment needs a changelog entry, and the checker's `rules.json` must equal the new `rules-approved.json`. The amendments change no golden result, because the samples were written to these readings (they are frozen): they bring the approved text up to what was built and sampled.

### 1.1 Position and count rows (no new rule)

The Q152 rows for IDIOM-002 to IDIOM-006, IDIOM-008 to IDIOM-010 and their count rows were added on 24 December 2026 and are in the standard now: nothing to decide. The rows still missing from "How findings are reported" are these. A row marked "default" restates the default position, because the build's agents never guess.

**Rows to add to the position table**

| Rule | Position | Source of the reading |
| --- | --- | --- |
| ERR-003 | The first token of the receiver of the call (`e` in `e.printStackTrace()`, `this` in `this.printStackTrace()`); the name token when there is no receiver. | Q174 (default, restated) |
| ERR-007 | The keyword of the jump statement: `return`, `break`, `continue` or `throw`. | Q174 |
| OPT-003 | The first token of the conditional expression. | Q175 |
| OPT-004 | The first token of the first `!= null` test of the chain. | Q175 |
| OPT-005 | The first token of the comparison (for `null != m.get(k)`, the `null`). | Q175 |
| API-003 | The name token of a declared `finalize`; the first token of a call of it. | default, restated |
| API-004, API-005, API-006 | The first token of the call (`System` in `System.exit(1)`, the receiver of `exec` or `setAccessible`). | default, restated |
| LAMBDA-002 | The first token of the lambda. | Q162 |
| CLS-006 | The name token of the method that lacks `@Override`. | Q168 |
| CONC-002 | The name token of the method. | default, restated (as built) |
| IMM-006 | Unchanged: the first token of the type name. | Q180 |

**Rows to add to the count table** (a rule not named reports once per fault)

| Reported once per | Add |
| --- | --- |
| method or constructor, however many exception types its `throws` clause lists (`throws Exception, Throwable` is one finding) | ERR-004 (new row; Q174) |
| declaration | add IMM-006 to the existing row (`Optional<String> a, b;` is one finding, at the type token; Q180) |
| lambda | LAMBDA-002 (new row; Q162) |
| comment (a comment with several markers is one finding) | CMT-003 (new row; Q192) |
| chain | add OPT-004 to the row for a `switch`, chain or loop (Q175) |

**Recommendation: keep.**

### 1.2 IMM-005 exempts `Map.ofEntries` (Q178)

Proposed text:

> A non-private method whose return type is a JDK collection (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or `ArrayDeque`) does not return a field of its own class directly. A field initialised, or assigned in a constructor, with `List.of`, `Set.of`, `Map.of`, `Map.ofEntries`, or with a call whose name begins with `copy`, `unmodifiable` or `immutable` (`List.copyOf(x)`, `Collections.unmodifiableList(x)`, `copy(x)`), is not judged.

Why and fix: unchanged (the fix of IMM-004 already names `Map.ofEntries`). The change is one name in the exempt list. The frozen IMM-A pass samples for `Map.ofEntries` contradict the approved text until this is applied. **Recommendation: keep.**

### 1.3 CMT-001 (Q190)

Proposed text:

> No commented-out code. The comment text is read after the comment markers. A run of `//` comments on adjacent lines, each alone on its line, is joined and read as one text; a `/* ... */` comment that is alone on its line is read as one text, with a leading `*` on each of its lines removed. A text is code when it parses completely as one or more Java statements or declarations (an `import` or a `package` is a declaration) and ends in `;` or `}`. A fragment that does not parse on its own, such as `// if (x) {`, is not judged. A run that mixes prose and code is judged as one text, so it does not parse and passes. A comment that follows code on the same line, a Javadoc comment (`/** ... */`) and a `///` comment are not judged.

Why and fix: unchanged. Position: unchanged (the `//` or `/*` that starts the first line of the run). As built: `javacheck/rules/comments.py` and `syntax/snippet.py`. The code still lists `{` as a possible last token, which a complete parse can never end with, so dropping it from the text changes no verdict. **Recommendation: keep.**

### 1.4 CMT-002 (Q191)

Proposed text:

> `TODO`, `FIXME` and `XXX` in a comment take the form `TODO(ABC-123): text`, naming a ticket and never a person, wherever the word stands in any comment (`//`, `/* */` or Javadoc). Each of the three words keeps its own name: the word, then `(`, a ticket, `)` and a colon. A ticket matches `[A-Z][A-Z0-9]*-[0-9]+`. The text after the colon may be empty. Only a whole upper-case word is judged: it is not next to a letter, a digit, `_` or `$` (`todo`, `TODOS` and `XXXL` are not judged).

The boundary characters are as built (`comments.py`, `_WORD_CHARS`); Q191 does not name them, so Jon confirms them in this item. Why and fix: unchanged. **Recommendation: keep.**

### 1.5 CMT-003 (Q192)

Proposed text:

> No comment contains a marker that silences a tool, in any letter case: `NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`, `@formatter:on`, `fmt:off`, `fmt:on`. A marker counts anywhere in any comment (Javadoc included), as a substring written without a space inside it. A comment with one or more markers is one finding, at its first character.

**Recommendation: keep.**

### 1.6 CMT-004 (Q192)

Proposed text:

> No `@SuppressWarnings` and no `@SuppressFBWarnings` annotation, with any value, written simply or qualified (an annotation is judged by the last part of its name, so `@java.lang.SuppressWarnings` is judged). Each annotation is one finding, at its `@`.

**Recommendation: keep.**

### 1.7 CONC-001 (Q188, Q189)

Proposed text:

> No `new Thread(...)` and no class that `extends Thread`. `Thread.ofVirtual()`, `Thread.ofPlatform()`, `Thread.startVirtualThread` and `Thread::new` are not judged. Also not judged: a `new Thread(...)` written as an argument of `addShutdownHook` on `Runtime.getRuntime()` (matched by name; `java.lang.Runtime` is accepted); a class of the file that `extends Thread` when the file passes `new` of that class to such a call, even if the file creates it elsewhere too; and a `new Thread(...)` in a method named `newThread`, where the innermost method that holds the creation decides (a lambda inside the method counts as the method, and a method of a local or anonymous class is a method of its own). A thread held in a variable and passed to the hook later is not followed. The names must be JDK names (Definitions).

**Recommendation: keep.**

### 1.8 CONC-002 (Q189)

Proposed text:

> A `public` method is not declared `synchronized`. The modifiers decide: a method that has both is a finding in any type, a local or anonymous class included.

**Recommendation: keep.**

### 1.9 DOC-001 (Q185, Q187)

Proposed text:

> A `public` or `protected` type, method, constructor or field that is a member of a public or protected type (or is a public top-level type) has a Javadoc comment (`/** ... */`). A member of an interface or annotation type is public without the modifier, so it is covered. A method annotated `@Override` or `@java.lang.Override`, and an enum constant, are exempt. A `///` comment is an ordinary comment under Java 21 and does not count. A Javadoc comment belongs to a declaration when the token that follows the comment is the declaration's first token or one of its annotations or modifiers: blank lines and `//` and `/* */` comments before that token do not break the link, and a Javadoc comment placed between the annotations and the modifiers still belongs to the declaration (Q187). Of several Javadoc comments before one declaration, only the last belongs to it. `/**/` is an ordinary comment, and `/*** x */` is a Javadoc comment. A declaration of several variables (`public int a, b;`) with no Javadoc comment is one finding for each name.

**Recommendation: keep.**

### 1.10 DOC-002 (Q185, Q186)

Proposed text:

> The first sentence of every Javadoc comment, one that belongs to a declaration or a dangling one, is not empty, and every `@param`, `@return` and `@throws` tag has a description. A first sentence that consists only of an inline tag such as `{@inheritDoc}`, or only of HTML, is not empty. An `@exception` tag is not judged. A dangling empty comment is therefore a finding of DOC-002 and of DOC-005.

**Recommendation: keep.**

### 1.11 DOC-003 (Q186)

Proposed text:

> The Javadoc of a method or constructor that DOC-001 covers has one `@param` for each parameter, in order, and no other `@param` for a value. A tag for a type parameter, written `@param <T>`, is not counted and is allowed. The parameters of a compact constructor of a record are the components of the record, and a receiver parameter (`Type this`) is not a value parameter. A method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt.

**Recommendation: keep.**

### 1.12 DOC-004 (Q186)

Proposed text:

> The Javadoc of a method that DOC-001 covers and that returns a value has a `@return` tag or an inline `{@return ...}` tag. A method returns a value when its return type is anything other than `void`: `Void` counts, and so does the element of an annotation type. A method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt.

**Recommendation: keep.**

### 1.13 DOC-005 (Q185 to Q187)

Proposed text:

> A `/** ... */` comment appears only directly before a declaration, and only a package, a type (a local type included), a field, a constructor, a method, an enum constant or an element of an annotation type may take one. A Javadoc comment anywhere else (before an initialiser block, an import, a parameter, a record component or a local variable) is dangling. A Javadoc comment belongs to a declaration as DOC-001 says: the token that follows it is the declaration's first token or one of its annotations or modifiers, and a comment between the annotations and the modifiers still belongs to it (Q187). Of several Javadoc comments before one declaration, only the last belongs to it and the others are dangling. A `package` declaration is a declaration, so a comment directly before it, as in `package-info.java`, is attached.

The "six confirmed assumptions" of Q186 are not written in `java-state.md` and are not folded in; if any of them changes the text, the clause author's notes hold it (section 7, "raised"). **Recommendation: keep.**

### 1.14 IDIOM-008 (Q158)

Proposed text:

> A `final` class with no `extends` clause and no annotation on the class, whose instance members are only these, is a record: private final instance fields (at least one); one constructor whose parameters are the fields in the order declared and whose body is only the assignment of each field from the parameter of the same name, in the same order; for every field a method named like the field that returns it; and `equals`, `hashCode` and `toString`. Static members are not judged, and an annotation on a field or a method does not stop the rule: only an annotation on the class does.

**Recommendation: keep.**

### 1.15 IDIOM-009 (Q158)

Proposed text:

> A local variable declared and initialised as one statement with `new ArrayList` or `new LinkedList` and no arguments (the diamond or explicit type arguments, either way), followed at once by an enhanced `for` loop whose body is only `name.add(expression)`, or one `if` with no `else` around it, is a stream.

**Recommendation: keep.**

### 1.16 IDIOM-010 (Q157)

Proposed text:

> A `for` loop of the form `for (int i = 0; i < a.length; i++)` or `i < list.size()` whose body uses `i` only to read `a[i]` or `list.get(i)`, reads at least one element, and uses `list` or `a` only so, is an enhanced `for`. A body that reads no element is not judged.

**Recommendation: keep.**

### 1.17 Other agreed readings that the rule texts do not yet carry

These are in `java-state.md` as agreed, and the code and the frozen samples follow them. The standard's text for the same rule does not say them. I have not drafted them, because the brief's list does not include them and I will not fold them in silently. I have not compared each against the current text line by line; the list is from the state file. **Recommendation: include them in this batch.** On a yes, the drafter drafts each text from the reading as worded, and Jon sees it before the write-up.

| Family | Rules | Readings |
| --- | --- | --- |
| ERR | ERR-001, 002, 004 to 007 | Q173 (`;`-only body is empty; only a no-argument `close()` call is exempt; a resource-header `try` is exempt; ERR-002 passes only a call with the bare caught variable, and exempts only `public static void main(String[])` of the top-level type), Q174 (ERR-004 anonymous and enum-constant methods; ERR-005 `new RuntimeException(...) {}` not judged; ERR-006 constructors and initialisers count as a method; ERR-007 one finding per jump), Q176 (ERR-007 inner `try` with a `catch`), Q181 (ERR-002 exempts a varargs `main`) |
| OPT | OPT-001 to 005 | Q175 (JDK-name collection types, local and anonymous classes, only the literal `return null;`, OPT-003 shapes, OPT-004 one finding per chain, OPT-005 only a variable declared `Map`), Q183 (OPT-005 file-wide `Map` names; OPT-004 `null != a` and a bracketed operand are not tests) |
| API | API-001, 002, 004, 005 | Q177 (API-001 only the signature of an `@Override` method is exempt and only the listed positions are judged; API-004 only the `main` of the top-level type; API-005 a variable by its written type), Q179 (API-002 arrays, bounds, pattern variables), Q182 (API-001 judges a type-variable bound) |
| IMM | IMM-001 to 006 | Q178 (`--` counts like `++`; implicit modifiers; only the initialiser expression; a record component is not a field; arrays by element type) |
| LAMBDA | LAMBDA-001, 002 | Q162, Q164, Q165, Q170, Q172 (LAMBDA-002 judges a qualified receiver only when every name before the method starts with a capital, and `new Type(...)` only when the first name does; Q170 and Q172 supersede Q165 item 4) |
| CLS | CLS-001, 004 to 006 | Q166, Q167, Q168, Q171 |
| FLOW | FLOW-002 to 007 | Q146, Q147, Q151 (FLOW-007 counts a unary minus before an integer literal) |
| FUNC and NUM | FUNC-004 to 006, NUM-001 | Q148, Q149 (a unary minus is part of the literal) |
| IDIOM | IDIOM-002 to 007 | Q155, Q156, Q157, Q159, Q163 |

## 2. The three edge cases and the formatter flag

### 2.1 IMP-004: a block comment between imports

**What is open.** IMP-004's text says a comment line between two imports is allowed inside a block and is not the blank line between the blocks. It does not say what happens when the comment is a `/* ... */` block, runs over several lines, or has blank lines round it or inside it.

**As built** (`javacheck/imports.py`, `_blank_lines`): the rule counts the lines strictly between two imports that hold only spaces, tabs or form feeds. A comment line is not blank. A blank line inside a multi-line comment is counted like any other.

**Examples (as built)**

| Case | Result |
| --- | --- |
| `import a.B;` then `/* generated */` then `import c.D;` | passes: no blank line, the comment is transparent |
| `import a.B;`, a blank line, `/* generated */`, `import c.D;` (both ordinary) | fails: a blank line inside a block |
| `import a.B;`, a blank line, `// statics`, `import static e.F.g;` | passes: one blank line between the blocks, the comment follows it |
| `import a.B;`, a blank line, `/* statics */`, a blank line, `import static e.F.g;` | fails: two blank lines between the blocks |
| a two-line `/* ... */` with an empty line inside, between two ordinary imports | fails: the empty line inside the comment is a blank line |

**Options.** (a) Keep as built: one simple rule, a blank line is a blank line wherever it is. (b) Change it: lines inside a comment are never blank lines. That makes the last case pass, and needs a code change and an IMP-A re-freeze.

**Recommendation: (a), keep as built.** No code change, no re-freeze. The proposed sentence for IMP-004: "A comment between two imports, of any form, is allowed inside a block and is not the blank line between the blocks. A blank line is a line that holds only white space, wherever it is, a line inside a comment included."

### 2.2 NAME-011 inside an anonymous class

**What is open.** Whether a method of an anonymous class (`new Comparator<>() { public int compare(...) }`, or an enum-constant body) is judged by NAME-011.

**As built** (`rules/naming_members.py`, `_owner_of`): an anonymous class has no owning type declaration, so none of the owner exemptions applies (not an annotation type, not a `*Builder`, not a record accessor). Its methods are judged like any method, and `@Override` (simple or `@java.lang.Override`) exempts them. The Q143 sample for a method in an anonymous class is in the frozen NAME-B family; I did not open it.

**Examples**

| Case | Result |
| --- | --- |
| `@Override public int compare(String a, String b)` in an anonymous `Comparator` | passes: `@Override` |
| `public void visit(Node n)` with no `@Override` | passes: `visit` is a verb |
| `public void node(Node n)` with no `@Override` | fails: not a verb |

**Options.** (a) Judge it, as built. (b) Exempt every method of an anonymous class, because such methods implement a supertype whose names the file does not choose.

**Recommendation: (a).** The fix is `@Override`, which the Google guide asks for anyway (source `google-java-style`, section 6.1: `@Override` is always used where it is legal), and the rule already exempts it. Option (b) would let a helper method of an anonymous class be named with a noun. No code change. Proposed addition to NAME-011's text: "A method of an anonymous class or of an enum constant body is judged like any other method." Proposed addition to its fix: "A method that implements a method of a supertype carries `@Override`."

### 2.3 IMP-003: a repeated `java.lang` import

**What is open.** `import java.lang.String;` written twice: how many findings, and which.

**As built** (`imports.py`, `_redundant`): the check for a repeat comes first and an import gets one reason only. The first copy is a `java.lang` import (finding); each later copy is a repeat (finding); that is one finding per import line, so two copies give two findings, at their own `import` keywords. A nested type of `java.lang` (`java.lang.Thread.State`), a type of `java.lang.annotation`, and a static import of `java.lang` members are not redundant.

**Recommendation: keep as built**, with this added to IMP-003's text: "An import line is one finding at most, even when it is both a `java.lang` import and a repeat." Count row: "import line | IMP-003". No code change.

### 2.4 IMP-003: wildcard imports

**What is open.** Whether IMP-003 judges a wildcard import, repeated or of `java.lang`.

**As built:** `import java.lang.*;` is not an IMP-003 finding (IMP-001 bans it). A second `import java.util.*;` is an IMP-003 finding (a repeat), beside IMP-001 on both copies. A wildcard import of the own package is IMP-001 only (Q139 item 5).

**Options.** (a) As built: a repeat is a repeat, whatever the form. (b) IMP-003 never judges a wildcard, which matches how Q139 handles the own package and IMP-002, and needs a one-line code change and an IMP-A re-freeze.

**Recommendation: (a).** It keeps the standard's own words ("a repeated import: each copy after the first is a finding"), and the double report on a repeated wildcard is a rare case. Proposed addition to IMP-003's text: "A wildcard import is judged only as a repeat: `import java.lang.*;` is IMP-001's finding and not this rule's."

### 2.5 The formatter flag (Q136)

**What I checked.** The register holds one google-java-format entry, `google-java-format-licence`: a summary of the licence file. The README entry that would have named the options was removed from the register on 22 December. No pinned source therefore names `--skip-sorting-imports`, so I cannot confirm it from pinned evidence. My own knowledge of the tool is that the flag exists (and is separate from `--skip-removing-unused-imports`), but that is not a source, and a standard text must not rest on it.

**Recommendation:** the standard's "The paired formatter" section already says "its option that skips the sorting of imports" without naming the flag, and that stays. A researcher registers the project's usage page (with its SHA-256) first; the flag is named in the standard only after that. This does not block anything else. There is no code or sample that depends on the flag.

## 3. New rules

Every rule below is decided from the syntax tree of one file, deterministically, with no other file opened. Every one is stage 4 (it needs the parsed tree). "JDK name" is the standard's definition. "Principles" are the constitution's P-numbers. Each rule names the families it overlaps. Examples are fragments, not whole files. Every fix is written in a form that itself passes the standard (arrow labels, no `StringBuffer`, no `@SuppressWarnings`, an upper-case `L`).

The rules are grouped by family, so the item numbers of the decision table (3.1 to 3.38) are not in order here; each heading carries its item number.

The drafter's working labels (ANN-005, SEC-X, TEST-X, CONC-X, LAMBDA-X) are not IDs: a rule recommended for drop gets no ID, so the kept rules are numbered without gaps.

### The ANN family (annotations)

Jon's four rules, drafted. The family is new. It overlaps LAY-011 (modifier order, which ignores annotations), CMT-004 (which bans two annotations by name) and CLS-006 (which requires `@Override`).

#### 3.1 ANN-001: annotations on their own lines

- **Text.** The annotations that stand before the modifiers of a type, method or constructor declaration, or, when it has no modifier, before its type or `void` (`@Nullable String find(String key);` in an interface), are each on a line of their own: nothing but white space or a comment is on the line before the annotation's first token, and nothing but a comment is after its last token. An annotation that follows a modifier (`public @Nullable String name()`) is not judged, because one file cannot tell whether it is a declaration annotation or a type annotation, and a style that puts it there is common. An annotation that leads the declaration is judged whichever it is: moving it above the modifiers is always legal Java and means the same. An annotation on a parameter, a local variable, a record component, an enum constant or a field, and one inside a type (`List<@Nullable String>`), is not judged.
- **Why.** An annotation on its own line keeps a declaration's line for the declaration, and a diff that adds or removes an annotation touches one line. The Google Java Style Guide lays out type, method and constructor annotations this way; the register's summary of the guide does not cover its annotation section, so the claim needs the source (section 6).
- **Fix.** Put each annotation on its own line, above the modifiers.
- **Kinds** all. **Principles** P3, P4. **Position** the `@` of each annotation that shares a line; **count** once per annotation (`@A @B class X` is two findings).
- **Fails.** `@Override public String toString() {` and `@Nullable @Deprecated class Old {`.
- **Passes.** `@Override` on one line and `public String toString() {` on the next; `public @Nullable String name() {`.
- **Sources.** `google-java-style`, `checkstyle-checks-index` (the register lists no annotation-layout check by name). **Source needed.**
- **Recommendation: keep, narrowed** to what a single file can settle (types, methods, constructors, annotations before the first modifier).

#### 3.2 ANN-001: the clause for fields

Jon's list includes field annotations. If kept, the text above reads "type, method, constructor or field declaration" and the field is no longer in the "not judged" list.

**Evidence against.** The paired formatter is google-java-format (decision A6, which says the formatter owns layout). My recollection is that it puts annotations without arguments that precede a field on the same line as the field (`@Nullable private String name;`) and keeps one per line only for those that have arguments. Google's own guide allows several annotations on one line for a field. If that is right, a field clause makes the formatter's output fail the standard, the way IMP-004 would have failed if the formatter had sorted imports (Q136). **I cannot verify this from the register**: it holds only the formatter's licence. This is the second reason (after 2.5) to register the formatter's documentation.

**Options.** (a) Types, methods and constructors only. (b) Add fields, and accept the conflict, or check first.

**Recommendation: (a).** Jon may choose (b) after the researcher has checked the formatter's behaviour.

#### 3.3 ANN-002: no parentheses on a marker annotation

- **Text.** A marker annotation, one with no arguments, is written without parentheses: `@Override`, not `@Override()`.
- **Why.** Empty parentheses add nothing, and one form means a reader and a search find every use the same way.
- **Fix.** Delete the `()`.
- **Kinds** all. **Principles** P3, P5. **Position** the `@`; **count** once per annotation.
- **Fails.** `@Override()`. **Passes.** `@Override`; `@Deprecated(since = "21")`.
- **Sources.** `checkstyle-checks-index`, `google-java-style`. **Source needed** (Checkstyle's `AnnotationUseStyle`).
- **Recommendation: keep.**

#### 3.4 ANN-003: the short form for a single `value`

- **Text.** An annotation whose only argument is named `value` is written without the name: `@Retention(RetentionPolicy.RUNTIME)`, not `@Retention(value = RetentionPolicy.RUNTIME)`.
- **Why.** The short form is what the language defines for one element named `value`, and one form is easier to search and to read.
- **Fix.** Delete `value =`.
- **Kinds** all. **Principles** P3, P5. **Position** the `@`; **count** once per annotation.
- **Fails.** `@Retention(value = RetentionPolicy.RUNTIME)`. **Passes.** `@Retention(RetentionPolicy.RUNTIME)`; `@Target(value = ..., other = ...)` is not judged (two arguments).
- **Sources.** `checkstyle-checks-index`. **Source needed** (the JLS annotation chapter, and `AnnotationUseStyle`).
- **Recommendation: keep.**

#### 3.5 ANN-004: no braces round one array element

- **Text.** An annotation argument that is an array with exactly one element is written without braces: `@Target(ElementType.TYPE)`, not `@Target({ElementType.TYPE})`, and `roles = "admin"`, not `roles = {"admin"}`. A trailing comma does not make a second element. An empty array `{}` and an array of two or more elements are not judged. The same holds for the default value of an element in an annotation type.
- **Why.** The language lets a single element stand for the array, and the braces add noise.
- **Fix.** Delete the braces (and the trailing comma if there is one).
- **Kinds** all. **Principles** P3, P5. **Position** the `@` of the annotation; **count** once per annotation, not per argument.
- **Fails.** `@Target({ElementType.TYPE})`. **Passes.** `@Target(ElementType.TYPE)`; `@Target({ElementType.TYPE, ElementType.METHOD})`.
- **Sources.** `checkstyle-checks-index`. **Source needed.**
- **Recommendation: keep.** Jon's fourth bullet also said "`name = value` in declared order for several". The first half is forced by the language already (two arguments need names), and the order is in 3.6.

#### 3.6 ANN-005 (label): arguments in the declared order

- **Text (as it would have to be).** When an annotation has two or more arguments, they are in the order in which its type declares its elements, for an annotation type declared in the same file and for `@Deprecated` (`since`, then `forRemoval`).
- **Why it fails admission.** The order of an annotation's elements is in the file that declares the annotation type, which is almost never the file being judged. The rule could judge nothing but `@Deprecated` and same-file annotation types. A rule that judges almost nothing is not worth a family slot, and a reader cannot tell from the rule which annotations it covers.
- **Recommendation: drop.** No ID is assigned.

### Control flow (FLOW rules 008 to 012)

#### 3.7 FLOW-008: no empty statement

- **Text.** No empty statement and no stray semicolon: a `;` that is a statement by itself in a block or after a label (`x = 1;;`), a `;` between the members of a type (`void run() { };`), a `;` after an import, and a `;` after a top-level type. Not judged: the `;` that ends the constant list of an enum, the `;` that separates or ends the resources of a `try`, the `;` of a `for` header, and a body that is only `;` after `if`, `else`, `for`, `while` or `do`, which FLOW-001 reports.
- **Why.** A stray semicolon is usually a typing slip, and after `if (ready);` it ends the statement, so the block that follows runs every time. Where it is not a slip it is noise.
- **Fix.** Delete the `;`.
- **Kinds** all. **Principles** P1, P3. **Position** the `;`; **count** once per fault.
- **Boundary with LAY-008.** `count++;;` on one line has a second statement that begins where the first ends, so LAY-008 may report the same `;` (I have not run it; LAY-008 judges the statements of a block, and I believe an empty statement is one). The two rules ask different questions (the layout of lines, and a stray token), and the fix of each is the same deletion. I propose to accept the double report and not to carve an exemption into either rule.
- **Fails.** `count++;;` and `class Box { void run() { }; }`. **Passes.** `enum Colour { RED, GREEN; }`.
- **Overlaps.** FLOW-001 (a body that is only `;` is reported there and not here, so there is no double report); FLOW-011 (an empty block `{ }`).
- **Sources.** `jls21-ch19-syntax` (EmptyStatement and the empty class-body declaration are productions of the grammar), `checkstyle-checks-index`. **Source needed** for Checkstyle's `EmptyStatement`.
- **Recommendation: keep.**

#### 3.8 FLOW-009: a `switch` statement over a string or a same-file enum has a `default`

- **Text.** A `switch` statement whose case labels are all string literals, or all constants of one enum declared in the same file (as IDIOM-006 reads them, a qualified label included), has a `default`, unless its labels name every constant of that enum, where IDIOM-006 says it has none. `case null, default` counts as a `default`. A `switch` expression, a `switch` with a pattern label, and a `switch` over any other labels are not judged.
- **Why.** A value that no `case` names passes through a `switch` statement without a word. Unlike a `switch` expression, a statement over an enum or a string need not cover every value, so the compiler says nothing when a constant is added to the enum later. A `default` says what happens to the rest. With IDIOM-006 the pair settles it: a statement that names every constant has no `default`, and when a constant is added later it no longer names them all, so this rule reports it.
- **Fix.** Add `default -> throw new IllegalArgumentException(...)` to refuse other values, or a `default` arm that handles them. `default -> { }` says that nothing is to be done, and FLOW-011 allows it.
- **Kinds** all. **Principles** P1, P2. **Position** the `switch` keyword; **count** once per `switch`.
- **Fails.** `switch (mode) { case "fast" -> start(); case "slow" -> stop(); }`. **Passes.** the same with `default -> throw new IllegalArgumentException("mode");` added.
- **Narrowing, and why.** An enum from another file cannot be told from an `int` constant by one file's syntax, so only same-file enums and string literals are judged. A `switch` over an `int` or a `char` is not judged.
- **Overlaps.** IDIOM-006 (the complement: together they say a statement over a same-file enum either names every constant and has no `default`, or has one); IDIOM-001; FLOW-011; FUNC-001 (a `default` counts 0).
- **Sources.** `pmd-java-bestpractices` (`NonExhaustiveSwitch`, `ExhaustiveSwitchHasDefault`), `checkstyle-checks-index` (`MissingSwitchDefault`).
- **Recommendation: keep, narrowed.**

#### 3.9 FLOW-010: no assignment inside a condition

- **Text.** The condition of an `if`, `while`, `do` or `?:`, and the condition (the middle part) of a `for`, contains no assignment, `=` or a compound form such as `+=`, at any depth of parentheses, `!`, `&&`, `||` or comparison. `++` and `--` are not assignments here, and an assignment inside a lambda or class body that sits in the condition is not in the condition. Not judged: the condition of a `while` that is one comparison, by `!=` or `==`, of a parenthesised assignment with `null` or a literal (`while ((line = reader.readLine()) != null)`, `while ((count = in.read(buffer)) != -1)`); a unary minus directly before a literal is part of the literal (decisions Q149 and Q151 read it so elsewhere).
- **Why.** An assignment inside a condition reads like a comparison (`if (ready = check())` for `==`) and hides a side effect in a test.
- **Fix.** Assign on its own line before the condition (`next = lookup(key);` then `if (next != null)`), or in the update part of a `for`. For a `while`, assign at the top of the body and `break` when the value ends the loop.
- **Kinds** all. **Principles** P3, P5. **Position** the first token of the assignment (its target); **count** once per assignment, so `if ((a = b = c) > 0)` is two findings.
- **Fails.** `if ((match = pattern.matcher(text)).matches()) {`. **Passes.** the `while` read idiom above.
- **Why the idiom is exempt.** Reading until the end of a stream is an everyday loop, and the only other forms (`for` with the read twice, or a `while (true)` with a `break`) are worse. The exemption is the one Checkstyle makes too (source needed).
- **Overlaps.** none in the standard. **Proxy candidate** (the exemption may be too narrow or too wide).
- **Sources.** `checkstyle-checks-index` (it lists `ParameterAssignment`, not the inner-assignment check). **Source needed.**
- **Recommendation: keep, narrowed.**

#### 3.10 Modifier order: not added

Jon asked for "modifier order (JLS), check overlap with LAY-011". LAY-011 is that rule: "Modifiers appear in the order the Java Language Specification recommends: `public protected private abstract default static sealed non-sealed final transient volatile synchronized native strictfp`." A second rule would report the same fault twice. **No decision; nothing is added.**

#### 3.12 FLOW-011: no empty block other than a `catch`

(Numbered after 3.11 in the decision table; written here with the other FLOW rules.)

- **Text.** No block is empty (`{ }`, whatever comments it holds) where it is the body of an `if`, `else`, `for`, `while`, `do`, `try` or `finally`, the body of a `synchronized` statement, or a block that stands alone. Not judged: a `catch` block (ERR-001), the body of a method, constructor, initialiser, lambda or type, the body of an arrow `case` (`default -> { }` states that nothing is done), and a body that is only `;` (FLOW-001).
- **Why.** An empty block is unfinished code or code that no longer does anything, and a reader cannot tell which. A comment inside does not say (the same reading as ERR-001, decision D13).
- **Fix.** Delete the block and the statement that owns it, or write what the block was meant to hold. For a loop that waits, put `Thread.onSpinWait();` in its body.
- **Kinds** all. **Principles** P3, P5. **Position** the `{` of the block; **count** once per block.
- **Fails.** `if (ready) { }`, `else { }`, `while (!done()) { }`. **Passes.** `catch (IOException e) { ... }` is ERR-001's; `Runnable idle = () -> { };` is not judged.
- **Narrowing, and why.** Empty methods, lambdas and type bodies are everyday and legitimate (a no-op `close()`, a no-op callback), so they are not judged.
- **Overlaps.** ERR-001 (catch), FLOW-001 and FLOW-008 (a body that is `;`), FLOW-009 (`default -> { }`), CMT-001.
- **Sources.** `checkstyle-checks-index` (`EmptyBlock`), `pmd-java-rules-index` (`EmptyCatchBlock` only).
- **Recommendation: keep, narrowed.** **Proxy candidate** (a spin loop or an `else { }` with a comment may be judged a good reading by some).

#### 3.25 FLOW-012: no `==` or `!=` between two boxed variables

(Numbered under the nine areas of Q116, written here with the other FLOW rules.)

- **Text.** `==` and `!=` do not compare two boxed values. Both operands are simple names (or `this.name`), and every declaration of each of them in the file has the type `Integer`, `Long`, `Short`, `Byte`, `Character`, `Boolean`, `Float` or `Double`, as a JDK name. A comparison with `null`, a literal or a primitive is not judged, nor is an operand that is a call.
- **Why.** `==` on two boxed values compares the objects and not the numbers, and holds only for the values the JDK caches (source needed: the JLS section on boxing).
- **Fix.** Compare with `equals`, `Objects.equals(a, b)` or by unboxing one side: `a.intValue() == b.intValue()`.
- **Kinds** all. **Principles** P1, P3. **Position** the first token of the comparison; **count** once per comparison.
- **Fails.** `Integer a = x(); Integer b = y(); if (a == b) {`. **Passes.** `a.equals(b)`; `a == 5`; `a == null`.
- **Narrowing, and why.** One file cannot tell the type of a call's result, so only declared names count; a name with another declaration of a primitive type in the same file is not judged (every declaration must be boxed). This is the precedent of OPT-005 (decision Q183), tightened. **Known gap:** `a.getId() == b.getId()` is not caught.
- **Overlaps.** FLOW-004 (a `Boolean` compared with `true` or `false`), FLOW-005 (`==` with a string literal).
- **Sources.** `jls21-ch3-lexical` does not cover boxing. **Source needed** (JLS 5.1.7).
- **Recommendation: keep, narrowed.**

### Classes and types

#### 3.11 CLS-007: no unused private field or method

- **Text.** A `private` field or method of a type is used somewhere in the file: its name appears as an identifier outside its own declaration (`name`, `this.name`, `other.name`, `name(...)`, `::name`). A local variable or parameter of the same name counts as a use, and all overloads of one method name count together, so only a name that appears nowhere else is reported. Not judged: a member that has any annotation, a field named `serialVersionUID`, a method named `readObject`, `readObjectNoData`, `readResolve`, `writeObject` or `writeReplace`, and a constructor. A field that is assigned but never read is not judged.
- **Why.** No other file can refer to a private member, so one that this file never refers to is dead code, unless reflection or a framework reaches it. The exemption for an annotated member covers the usual frameworks. A reflective use with no annotation cannot conform, as for API-006 (decision D9).
- **Fix.** Delete the member.
- **Kinds** all. **Principles** P3, P5. **Position** the name token of the member; **count** once per declared name.
- **Fails.** `private int retries;` that nothing mentions; `private void log() { }` that nothing calls. **Passes.** a private method called once; `@Inject private Service service;`.
- **Overlaps.** CLS-001 (an unused private method counts towards the method limit), IMM-001. **Proxy candidate** (plain fields filled by a JSON library are used reflectively).
- **Sources.** `pmd-java-rules-index` (`UnusedPrivateField`, `UnusedPrivateMethod`), `checkstyle-checks-index` (`UnusedPrivateField`).
- **Recommendation: keep, narrowed.**

#### 3.21 TYPE-005: no `...Impl` type in a field, parameter or return (Jon's "DI-002", Q115)

- **Text.** The declared type of a field, parameter, return value or record component is not a type whose last word is `Impl` (`UserServiceImpl`). A word ends at an upper-case letter, a digit or an underscore, as CLS-004 reads it. An array is judged by its element type, a type argument is not judged, and a type declared in the same file is not judged.
- **Why.** A declared type that names an implementation ties every caller to it, as TYPE-001 says of a collection. The suffix `Impl` marks a class that implements an interface by a common convention that one file cannot confirm; the rule is a name proxy. House choice (no source).
- **Fix.** Declare the interface (`UserService`) and create the object with `new UserServiceImpl()`. This works with or without dependency injection, and the standard does not ask for either (Q115).
- **Kinds** A, L (a test of an implementation class declares it by name). **Principles** P3, P5. **Position** the first token of the type name; **count** once per declaration.
- **Fails.** `private final UserServiceImpl service;`. **Passes.** `private final UserService service;`.
- **Why TYPE-005 and not DI-002.** There is no DI-001, and a family of one rule that starts at 002 would be an oddity. The family TYPE already holds "interface types over concrete ones". Jon names the ID; the drafter recommends TYPE-005.
- **Overlaps.** TYPE-001, CLS-004 (the word cutting). **Proxy candidate.**
- **Sources.** `checkstyle-illegaltype` (a list of illegal types by name), `pmd-java-bestpractices` (`LooseCoupling`). The Impl suffix has **no source**.
- **Recommendation: keep, as TYPE-005.**

#### 3.34 CLS-008: `serialVersionUID` in a class that names `Serializable`

- **Text.** A class whose own `implements` clause names `Serializable` (a JDK name, or `java.io.Serializable`) declares a field `static final long serialVersionUID`. An enum, a record, an interface and an anonymous class are not judged, and neither is a class that is serialisable only through a supertype.
- **Why.** Without it the compiler computes the version from the shape of the class, so a harmless change to the class makes objects that were written earlier unreadable (source needed: the JDK `Serializable` page).
- **Fix.** Declare `private static final long serialVersionUID = 1L;`.
- **Kinds** all. **Principles** P1, P2. **Position** the name token of the class; **count** once per class.
- **Fails.** `class Point implements Serializable { int x; }`. **Passes.** the same with the declaration added; `class Boom extends Exception { }` (not judged: Serializable comes from the supertype).
- **Overlaps.** NAME-004 (it already exempts the name `serialVersionUID`), NUM-001 (the initialiser of a `static final` is allowed), LAY-010, CLS-007 (it exempts the field), SEC-003.
- **Sources.** `pmd-java-rules-index` (`MissingSerialVersionUID`). **Source needed.**
- **Recommendation: keep.** The "implements in the same file only" scope is Jon's (Q116).

### Naming

#### 3.20 NAME-012: a boolean method starts with a question word or `try`

- **Text.** A method that has no parameters and returns `boolean` has a name whose first word is `is`, `has`, `can`, `should` or `try` (`tryLock`). The first word is cut as NAME-011 cuts it. Not judged: a method annotated `@Override`, a method declared in an annotation type, a method named for a field or a record component of its own class (a record's accessors), and every method of a type whose name ends in `Builder`. A method with parameters is not judged here, and NAME-011 covers it.
- **Why.** A name that starts with `is`, `has`, `can` or `should` tells a reader that the method answers a yes-or-no question and changes nothing; a name that starts with `try` tells a reader that it is an action that reports whether it worked, which would otherwise be an everyday exception to the rule. This is a house rule. JLS 6.1 says only that method names should be verbs or verb phrases (`jls21-6-1-naming`), and nothing makes a prefix mandatory. NAME-011 leaves a method with no parameters that returns a value unjudged, so `valid()` passes NAME-011 and is judged here.
- **Fix.** Rename it: `isValid()`, `hasChildren()`, `canRetry()`, `shouldFlush()`.
- **Kinds** A, L (as NAME-011). **Principles** P3, P4. **Position** the name token; **count** once per method.
- **Fails.** `boolean valid()`, `boolean empty()`. **Passes.** `boolean isValid()`; `boolean tryLock()`; `boolean contains(String name)` (it has a parameter).
- **What I narrowed, and why (Q113 C).** Jon's text is "a boolean-returning method starts with is, has, can or should". Read literally, a method with parameters is judged too, and then `contains(x)`, `matches(x)`, `add(x)`, `remove(x)` and `equals(Object)` are findings, and they are the everyday names of the collection and comparison contracts, so the rule would fail ordinary files. Methods with parameters are already judged by NAME-011 for a verb. What is left that nothing judges is the no-parameter boolean method, so the rule takes only that.
- **Prefix list (Jon's to settle, Q113 C).** (a) `is`, `has`, `can`, `should` (Jon's four). (b) Those four and `try`, so a `tryLock()`-style action passes (recommended). (c) The four and `exists`, `contains`, `matches`, `starts`, `ends`, `does`, `wants`, `try`: more permissive, and in my judgement `exists()` should be `isPresent()`. A no-parameter action that returns a success flag (`delete()`, `next()`) is a finding under (a) to (c), and its fix is a rename or a `void` return; this is the cost of the rule.
- **Overlaps.** NAME-011, FUNC-006 (a boolean parameter).
- **Sources.** `jls21-6-1-naming`, `oracle-tutorial-defining-methods`, `google-java-style-naming`. The question-word prefix has **no source**.
- **Recommendation: narrow to no-parameter methods, prefix list (b).** **Proxy candidate.**

#### 3.13 `equals` without `hashCode`: not added

Jon's list of missing rules has "equals without hashCode". CLS-005 is that rule, in both directions: "A class that declares `equals(Object)` declares `hashCode()`, and a class that declares `hashCode()` declares `equals(Object)`." **No decision; nothing is added.** (This is the same kind of duplicate as the string-literal `==` and the array style that Jon already found on 23 December.)

### Legacy and risky APIs (API rules 007 to 011)

#### 3.14 API-007: no `System.out` or `System.err` in a library

- **Text.** A library does not use `System.out` or `System.err`: no expression `System.out` or `System.err`, whether it is called (`System.out.println(x)`) or passed (`new PrintWriter(System.out, true)`). `System` must be a JDK name (Definitions).
- **Why.** A library cannot know where its caller wants output to go, so one that prints decides for every program that uses it, and its output cannot be redirected, kept or silenced by the caller. A caller can pass the destination in. This is one of the four ideas left for Jon in the standard's known gaps (decision C15).
- **Fix.** Take a `PrintStream` or an `Appendable` as a parameter, or log through the file's logger.
- **Kinds** L only (an application may print, and a test may). **Principles** P2, P8. **Position** the first token of the expression (`System`); **count** once per use.
- **Fails.** `System.err.println("retrying");` in a library. **Passes.** `out.println("retrying");` where `out` is a `PrintStream` parameter.
- **Overlaps.** ERR-003 (`printStackTrace()`, which writes to the same stream but is a different construct).
- **Sources.** `pmd-java-bestpractices` (`SystemPrintln`).
- **Recommendation: keep.** **Proxy candidate** (a library whose job is to print, such as a console helper, cannot conform).

#### 3.24 API-008: no deprecated boxing constructor

- **Text.** No `new` of a boxed primitive class: `new Integer(...)`, `new Long(...)`, `new Short(...)`, `new Byte(...)`, `new Character(...)`, `new Boolean(...)`, `new Float(...)` or `new Double(...)`. The name must be a JDK name (Definitions).
- **Why.** The JDK deprecates these constructors in favour of `valueOf` (source needed: the pages of the boxed classes are not in the register), and a new object for each call defeats the cache that `valueOf` uses.
- **Fix.** Write `Integer.valueOf(x)`, or let the compiler box the value.
- **Kinds** all. **Principles** P1, P5. **Position** the type name token after `new` (as CONC-001); **count** once per `new`.
- **Fails.** `Integer count = new Integer(0);`. **Passes.** `Integer count = Integer.valueOf(0);`.
- **Overlaps.** API-001 and API-002 (the same style: a JDK type to avoid). **Sources.** `jdk21-legacy-apis` covers other classes. **Source needed.**
- **Recommendation: keep.**

#### 3.22 API-009: `toLowerCase` and `toUpperCase` take a `Locale`

- **Text.** A call of a method named `toLowerCase` or `toUpperCase` has an argument: a call of either name with no arguments is a finding. The rule reads the method name and does not look at the type of the receiver.
- **Why.** With no argument they use the default locale of the machine, so the same text can give another result in another locale (in Turkish, `I` does not become `i`) (source needed: the JDK `String` page).
- **Fix.** `text.toLowerCase(Locale.ROOT)`, or `Locale.getDefault()` where the reader's own locale is meant.
- **Kinds** all. **Principles** P1, P2. **Position** the first token of the call (the receiver); **count** once per call.
- **Fails.** `name.toUpperCase()`. **Passes.** `name.toUpperCase(Locale.ROOT)`.
- **Overlaps.** none. **Proxy candidate:** likely to give many hits, each fixed by one argument.
- **Sources.** `checkstyle-checks-index`, `pmd-java-rules-index` name no check for this. **Source needed.**
- **Recommendation: keep.**

#### 3.23 API-010: a character set is named

- **Text.** A character set is named where text and bytes meet. These are findings: a call of `getBytes()` with no arguments; `new FileReader(x)` or `new FileWriter(x)` with one argument, or with two when the second is the literal `true` or `false`; and `new String(x)` where `x` is a name every declaration of which in the file has the type `byte[]`. The `new` forms must be JDK names (Definitions).
- **Why.** The call says which character set the bytes use, and does not rely on a default. Since Java 18 the default is UTF-8 unless a launch option changes it, so this is a rule about saying it in the code, and not about a platform default that differs (source needed: the JDK charset documentation).
- **Fix.** `text.getBytes(StandardCharsets.UTF_8)`, `new FileReader(file, StandardCharsets.UTF_8)`, `new String(bytes, StandardCharsets.UTF_8)`.
- **Kinds** all. **Principles** P2. **Position** the first token of the call, or the type name after `new`; **count** once per call.
- **Fails.** `byte[] data = text.getBytes();`. **Passes.** `text.getBytes(StandardCharsets.UTF_8)`.
- **Narrowing, and why.** `new String(x)` also takes a `char[]`, a `String` and a `StringBuilder`, and one file cannot tell, so only a name declared `byte[]` is judged (the precedent of OPT-005). A `new FileWriter(x, true)` is a finding because its second argument is a flag and not a charset.
- **Overlaps.** none. **Proxy candidate.**
- **Recommendation: narrow, and keep as an explicitness rule.** It is the weakest rule in this batch at a Java 21 baseline, and Jon may reasonably drop it.

#### 3.33 API-011: the format of `String.format` is a constant

- **Text.** The format of `String.format` and of `formatted` is not built from a value in the call. For `String.format(format, ...)` the format is the first argument, or the second when the first is `Locale.` followed by an upper-case name, `Locale.of(...)`, `Locale.forLanguageTag(...)` or `new Locale(...)`. For `formatted` it is the receiver. It is a finding when the format is a `+` concatenation that has an operand which is not a string literal or a constant. A constant is a string literal, or a name or a qualified name (`Messages.GREETING`) whose last part is written in UPPER_SNAKE_CASE (NAME-004). A format held in a variable is not followed. `String` must be a JDK name.
- **Why.** A value joined into the format is read as format text, so a `%` in it makes the call throw or print something else (source needed: the JDK `Formatter` page).
- **Fix.** Keep the format a literal and pass the value as an argument: `String.format("user %s", name)`.
- **Kinds** all. **Principles** P1. **Position** the first token of the concatenation; **count** once per call.
- **Fails.** `String.format("user " + name + ": %d", count)`. **Passes.** `String.format("user %s: %d", name, count)`.
- **Overlaps.** SEC-004 (the same test for a constant), IDIOM-005.
- **Recommendation: keep, narrowed.**

### Security (SEC rules; a new family)

Jon's "security basics" is four unrelated faults with four different reasons and fixes, so each is its own rule, the way API-001 to API-006 are. The family is new, and the drafter proposes the name SEC. Two of Jon's four are narrowed so that they can be decided from one file, and one is dropped. The SQL rule is Jon's separate item and joins the family. Every rule here needs a source (section 6); the register has only the category name "Security" from PMD, which is not enough.

#### 3.15 SEC-001: no literal key or initialisation vector

- **Text.** The key, password or initialisation vector of a cipher is not written in the file: the first argument of `new SecretKeySpec(...)`, `new PBEKeySpec(...)` and `new IvParameterSpec(...)` is not a string literal, a call of `getBytes` or `toCharArray` on a string literal, or an array creation with an initialiser. The names must be JDK names (Definitions).
- **Why.** A key in the source goes into every copy of the program and of its history, and cannot be changed without a release. The same two checks exist in PMD (`HardCodedCryptoKey`, `InsecureCryptoIv`), whose pages the register names but does not summarise in detail.
- **Fix.** Read the key from a key store or the environment and pass it in: `new SecretKeySpec(keyBytes, "AES")`.
- **Kinds** A, L. **Principles** P1, P7 (a key is configuration). **Position** the first token of the argument; **count** once per argument.
- **Fails.** `new SecretKeySpec("0123456789abcdef".getBytes(StandardCharsets.UTF_8), "AES")`. **Passes.** `new SecretKeySpec(keyBytes, "AES")`.
- **Narrowing, and why.** Jon's wording was "hard-coded secret". A rule that finds a string assigned to a variable named `password` or `token` would be a name proxy that flags `PASSWORD_FIELD = "password"` and `TOKEN_TYPE = "Bearer"` (a name for a field, not a secret), which are everyday. The cipher-constructor form has no such cases.
- **Overlaps.** none. **Sources.** `pmd-java-rules-index`. **Source needed.**
- **Recommendation: keep, narrowed.**

#### 3.16 SEC-002: no weak digest

- **Text.** `MessageDigest.getInstance` is not called with a string literal that names `MD2`, `MD4`, `MD5`, `SHA-1` or `SHA1`, in any letter case. `MessageDigest` must be a JDK name (Definitions).
- **Why.** Collisions can be produced for these digests, so a digest of them should not be used to show that data is unchanged (source needed).
- **Fix.** Use `MessageDigest.getInstance("SHA-256")` or a stronger digest.
- **Kinds** A, L. **Principles** P1. **Position** the first token of the call (`MessageDigest`); **count** once per call.
- **Fails.** `MessageDigest.getInstance("MD5")`. **Passes.** `MessageDigest.getInstance("SHA-256")`.
- **Overlaps.** none. **Proxy candidate:** a protocol that requires SHA-1 (the WebSocket handshake does) cannot conform, and a non-security checksum is flagged too. The fix is always one word, and a hash that must be SHA-1 is rare.
- **Sources.** none registered. **Source needed.**
- **Recommendation: keep.**

#### 3.17 SEC-003: no `new ObjectInputStream`

- **Text.** No `new ObjectInputStream(...)`. `ObjectInputStream` must be a JDK name (`java.io`). A class that extends it is not judged.
- **Why.** Reading objects with Java serialisation can create objects and run code chosen by whoever wrote the bytes, and one file cannot show that its input is trusted (source needed: the JDK's serialisation filter guidance).
- **Fix.** Read a data format that carries no code, such as JSON, with a library that reads it.
- **Kinds** A, L. **Principles** P1. **Position** the type name token after `new`; **count** once per `new`.
- **Fails.** `new ObjectInputStream(in)`. **Passes.** `objectMapper.readValue(in, Order.class)`.
- **Known gap.** A file that must read Java serialisation (RMI, a session store) cannot conform. Jon accepted the same trade-off for API-006 (decision D9). If Jon prefers, the rule can be dropped instead.
- **Overlaps.** CLS-008 (a class that is `Serializable`). **Proxy candidate.**
- **Sources.** none registered. **Source needed.**
- **Recommendation: keep, with the known gap written in the standard.**

#### 3.18 SEC-004: no SQL built by concatenation

- **Text.** The query passed to a call of `executeQuery`, `executeUpdate`, `executeLargeUpdate`, `prepareStatement`, `prepareCall`, `createQuery` or `createNativeQuery` is not built in the call from a value: the argument is not a `+` concatenation, and not a call of `String.format` or `formatted`, that has an operand or an argument which is not a string literal or a constant. A constant is a string literal, or a name or a qualified name (`Queries.SELECT_BY_ID`) whose last part is written in UPPER_SNAKE_CASE (NAME-004). A query held in a variable first is not followed.
- **Why.** A value joined into the query text can change what the query means (SQL injection), and a `?` placeholder cannot (source needed).
- **Fix.** Write the query with `?` placeholders and set the values on a `PreparedStatement`: `connection.prepareStatement("SELECT name FROM account WHERE id = ?")`.
- **Kinds** A, L. **Principles** P1. **Position** the first token of the argument; **count** once per call.
- **Fails.** `statement.executeQuery("SELECT * FROM account WHERE id = " + id)`. **Passes.** `connection.prepareStatement(SELECT_BY_ID)`.
- **Narrowing, and why.** `execute` alone is not matched, because `Executor.execute` exists and one file cannot tell a `Statement` from an `Executor`. The seven names belong to JDBC and JPA. A concatenation of literals and constants only is allowed, because `"SELECT * FROM " + TABLE` is not an injection. **Known gap:** a query put in a variable first is not caught.
- **Overlaps.** API-011 (the same test for a constant). **Proxy candidate.**
- **Sources.** none registered. **Source needed.**
- **Recommendation: keep, narrowed.**

#### 3.19 "Random for tokens" (label SEC-X)

- **Why it fails admission.** Whether a `java.util.Random` produces a token is a matter of intent. One file's syntax shows `new Random()` and the name of the variable and nothing else. A rule that bans `Random` everywhere flags every shuffle, sample and jitter, which is a common, legitimate use. A rule that matches variable names (`token`, `secret`, `nonce`, `salt`) is a name proxy with the problem of 3.15.
- **Recommendation: drop.** No ID is assigned. If Jon wants a form: "no `Random` or `Math.random()` whose result is assigned to a name containing `token`, `secret`, `password`, `nonce` or `salt`", marked proxy.

### Tests (TEST rules; a new family)

Rules for a file of kind T only. The proxy set has few test files, so none of them can be tried on real code in a useful way (section 7).

#### 3.26 TEST-001: `@Disabled` and `@Ignore` carry a reason

- **Text.** An annotation named `Disabled` or `Ignore` (judged by the last part of its name, so a qualified one counts) has an argument that is a string literal with at least one character that is not white space.
- **Why.** A disabled test with no reason is forgotten, and no one can tell whether its cause was fixed.
- **Fix.** `@Disabled("ABC-123: fails on the build server")`.
- **Kinds** T. **Principles** P3, P8. **Position** the `@`; **count** once per annotation.
- **Fails.** `@Disabled`. **Passes.** `@Disabled("ABC-123: fails on the build server")`.
- **Overlaps.** CMT-002 (a to-do names a ticket), CMT-003. **Sources.** none registered (the JUnit user guide). **Source needed.**
- **Recommendation: keep.** Name-based, so a user annotation called `Ignore` would also be judged, which is rare.

#### 3.27 TEST-002: no `Thread.sleep` in a test

- **Text.** A call of `Thread.sleep` is not made in a file of kind test. `Thread` must be a JDK name (Definitions).
- **Why.** A sleep of a fixed time makes a test slow when it is long and unreliable when it is short.
- **Fix.** Wait for the event itself: `CountDownLatch.await(timeout, unit)`, `Future.get(timeout, unit)`, or an injected clock.
- **Kinds** T. **Principles** P1, P3. **Position** the first token of the call (`Thread`); **count** once per call.
- **Fails.** `Thread.sleep(500);`. **Passes.** `latch.await(5, TimeUnit.SECONDS);`.
- **Overlaps.** none. **Sources.** none registered. **Source needed.**
- **Recommendation: keep.**

#### 3.28 A test method has an assertion (label TEST-X)

- **Why it fails admission.** A test often asserts through a helper (`runScenario()`, `mockMvc.perform(...).andExpect(...)`, a custom `check(...)`), so a test that names no `assert...` call is frequently a good test. A narrowed form (judge only a test that calls no method of the same file and no method on a variable) judges almost nothing. Helpers defeat any form one file can decide.
- **Recommendation: drop.** No ID.

### Concurrency (CONC rules 003 and 004)

#### 3.29 CONC-003: `SimpleDateFormat` is not a static field

- **Text.** A `static` field (a field of an interface counts as static) is not of the type `SimpleDateFormat` and is not initialised with `new SimpleDateFormat(...)`. `SimpleDateFormat` must be a JDK name (`java.text`).
- **Why.** `SimpleDateFormat` keeps state while it formats, so one shared by several threads can give a wrong result or fail (source needed: the JDK page says date formats are not synchronised).
- **Fix.** Use `DateTimeFormatter`, which is immutable (API-002 points the same way), or create the format where it is used.
- **Kinds** A, L (as CONC-001, CONC-002). **Principles** P1. **Position** the name token of the field; **count** once per declared name.
- **Fails.** `private static final SimpleDateFormat FORMAT = new SimpleDateFormat("yyyy");`. **Passes.** `private static final DateTimeFormatter FORMAT = DateTimeFormatter.ofPattern("yyyy");`.
- **Overlaps.** API-002 (`Date` and `Calendar`), IMM-003. **Sources.** none registered. **Source needed.**
- **Recommendation: keep.**

#### 3.30 CONC-004: `wait` only in a loop

- **Text.** A call of `wait()`, `wait(timeout)` or `wait(timeout, nanos)` is inside the body of a `while` or `do` loop of the same method. A lambda body or a class body is a boundary: a loop outside it does not count. The rule reads the method name and the number of arguments and does not look at the receiver.
- **Why.** A thread can wake with no notification, or after the condition has changed again, so it must test the condition again each time (source needed: the JDK `Object.wait` page).
- **Fix.** `while (!ready) { lock.wait(); }`.
- **Kinds** A, L. **Principles** P1. **Position** the first token of the call; **count** once per call.
- **Fails.** `if (!ready) { lock.wait(); }`. **Passes.** `while (!ready) { lock.wait(); }`.
- **Overlaps.** CONC-002, FLOW-011. **Sources.** `jdk21-legacy-apis` covers `Object` but its summary does not mention `wait`. **Source needed.**
- **Recommendation: keep.**

#### 3.31 No `Thread.sleep` outside tests (label CONC-X)

- **Evidence against.** Application and library code that sleeps is common and often right: a retry back-off, a poll, a shut-down wait, a throttle. Under virtual threads (Java 21) a sleep is cheap. The compliant forms (a `ScheduledExecutorService`, a `Condition`) are a contortion for a back-off loop. The Tomcat part of the proxy set is full of them.
- **Options.** (a) Do not build it. (b) Merge it with 3.27 into one rule for all kinds.
- **Recommendation: (a), do not build.** The test rule (3.27) is the half that has no legitimate case.

### Idioms and strings

#### 3.32 IDIOM-011: no `+=` on a string in a loop

- **Text.** A `String` is not extended with `+=` in a loop: a `+=` statement in the body of a `for`, enhanced `for`, `while` or `do` loop, whose target is a simple name or `this.name` that is declared outside the innermost such loop and every declaration of which in the file has the type `String`, is a finding. A lambda body or a class body is a boundary.
- **Why.** Each `+=` copies the whole text so far, so a long loop can take time that grows with the square of the number of steps (source needed: the JDK `String` page on immutability).
- **Fix.** Append to a `StringBuilder` declared before the loop and call `toString()` after it, or use `String.join(...)` or `Collectors.joining(...)`.
- **Kinds** A, L (as IDIOM-009). **Principles** P3, P5. **Position** the first token of the statement; **count** once per statement.
- **Fails.** `for (String part : parts) { text += part; }`. **Passes.** `StringBuilder builder = new StringBuilder();` with `builder.append(part);` in the loop.
- **Narrowing, and why.** A variable declared inside the loop body is rebuilt on each pass and is not judged. A name with a declaration of another type is not judged.
- **Overlaps.** IDIOM-009, IDIOM-005. **Proxy candidate** (a loop of two or three steps is acceptable code).
- **Recommendation: keep, narrowed.**

### Documentation (DOC rules 006 and 007)

#### 3.35 DOC-006: no `@author` tag

- **Text.** No Javadoc comment contains an `@author` tag.
- **Why.** A name in a comment goes stale when people move on, and version control already records who wrote what. CMT-002 says the same of to-dos. This is a house rule.
- **Fix.** Delete the tag.
- **Kinds** all. **Principles** P3, P4. **Position** the `/**` that starts the comment; **count** once per Javadoc comment.
- **Fails.** `/** Prices an order. @author jb */`. **Passes.** the same without the tag.
- **Overlaps.** DOC-002. **Sources.** none (house rule); the register's summary of the Google guide says nothing on it. **Proxy candidate:** old files carry `@author` in bulk, so the count will be high and the fix is a deletion.
- **Recommendation: keep.**

#### 3.36 DOC-007: a `@throws` tag for each exception in the `throws` clause

- **Text.** The Javadoc of a method or constructor that DOC-001 covers has a `@throws` (or `@exception`) tag for each type named in its `throws` clause, by simple name or qualified. A method annotated `@Override`, and a comment that contains `{@inheritDoc}`, are exempt. A type named twice in the clause needs one tag.
- **Why.** A caller learns from the documentation what can fail and why, without opening the code.
- **Fix.** `@throws IOException when the file cannot be read`.
- **Kinds** A, L (as DOC-003). **Principles** P3, P4. **Position** the `/**` that starts the comment; **count** once per Javadoc comment, whatever tags are missing (as DOC-003 and DOC-004).
- **Fails.** a documented `void load() throws IOException` with no `@throws`. **Passes.** the same with the tag.
- **Narrowing, and why.** Jon said "a declared checked exception". One file cannot tell whether a name is checked (`IOException` is, `IllegalStateException` is not), so the rule uses the `throws` clause as it is written. A listed unchecked exception is a good thing to document anyway.
- **Overlaps.** DOC-002 (a `@throws` has a description), DOC-003, DOC-004, ERR-004. **Proxy candidate** (count likely high).
- **Sources.** `checkstyle-checks-index` (the Javadoc checks `JavadocMethod`). **Source needed.**
- **Recommendation: keep, as the clause is written.**

### Lambdas and streams (LAMBDA rule 005)

LAMBDA-003 and LAMBDA-004 are dropped IDs and are not reused, so the new rule is LAMBDA-005.

#### 3.37 No lambda inside a lambda (label LAMBDA-X)

- **Text (as it would have to be).** A lambda body contains no other lambda: a lambda nested inside the body of another lambda is a finding, at the first token of the inner lambda, once for each. A lambda inside a class declared in the body is not judged.
- **Why it fails admission.** A nested lambda makes the reader hold two sets of parameters and two scopes at once, which is a fair reason. But `flatMap(a -> b.stream().map(c -> ...))`, `computeIfAbsent(k -> list.stream().filter(x -> ...))` and `CompletableFuture` chains nest a lambda in a lambda in everyday code, and the compliant form (a named method) is a contortion where the inner lambda uses the outer one's parameter. A rule with common legitimate cases is narrowed until it has none, or dropped, and I can find no narrowing that keeps the idea.
- **Recommendation: drop.** No ID is assigned. If Jon wants it kept, it goes to the proxy tester first, and he decides again on the count.

#### 3.38 LAMBDA-005: a stream chain has at most 6 calls after its source

- **Text.** A chain of calls that starts at a call of `stream()` or `parallelStream()` with no arguments, `Stream.of(...)` or `Arrays.stream(...)` has at most 6 calls after that call. A lambda or a call inside an argument starts a chain of its own. `Stream` and `Arrays` must be JDK names.
- **Why.** A long pipeline hides which step does what. The JDK's own advice is that the functions passed in are simple and that a reduction is preferred to a mutable accumulator (`jdk21-java-util-stream`); it says nothing about length, so the limit is a house number.
- **Fix.** Extract the first steps into a method with a name that says what they produce.
- **Kinds** A, L. **Principles** P3, P5. **Position** the first token of the chain; **count** once per chain.
- **Fails.** `items.stream().filter(...).map(...).sorted().distinct().limit(5).skip(1).map(...).toList();` (8 calls). **Passes.** `items.stream().filter(...).map(...).toList();`.
- **The new number.** 6 calls after the source. **Provisional: nothing in the register supports it.** The proxy tester should measure the length of every chain on the 1,332 files before Jon fixes it. **Fixed, not tunable** (decision A5 allows three tunable numbers only; this would be the fourth).
- **Overlaps.** FUNC-001 (a stream chain adds no `if` but its lambdas do), IDIOM-009 and IDIOM-010 (they move code into streams, and this limits how far).
- **Sources.** `jdk21-java-util-stream` (no length is given there; the number is a house number).
- **Recommendation: keep at 6, provisional, fixed.** **Proxy candidate.**

## 4. The open question: extend TYPE-001's list

Jon has not answered whether TYPE-001's list should grow to File streams, `ArrayDeque` and `PriorityQueue` (state, Q115). These are two decisions. TYPE-001 judges the declared type of a field, parameter, return value or record component, not a local variable.

### 4.1 `ArrayDeque` and `PriorityQueue`

**This reopens decision B2**, which put TYPE-001 at the six of Checkstyle's `IllegalType` plus `ArrayList` and `LinkedList`, and kept `ArrayDeque` in IMM-004 only. The register's Checkstyle page lists neither type, so there is no source for either (house choice, like the two lists already added in B2).

**For `ArrayDeque`.** API-001's own fix says "declare `List`, `Deque` or `Map` and create `new ArrayDeque<>()`". A standard that tells a reader to declare `Deque` and then lets `ArrayDeque` stand as a declared type is inconsistent. To my knowledge the only method `ArrayDeque` has that `Deque` lacks is `clone` (not checked against a registered page).

**For `PriorityQueue`.** The same argument with `Queue`. The method `Queue` lacks that `PriorityQueue` has is `comparator()`, which is rarely called. A file that needs it cannot conform, a known gap of the same kind as API-006 (decision D9). (Also from my knowledge, not from a registered page.)

**Proposed text** (the new words are the last two names): "The declared type of a field, parameter, return value or record component is not a concrete JDK collection: `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque` or `PriorityQueue`." The fix gains "`Deque` for `ArrayDeque`, `Queue` for `PriorityQueue`". The Definitions list "Concrete JDK collections (TYPE-001)" gains the same two names and its sentence on IMM-004 is reworded.

**Consequences.**

- It is a text change to a frozen, merged rule: TYPE-A is re-frozen (Jon approves), and `typeuse.py` and its samples change.
- The 182 corpus files and 6 comfort files may declare `ArrayDeque` as a type; I did not search them. The corpus author checks.
- IMM-004, IMM-005 and OPT-001 keep their own pinned lists. If Jon wants `PriorityQueue` there too, that is a further change (a static final `PriorityQueue` is as mutable as a static final `ArrayDeque`).
- A new proxy run of TYPE-001 on the 1,332 files is advisable before the freeze.

**Recommendation: add both.** Add `ArrayDeque` for the consistency with API-001. Add `PriorityQueue` too: the cost is low and the reason is the same.

### 4.2 The File streams

The question is whether `FileInputStream`, `FileOutputStream`, `FileReader` and `FileWriter` become illegal as declared types, with `InputStream`, `OutputStream`, `Reader` and `Writer` as the fix.

**Against.** No registered source advises it. PMD's `AvoidFileStream` is named in the register's index (category Performance) but not summarised. These are not collections, so the reason that TYPE-001 gives ("a declared type that names an implementation ties every caller to it, and hides which behaviour the code depends on") is the only reason that carries over, and here it is weaker: `FileInputStream` has `getChannel()` and `getFD()`, which the interface lacks, so a file that needs them cannot conform. ERR-006 already pushes these into try-with-resources, where a local variable's type is not judged.

**Recommendation: do not add.** If Jon wants the idea, it is a rule of its own (TYPE-006, with its own rationale and a source), not a longer list in a rule about collections.

## 5. Numbering, counts, positions and overlaps

### 5.1 Numbering

- IDs continue each family's last ID. CLS-003, LAMBDA-003 and LAMBDA-004 stay gaps and are never reused, so the new CLS rules are CLS-007 and CLS-008, and the new LAMBDA rule is LAMBDA-005.
- Three new families: **ANN** (annotations), **SEC** (security) and **TEST** (tests). Jon approved ANN. SEC and TEST are the drafter's proposal. The alternatives are to put the security rules in API and the test rules in CONC or CMT; I recommend separate families because each has a different subject and a different reader.
- Jon's "DI-002" becomes **TYPE-005** (3.21).
- The rules recommended for drop have no ID.

### 5.2 Counts

| Family | Now | Added | Total | New IDs |
| --- | --- | --- | --- | --- |
| STRUCT | 11 | 0 | 11 | |
| LAY | 11 | 0 | 11 | |
| NAME | 11 | 1 | 12 | NAME-012 |
| IMP | 5 | 0 | 5 | |
| TYPE | 4 | 1 | 5 | TYPE-005 |
| FUNC | 6 | 0 | 6 | |
| NUM | 1 | 0 | 1 | |
| FLOW | 7 | 5 | 12 | FLOW-008 to FLOW-012 |
| IDIOM | 10 | 1 | 11 | IDIOM-011 |
| LAMBDA | 2 | 1 | 3 | LAMBDA-005 |
| CLS | 5 | 2 | 7 | CLS-007, CLS-008 |
| ERR | 7 | 0 | 7 | |
| IMM | 6 | 0 | 6 | |
| OPT | 5 | 0 | 5 | |
| API | 6 | 5 | 11 | API-007 to API-011 |
| CONC | 2 | 2 | 4 | CONC-003, CONC-004 |
| DOC | 5 | 2 | 7 | DOC-006, DOC-007 |
| CMT | 4 | 0 | 4 | |
| ANN (new) | 0 | 4 | 4 | ANN-001 to ANN-004 |
| SEC (new) | 0 | 4 | 4 | SEC-001 to SEC-004 |
| TEST (new) | 0 | 2 | 2 | TEST-001, TEST-002 |
| **Total** | **108** | **30** | **138** | **21 families** |

**Two totals.** All my recommendations accepted: **138 rules in 21 families.** Everything in this document kept, including the five I recommend dropping or not building (ANN-005, SEC-X, TEST-X, CONC-X, LAMBDA-X): **143 rules in 21 families.**

### 5.3 How this differs from the totals recorded in `java-state.md`

The state file records 116, 123 and 124. Those figures include two duplicates and count "security basics" as one rule. The record is 108 + 4 (ANN) + 4 (the four extra rules) + 6 (the six missing rules) + 1 (boolean naming) + 1 (DI-002) = 124. Here the same items give: ANN 4; the extra rules 3 (modifier order is LAY-011); the missing rules 7 (equals and hashCode is CLS-005; security basics is three rules, and the SQL rule is a fourth in the SEC family: unused private member, empty block, `System.out`, three security rules, SQL); boolean naming 1; TYPE-005 1. That is 16, so 124 again, by coincidence of two removed duplicates and two added splits. The nine areas of Q116 then add 14 (17 items, of which TEST-X, CONC-X and LAMBDA-X are not recommended), giving 138.

### 5.4 Rows for "How findings are reported" (new rules)

The default position (a declaration at its name token, a statement or an expression at its first token) and the default count (once per fault) apply to every rule not named below.

| Rule | Position | Count |
| --- | --- | --- |
| ANN-001 to ANN-004 | The `@` of the annotation | Once per annotation |
| FLOW-008 | The `;` | Once per fault |
| FLOW-009 | The `switch` keyword | Once per `switch` |
| FLOW-010 | The first token of the assignment | Once per assignment |
| FLOW-011 | The `{` of the block | Once per block |
| FLOW-012 | The first token of the comparison | Once per comparison |
| CLS-007 | The name token of the member | Once per declared name |
| CLS-008 | The name token of the class | Once per class |
| TYPE-005 | The first token of the type name | Once per declaration |
| NAME-012 | The name token of the method | Once per method |
| API-007 | The first token of the expression (`System`) | Once per use |
| API-008 | The type name token after `new` | Once per `new` |
| API-009 to API-011 | The first token of the call (API-010: the type name after `new` for a `new` form; API-011: the first token of the concatenation) | Once per call |
| SEC-001, SEC-004 | The first token of the argument | Once per call |
| SEC-002 | The first token of the call (`MessageDigest`) | Once per call |
| SEC-003 | The type name token after `new` | Once per `new` |
| TEST-001 | The `@` of the annotation | Once per annotation |
| TEST-002 | The first token of the call (`Thread`) | Once per call |
| CONC-003 | The name token of the field | Once per declared name |
| CONC-004 | The first token of the call | Once per call |
| IDIOM-011 | The first token of the statement | Once per statement |
| DOC-006, DOC-007 | The `/**` that starts the comment | Once per Javadoc comment (add to the row "Javadoc comment (whatever is wrong in it)") |
| LAMBDA-005 | The first token of the chain | Once per chain |

### 5.5 Kinds

- Rules that do not apply to a test file (Definitions, decision C7) gain: API-007 (library only), NAME-012, TYPE-005, SEC-001 to SEC-004, CONC-003, CONC-004, IDIOM-011, DOC-007, LAMBDA-005.
- Rules for kind T only: TEST-001, TEST-002.
- Every other new rule applies to all three kinds.
- The Principles table is recomputed at the write-up.

### 5.6 Overlaps (one row for each pair that could report the same fault)

| New rule | Overlaps with | How the boundary is drawn |
| --- | --- | --- |
| ANN-001 | LAY-011, CMT-004, CLS-006 | LAY-011 ignores annotations; the other two judge which annotation, not where it stands |
| FLOW-008 | FLOW-001, FLOW-011, LAY-008 | A body that is only `;` is FLOW-001's; `{ }` is FLOW-011's; `x;;` on one line may be reported by LAY-008 too, and the double report is accepted (3.7) |
| FLOW-009 | IDIOM-006, IDIOM-001, FLOW-011 | IDIOM-006 is the complement; `default -> { }` is allowed by FLOW-011 |
| FLOW-011 | ERR-001, FLOW-001, FLOW-008, FLOW-009 | `catch` is ERR-001's; an arrow `case` body is not judged |
| FLOW-012 | FLOW-004, FLOW-005 | Different operand types |
| CLS-007 | CLS-001, IMM-001 | An unused private method still counts in CLS-001 |
| CLS-008 | NAME-004, NUM-001, LAY-010 | The field `serialVersionUID` is exempt there |
| NAME-012 | NAME-011 | NAME-011 judges a method with parameters or no result; NAME-012 a no-parameter `boolean` method |
| TYPE-005 | TYPE-001, CLS-004 | A different list of names; CLS-004's word cutting is reused |
| API-007 | ERR-003 | A different construct |
| API-011, SEC-004 | IDIOM-005 | A text block is a different fix |
| SEC-003 | CLS-008 | One writes objects, the other reads them |
| TEST-001 | CMT-002, CMT-003 | A disabled-test reason is not a to-do |
| LAMBDA-005 | FUNC-001, IDIOM-009, IDIOM-010 | A different measure: the length of a chain, not the branches in it |
| IDIOM-011 | IDIOM-009, IDIOM-005 | A different loop shape |
| DOC-007 | DOC-002, DOC-003, DOC-004, ERR-004 | One missing tag is one finding for the comment |

## 6. Sources that the researcher must add before the write-up

The register has 54 sources. These rules have none, or none that supports them. A rationale must not say "the JDK says" without one. Each "why" in this document that rests on a JDK, JLS or tool page the register lacks is marked "source needed" where the claim is made; the researcher registers these pages (with a SHA-256 and a date), and the drafter then cites them and rewords any claim the page does not bear out.

| Rule | Source needed |
| --- | --- |
| ANN-001 to ANN-004 | Google Java Style Guide section on annotations (the registered page's summary omits it); Checkstyle `AnnotationLocation` and `AnnotationUseStyle`; JLS chapter 9 on annotations |
| FLOW-008 | Checkstyle `EmptyStatement` |
| FLOW-010 | Checkstyle `InnerAssignment`, including its note on the loop idiom |
| FLOW-012 | JLS 5.1.7 (boxing) |
| API-008 | The JDK pages of `Integer` and the other boxed classes |
| API-009 | The JDK `String` page (`toLowerCase`) |
| API-010 | JEP 400 (UTF-8 by default) and the JDK `Charset` page |
| API-011 | The JDK `Formatter` page |
| SEC-001 | PMD `HardCodedCryptoKey` and `InsecureCryptoIv` pages (the register has the category name only) |
| SEC-002 | The JDK `MessageDigest` page; a reference on collisions in MD5 and SHA-1 |
| SEC-003 | The JDK serialisation filter guidance (`ObjectInputFilter`) |
| SEC-004 | A reference on SQL injection and `PreparedStatement` |
| TEST-001, TEST-002 | The JUnit 5 user guide on `@Disabled` |
| CONC-003 | The JDK `SimpleDateFormat` page |
| CONC-004 | The JDK `Object.wait` page |
| IDIOM-011 | The JDK `String` page (immutability) |
| CLS-008 | The JDK `Serializable` page |
| DOC-006, DOC-007 | The Javadoc tool documentation on `@author` and `@throws` |
| 2.5 and 3.2 | google-java-format's usage page (its options, and how it lays out field annotations) |
| NAME-012, TYPE-005, DOC-006, LAMBDA-005 (the number 6) | None exists: they are house rules, and the text says so |

The licences of the Oracle pages and of PMD's rule pages are as the register already records: link and summarise, never quote.

## 7. Proxy candidates, rules not tested on real code, and what is raised

**None of the new rules has been tried on real code.** The proxy tester runs them on the 1,332 files before any clause work, as for the first 108.

**Proxy candidates**, the rules most likely to flag acceptable code: FLOW-009 (string switches without a default are common), FLOW-010 (the exemption for the read loop may be too narrow), FLOW-011 (spin loops, `else { }` with a comment), CLS-007 (fields filled by reflection), API-007 (a library that prints by design), API-009 (many hits, each trivial), API-010, SEC-002 (SHA-1 where a protocol demands it), SEC-003, SEC-004, NAME-012, TYPE-005, IDIOM-011 (short loops), DOC-006 (old files carry `@author` in bulk), DOC-007 (count likely high), LAMBDA-005 (the number 6 is provisional), and ANN-001 (the field clause in 3.2).

**Not tested on real code, and not testable on the proxy set** because it has few or no test files: TEST-001 and TEST-002 (kind T only). Their families cannot be shown to be acceptable until the checker runs on test code.

**Not tested at all because the proxy tester has not run them:** every new rule.

### What stopped me or that a person should know

- **The progress tool and the report check are refused to this role.** The hook allows only `rules_lint` and `source_register check`. No progress file was written, and no `report_check` was run. The orchestrator should record the steps.
- **One document only.** The brief allows one proposal document, so no candidates `rules.json` was written and no `rules_lint --draft` was run. The texts above are the texts the candidates would carry; on approval the drafter writes them, with `decidable` and `sources`, and lints them. `source_register check` passed at the start of the task.
- **The as-built statements** (2.1 to 2.4, 1.3, 1.4, 1.7, 1.8) come from my reading of `imports.py`, `rules/imports.py`, `rules/naming_members.py`, `rules/comments.py`, `rules/concurrency.py` and `syntax/snippet.py`. I did not open the golden samples and ran no tests, so each is the code as I read it.
- **Two things I could not verify** from the register: the flag `--skip-sorting-imports` (2.5), and google-java-format's treatment of field annotations (3.2). Both rest on my recollection and are flagged as such.
- **Q186's "six confirmed assumptions"** are not written in `java-state.md`. I have not folded any in. If one of them changes a DOC text, the DOC clause author's notes hold it.
- **CMT-002's word boundary** (1.4) is as built, not as Q191 words it: Jon confirms it.
- **1.17** lists the readings that the texts do not carry and I was not asked to draft.
- **IDIOM-006's approved "why" overstates.** It says a `default` "turns off the compiler's check that every case is covered". That holds for a `switch` expression and for a pattern `switch`, but not for a plain `switch` statement over an enum, which is what IDIOM-006 mostly judges. I have not edited it (a change of an approved text is Jon's); FLOW-009's "why" (3.8) is worded to avoid the same claim.
- **Also read in the code, for the position rows (1.1) and the DOC texts:** `rules/api.py` (API-003 declared at the name token, a call at the first token of the chain, API-004 to API-006 likewise) and `javadoc.py`, `rules/documentation.py` (a Javadoc comment attaches when the next token is the declaration's first token or one of its annotations or modifiers; the last of several before one declaration wins; `@java.lang.Override` is accepted).
- **The Markdown checker was not run on this document** (the hook allows no such command). Three bold lines that an editor reports as headings (MD036) are left as they are.
