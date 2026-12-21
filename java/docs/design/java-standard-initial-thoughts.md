# Java standard: initial thoughts

Status: notes only, 21 December 2026. Nothing here is decided, no rule text is written and no code exists. The decisions in the last section are Jon's. Each claim cites a source by its ID in [sources.json](sources.json), in square brackets. The saved text of each source is in `sources/`.

Jon's inputs (A to E, the firm additions and the "propose, then test" list) are in `docs/flavour-builds/java-state.md`. This note checks each one against what a one-file, never-execute, standard-library checker can decide.

## Why Java fits, and what it costs

- **The checker can stay standard-library Python, but it must write its own parser.** The Python standard library parses only Python [python312-language-services]. The one pure-Python Java parser found, javalang, is MIT-licensed, last pushed in September 2023 and targets Java 8, so it has no `var`, records, sealed types, switch expressions, text blocks or patterns [javalang-readme]. It is also a third-party package, which the checker may not use. The Markdown checker already carries its own CommonMark parser (PRD section 14), so this has a precedent.
- **The grammar is fully specified.** JLS 21 chapter 19 collects the whole syntactic grammar, starting from `CompilationUnit` [jls21-ch19-syntax]. Chapter 3 fixes the lexer: Unicode escapes, line terminators, comments, text blocks, 51 reserved keywords and 17 contextual keywords [jls21-ch3-lexical].
- **Nothing needs to run.** Parsing reads text only. Java has no preprocessor and no textual include. Imports name types; they do not pull in text [jls21-ch7-packages]. F9 and AC12 hold naturally.
- **A development-time oracle exists.** JDK 21 is installed on Jon's machine as the dev-only oracle (java-state). Two ways to use it:
  - `javac` with `-proc:none --release 21 -encoding UTF-8` and no class path. Without `-proc:none` javac runs annotation processors found on the class path, which is running code [javac21-man].
  - A small Java program calling `JavacTask.parse()`, which returns syntax trees without compiling [javactask-api]. The API page does not say in so many words that parse skips annotation processing; check that by experiment first.

  A full javac compile of one file usually fails on imports it cannot resolve, and javac searches the class path for other source files [javac21-man]. So the oracle should be parse-only.
- **AC14 would not apply.** The checker is written in Python, outside the Java standard, as with Markdown (PRD AC14).
- **Cost.** This is the largest parser of any flavour. The source gives only a rough estimate of 300 to 350 productions [jls21-ch19-syntax], with expressions the deepest part. The parser builder needs a pinned corpus and the javac oracle from the start.

## Where the syntax changes between versions

| Release | What is new for the language [oracle-language-changes-25] |
| --- | --- |
| 16 | Records and `instanceof` patterns final |
| 17 | Sealed classes final |
| 21 | Record patterns and pattern `switch` final. Preview only: string templates, unnamed `_` patterns and variables, unnamed classes and instance `main` |
| 22 | Unnamed variables and patterns final. Preview: statements before `super(...)` |
| 23 | String templates withdrawn. Preview: primitive patterns, module imports |
| 25 | Module imports, compact source files and instance `main`, and flexible constructor bodies final. Primitive patterns still preview |

Java 21 and Java 25 are both long-term-support releases. Oracle's premier support for 21 runs to September 2028 [endoflife-oracle-jdk].

