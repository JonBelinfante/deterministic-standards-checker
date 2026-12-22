# Java standard: decisions and their outcomes

Status: **every decision taken by Jon Belinfante on 21 December 2026**, with the outcomes written up in `java/docs/java-standard.md` (version 1, 108 rules in 18 families) and `java/docs/rules-approved.json`. Where this file differs from `docs/flavour-builds/java-state.md`, section "Standard decisions taken", the state file wins. Letters follow the Python model: A is the researcher's eight decisions, B its ten readings, C what the draft raised, D what the proxy test raised. Section E holds the readings the write-up raised, which Jon has since answered (22 December 2026).

Already settled by Jon before these decisions, and not reopened: one Java 21 baseline with no Java 17 version; inputs A to E, the firm additions and the "propose, then test" list (`docs/flavour-builds/java-state.md`); the names (`java`, `javacheck`, `JAV-`, `.java`, `// java-kind:`, `java-standard`, `java-v`, `python3.12`); the proxy set, which includes Java 21 code (Tomcat `coyote` and `catalina`, commit b8eff30a), with Helidon and gson held back.

## A. The researcher's eight decisions

| # | Decision | Outcome |
| --- | --- | --- |
| A1 | PRD amendment | **Amend the PRD for Java.** Wording: judges Java 21 source without preview features; later versions are accepted only where the source uses no syntax newer than Java 21 (later syntax fails under the parse rule, and adding it is a tool release). The amendment is drafted as a separate stop; the drafter does not edit the PRD. |
| A2 | Kinds and the `// java-kind:` line | **Three kinds (`application`, `library`, `test`) on line 1.** A licence comment goes below. Interface files are `library`. The standard says CLS-001 and CLS-002 do not judge interfaces (since E1, CLS-002 judges class declarations only; CLS-001 judges a class, enum or record), and that DOC-001 covers implicit public interface methods (written into the rule texts and Definitions). |
| A3 | Identifiers | **ASCII only (house rule).** NAME-008 stays. |
| A4 | Unicode escapes | **The lexer translates `\uXXXX` as JLS 3.3 says, and LAY-007 bans an escape outside a string, character or text-block literal.** |
| A5 | Thresholds | **Bash model.** The tunable numbers are CLS-001, CLS-002 and STRUCT-010 only (CLS-003 was dropped). Everything else is fixed, complexity 8 by Repository decision 003. |
| A6 | Layout | **Minimal layout rules; google-java-format is named as the paired formatter.** This also settles C18. Its licence file has been read: Apache 2.0, with one helper script under the NCSA licence. |
| A7 | Development oracle | **None.** The parser is judged by the project's own tests only. This is recorded in the state file; it is not part of the standard. |
| A8 | Java 21 corpus | **Settled by Jon: Tomcat `coyote` and `catalina` are in the proxy set.** The research note `java-standard-initial-thoughts.md` has been corrected (risk 7 and decision 8). Records, switch expressions and `instanceof` patterns are in Tomcat; pattern `switch`, text blocks and `var` are thin. |

## B. The ten readings

| # | Rule | Outcome |
| --- | --- | --- |
| B1 | FUNC-001: what counts | **Checkstyle's default counting, built to Checkstyle 14.5.0 and named in the rule text.** Counts 1 each: `switch`, each `case` label (a multi-constant label once), `when`, `if`, `for`, enhanced `for`, `while`, `do`, `catch`, `?:`, `&&`, `\|\|`. `default` counts 0. Lambdas count in their method. Correction to the earlier explanation: `switch` itself counts 1. |
| B2 | TYPE-001 and IMM-004 list | **The six of Checkstyle IllegalType plus `ArrayList` and `LinkedList`** in TYPE-001. `ArrayDeque` is kept in IMM-004 only. `Properties` is not listed. |
| B3 | API-001 list | **`Vector`, `Hashtable`, `StringBuffer`, plus `Stack` and `Dictionary`.** `Enumeration` is not banned. `LinkedList` stays with TYPE-001. |
| B4 | ERR-005 | **Narrow:** only `new RuntimeException` thrown inside a `catch` without the caught exception as its cause. |
| B5 | CONC-001 | **Only `new Thread` and `extends Thread`.** The Java 21 thread builders are allowed. |
| B6 | STRUCT-007 | **Every top-level type counts** (a house convention, stated in the rationale). Nested types are fine. `package-info.java` is exempt. |
| B7 | DOC-001 | **Public and protected members of public types; `@Override` and enum constants exempt; only `/** */` counts.** `///` is a Java 23 feature and does not count. |
| B8 | NAME-004 | **UPPER_SNAKE_CASE only for a `static final` field of a primitive, boxed, `String` or a pinned list of immutable JDK types.** Another `static final` field may use either style. |
| B9 | IDIOM-009 | **One loop-to-stream shape first:** an empty list built by an enhanced `for` that only adds each mapped or filtered element. |
| B10 | STRUCT-009 | **The file's folder path ends with the package's folders** (any source root). |

## C. Raised by the draft

| # | Decision | Outcome |
| --- | --- | --- |
| C1 | The `test` kind | **A file that has test classes.** Fixtures and helpers declare themselves `library`. NAME-010 (a `Test` suffix) holds for every test file. |
| C2 | The JDK name | **As drafted:** imported by name from its package, written fully qualified, or from `java.lang` and not declared or imported otherwise. Known gap: a same-package class that shadows a `java.lang` name. |
| C3 | `var` | **No rule.** |
| C4 | CMT-004 | **`@SuppressWarnings` is banned with any value** (F5, no waivers). Cost accepted: an unavoidable generic cast needs a typed helper. See D15. |
| C5 | How findings are reported | **The defaults and the table of exceptions approved as written** (name token for declarations, first token for statements, code-point columns, once per fault). The text is in the standard, section "How findings are reported", with the rows for the dropped rules removed. |
| C6 | The numbers | **As drafted:** file 500 lines, method 40 lines, 5 parameters, nesting 3, 4 returns, 15 distinct method names, 10 instance fields, line length 100, complexity 8. (The LCOM4 limit went with CLS-003.) |
| C7 | Rules that do not apply to tests | **As drafted**, with the dropped rules removed: ERR-002, ERR-004, FUNC-006, IMM-001 to IMM-006, NUM-001, API-006, CONC-001, CONC-002, DOC-001, DOC-003, DOC-004, CLS-001, CLS-002, CLS-004, OPT-001 to OPT-005, IDIOM-008, IDIOM-009 (kinds A and L only). |
| C8 | Line terminators | **As the JLS does:** CR, LF and CR LF each end one line. |
| C9 | LAMBDA-002 | **Three shapes only** (`Type.m(x)`, `m(x)`, `new T(x)`). `x -> x.m()` is not judged, and neither is an overloaded name. |
| C10 | LAMBDA-003 | **Dropped (Jon).** Removed from the standard, the C7 list, the pinned lists and the position tables. |
| C11 | `module-info.java` and `package-info.java` | **`package-info.java` is exempt from STRUCT-007 and STRUCT-008. `module-info.java` is out of scope** (it fails STRUCT-001, as expected). |
| C12 | IDIOM-008 | **The narrow form** (a final, unannotated class whose accessors are named like its fields). |
| C13 | OPT-003 fix | **Names `Objects.requireNonNullElse(x, d)` first and `Optional.ofNullable(x).orElse(d)` second.** Jon: either is fine. |
| C14 | CLS-003 (LCOM4) | **Dropped (Jon).** See D3. |
| C15 | Four extra rules | **None added:** `System.out` in libraries, parameter reassignment, `@Override` on record accessors, double-brace initialisation. They are candidates for later. |
| C16 | Thin sources | **Sources added before approval.** The register has 55 entries. The rules now cite `checkstyle-cyclomatic-14.5.0`, `google-java-format-licence`, `jdk21-optional-summary`, `jdk21-objects`, `jls21-14-20-3`, `jdk21-java-util-stream`, `jdk21-sequencedset`, `jdk21-sequencedmap`, `house-python-kind` and `pep-263` in place of the older entries. Removing the old entries is the orchestrator's step. |
| C17 | Python carry-over rules | **Stay:** FUNC-005, FLOW-002 to FLOW-007, IDIOM-010, STRUCT-011, LAY-008 to LAY-011, NAME-009. |
| C18 | The formatter | **google-java-format is named** (see A6). |
| C19 | OPT-002 | **As drafted:** `@Override` and `@Nullable` methods exempt. See D8. |

## D. Raised by the proxy test

The proxy test (`java-standard-proxy-test.md`) ran 57 rules on 1,332 files, and the second run (`java-standard-proxy-test-2.md`) re-ran the 23 narrowed rules after Jon's decisions. Both read few hits per rule with rough detectors, so every verdict is a reading of thin evidence.