What this means for a Java 21 baseline (Jon's input):

- The checker must accept records, sealed types, `instanceof` and record patterns, pattern `switch` with `when` guards and `case null`, text blocks, `var` and switch expressions [oracle-language-guide-21].
- It must reject, under one named rule on every interpreter, syntax that 21 accepts only as a preview or that arrives later: `_` as an unnamed variable or pattern, string templates, a file with no class (compact source), `import module`, statements before `super(...)`, and primitive type patterns [oracle-language-changes-25]. This is the Java form of the Python flavour's STRUCT-002 and AC24.
- Helidon's default branch already builds with release 27 [repo-helidon-4x]. Real code newer than the baseline is common, and that rule will be met.
- Markdown doc comments (`///`) came in Java 23. Under 21 they are ordinary line comments, and javadoc reads only `/** */` [javadoc-markdown-comments]. The Google guide now prefers `///` for new comments [google-java-style], which a Java 21 standard cannot follow.

## Lexer and parser hazards

1. **Unicode escapes come first.** `\uXXXX` is translated before tokens are formed. An escape can end a comment, close a string or form a keyword [jls21-ch3-lexical]. Either the lexer applies the escapes exactly as JLS 3.3 says, or a rule bans `\u` escapes outside string and character literals (Checkstyle has AvoidEscapedUnicodeCharacters [checkstyle-checks-index]). I recommend both: translate them faithfully so the parse is right, and ban them outside literals so the file reads as it runs.
2. **Identifiers depend on Unicode data.** JLS 3.8 defines identifier characters by `Character.isJavaIdentifierStart` and `isJavaIdentifierPart`, which come from the JDK's Unicode version [jls21-ch3-lexical]. Python's `unicodedata` changes from one interpreter to the next. That is why the Markdown flavour pinned the 3.9, 3.12 and 3.14 versions and has no rule that depends on them (PRD section 14). The Google guide allows only ASCII letters and digits in identifiers [google-java-style]. Recommendation: the lexer accepts only ASCII identifiers, and a non-ASCII identifier fails under a named rule. The output then never depends on the interpreter's Unicode tables.
3. **Contextual keywords.** `record`, `sealed`, `non-sealed`, `permits`, `var`, `yield` and `when` are identifiers except in certain positions [jls21-ch3-lexical]. `non-sealed` is spelled with a hyphen. The parser decides each one by its position.
4. **Ambiguities that need look-ahead.** A cast against a parenthesised expression, a lambda against a parenthesised expression, generic method calls, and `>` in nested type arguments. In a type context `>>` is two tokens [jls21-ch3-lexical]. javalang solved the last one by lexing `>` singly and settling it in the parser [javalang-readme]. Where the grammar notation needs extra look-ahead is my expectation, not something the chapter states [jls21-ch19-syntax].
5. **Text blocks.** The opening `"""` must be followed by a line terminator. The value is computed by normalising line ends, stripping indentation, then translating escapes [jls21-ch3-lexical]. Rules see the raw token, so the checker need not compute the value except where a rule depends on it.
6. **Line endings and encoding.** CR, LF and CR LF are all line terminators [jls21-ch3-lexical]. javac uses the platform encoding unless told otherwise [javac21-man], and the Google guide fixes UTF-8 [google-java-style]. Recommendation, as in the other flavours: UTF-8 without a byte order mark and LF only, each enforced by a rule (AC4).

## Where the rules come from

| Source | Licence | What it gives |
| --- | --- | --- |
| JLS 21, chapters 3, 7 and 19 | Oracle documentation | The grammar, the lexer, imports and the file-naming convention [jls21-ch3-lexical], [jls21-ch7-packages], [jls21-ch19-syntax] |
| Oracle's Java 21 API and language guides | Oracle documentation | The rationale for the Optional, legacy-API, time, threading and reflection rules, and for the modern idioms [jdk21-optional], [jdk21-legacy-apis], [jdk21-java-time], [jdk21-thread], [jdk21-accessibleobject], [jdk21-java-util-function], [oracle-language-guide-21], [oracle-tutorial-lambdas] |
| Google Java Style Guide | CC BY 3.0 [google-styleguide-licence] | Naming, file structure, imports, `@Override`, empty catch, `finalize`, Javadoc and the column limit of 100 [google-java-style] |
| Checkstyle 14.5.0 | LGPL-2.1 [checkstyle-licence] | Names and ideas only: the complexity count, IllegalType (concrete types, import-aware), MagicNumber (allows -1, 0, 1 and 2) and size checks [checkstyle-checks-index], [checkstyle-cyclomatic], [checkstyle-illegaltype], [checkstyle-magicnumber] |
| PMD 7.30.0 | BSD-style plus Apache 2.0 [pmd-licence] | Names and ideas only: LooseCoupling, GodClass, TooManyMethods and TooManyFields, MutableStaticState, PreserveStackTrace, LambdaCanBeMethodReference, ImplicitFunctionalInterface and others [pmd-java-rules-index], [pmd-java-design], [pmd-java-bestpractices], [pmd-java-codestyle] |
| Error Prone | Apache 2.0 [errorprone-licence] | JdkObsolete: an independent list of obsolete JDK types [errorprone-jdkobsolete] |
| Cohesion metrics | Vendor documentation | The LCOM4 and TCC definitions [aivosto-cohesion-metrics] |
| google-java-format | "other" on GitHub, licence file not read | A fixed formatter that can own layout, as Black does for Python [google-java-format-readme] |

SonarJava is under a source-available licence [sonar-java-licence], so I have used none of its rules or keys. No rule text from any linter is copied here. Rule texts are written fresh by the drafter.

## Candidate families

Families are named by what they cover. The drafter chooses prefixes under `JAV-`. Each item says how far it can be decided from one file.

### Carried over from Python and Bash (Jon: complexity, size, naming, comments)

1. **Structure and input.**
   - The file parses as Java 21.
   - It uses no newer or preview syntax.
   - UTF-8, LF, no tabs, no trailing white space, one final newline.
   - It declares its kind on the `// java-kind:` line (F7).
   - It has one top-level type, and the package matches the path.
   - Order: package, imports, type [google-java-style].
   - JLS 7.6 requires a file named after its type only for a public type, and lets the host decide [jls21-ch7-packages]. So "one top-level type" and "package matches path" are house conventions, and the rationale must say so.
   - "Package matches path" depends on the root the caller declares. Recommendation: the file's directory path, relative to the root, ends with the package's directories.
2. **Complexity and size** (Jon's A and the method-shape addition).
   - Cyclomatic complexity at most 8 per method (Repository decision 003). Checkstyle's count is decision points plus one, and counts `if`, loops, `?:`, `catch`, `case`, `when`, `&&` and `||` [checkstyle-cyclomatic]. PMD reports at 10 [pmd-java-design].
   - Limits on method length, parameters, nesting depth and file length. Python's numbers are 40 lines, 5 parameters, nesting 3 and 500 lines (Python standard, Thresholds).
   - Python fixes its numbers in the checker. Bash has a section of tunable thresholds (Bash standard, section 4). Jon has said that thresholds are tunable for E (java-state). PRD section 12 lets configuration tune numbers only.
3. **Naming.**
   - UpperCamelCase for types, lowerCamelCase for methods, fields, parameters and locals, and UPPER_SNAKE_CASE for constants.
   - Lower-case packages, ASCII only, and type variables of one capital letter (with an optional digit) or a name ending in `T` [google-java-style].
   - PMD's default patterns agree [pmd-java-codestyle].
   - "Constant" in the Google guide means a `static final` field whose value is deeply immutable [google-java-style]. From one file that is decidable only for primitives, `String` and a fixed list of known immutable types. This needs a reading.
4. **Comments and Javadoc.**
   - No commented-out code. There is no permissive-licence source for this check; the Python CMT-001 approach (a comment that parses as a statement) carries over.
   - To-dos name a ticket and never a person [google-java-style].
   - Javadoc `/** */` on every public and protected type and member, except overrides [google-java-style]. "Public API" needs a reading.
   - No suppression comments or `@SuppressWarnings` (F5). javac lets `@SuppressWarnings` silence lint keys [javac21-man], and PMD and Checkstyle have their own suppression forms [pmd-java-bestpractices], [checkstyle-checks-index].

### Jon's inputs

5. **Interfaces over concrete types (B).**
   - Flag a concrete JDK collection type used as the type of a field, parameter or return.
   - Checkstyle's IllegalType does this. It reads the imports so that a same-named user type is not flagged [checkstyle-illegaltype]. PMD's LooseCoupling is the same idea [pmd-java-bestpractices].
   - Decidable from one file only when the name is imported explicitly from `java.util` or written fully qualified. A bare simple name may be a type in the same package, which the checker cannot see [jls21-ch7-packages]. A ban on wildcard imports makes this sound.
   - The list is a reading: Checkstyle's default omits `ArrayList` and `LinkedList` [checkstyle-illegaltype].
6. **Modern idioms (C).** Each must be narrowed to a shape decidable from the tree.
   - **Records.** A class with only private final fields, a constructor that assigns each one, and accessors. That is what a record declares implicitly [oracle-language-guide-21].
   - **Switch expressions and arrow labels.** No fall-through and no colon labels. Oracle recommends arrows as less error-prone [oracle-language-guide-21], and so does Google [google-java-style].
   - **`instanceof` patterns.** An `instanceof T` test followed by a cast to `T` of the same variable [oracle-language-guide-21].
   - **Text blocks.** A string concatenation of several literals that contain `\n`.
   - **Method references.** A lambda whose body is one call that passes every parameter in order (PMD's shape [pmd-java-codestyle]; the four kinds are in [oracle-tutorial-lambdas]).
     - Overloading can make the reference ambiguous where the lambda was not.
     - A receiver that may be null behaves differently: PMD's own page is inconsistent about this [pmd-java-codestyle].
   - **Loop to stream.** Only narrow shapes, for example a `for` loop that only adds each element mapped or filtered to a new list. This needs a reading per shape. I recommend testing it last with the proxy-tester, because every shape is a judgement about readability.
7. **Functional interfaces (D).**
   - A custom one-method interface whose shape duplicates one of the 43 `java.util.function` interfaces [jdk21-java-util-function]. Decidable inside the file by comparing the method's parameter and return types against the table of shapes.
   - Anonymous class to lambda: safe only for an anonymous class with one method, no fields, no initialiser and no `this`, that implements an interface known to be functional. A lambda cannot have fields or extra methods [oracle-tutorial-lambdas]. "Known" means the 43, a fixed JDK list (`Runnable`, `Callable`, `Comparator`), or an interface in the same file.
   - `@FunctionalInterface` on a one-method interface [jdk21-java-util-function]; PMD's ImplicitFunctionalInterface [pmd-java-bestpractices].
8. **Single responsibility by proxies (E).**
   - Method count, field count, class length, a cohesion measure, and names such as `Manager`, `Util` and `Helper`. PMD's TooManyMethods (10, not counting accessors) and TooManyFields (15, non-final, non-static) are reference points [pmd-java-design].
   - **Cohesion.** LCOM4 counts groups of methods joined by a shared field or a call. It is a whole number; 1 is cohesive, and constructors are left out [aivosto-cohesion-metrics]. It fits the PRD's ban on floats (section 10). TCC, which PMD's GodClass uses [pmd-java-design], is a ratio.
   - Sources differ on whose definition LCOM4 is [aivosto-cohesion-metrics], so the standard must spell out its own definition.
   - The rationale says "this class shows a sign of more than one job". It must not claim to prove anything (Jon's E).
9. **Exceptions.**
   - No empty catch (Google 6.2 [google-java-style]; EmptyCatchBlock [pmd-java-rules-index]).
   - No catch of `Throwable` or `Exception` (AvoidCatchingGenericException, AvoidCatchingThrowable [pmd-java-design], [pmd-java-rules-index]).
   - No `printStackTrace` (AvoidPrintStackTrace [pmd-java-bestpractices]).
   - No `throws Exception` (SignatureDeclareThrowsException [pmd-java-design]).
   - **"No bare RuntimeException without a cause"** needs a reading. PMD's AvoidThrowingRawExceptionTypes bans `new RuntimeException` outright [pmd-java-design]. PreserveStackTrace is narrower: it flags a throw inside a catch that drops the caught exception [pmd-java-bestpractices].
   - Try-with-resources, from the propose-then-test list (UseTryWithResources [pmd-java-rules-index]). Decidable only for a fixed list of JDK `AutoCloseable` types created in the method.
10. **Immutability and null.**
    - Final fields where never reassigned (ImmutableField [pmd-java-design]).
    - No public non-final fields (VisibilityModifier [checkstyle-checks-index]).
    - No mutable static state (MutableStaticState: static and neither private nor final [pmd-java-design]). Jon's wider sense, a `static final` collection that is built mutable, is decidable for JDK collection constructors.
    - No `Optional` as a field or parameter. The JDK says `Optional` is meant mainly as a return type, and a variable of that type should never be null [jdk21-optional].
    - No null return for a collection or `Optional` return type (ReturnEmptyCollectionRatherThanNull [pmd-java-rules-index]).
    - Unmodifiable returns: a method returning a collection field directly (compare MethodReturnsInternalArray [pmd-java-bestpractices]). Records are only shallowly immutable unless they copy, for example with `List.copyOf` [oracle-language-guide-21].
11. **Optional where null is used.** All are tree shapes inside one method:
    - `return null` in a method returning a reference type;
    - a null-check ternary with a default;
    - chains of null checks;
    - `map.get` followed by a null check (for a name declared as a JDK `Map`).

    `Optional` is for return values only [jdk21-optional]. Rule 10's ban on `Optional` fields and parameters is the other half of the same idea.
12. **Banned legacy APIs.**
    - Only `finalize` (deprecated for removal) and the string forms of `Runtime.exec` (deprecated since 18) are deprecated by the JDK itself [jdk21-legacy-apis].
    - For `Vector`, `Hashtable` and `StringBuffer`, the JDK only recommends `ArrayList`, `HashMap` or `ConcurrentHashMap`, and `StringBuilder` [jdk21-legacy-apis]. `java.time` is named as the successor of `Date` and `GregorianCalendar` [jdk21-java-time]. So the rationale must say that this is a house choice resting on the JDK's own advice.
    - Error Prone's JdkObsolete independently flags the same types and adds `Stack`, `Dictionary`, `Enumeration`, `LinkedList`, `SortedSet` and `SortedMap` [errorprone-jdkobsolete].
    - `setAccessible` skips the language's access checks [jdk21-accessibleobject] (AvoidAccessibilityAlteration [pmd-java-rules-index]).
    - `System.exit` outside `main` (DoNotTerminateVM [pmd-java-rules-index]; `Runtime.exit` never returns [jdk21-legacy-apis]).
    - Detection is by imported or fully qualified name, as in rule 5.
13. **Method shape** (the firm addition).
    - Maximum parameters, length and nesting depth (family 2).
    - No boolean flag parameters. The Python standard's FUNC-009 is the precedent: in Python the fix is keyword-only, which Java lacks, so the Java fix is an enum or two methods.
    - No magic numbers: Checkstyle allows -1, 0, 1 and 2 and literals in a `final` initialiser [checkstyle-magicnumber], as Python's NUM-001 does.

### Propose, then test with the proxy-tester

14. **Raw types.** `List x` rather than `List<...>`, for a fixed list of JDK generic types. javac's `-Xlint:rawtypes` flags these [javac21-man].
15. **Imports.**
    - No wildcard imports (Google 3.3; OnDemandImport [google-java-style], [pmd-java-bestpractices]).
    - No unused imports: decidable from one file, because an unused import is a name never used in the file. The JLS does not make it an error [jls21-ch7-packages].
16. **Annotations.**
    - `@Override` is required wherever it applies [google-java-style]. From one file this is decidable only for methods of `Object` (`equals`, `hashCode`, `toString`) and for supertypes declared in the same file. Elsewhere the supertype is unseen [jls21-ch7-packages].
    - `@FunctionalInterface`: see rule 7.
17. **Enums and sealed types with pattern switch.**
    - A switch over a sealed type or an enum that is exhaustive without `default`. A `default` there turns off the compiler's exhaustiveness check (ExhaustiveSwitchHasDefault [pmd-java-bestpractices]; sealed and pattern rules [oracle-language-guide-21]).
    - Decidable only when the sealed type or enum is in the same file.
18. **Basic concurrency.**
    - No `new Thread` or `extends Thread`; most applications have little need to extend Thread [jdk21-thread].
    - No `synchronized` public method (AvoidSynchronizedAtMethodLevel [pmd-java-rules-index]).
    - Whether `Thread.ofVirtual()` and `Thread.startVirtualThread` count as raw is a reading [jdk21-thread].

### Seen in the sources, not in Jon's inputs

Raised for Jon only. None is proposed for the drafter unless he asks:

- `System.out` and `System.err` in library code (SystemPrintln [pmd-java-bestpractices]; P8);
- no parameter reassignment [pmd-java-bestpractices];
- `@Override` on record accessors [checkstyle-checks-index];
- no double-brace initialisation [pmd-java-bestpractices].

## Layout

google-java-format fixes layout with few options [google-java-format-readme]. The Google guide sets 2-space indentation and 100 columns [google-java-style]. As with Python, the checker could keep layout rules to the minimum (encoding, line endings, tabs, trailing white space, line length) and leave the rest to the formatter.

## Risks

1. **Parser size and correctness.** The biggest risk to the build is the expression grammar and the ambiguities in hazard 4. Mitigation: the javac parse-only oracle on every corpus file, from the first parser milestone [javactask-api].
2. **One file, unseen types.** A simple name can be a same-package type [jls21-ch7-packages]. Rules B, D, `@Override`, exhaustiveness and legacy APIs are sound only through explicit imports, fully qualified names or same-file declarations. Each such rule must say so in its text, or it will produce false findings or miss cases without saying.
3. **Unicode.** Identifier classes and Unicode escapes (hazards 1 and 2). If the lexer used Python's `unicodedata`, a newer interpreter could give a different verdict.
4. **Newer syntax in the wild.** Helidon's main branch targets release 27 [repo-helidon-4x]. Many files will fail the baseline rule, which is correct but may look harsh.
5. **Readability judgements made mechanical.** Loop to stream, lambda to method reference and records are judgements of style. Applied too widely they break legitimate code (constitution, rule of thumb 5). The proxy-tester must test each shape on real files.
6. **Single-responsibility proxies.** Accessors, builders and framework classes (for example Spring components) inflate method counts. The cohesion page warns that some kinds of class score badly by design [aivosto-cohesion-metrics].
7. **Corpus coverage.** Helidon 4.x is written to Java 21, and it is in the held-back set [repo-helidon-4x]. The proxy set now has Java 21 code too: Tomcat `coyote` and `catalina` at commit b8eff30a (Jon's decision, 21 December 2026), beside petclinic and langchain4j at 17 and jsoup at 8 [repo-tomcat], [repo-spring-petclinic], [repo-langchain4j], [repo-jsoup]. Records, switch expressions and `instanceof` patterns are in Tomcat; pattern switch, text blocks and `var` are still thin, so the rules for them may stay "not tested on real code". Gson is Java 8 and held back [repo-gson].
8. **Licences.** PMD's licence mixes a BSD-style text with a DARPA notice and Apache 2.0 [pmd-licence]. google-java-format's licence file was not read [google-java-format-readme]. Oracle's documentation terms were not read; two sentences of the Optional API note are quoted [jdk21-optional]. Only names and ideas are taken from linters.

## Decisions for Jon

The baseline (Java 21) and the names are Jon's inputs already (java-state). They are not reopened here.

1. **PRD amendment.** Sections 8 and 14 state no runtime and no specifics for Java, and AC14 says nothing about Java. Recommendation: an amendment like v1.7 and v1.8. Python 3.12 or later, judges Java 21 source without preview features, F7 through `// java-kind:`, and AC14 not applicable.
2. **The kinds behind `// java-kind:`, and where the line goes.** Recommendation: three kinds, `application` (has `main`), `library` and `test`, mirroring Python's profiles. The line should be the first line of the file. The Google order allows a licence comment first [google-java-style], so the marker could otherwise sit straight after it. First line is simplest.
3. **Identifiers.** Recommendation: ASCII only, with a named failure for anything else, so no verdict depends on Unicode tables (hazard 2; Google 5 [google-java-style]).
4. **Unicode escapes.** Recommendation: the lexer translates them per JLS 3.3, and a rule bans them outside string and character literals (hazard 1).
5. **Thresholds file.** Jon has said thresholds are tunable for E. Recommendation: the Bash model. Defaults in the binary, numbers only, and the list of tunable names fixed with the rules (PRD section 12). Complexity 8 stays fixed by Repository decision 003.
6. **Layout.** Recommendation: minimal layout rules, with the line length at 100 as in Google [google-java-style] (not Python's 79), and the rest left to a formatter.
7. **Oracle.** Recommendation: a dev-only parse oracle using `JavacTask.parse()` on JDK 21 [javactask-api], never part of the checker, with `-proc:none` wherever javac itself is run [javac21-man].
8. **Corpus.** Settled by Jon (decision A8, 21 December 2026): the proxy set holds Java 21 code, Tomcat `coyote` and `catalina` at commit b8eff30a; Helidon and gson are held back (risk 7).

## Readings to settle (each with a recommendation)

| Topic | Options | Recommendation |
| --- | --- | --- |
| What counts towards complexity 8 | Per `case` or per `switch`; whether `&&` and `\|\|`, `?:`, `catch` and `when` count; whether a lambda's branches count in its method | Count as Checkstyle does by default, with each `case` and `when` counted [checkstyle-cyclomatic], and lambdas counted in their method. This matches Python's FUNC-001 spirit. |
| B's type list | Checkstyle default (Hash/LinkedHash/Tree Map and Set) or add `ArrayList`, `LinkedList`, `ArrayDeque`, `EnumMap` | Add `ArrayList` and `LinkedList`, since a field typed `ArrayList` is the commonest case [checkstyle-illegaltype] |
| Legacy list | Jon's list, or add Error Prone's `Stack`, `Dictionary`, `Enumeration`, `LinkedList` | Add `Stack`, `Dictionary` and `Enumeration`. Keep `LinkedList` to B. [errorprone-jdkobsolete] |
| "Bare RuntimeException without a cause" | Ban every `new RuntimeException(...)`, or only one thrown in a catch without the caught exception | Only in a catch without the caught exception, as in PreserveStackTrace [pmd-java-bestpractices]. A plain `RuntimeException` is otherwise a type choice. |
| Raw Thread | Ban only `new Thread` and `extends Thread`, or also the `Thread.of...` builders | Only `new Thread` and `extends Thread`. The builders are the Java 21 API [jdk21-thread]. |
| One top-level type per file | All types, or only public ones (JLS 7.6) | All types, as Google 3 says [google-java-style]. The rationale states it is a house convention. |
| Javadoc "public API" | Public and protected members of public types; overrides exempt; `///` not accepted | As Google 7 [google-java-style], with `/** */` only under Java 21 [javadoc-markdown-comments] |
| Constant naming | UPPER_SNAKE for every `static final`, or only for deeply immutable values | Only primitives, `String` and a fixed list of immutable JDK types, as decidable from one file [google-java-style] |
| Loop to stream | Which shapes | One shape first (a loop that only adds mapped or filtered elements to a new list), tested on the proxy set before any other |