| # | Decision | Outcome |
| --- | --- | --- |
| D1 | LAY-005 (100 columns), STRUCT-010 (500 lines), IMP-004 (one unbroken import block) | **Kept as drafted.** 81, 11 and 53 per cent of the proxy files fail them, and a formatter run fixes all three. |
| D2 | OPT-004 | **Kept as drafted** (Jon chose to keep, against the recommendation to drop). The PROPOSED FOR DROP marker is removed. The second run read 9 hits, all short guards where a chain is longer and no clearer; the evidence is unchanged. |
| D3 | CLS-003 | **Dropped (Jon).** ID left as a gap. |
| D4 | LAMBDA-003 | **Dropped (Jon).** ID left as a gap. |
| D5 | LAMBDA-004 | **Dropped (Jon).** ID left as a gap. |
| D6 | CLS-004 list | **`Util`, `Utils`, `Helper`, `Helpers`, `Misc`.** `Manager` removed. The fix example now reads `OrderPricer`, not `OrderHelper`. |
| D7 | CLS-001 and CLS-002 | **Confirmed at 15 distinct method names and 10 instance fields; both tunable.** |
| D8 | OPT-001 and OPT-002 | **OPT-002 as drafted** (`@Override` and `@Nullable` exempt). Second run: 381 hits in 130 files. **OPT-001 now also exempts `@Override`**, as OPT-002 does (proxy-2 reading 2). |
| D9 | API-006 | **Kept as written;** reflective containers cannot conform. |
| D10 | DOC-001, DOC-003, DOC-004 | **DOC-001 kept as written** (every public constructor and accessor documented). **DOC-003 and DOC-004 limited to what DOC-001 covers;** `@Override` and `{@inheritDoc}` exempt. |
| D11 | TYPE-001 fix | **Names `SequencedSet` and `SequencedMap`** for ordered types. The register now has both pages. |
| D12 | NUM-001 | **Kept as narrowed, and narrowed again after the second run:** hexadecimal and binary literals, direct operands of the bit operators and `case` labels are exempt; table rows are not. About 1,176 hits in 194 files remain. Jon decides again if the count is still mostly noise. |
| D13 | ERR-001 | **A comment does not make an empty catch acceptable;** a `try` whose body is only `close()` is exempt. |
| D14 | API-001 | **As drafted:** `@Override` methods exempt, `StringBuffer` kept on the list; a forced `StringBuffer` passed to a JDK method is not exempt. |
| D15 | CMT-004 | **The ban on all values stands** (see C4). |
| D16 | IDIOM-001 | **Kept as a style rule** (arrow labels in every `switch`). |
| D17 | STRUCT-009 | **Approved untested;** test it when the checker exists. |

Other changes from the proxy-2 evidence, taken by Jon: IMM-005 also exempts a constructor assignment from a call whose name begins `copy`, `unmodifiable` or `immutable` (78 hits in 62 files remain); ERR-006 is widened to an assignment of `new` for a closeable type anywhere in the same method. Left as they were: CONC-001, API-001, OPT-002, OPT-004, STRUCT-007, NAME-004, TYPE-001, ERR-001, ERR-002, DOC-003, DOC-004, CLS-001, CLS-002 and CLS-004. STRUCT-008 and IDIOM-008 stay untested.

## E. Readings raised by the write-up (decided 22 December 2026)

Each was a place where the approved text did not settle a case. The recommendation is the drafter's. Jon's outcomes follow the table.

| # | Rule | Open question | Recommendation |
| --- | --- | --- | --- |
| E1 | CLS-002 | The text says "class". Does it judge an enum or a record? (A record's components are its instance fields.) | **Class declarations only, as written.** Counting record components would flag records the standard asks for elsewhere (IDIOM-008). |
| E2 | ERR-006, OPT-001, IMM-005 | Each names a category of JDK type, not a closed list ("input or output stream, reader, writer"; "one of their concrete types"; "a JDK collection"). | **Pin a list for each.** ERR-006: the `java.io` classes whose names end `InputStream`, `OutputStream`, `Reader` or `Writer`, plus `Scanner`, `Socket` and `ServerSocket`. OPT-001 and IMM-005: the interfaces named in OPT-001 plus the nine concrete types of IMM-004. |
| E3 | NUM-001 | Three edges: a literal in an array dimension (`new byte[13]`: 80 hits in 8 files), a literal in an interface field (implicitly `static final`), and a compound assignment (`x &= 0xFF`). | **Exempt an interface field** (it is `static final`) **and a compound bit assignment; judge an array dimension** (a name helps). Each is a one-clause change to the text. |
| E4 | Position of a finding | Rules with no row in the table, where the fault is part of a statement (FLOW-001, FLOW-005, NUM-001's literal), have the default "first token of the statement or expression". | **Read the default as the first token of the faulty part** (the unbraced body, the string literal's operand, the literal). Add the rows. |
| E5 | ERR-006 | Position when the variable is declared in one place and given `new` in another. The table says "the name token of the variable". | **The name token of the declaration.** Add that wording to the table row. |
| E6 | FUNC-001 | The Checkstyle page does not say how `case null, default ->` counts, or whether a lambda counts in its method; Jon's B1 settles the lambda. The page carries the 14.5.0 label with a publication date before that version's release date. | **Count `case null, default` as one `case` label** (it is the `case` token). Keep the name of the version. |
| E7 | Configuration keys | The names of the three tunable numbers. | **`max_file_lines`, `max_class_methods`, `max_class_fields`**, in the style of Bash's `max_file_lines`. |
| E8 | STRUCT-001 | The fix named a compiler command, which is an oracle in effect (A7). | **Done:** the fix says "a Java 21 compiler run on the file names the line", with no command. Jon may prefer a fix that names no compiler at all. |
| E9 | IMM-006 and OPT-001 | The research register names the ban on `Optional` fields and parameters "OPT-001". In the rule list it is IMM-006, and OPT-001 is the rule on `return null`. | **The house-reading wording is in IMM-006,** the rule that holds the ban. OPT-001 claims nothing the Oracle page does not say. |

### Outcomes of section E (Jon, 22 December 2026)

The table above is the question as the write-up put it, with the drafter's recommendation. Jon's answers are in `docs/flavour-builds/java-state.md` (lines E1 to E7) and are applied in the standard, `rules-approved.json` and the candidates file.

| # | Outcome |
| --- | --- |
| E1 | **CLS-002 judges class declarations only,** not enums, records, interfaces or annotation types. The coordinator corrected an earlier over-reading: Jon's E1 answer was about CLS-002 only, so **CLS-001 is restored** to "A class, enum or record has at most 15 distinct method names", with an interface or annotation type not judged. |
| E2 | **Lists pinned.** ERR-006: a JDK name from `java.io` that ends in `InputStream`, `OutputStream`, `Reader` or `Writer`, and `Scanner`, `Socket`, `ServerSocket`. OPT-001 and IMM-005: `Collection`, `List`, `Set`, `Map`, `Queue`, `Deque` and the nine concrete types of IMM-004. The `java.io` members are fixed by the ending, because no registered source lists that package. |
| E3 | **NUM-001 exempts a field of an interface and a compound bit assignment** (`&=`, `\|=`, `^=`, `<<=`, `>>=`, `>>>=`). **An array dimension is judged** (`new byte[13]`). |
| E4 | **FLOW-001, FLOW-005 and the NUM-001 literal are reported at the first token of the faulty part.** Rows added to the position table: the body with no braces; the string literal or text block operand; the literal. |
| E5 | **ERR-006 is reported at the name token of the variable's declaration;** the wording is in its row. |
| E6 | **`case null, default` counts as one `case` label (+1);** a plain `default` counts 0. In the FUNC-001 text and the complexity table. |
| E7 | **Tunable keys:** `max_file_lines` (STRUCT-010), `max_class_methods` (CLS-001), `max_class_fields` (CLS-002). Named in the standard's Thresholds. |
| E8 | **Accepted:** STRUCT-001's fix names no compiler command. |
| E9 | **Noted:** the ban on `Optional` fields and parameters is IMM-006. |

## F. Raised after the write-up

| # | Decision | Outcome |
| --- | --- | --- |
| F1 | CLS-001 scope | **CLS-001 judges a class, an enum or a record** (as first drafted); an interface or annotation type is not judged. Jon's E1 answer was about CLS-002 only. |
| F2 | JAV-NAME-011, a verb-first method name (Jon, 22 December 2026) | **Kept, narrowed, and added to the approved standard (108 rules).** Kinds A and L; reported at the method's name token, once per method. Proxy test 3 (`java-standard-proxy-test-3.md`) found 1,949 hits in 576 of 1,332 files on the first draft, about half of them plain nouns. Narrowing: the pinned verb list is extended with the verbs the test found and British spellings; `equals(Object)`, `hashCode()` and `toString()` are exempt with or without `@Override`; `builder()` and a method whose first word is `on` or `new` are exempt; nouns stay flagged. The rationale says plainly that it is a house rule that hardens the JLS 6.1 "should" into a "must", and that no source makes it mandatory. Cited: `jls21-6-1-naming`, `oracle-tutorial-defining-methods`, `google-java-style-naming`. The narrowed rule was re-run in proxy test 4 (see F3). |
| F3 | NAME-011 tidy-up after the final proxy test (Jon, 22 December 2026) | **Applied.** Proxy test 4 (`java-standard-proxy-test-4.md`) ran the final text and list: 1,411 hits in 404 of 1,332 files, down from 1,949 in 576, almost all nouns and other non-verbs. Jon decided three changes: the verbs `chat`, `embed`, `score`, `deserialize`, `moderate`, `access`, `guess` and `ingest` are added to the pinned list; a method declared in an annotation type (an `@interface` element, `String[] value()`) is exempt; `builder(...)` is exempt with any parameters. NAME-011 has been tested twice (before narrowing and on the final text); the tidy-up itself was not re-run. Rule count stays 108. |

No class-suffix rule was added (Jon). Camel case for methods, fields, parameters and locals is NAME-002 and NAME-003, and an UpperCamelCase class name is NAME-001.

## Not decided here

The PRD amendment text and the repository decision for Java (A1) are drafted as a separate stop. Nothing in the PRD has been edited.
