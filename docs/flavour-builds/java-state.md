# java: state

Where the build is now. Overwritten as it moves; the history is in java-journal.md.

**Phase:** S, the standard.
**Next action:** Jon decides the open items in `java/docs/design/java-standard-decisions.md` (A1 to A7, B1 to B10, C1 to C19, D1 to D17), one at a time. Then the drafter writes the approved standard and `rules-approved.json`; then the architect.
**Waiting on Jon:** the standard's open decisions. Four proposed drops (OPT-004, CLS-003, LAMBDA-003, LAMBDA-004) are his; 17 narrowed rules need a re-test after his answers.

## Readings
None yet.

## Jon's inputs to the researcher and standard-drafter (21 December 2026)
Baseline Java 21 (JDK 21.0.13.1 installed on this machine as the dev-only oracle). The checker stays standard-library Python.

- A. Complexity at most 8 per method, as Python (Repository decision 003).
- B. Interfaces over concrete types: a fixed list of JDK concrete collection types in fields, parameters and returns; same file only.
- C. Modern idioms: records, switch expressions, `instanceof` patterns, text blocks, method references; loop-to-stream only in narrow shapes.
- D. Functional interfaces: custom one-method interfaces that duplicate `java.util.function`; anonymous classes to lambdas; lambdas to method references.
- E. Single responsibility by proxies only (method count, field count, lines, lack of cohesion, names such as Manager and Util). Thresholds tunable. The rationale must not claim to prove single responsibility.
- Firm additions: exceptions (no empty catch, no catch of Throwable or Exception, no printStackTrace, no throws Exception, no bare RuntimeException without a cause); immutability and null (final fields, no public non-final fields, no mutable static state, no Optional as a field or parameter, no null returns for collections or Optional, unmodifiable returns); Optional where null is used (return null in a reference-returning method, null-check ternary with a default, null-check chains, `map.get` then a null check; Optional for return values only); banned legacy APIs (Vector, Hashtable, StringBuffer, Date, Calendar, finalize, System.exit outside main, Runtime.exec, setAccessible); method shape (maximum parameters, length and nesting depth, no boolean flag parameters, no magic numbers).
- Propose, then test with the proxy-tester: raw types; wildcard and unused imports; try-with-resources; `@Override` and `@FunctionalInterface`; naming, one top-level type per file, package matches path, Javadoc on public API, no commented-out code; enums and sealed types with pattern switch; basic concurrency (no raw Thread, no synchronized public method).
- The researcher starts from the Python and Bash rule families (complexity, size, naming, comments).

## Names (confirmed by Jon, 21 December 2026)
Name `java`, folder `java/`, package `javacheck`, rule prefix `JAV-`, suffix `.java`, plugin `java-standard`, tag prefix `java-v`, comment marker `// java-kind:`, interpreter `python3.12`.

## Agent models (Jon, 21 December 2026, commit f249620f)
Drafter and architect on sonnet high; parser builder and rule implementer on sonnet medium.

## Decisions taken (Jon, 21 December 2026)
- One Java 21 baseline; no Java 17 standard version.
- Real files approved: spring-petclinic, jsoup, langchain4j-core, Tomcat (`coyote` and `catalina`, commit b8eff30a) as proxy; Helidon webserver and gson held back. Downloaded under `.agent/real-files/`, 1,539 files in the manifest (proxy 1,332; held-back 207). Held-back files are not opened.

## Families in flight
None yet.

## Standard decisions taken (21 December 2026)
- A1: amend the PRD for Java. Wording: judges Java 21 source without preview features; later versions accepted only where the source uses no syntax newer than Java 21 (later syntax fails under the parse rule; adding it is a tool release).
- A2: three kinds (application, library, test) on line 1 as `// java-kind:`; licence comment goes below. Interface files are `library`. Drafter to say explicitly whether CLS-001 to CLS-003 apply to interfaces (text says "class") and that DOC-001 covers implicit public interface methods.
- A3: ASCII-only identifiers (house rule), NAME-008 stays.
- A4: lexer translates backslash-u XXXX per JLS 3.3; LAY-007 bans backslash-u escapes outside string and character literals (names, keywords, operators, comments).
- A5: Bash model; tunable numbers only CLS-001, CLS-002, CLS-003 (if it survives) and STRUCT-010; everything else fixed.
- A6: minimal layout rules; google-java-format named explicitly as the paired formatter (this also settles C18, subject to reading its licence file before approval).
- A7: NO dev oracle. The parser is judged by our own tests only; javac is never run, even in development. Consequence for the architect: the parser test strategy rests on JLS-derived tests, the corpus, and parsing the 1,539 real files (and later the held-back files) without a false parse failure. JDK 21 is not needed by the build.
- B1: Checkstyle default counting for FUNC-001 (lambdas counted in their method; a multi-constant case counts once; default does not). Jon: the standard must document the Checkstyle version it is built to. The source register pins the page by SHA-256 and date only, so the drafter must find and record the version (in FUNC-001 and the source entry).
- B2: TYPE-001 list = Checkstyle six plus ArrayList and LinkedList; ArrayDeque kept in IMM-004 only; Properties not listed.
- B3: API-001 legacy list = Vector, Hashtable, StringBuffer plus Stack and Dictionary; Enumeration not banned; LinkedList stays with TYPE-001.
- B4: ERR-005 narrow: only new RuntimeException thrown inside a catch without the caught exception as cause.
- B5: CONC-001 flags only new Thread and extends Thread; Java 21 thread builders allowed.
- B6: STRUCT-007 every top-level type counts (house convention); nested types fine; package-info.java exempt.
- B7: DOC-001 covers public/protected members of public types; @Override and enum constants exempt; only /** */ counts, /// does not (Java 23).
- B8: NAME-004 UPPER_SNAKE only for static final primitives, String and a pinned list of immutable JDK types; other static final fields may use either style.
- B9: IDIOM-009 one loop-to-stream shape first (empty list built by an enhanced for that only adds each mapped or filtered element).
- B10: STRUCT-009 the file folder path ends with the package folders (any source root).
- C1: a test file is one that has test classes; fixtures and helpers declare themselves library; NAME-010 (Test suffix) holds for every test file.
- C2: JDK name = imported by name from its package, written fully qualified, or from java.lang and not declared or imported otherwise; known gap: a same-package class shadowing a java.lang name.
- C3: no rule about var.
- C4 and D15: CMT-004 bans @SuppressWarnings with any value (F5, no waivers). Cost accepted: an unavoidable generic cast needs a typed helper.
- C5: "How findings are reported" defaults and its table of exceptions approved as written (name token for declarations, first token for statements, code-point columns, once per fault).
- C6: numbers as drafted: file 500 lines, method 40 lines, 5 parameters, nesting 3, 4 returns, 15 methods, 10 instance fields, LCOM4 at most 2 groups over 6+ methods, line length 100, complexity 8. D1 (100 columns, 500 lines, import block) still to be asked.
- C7: rules not applying to test files as drafted: ERR-002, ERR-004, FUNC-006, IMM-001 to IMM-006, NUM-001, API-006, CONC, DOC-001, DOC-003, DOC-004, CLS-001 to CLS-004, OPT, IDIOM-008, IDIOM-009, LAMBDA-003, LAMBDA-004 (A and L only).
- C8: line ends counted as the JLS does (CR, LF, CR LF each one).
- C9: LAMBDA-002 three shapes only (Type.m(x), m(x), new T(x)); x -> x.m() not judged; overloaded names not judged.
- C10 and D4: LAMBDA-003 dropped (Jon). Drafter removes it at write-up; remove it from the C7 test list.
- C11: package-info.java exempt from STRUCT-007 and STRUCT-008; module-info.java out of scope (fails STRUCT-001, expected).
- C12: IDIOM-008 narrow form (final unannotated class, accessors named like fields).
- C13: OPT-003 fix names both Objects.requireNonNullElse(x, d) (first) and Optional.ofNullable(x).orElse(d); Jon: either is fine.
- C14 and D3: CLS-003 (LCOM4) dropped (Jon). A5 tunables are now CLS-001, CLS-002 and STRUCT-010 only.
- C15: none of the four extra rules added (System.out in libraries, parameter reassignment, @Override on record accessors, double-brace initialisation); candidates for later.
- C16: add sources before approval: Objects (requireNonNullElse), try-with-resources JLS 14.20.3, java.util.stream, Sequenced interfaces, the java-kind convention, plus the Checkstyle version (B1) and the unread licences (google-java-format, PMD mix, Oracle docs terms). Researcher task after the decisions.
- C17: Python carry-over rules stay (FUNC-005, FLOW-002 to FLOW-007, IDIOM-010, STRUCT-011, LAY-008 to LAY-011, NAME-009).
- C19 and D8: OPT-002 as drafted (@Override and @Nullable methods exempt); OPT-001 as drafted. Re-run after the exemption to see the remaining count.
- D1: LAY-005 (100 columns), STRUCT-010 (500 lines) and IMP-004 (one unbroken import block) kept as drafted.
- D2: OPT-004 KEPT as drafted (Jon chose option 2 against the recommendation to drop). Remove the PROPOSED FOR DROP marker at write-up.
- D5: LAMBDA-004 dropped (Jon).
- D6: CLS-004 list = Util, Utils, Helper, Helpers, Misc (Manager removed).
- D7: CLS-001 (15 distinct method names, as narrowed) and CLS-002 (10 instance fields) confirmed; both tunable.
- D9: API-006 (setAccessible) kept as written; reflective containers cannot conform.
- D10: DOC-001 kept as written (every public constructor and accessor documented); DOC-003 and DOC-004 narrowed to what DOC-001 covers, @Override and {@inheritDoc} exempt.
- D11: TYPE-001 fix names SequencedSet and SequencedMap for ordered types (source to be added, C16).
- D12: NUM-001 kept as narrowed; proxy-tester re-runs it, and Jon decides again if the count is still mostly noise.
- D13: ERR-001 a comment does not make an empty catch acceptable; a try whose body is only close() is exempt.
- D14: API-001 as drafted: @Override methods exempt, StringBuffer kept on the list; a forced StringBuffer passed to a JDK method is not exempt.
- D16: IDIOM-001 kept as a style rule (arrow labels in every switch).
- D17: STRUCT-009 approved untested; test when the checker exists.
- ALL standard decisions taken (A1-A7, B1-B10, C1-C19, D1-D17). Net changes to the draft: drop LAMBDA-003, LAMBDA-004, CLS-003; keep OPT-004; remove Manager from CLS-004; OPT-003 fix names both forms; add sources (C16); no dev oracle.
- Next: researcher adds the missing sources and reads the unread licences; proxy-tester re-runs the narrowed rules; then drafter writes the approved standard, rules-approved.json and "How findings are reported"; PRD amendment (A1) drafted as a separate stop.
- FUNC-001 (Jon, after research-3): spell out the full count in the rule text and name Checkstyle 14.5.0. Tokens: while, do, for, if, switch (+1 itself), each case, catch, ?:, &&, ||, when; default 0; lambdas in their method; a multi-constant case once. Correction to the B1 explanation: switch itself counts +1.
- Licence verdicts (research-3, for the drafter): google-java-format Apache 2.0 (diff script NCSA), clears A6/C18; PMD rule docs state no licence, so name and summarise, never quote; Oracle docs and JLS: link and summarise, never quote. Drafter cites the new source ids (checkstyle-cyclomatic-14.5.0, google-java-format-licence, pmd-licence-file), not the old ones.
- Research-4: jdk21-optional-summary added (55 sources). Drafter must re-cite OPT-001 to OPT-005 to it; then orchestrator removes old jdk21-optional entry and file. OPT-001 rationale must say the page gives only the return-type intent; the ban on fields and parameters is the house reading, not Oracle forbidding it.
- Proxy-2 / NUM-001: narrowed again: exempt hex and binary literals, bit operands and case labels (not table rows). 1,176 hits in 194 files remain.
- Proxy-2 / OPT-001: @Override methods exempt, as in OPT-002 (13 hits in 7 files).
- Proxy-2 / IMM-005: also exempt a constructor assignment from a call named copy*, unmodifiable* or immutable* (78 hits in 62 files).
- Proxy-2 / ERR-006: widened to an assignment of new for a closeable type anywhere in the same method (older open-and-close-in-finally pattern).
- Proxy-2 left as is: CONC-001 (ThreadFactory lambda), API-001 (D14), OPT-002 (D8), OPT-004 (D2), STRUCT-007, NAME-004, TYPE-001, ERR-001, ERR-002, DOC-003, DOC-004, CLS-001, CLS-002, CLS-004 kept. STRUCT-008 untested (needs file name), IDIOM-008 untested in effect.
- Next: drafter writes the approved standard (stage: write up an approved standard).
- Writeup done (107 rules). Open E-points from the drafter, to put to Jon one at a time: E1 CLS-002 class only; E2 pin lists for ERR-006, OPT-001, IMM-005; E3 NUM-001 edges; E4 positions FLOW-001, FLOW-005, NUM-001 literal; E5 ERR-006 position; E6 case null, default; E7 config key names. Informational: STRUCT-001 fix no longer names a compiler command; the ban on Optional fields and parameters is IMM-006 (my brief said OPT-001). Then: remove old register entries jdk21-optional, checkstyle-cyclomatic, google-java-format-readme, pmd-licence; draft PRD amendment; Jon reads the standard.
- E1: CLS-001 and CLS-002 judge class declarations only (not enums, records or interfaces), as written.
- E2: pin lists in the standard now. ERR-006: java.io classes ending InputStream, OutputStream, Reader or Writer, plus Scanner, Socket, ServerSocket. OPT-001 and IMM-005: the collection interfaces named in OPT-001 plus the nine concrete types of IMM-004. Drafter amendment needed.
- E3: NUM-001 exempts an interface field and a compound bit assignment; an array dimension is judged.
- E4: FLOW-001, FLOW-005 and the NUM-001 literal are reported at the first token of the faulty part; rows added to the table. Drafter amendment needed.
- E5: ERR-006 is reported at the name token of the variable declaration.
- E6: FUNC-001 counts case null, default as one case label (+1); plain default counts nothing.
- E7: tunable names max_file_lines (STRUCT-010), max_class_methods (CLS-001), max_class_fields (CLS-002).
- Jon (22 Dec): add a candidate NAME-011, a verb-first method name rule (pinned verb list; exemptions for record accessors, fluent builders, @Override, test methods), to be drafted and proxy-tested before Jon decides. No class-suffix rule. camelCase for methods, fields, parameters and locals is already NAME-002 and NAME-003; class names UpperCamelCase is NAME-001.
- CLS-001 scope: my state line for E1 wrongly extended Jon's CLS-002 answer to CLS-001. Question to Jon: does CLS-001 judge enums and records? Pending.
- CLS-001 (Jon): judges class, enum and record (as first drafted); interfaces and annotation types not judged. CLS-002 stays classes only. Drafter must restore CLS-001 text.
- CLS-001 restored. NAME-011 drafted in candidates only (verb list in its reason, about 230 words; *Builder types exempt; kinds A and L). Proxy test of NAME-011 running; then Jon decides keep, narrow or drop, the verb list, and the source question (researcher look vs house convention).
- Proxy-3 NAME-011: 1,949 hits in 576 of 1,332 files (petclinic 5, jsoup 562, langchain4j 772, tomcat 610). About half plain nouns (name(), value(), fluent setters), 16 to 21 per cent verbs missing from the list, 13 per cent idioms (builder(), on*, new*). Recommendation: narrow (extend verb list, exempt equals/hashCode/toString signatures and the idioms, keep flagging nouns). Awaiting Jon.
- NAME-011 (Jon): keep, narrowed: extend the verb list with the verbs found (incl. British spellings), exempt equals/hashCode/toString signatures with or without @Override, exempt builder(), on* and new*; nouns still flagged. Goes into the approved standard (108 rules) after the source question.
- NAME-011 source (Jon): researcher looks for a published source for verb-first method names before the drafter finalises it.
- NAME-011 (Jon): house "must" hardening the JLS 6.1 "should"; rationale says so; cites jls21-6-1-naming (main) and oracle-tutorial-defining-methods; claims no source makes it mandatory. oracle-code-conventions-naming (unread, 403) to be removed from the register.
- NAME-011 now in the approved standard (108 rules), verb list about 450 words (drafter added everyday verbs on its own judgement, listed in its report, for Jon to see). Register cleaned: removed jdk21-optional, checkstyle-cyclomatic, google-java-format-readme, pmd-licence, oracle-code-conventions-naming (54 sources). Narrowed NAME-011 not re-run.
- Jon: re-run NAME-011 on the final list (proxy-4) before approving the standard.
- Proxy-4 NAME-011 on the final list: 1,411 hits in 404 of 1,332 files (petclinic 3, jsoup 490, langchain4j 513, tomcat 405); about 10 per cent of hits are verbs still missing (chat 26, embed 8, score 8, deserialize 7, moderate 6, access 5, guess 5, ingest 5: 70 hits); 0.5 per cent wrongly flagged idioms (builder(...) with parameters 4, annotation value() 3). Of 40 hits read, 15 per cent acceptable. Recommendation keep.
- NAME-011 tidy (Jon): add verbs chat, embed, score, deserialize, moderate, access, guess, ingest; exempt annotation-type elements and builder(...) with any parameters. Drafter amendment needed.
- NAME-011 tidy applied (writeup-5). Standard: 108 rules, version 1, java/docs/java-standard.md. Next: Jon approves the written standard; then the PRD amendment is drafted as a separate stop.
- Jon (22 Dec): APPROVED the written standard (version 1, 108 rules) after reading it; the first checker release is to be 0.1.0 (Markdown pattern: checker 0.x, standard version an integer). Next: PRD amendment drafted as a separate stop; then the architect.
- PRD amendment draft written: java/docs/design/prd-amendment-draft.md (v1.9; repository decision number is 010, the next free; date 22 December 2026 on approval). PRD already names Java in sections 1 and 8 (six binaries incl. Java), so no change to counts. Awaiting Jon: approve Part A and the decision; A15 (widen AC23, AC24 to Java).
- Jon (22 Dec): APPROVED the PRD amendment (v1.9) and widened AC23 and AC24 to the Java checker. Applied to docs/prd-deterministic-standards-checker.md; new docs/decisions/010-java-flavour.md. Both pass the Markdown checker. Next: the architect (design, test strategy, corpus plan, delivery plan).
- Architect done (java-design): solution design, test strategy, corpus plan (182 corpus files + 6 comfort), delivery plan (81 tasks, plan_lint passes), 13 Java decisions in java/docs/decisions/. Stops for Jon: (1) design, test strategy and delivery plan; (2) corpus plan separately. Open reading: PRD s11 says raw-text rules run on an unparseable file, STRUCT-001 says alone; Repository decision 010 wording to correct after Jon decides.
- Q69 (Jon): a file that does not parse is judged by STRUCT-001 alone, matching Python and the standard (design decision 005 stands). Repository decision 010 wording corrected; PRD section 11 left unchanged, as for Python.
- Q70 (Jon): a file that is not valid UTF-8 is judged by LAY-001 and LAY-002 only, on the bytes; no STRUCT-001 (design decision 005 table stands).
- Q71 (Jon): newer or preview syntax fails STRUCT-002 only. Drafter to fix the preamble sentence in java-standard.md ("STRUCT-001 and STRUCT-002") at the next amendment; wording only.
- Q72 (Jon): parser nesting limit 100; deeper fails STRUCT-001 (design decision 008).
- Q73 (Jon): thresholds via --config FILE of "name = integer" lines (Bash model); values in force shown in the verdict header (design decision 010).
- Q74 (Jon): the lexer accepts any code point from U+0080 up in an identifier; NAME-008 reports it (design decision 013).
- Q75 (Jon): the kind line is exact: "// java-kind: <word>", nothing after the word, trailing space invalid, BOM stripped, CR LF tolerated (design decision 002).
- Q76 (Jon): the six comfort files are authored whole files by the corpus author; the standard gets no examples.
- Q77 (Jon): STRUCT-008 and STRUCT-009 samples use a paths.json sidecar; byte-exact samples use bytes.json and make py-bytes (design decision 011).
- Q78 (Jon): a rule that raises ends the run with exit 3 and no report (design decision 004). Note: my claim that Python does the same was not checked; Bash reports incomplete (Bash decision 028).
- Q79 (Jon): the checker's own Python is checked with the Python checker at acceptance (A-5) and in py-release, not as a suite test (design decision 012).
- Q80 (Jon): py-real attaches a kind to a real file: application if the text has "static void main(", test if a path folder is named test or tests, otherwise library (development tool only, A-6).
- All eleven architect readings answered. Next: Jon approves design, test strategy, delivery plan (stop 1), then the corpus plan (stop 2). Drafter to fix the standard preamble (Q71) at some point; architect to reflect Q69-Q80 outcomes (already its recommendations; no change except Q71 wording).
- Stop 1 (Jon, 22 Dec): APPROVED the solution design, test strategy and delivery plan (81 tasks). Next: stop 2, the corpus plan.
- Stop 2 (Jon, 22 Dec): AGREED the corpus plan, 188 whole files (182 corpus + 6 comfort). Next: drafter fixes the standard preamble (Q71), then phase 0 scaffolder.
- Standard preamble fixed (Q71): newer syntax fails STRUCT-002 only; version history note added.
- T0-1 done (scaffold; gates architecture, build, test pass; 56 skeleton tests). Manual for Jon later: add java-v* to the GitHub rule "Release tags are fixed". Later docs task: README.md, CLAUDE.md, SECURITY.md, CITATION.cff, .gitleaksignore, docs/releasing.md, docs/new-flavour-guide.md, tools/README.md, tools/complexity.py folder list, tools/test_complexity.py, tools/test_drift.py, tools/vendor_covtrace.py, tools/refactor_*.py name the other flavours.
- Phase 0 done (T0-1 to T0-6), committed 3cdab283. Next: phase 1 parser (P-1 first), facts (F-1, F-3) and core (C-2, C-8) as dependencies allow. Jon (22 Dec): carry on through phase 1 and as far as the control gates allow.
- Q82 (Jon, 23 December 2026): LAY-006 control characters are C0 (U+0000 to U+001F), DEL (U+007F) and C1 (U+0080 to U+009F), other than LF, CR and tab. P-1 `decode` already does this. The lexer (P-3) must decide how C1 characters reach identifiers (decision 013: code points from U+0080 up are identifier characters, NAME-008 reports them).
- Q83 (Jon, 23 December 2026): a --config value must be a whole number of at least 1; 0 is refused. Decision 010 reworded.
- Q84 (Jon, 23 December 2026): a C1 character (U+0080 to U+009F) outside a comment or literal is the parse error control (STRUCT-001 alone). Decision 013 reworded to U+00A0.
- Q85 (Jon, 23 December 2026): the 64-character literal limit (STRUCT-001) applies to numeric literals only.
- Q86 (Jon): a form feed is white space in the lexer; LAY-006 still reports it. Other C0, DEL and C1 characters outside comments and literals are the parse error control.
- Q87 (Jon): NAME-002, one or more underscores separate parts of a test name; a leading or trailing underscore fails.
- Q88 (Jon): NAME-011 first word ends only at an ASCII capital or digit.
- Q89 (Jon): NAME-009 single letter is ASCII a-z or A-Z only.
- Q90 (Jon, 23 December 2026): IDIOM-002 and IDIOM-003 colon switches are strict: an assigning arm needs a final unlabelled break unless it is the last arm; an empty (fall-through) arm or a return or throw arm with break is not uniform. As built in F-10.
- Q91 (Jon): CLS-001 accessor is get, is or set followed by an ASCII capital or digit and more text.
- Q92 (Jon): FUNC-004 counts a switch statement as a nesting level, not a switch expression.
- Q93 (Jon): the parser reads 100 levels and refuses the 101st; decision 008 reworded.
- Q94 (Jon, 23 December 2026): LAY-005 also exempts a comment line whose only other content is its marker (//, * or /**) and one URL. Rule text amended (standard-drafter, Stage: amend); F-7 is_only_url then to follow the new text.
- Q94 follow-up: the LAY-005 amendment is applied (commit 1539ae0a) and F-7 follows it. Still to do at the LAY family: a golden sample for the new exemption, and a decision record.
- Q95 (Jon, 23 December 2026): for DOC-005 a package declaration is a declaration, so a Javadoc comment directly before it (package-info.java) is attached and passes. DOC-005 wording may need one added phrase; the DOC family's clause author and the drafter to be told.
- Q96 (Jon, 23 December 2026): DOC-003 allows @param <T> tags for type parameters and does not count them among the value parameters. DOC-003 text to be amended.
- Q97 (Jon, 23 December 2026): a switch counts as two nesting levels (switch and case body); 50 nested switches pass, the 51st is refused. Decision 008 reworded. Frame cost of P-8 and P-9 constructs still to be checked at P-9.
- Q98 (Jon, 23 December 2026, read as yes, the recommendation): DOC-002 counts an inline tag such as {@inheritDoc} as a non-empty first sentence. DOC-002 text to be amended.
- Q99 (Jon, read as yes): an anonymous class body counts as three nesting levels; P-10 also turns RecursionError into the nesting error. Decision 008 reworded.
- Q100 (Jon, yes): an underscore ends the first word of a method name for NAME-011 (so calculate_total has first word calculate). NAME-011 text and javacheck/names.py first_word to be amended; this widens Q88.
- K-1 to K-8 done: corpus complete, 182 whole files, corpus_lint passes.
- P-13 (23 December 2026): make py-real on the 1,332 proxy files: 1,332 parsed, 0 failed, 0 skipped, in 4 seconds. The held-back files were not touched.
- Q101 (Jon, 23 December 2026): the nesting limit is 64 (65th level refused), with a switch at two levels and an anonymous class body at three; margin checked with the caller 300 frames deep on 3.12, 3.13, 3.14. Decision 008 rewritten.
- Q102 (Jon): DOC-005 declarations are package, type (also local), method, constructor, compact constructor, field and enum constant; a Javadoc before an initialiser, import, parameter, record component or local variable is dangling. As built in F-8.
- Open for Jon: STRUCT-002 position per form (built as the fault's own token; recommend keep); a syntax error plus a newer form is reported as newer (recommend keep); F-8 Javadoc attach (last Javadoc attaches, earlier ones dangle) and first sentence (ends at a period then blank, or the first block tag; recommend keep both).
- Phase 1 (parser, facts) done 23 December 2026: P-1 to P-13, F-1 to F-10, C-1 to C-5, C-8, K-1 to K-8. Running or next: C-6, C-7, then the rule families. P-11 left the parser lenient on an explicit constructor call that is not a whole statement and on any modifier on a constructor (no rule reads them; for Jon only if he wants a compile-style refusal). The 1,332 proxy files still parse.
- Q103 (Jon): STRUCT-002 bans only a top-level primitive type pattern or type test (instanceof int i, case int i ->, x instanceof int); a primitive component of a record pattern is allowed.
- Q104 (Jon): for switch, STRUCT-002 bans only a case int i -> label, not a primitive selector type.
- Q105 (Jon): STRUCT-002 bans a compact source file only in the sense of a top-level method or field outside any type; an interface, enum, record or annotation file is fine.
- Q106 (Jon): STRUCT-002 positions: _ at the _ token; string template at the processor token; import module at the import keyword; primitive type pattern at the primitive type token; a statement before super/this at the first token of each misplaced statement, once per statement; compact source file at the name token of the first top-level method or field. The standard's position table gets a STRUCT-002 row.
- Phase R started: R-1 (STRUCT-001 to 003) clauses written (56 samples), withheld STRUCT-002 clauses being added; not yet frozen.
- Q107 (Jon, 23 December 2026): a BOM before the kind line is absent for STRUCT-003; LAY-001 reports it.
- R-1 (STRUCT-001 to 003) frozen: manifest .agent/freeze/STRUCT-A.json, SHA-256 655e5868ceb7553b173eb5011ddb7af02b8bc9e9c40815bac7f5efa13f7ec70a, 324 files, commit 313632aa. Clauses 20, 35, 26. Rule implementer next.
- Q108 (Jon, 23 December 2026): STRUCT-004 judges main by modifiers, return type and parameter type only (parameter name, final, throws and String args[] do not matter); only the top-level type's own methods count for STRUCT-004 (a nested main is ignored); each main after the first is a finding and a wrong signature on any main is a finding of its own (once per fault); STRUCT-005 fails any method named main anywhere in the file, nested types included.
- Q109 (Jon): STRUCT-007: a file with no top-level type, other than package-info.java, fails at line 1, column 1; with three or more top-level types each type after the first is a finding at its name token.
- Q110 (Jon): STRUCT-011: one finding for each overload not next to the one before it, at its name token; any other member (field, nested type, constructor, initialiser) between overloads separates them and constructors are not overloads that must be together; the rule applies to the body of any type (class, interface, enum, record).
- Q111 (Jon, 23 December 2026): STRUCT-008 does not judge a file with no top-level type and compares the first top-level type only; STRUCT-009 compares directory names as whole names, case-sensitively, anchored at the end of the path. The standard's STRUCT-008 and STRUCT-009 texts to be clarified by the drafter (after the STRUCT-004/005/007/011 amendment).
- R-3 (STRUCT-008 to 010) frozen: manifest .agent/freeze/STRUCT-C.json, SHA-256 6d9b430914d65cb67a38c4e58c80015e2e3ad3af30a2be08eb269fa4ab6b6df1, 260 files, commit 510cacad. Clauses 15, 14, 7. The standard's STRUCT-004/005/007/011 texts amended for Q108 to Q110 (drafter); four follow-on readings put to Jon (STRUCT-004 no-main position, count of a wrong later main, extra modifiers, anonymous and local classes for STRUCT-011).
- Q112 (Jon, 23 Dec, agree all 4): STRUCT-004 no-main finding at the first top-level type's name token (1:1 if no type); a later main that is also wrong gives two findings at the same token; final, synchronized, strictfp and annotations on main are allowed; STRUCT-011 also judges anonymous and local class bodies. Clause author sent back to add samples.
- Additions wanted by Jon (23 Dec), not yet drafted; the standard-drafter amends version 1 after the current families are merged, and Jon approves the wording before any clause work: (1) new family ANN, ANN-001 to ANN-004 (own-line placement before modifiers for type, method, constructor and field annotations; no () on a marker annotation; short form for a single element; name = value in declared order for several, no braces for one array element); (2) four more rules: empty statement, switch statement over an enum or string without default, modifier order (JLS), assignment inside a condition. CORRECTION: == on a string literal and array style were also approved but already exist as FLOW-005 and TYPE-004, so they are not added. Not wanted: a missing-import rule. Total would be 116 rules in 19 families.
- Jon (23 Dec): add the six missing rules (unused private member, empty block other than catch, equals without hashCode, System.out and System.err in library code, security basics: hard-coded secret, weak hash, Random for tokens, ObjectInputStream; SQL built by concatenation). On NAME-011 (Q113, options B and C): (B) narrow it: a method with no parameters that returns a value is not judged; only void methods and methods with parameters are; (C) a new rule: a boolean-returning method starts with is, has, can or should (prefix list to be settled with Jon when the drafter reports). Total would be 123 rules in 19 families. NAME-011's amendment must be made before the R-7 clause author starts; the drafter amends all of these together after the current families are merged, except NAME-011 and the boolean rule, which come first.
- Q114 (Jon, 23 Dec): IMP-004 reversed: static imports come AFTER the other imports (two blocks: all other imports, then all static imports; one blank line between, none inside a block; each block in ASCII order). The drafter amends IMP-004 and its position row with the other amendments. Ripple: 11 corpus, comfort and golden files hold static imports in the old order (9 under java/corpus, OrderPricerTest in comfort, STRUCT-002 pass/import_look_alikes); the corpus author and the owner of the STRUCT-002 samples must reorder them. STRUCT-002/import_look_alikes is frozen (STRUCT-A), so editing it is a re-freeze that needs Jon's approval, unless the sample holds only one kind of import.
- STRUCT-A re-frozen with Jon's approval (23 Dec, Q114): pass/import_look_alikes.java reordered (static import last). New manifest .agent/freeze/STRUCT-A.json, SHA-256 fbcbaa88b066348d87b4605b4319ded262e76906ff8fac7b980da38009fc6ea1 (it lists 337 files; the first freeze recorded 324, not yet explained). The R-1 verifier must use this SHA. Harness fix: tests/test_golden.py judged_path now looks a sample up by its name without the suffix, as decision 011 says. STRUCT-B frozen: .agent/freeze/STRUCT-B.json, SHA-256 8fe4733b1abeb4e0b346ffe7e785a2d746759d7eac9366a4178e7bb136e9c879 (commit d5c5043b).
- Q115 (Jon, 23 Dec): dependency injection and interface-dependence: only DI-002 is added (a field, parameter or return type is not named ending in Impl; it works with or without DI). Dropped: field injection ban, getInstance ban, new of a collaborator ban; Jon wants flexibility not to use DI, and whether a type is an interface cannot be known from one file. Open: extending TYPE-001's list with File streams, ArrayDeque and PriorityQueue (Jon has not answered). Total with every addition recorded: 124 rules in 19 families (DI-002 to sit in the TYPE family or its own; the drafter proposes).
- Q116 (Jon, 23 Dec): add every area from the last list; a large rule set is fine because Java has a lot of syntax. For the drafter to draft as rules, one per fault and each proposed with its text, rationale, fix, position row and kinds: portability (toLowerCase and toUpperCase take a Locale; getBytes, new String(bytes) and new FileReader name a charset); deprecated boxing constructors (new Integer, Long, Boolean, Double and the like); == or != between two boxed types; tests (@Disabled carries a reason, no Thread.sleep in a test, a test method has an assertion); concurrency (no Thread.sleep outside tests, SimpleDateFormat is not a static field, wait() only in a loop); strings (no += on a string in a loop, String.format with a constant format not built by concatenation); serialVersionUID in a Serializable class (same-file implements only); Javadoc (no @author, @throws for a declared checked exception); streams (a chain over a set number of calls, a lambda nested in a lambda; a new threshold, which Jon must approve when drafted). Rule count and IDs come from the drafter. Jon sees each rule's wording before clause work starts.
- Q117 (Jon, 23 Dec, yes to all seven): LAY-001 is judged on the raw bytes (a byte order mark or invalid UTF-8 gives one finding at 1:1, whether or not the file parses); LAY-004 white space is space, tab or form feed, not NBSP; LAY-004 passes an empty file; LAY-004 treats a final CR LF as a final newline (LAY-002 reports the CR); a doubled final newline is reported at the empty last line, column 1; LAY-005 counts only http:// and https:// as URLs, text-block delimiter lines are judged and only the content lines between them are exempt; LAY-006 control characters are category Cc (C0, DEL, C1), not format characters, reported once per fault at its own column. The drafter amends LAY-001, 004, 005 and 006 text and positions with the other amendments.
- Freeze problem found by the R-1 verifier (23 Dec): a manifest covers the whole of java/tools, test_golden.py and the agent tools, so a worktree branched earlier fails the freeze check. Fix: save all three manifests (STRUCT-A, B, C) again from one clean commit once R-4's clauses are committed, sync the harness into each worktree and verify again. No sample changes.
- Q118 (Jon, 23 Dec, yes): a file with a newer form and another syntax error is not parsed (STRUCT-001 only); STRUCT-002 stays silent, as the frozen sample pass/not_parsed.java requires.
- Q119 (Jon, 23 Dec, yes to both): (1) the R-1 parser change stands (Parsed.newer_reports, Refusal.reports, newer.find_all_in_tokens, newer.as_java21); decision 005 is reworded by the standard-drafter to say each newer form is reported at its own position, as the standard's position table says; (2) four known gaps stay, with no sample: a file refused on the spot (statement before super, import module, compact source) with a later syntax error is still classed newer; two kinds of grammar-refused form report only the first kind; a second string template is not reported (the lexer stops at the first); g(_) as a call argument is classed not parsed.
- Q120 (Jon, 23 Dec, agree): STRUCT-011 also judges the body of an enum constant like an anonymous class body; STRUCT-B is re-frozen with the new samples (Jon approved the re-freeze). The drafter amends the STRUCT-011 text. R-2's implementer reported (worktree .claude/worktrees/agent-a05047f15f1649e40): STRUCT-004, 005, 006, 011 pass; STRUCT-007 passes under tests.test_golden but not under golden_one, which does not apply paths.json (verifiers use tests.test_golden for samples listed in paths.json). Two top-level types and no main: the first type is judged (Q112 a).
- Manifests re-saved together at commit 9a900ea1 (23 Dec), after Q114 to Q120: STRUCT-A 348a00de47e6dcb219feed5d5fce9cc4ad14f6d09fb045be2ea8084be75e197a; STRUCT-B 4fcdeebac66cb8f4229f119b91d6aa0854a2bf2fae02cb1e391dbfe7c024e84b (includes the enum-constant-body samples); STRUCT-C 1199640e87759071aca1e6f735763552a78ac990b954c2ca961d70df45d4225a; LAY-A (LAY-001 to 006, R-4) c377c0e76a9b2fe09e833a77dc9ca68d86f3b7c16d8a00280e551f9f897bc745. These replace the earlier SHA-256 values recorded for STRUCT-A, B and C. R-4's implementer is not started; R-4 clauses committed at 11d16272.
- Q121 (Jon, 23 Dec, yes): LAY-004 reports three or more final newlines at the last empty line (line 8 for }\n\n\n); LAY-001 judges every file, LAY-002 parsed files and files not valid UTF-8, LAY-003 to LAY-006 parsed files only (decision 005 and Q70).
- Q122 (Jon, 23 Dec, yes to all seven): LAY-011 reports the later modifier that follows one that belongs after it (static in final static; public in static public), one finding per declaration, annotations ignored; LAY-008 reports a line with several offending statements once, at the first offender; } else {, } catch (...) { and } finally { pass; only statements in a method, constructor, initialiser or lambda body count (fields and members do not); in an arrow case with a block body only the body as a whole is exempt; LAY-009 int a, b, c; gives one finding at b.
- R-5 (LAY-007 to 011) frozen: manifest .agent/freeze/LAY-B.json, SHA-256 52a5f0306397ff25f4b16abb0d3fe4d54e27d9af2fd17ba2dfca7ac9c235b2a5, commit 9a698cb3.
- Q123 (Jon, 23 Dec, yes to all seven): NAME-006 one finding per package declaration, at the first token of the name; NAME-005 uses NAME-004's pattern [A-Z][A-Z0-9]*(_[A-Z0-9]+)*; NAME-002 "in a test" means a file of kind test, a run of underscores separates parts and each part matches [a-z][a-zA-Z0-9]*; NAME-003 still judges a static final field (lowerCamelCase or UPPER_SNAKE_CASE); a field of an interface or annotation type counts as static final for NAME-003 and NAME-004; NAME-004's listed types count only as JDK names. The drafter amends the NAME-005 and NAME-006 position rows and the NAME-005 text with the other amendments.
- Q124 (Jon, 23 Dec, yes to all three): NAME-002 judges an annotation-type element as a method; NAME-004 does not judge an array of a primitive; NAME-003 judges the variable of an enhanced for as a local variable. R-6 (NAME-001 to 006) frozen: manifest .agent/freeze/NAME-A.json, SHA-256 d77e775b5b8fbf458b51a5c802d69bcb1361d08eb201b072d1959d07460d0f26, commit 4acd0edc. NAME-007 to 011 (R-7) wait for the NAME-011 amendment (Q113) and depend on R-6's module.
- Q125 (Jon, 23 Dec, yes): the missing mutation test on STRUCT-009 is accepted. golden_one and mutate do not apply paths.json, so the samples of STRUCT-007, 008 and 009 that are listed in paths.json are checked through tests.test_golden only, and STRUCT-009 has no mutation evidence. Fixing the shared tool would invalidate every freeze manifest. Verifier results so far (23 Dec): R-1 (STRUCT-A) and R-3 (STRUCT-C) pass every step except the branch gate, whose output a verifier cannot read (it runs more than 180 seconds); the orchestrator runs the branch gate and checks only the family's own modules. STRUCT-002 has no mutation evidence either (its logic is in newer.py and parse.py). newer.find_in_tokens is used only by a test: the hardener removes it.
- Q126, Q127, Q128 (Jon, 23 Dec, yes to all three, with the re-freezes): LAY-A gets three samples (LAY-004 fail x\n\n and x\r\n\n; LAY-006 pass with U+00A0 in a comment); LAY-B gets samples for the ten uncovered LAY-007 and LAY-008 cases the R-5 verifier found, including a nested body judged once; NAME-A gets clauses and samples for a try-with-resources variable (judged as a local variable by NAME-003; a resource naming an existing variable is skipped), a constant with exactly static and final that passes NAME-003, and a two-part type such as Other.String that NAME-004 does not judge. The drafter names resource variables in the NAME-003 text. Verifier results: R-5 (LAY-B) passes with survivors; R-4 (LAY-A) passes with four missing-sample survivors; R-6 (NAME-A) fails on the uncovered resource branch. The three families are merged only after their re-freeze and a new verifier run.
- Re-frozen after Q126 to Q128 at commit f19e4788 (23 Dec): LAY-A 1461ab62f9c834e2f975da3281f73f7f5a25266c9e11bfbc1f8cecdb201e60a9; LAY-B 302efc5895a7982fd0230d02b83f7662d3c268425358fa30c1767513676b2922; NAME-A 8a27ea5a99b9940f3a6754d98dd9fe34b056d3d29aec75e8700ccb8de520d28e. The earlier manifests of STRUCT-A, B and C stay valid for their own worktrees but no longer match the shared harness files in main (lay_004.py, lay_006.py and later clause files changed): when the families are all merged, re-save or retire them.
- Q129 (Jon, 23 Dec, yes): STRUCT-B gets four STRUCT-004 samples (fail: main(int[] args), main(Object[] args), main(String<Integer>[] args); pass: main(java.lang.String[] args)) and is re-frozen; the drafter states in the STRUCT-004 text that a fully qualified java.lang.String is accepted. Merged so far on build/java (23 Dec): R-1, R-3, R-4, R-5, R-6 (23 rules in data/rules.json). R-2 verified (pass) except these samples. Accepted survivors: LAY-004 boundary (exactly three line starts and a doubled final newline), LAY-007 last-character escape and LAY-011 repeated modifier on a local class, NAME-004 import of the form None.X, STRUCT-011 redundant TypeDecl branch, STRUCT-007 and STRUCT-009 mutation (Q125).
- R-2 (STRUCT-004 to 007, 011) merged after Q129: STRUCT-B re-frozen with the four extra samples, SHA-256 b938262c69ad1d9862f927ffa52adf059b31aa881059f3fc3e6cf56ef45a935b; the code was unchanged and mutation on STRUCT-004 now gives 37 breaks and no survivors. 28 rules registered.

## Q130 to Q132 (Jon, 23 Dec: "yes to Q130, Q131 and Q132")

- **Q130 (nine drafter readings), all agreed:** (1) keep Q114, IMP-004 fix reads "Sort the imports into the two blocks", note google-java-format differs; (2) STRUCT-001 text "...gets no other findings, other than LAY-001"; (3) NAME-011 fix examples are real findings (e.g. `setAccount(Account account)`); (4) NAME-011 void accessor exemption stays; (5) NAME-004 says an array type is not judged; (6) LAY-011 reports at the first misplaced modifier; (7) LAY-005: a URL ends at the next white space, and a content line ending in the closing delimiter is a delimiter line; (8) STRUCT-004 any other modifier is a wrong signature, STRUCT-009 a file with no package is not judged and a path with too few directories fails; (9) NAME-003 stays as written.
- **Q131 (FUNC), all agreed:** (1) an explicit canonical record constructor is exempt from FUNC-003; a compact constructor has no list; (2) FUNC-002 counts from the first token of the declaration when there is no annotation or modifier; FUNC-002 judges only methods and constructors, the position-table row is narrowed to FUNC-001; (3) "a class declared inside" (FUNC-001, FUNC-004) covers local class, anonymous class, local record, enum, interface; (4) a compact record constructor is a constructor for FUNC-001 and FUNC-002, reported at its name.
- **Q132 (TYPE), all agreed:** (1) TYPE-001 judges only the outer declared type; (2) TYPE-002 judges a raw type nested in a type argument or as an array element, not a cast or a qualifier; (3) TYPE-003 any explicit type arguments on a `new` initialising a declared generic variable is a finding; an anonymous class and a plain assignment are not judged; (4) TYPE-004 one finding per declarator with brackets after its name, at the first `[`; `int m()[]` is judged.
- Next: standard-drafter amends the texts; then clause authors add samples for the new readings; then freeze TYPE-A and FUNC-A.

## Q133 to Q136 (Jon, 23 Dec: "agree to recommendation" each)

- **Q133:** TYPE-001 judges an array by its element type (`ArrayList<String>[] f` is a finding), as TYPE-002 does.
- **Q134:** FUNC-004 and FUNC-005 judge methods only (not constructors, compact constructors or initialiser blocks); the text says so.
- **Q135:** FUNC-003's explicit canonical constructor is the JLS 8.10.4 meaning (types and names of the components, in order); kept as drafted.
- **Q136:** the formatter section recommends google-java-format's option that skips import sorting (exact flag to be confirmed against the pinned source), so IMP-004 stays satisfied.
- TYPE-A (TYPE-001 to 004) frozen 23 Dec after Q132/Q133: b9e070c2a0157c134ea57add8fe79402ddfb38587c85cb3a78b9514e52341189

## Q137 and Q138 (Jon, 23 Dec: "agree to recommendation")

- **Q137:** FUNC-002 counts the lines of a class declared inside a method in that method (no text change). A record constructor with the component types but other names is not canonical; no sample.
- **Q138:** (1) the parser accepts brackets after a for-each variable name (`for (String row[] : rows)`); `for (int x[] : a) ;` leaves `test_for_refused` in `test_syntax_grammar_statements.py`; TYPE-004 judges it. (2) TYPE-002 judges a raw `new List[3]`. (3) TYPE-003 judges a try-with-resources variable that repeats its type arguments.
- FUNC-A (FUNC-001 to 003) frozen 23 Dec after Q131/Q137: 2064704e65381d9b91bb185a2d1eeca69460b57dc50d0b3145fe6f05f1f4e1e3

## Q139 to Q141 (Jon, 23 Dec: "agree to recommendation")

- **Q139 (IMP):** (1) IMP-004 reports an ordering fault at the first import that follows one that belongs after it (`B, A` at `A`; a static import before an ordinary one at the ordinary import); a blank-line fault at the import just after the faulty gap; (2) IMP-003 a repeated import: each copy after the first, once each; (3) IMP-003 not a nested type of the own package; (4) not a static import of the own package; (5) not `import own.package.*` (IMP-001 only); (6) IMP-002 does not judge a wildcard import; (7) IMP-004 a comment line between imports is allowed inside a block and is not the blank line between the blocks. IMP-005 kept as written (bans every `com.sun` import).
- **Q140 (TYPE verifier):** TYPE-002 text says a type pattern, a record pattern and a method reference are not judged; TYPE-003 text adds "or a resource" (try-with-resources); samples for both and for a two-part qualified name in TYPE-001 and TYPE-002; TYPE-A re-freeze approved; TYPE-004 has no mutation evidence (the mutate tool crashes; hardener fixes it at A-5).
- **Q141 (NAME):** (1) NAME-007 class-style = NAME-001's pattern plus a final `T`; (2) NAME-008 judges every identifier token, uses included, once per token at its first character; (3) a non-ASCII character in code outside comments and literals is part of an identifier and fails NAME-008 (not STRUCT-001); (4) a Unicode escape is judged after translation; (5) NAME-009 judges every declared name (methods, types, enum constants, labels too), not uses; (6) `i`, `j`, `k` pass only in a basic `for` header; (7) NAME-010 judges the first top-level type only; (8) NAME-011 a name not starting with a lower-case letter has an empty first word and is a finding.
- TYPE-A re-frozen 23 Dec after Q140 (Jon approved): c5a93e5aeeea66dab19e452bac4c3c31bc9c229da80ed926cc5272a926a953b3
- IMP-A (IMP-001 to 005) frozen 23 Dec after Q139: a3fe566b3327d6914d4de8d6d47f5512395fcca8fa700eb643334888b776e20f
- **Q142:** NAME-008 keeps the C1 exception (a C1 control character outside a comment or literal fails STRUCT-001 only).
- NAME-B (NAME-007 to 011) frozen 23 Dec after Q141/Q142: 77e59d71697c3b8315eb83f72f074f2c98301e5770e5c7c0deae3fb2763b55dc

## Q143 (Jon, 23 Dec: "yes agreed")

- NAME-B gets more samples (two-character type variable such as AB, try-with-resources name, one-letter label, test file with no top-level type, equals with a primitive, method in an anonymous class, Unicode escape in an identifier, NAME-009 method/type/enum constant names) and is re-frozen (approved). NAME-011 also exempts java.lang.Object and @java.lang.Override (accepted; text to say so). TYPE-002 also judging throws, catch and explicit generic-method type arguments: accepted, text and samples to follow; a TYPE-A re-freeze for that is to be asked separately.

## Q144 (Jon, 24 Dec: "yes to Q144")

- TYPE-002 text says it also judges a raw type in a throws clause, a catch parameter and an explicit generic-method type argument; samples added; TYPE-A re-frozen again (approved). The code already does this.
- NAME-B re-frozen 24 Dec after Q143 (approved): 44b5fe6b01952ecde5535e6272ca33fdaf0cf2f97a47325a2f3ccfac192ef0ab
- TYPE-A re-frozen 24 Dec after Q144 (approved): e279620263c1ae49958649914f837c52257daa213c345fafa1038468252b88ca

## Q145 to Q147 (Jon, 24 Dec: "agree to recommendation" x3)

- **Q145 positions:** FLOW-002 at the outer conditional's first token; FLOW-003 at the `if` keyword; FLOW-004 at the first token of the comparison; FLOW-006 at the `return` keyword.
- **Q146:** FLOW-002 parenthesised conditional is an operand, one finding per conditional with a conditional operand; FLOW-003 braceless form also fails; FLOW-004 judges `Boolean` operands compared with the literal, not `Boolean.TRUE`; FLOW-005 `"a" == "b"` is two findings, parentheses transparent, concatenation passes; FLOW-006 only the last statement of the body itself.
- **Q147:** FLOW-007 a final `else` is not counted; either operand order counts; every comparing branch must match, one other branch clears the chain.
- Clause author to add the samples these readings need, then check, commit and freeze FLOW-A.
- FLOW-A (FLOW-001 to 007) frozen 24 Dec after Q145 to Q147: 491cd344c65cc0e9001b9e2cd1233d0019fe7f0c5e68b081481c07c50c086a81

## Q148 and Q149 (Jon, 24 Dec: "agree to recommendation" x2)

- **Q148:** FUNC-004 counts every `switch` (statement or expression) as a level; code in `catch` or `finally` is nested in its `try`; an `if` alone inside an `else` block is a new level. FUNC-005 `equals` exemption by name only. FUNC-006 parentheses are transparent; lambdas and classes in the body count; compact constructors not judged; only primitive `boolean`.
- **Q149:** NUM-001 a unary minus directly before a literal is part of its value (`-2` fails, `-1` passes, reported at the `-`); numeric value compared (`2.0`, `0.0` allowed); enum argument, subscript and `case` label must be the whole literal; an annotation type's `default 10` is judged.
- Clause author to add the samples these readings need, then check, commit and freeze FUNC-B.
- FUNC-B (FUNC-004 to 006, NUM-001) frozen 24 Dec after Q148, Q149: 80e0d462b2c990c75b1a695f7d619157eca1e65f7967566db1aee52187c1e41c
- NAME-B merged 24 Dec (23533aa7). Accepted survivor: NAME-011 annotation-type exemption (void element) has no sample; unit test covers it.

## Q150 (Jon, 24 Dec: "agree to recommendation")

- FLOW-A gets samples for the verifier's gaps (bracketed first operands, colon-form switch case, bodiless methods, FLOW-007 non-matching branch shapes) and is re-frozen (approved). FLOW-A freeze 491cd344... is superseded once the new one is recorded.

## Q151 (Jon, 24 Dec: "agree to recommendation")

- FLOW-007 counts a unary minus directly before an integer literal as an integer literal (`code == -1`). Samples added; the implementer follows.
- FLOW-A re-frozen 24 Dec after Q150 and Q151 (approved): 393f2b61d71e3412083edb247b107558b437ecd6b88ec33c09737761f6f12cd0

## Q152 and Q153 (Jon, 24 Dec)

- **Q152:** IDIOM-002, 003, 006 report at the `switch` keyword once per switch; IDIOM-004 at the first token of the `x instanceof T` test once per test; IDIOM-005 at the first string literal of the concatenation once per concatenation; IDIOM-010 at the `for` keyword once per loop. Six rows to be added to the position table by the standard-drafter, batched with the other IDIOM readings.
- **Q153:** FLOW-003 colon_case and arrow_case_block expected files corrected from 9:13 to 9:17 and FLOW-A re-frozen (approved).
- FLOW-A re-frozen 24 Dec after Q153 (approved): fbb5f83178bb607dd12ccf21ca98776eaaf7c980ae142054887b7dc665c8e7c8

## Q154 (Jon, 24 Dec: "yes")

- NUM-001 gets samples for the FUNC-B verifier's survivors (negative literals in allowed places, negative fraction, interface static field, nested class in an interface, literal in an anonymous class inside a static final initialiser); FUNC-B to be re-frozen (approved). FUNC-006 mutation was not seen by the verifier: re-run by the orchestrator before merge.
- FUNC-B re-frozen 24 Dec after Q154 (approved): 213936f8d701e9c7a782c6c2591f70d54997f70197d9e635ea266ace781710af

## Q155 to Q158 (Jon, 24 Dec: "agree to recommendation" x4)

- **Q155:** IDIOM-002 `default` not required, arrow and colon forms count, at least one `return`, last statement of the method body only, constructors and lambdas not judged. IDIOM-003 plain `=` only, `this.x` and `x` the same field, arrow form only, all-throw switch not a finding. IDIOM-006 a sealed type with no `permits` counts (same-file subtypes), `case null, default` is a default, a qualified label names the constant.
- **Q156:** IDIOM-007 final `else` not counted, any other branch clears the chain, `x instanceof T && flag` and `!(x instanceof T)` are not tests.
- **Q157:** IDIOM-004 only the whole `if` condition or the direct left operand of the `&&` holding the cast; IDIOM-005 every operand must be a string literal; IDIOM-010 the body must read at least one element.
- **Q158:** IDIOM-008 static members not judged; parameters and assignments both in field order; body only the assignments; only a class annotation counts. IDIOM-009 one `if` with no `else`; any no-argument `new ArrayList` or `new LinkedList`, explicit type arguments included.
- Next: standard-drafter adds the six position rows (Q152); clause authors add the samples these readings need; then check, commit and freeze IDIOM-A and IDIOM-B.
- IDIOM-B (IDIOM-004, 005, 008, 009, 010) frozen 24 Dec after Q152, Q157, Q158: 04f669eb466fe6c2aaafcd5a7d9b98c8e8b0ccc9d8d05469d524f2ef9107ee93

## Q159 (Jon, 24 Dec: "yes")

- IDIOM-006 judges a colon-form switch naming every constant; IDIOM-007 counts a binding variable as a test and does not treat `else { if }` as an `else if`; IDIOM-002 counts stacked colon labels as one arm. IDIOM-A samples then frozen.
- R-12 FLOW merged 24 Dec (6378cadb). Accepted survivor: FLOW-007 has no sample for a non-literal prefix operand (`n == -m`). Parser defect (StatementGrammar._parenthesised shadows PrimaryGrammar._parenthesised) left for the hardener at A-5; flow.py works round it.
- IDIOM-A (IDIOM-001, 002, 003, 006, 007) frozen 24 Dec after Q152, Q155, Q156, Q159: 40e865d8ace3edff64ccee0baa981b2c3c5a2819b0f76162d5604ed56fb1cbd5

## Q160 (Jon, 24 Dec: "agree to recommendation")

- IDIOM-B gets samples for the verifier's gaps (about 60 survivors) and is re-frozen (approved). IDIOM-A verifier passed with 15 missing-sample survivors, asked as Q161. FUNC-B merged (a9ae6a7e).

## Q161 (Jon, 24 Dec: "agree to recommendation")

- IDIOM-A gets samples for the verifier's 15 survivors and is re-frozen (approved). LAMBDA-A clause files are written (readings to follow as Q162).

## Q162 and Q163 (Jon, 24 Dec: "agree to recommendation" x2)

- **Q162:** LAMBDA-002 reports at the first token of the lambda once per lambda (a row to be added to the position table); no-parameter lambdas are judged; any upper-case receiver counts; the "declared more than once" exemption counts methods only and `new Box<>(x)` counts; `this.method(x)` is not judged; the declared-twice count is by name anywhere in the file.
- **Q163:** IDIOM-006 a guarded label does not count as naming its type; guarded_label becomes a pass sample; null_label_beside_patterns and class_without_modifier stay fails.
- IDIOM-A re-frozen 24 Dec after Q161 and Q163 (approved): a41a8433889d3a0a2cbc7c1b4896e84fb5f947a9c7110197d387766f59c0f290
- IDIOM-A freeze above replaced the same day (stale fail/guarded_label removed): 6cce6198e72d45124f7cc9d7e4785ba5a91074f82fd25550042629ee3177fa79
- IDIOM-B re-frozen 24 Dec after Q160 (approved): 93f1a6e5968b76aecb9eb1253eea4195787001a06d1b2d214152e7d0d121c960
- Q164 (Jon, 24 Dec: "agree for q164"): LAMBDA-001 only an unqualified call or a call on `this` is a call to its own method; any `this` token in the body counts; a same-file interface counts only its own abstract methods; only in-scope parameters and earlier locals of the enclosing method clash.
- LAMBDA-A (LAMBDA-001, 002) frozen 24 Dec after Q162, Q164: 5aefdb5bb7e119aa3166911352af36e35aaed68581c31560fcccef3de41efda4

## Q165 (Jon, 24 Dec: "Yes- agree")

- LAMBDA-001: a qualified same-file interface (`new Outer.Handler() {...}`) is not judged; names come from the nearest enclosing method only; pattern variables (`instanceof String s`, `case Foo f ->`) count as clashing locals. LAMBDA-002: a qualified receiver `Outer.Inner.method(x)` is judged whenever its first name is upper case.
- LAMBDA-A gets samples for these and for the verifier's survivors, then is re-frozen (approved). Implementer a00e6d589a4d51c23 then changes the code; second verifier round follows.
- LAMBDA-A re-frozen 24 Dec after Q165 (approved): 6759e7cb3784679a3d647631c16b65bce8cf52c6ac2e23dd6fbd04f4e57b90c6. Author's extra readings (consistent with Q165, unsampled): `outerObject.new Inner() {...}` not judged; `new Outer.Inner(x)` counts as `new Type(...)` when first name is upper case. Pattern-variable clash samples are in pass/ (a clash exempts).

## Q166 (Jon, 24 Dec: "agree to recommendation")

- CLS-006: a private or static method is exempt from `@Override`; a class with one same-file supertype and one declared elsewhere is judged against the same-file one only; indirect same-file supertypes count; parameter types are compared as written, by simple name.

## Q167 (Jon, 24 Dec: "agree to recommendation")

- CLS-005: every body that can declare both methods is judged (class, enum, record, local, anonymous; not interface); `equals(java.lang.Object)` counts. CLS-001: `X` in `getX`/`isX`/`setX` is upper-case-led; anonymous class not judged; a record counts declared methods only.

## Q168 (Jon, 24 Dec: "agree to recommendation")

- CLS-004 a word ends at an upper-case letter, digit or underscore; a nested class is judged on its own members only; each declarator is a field; CLS-006 reports at the name token of the declaration, once per fault (position row to add with LAMBDA-002's).
- CLS-A (CLS-001, 002, 004, 005, 006) frozen 24 Dec after Q166 to Q168: 009e096fdb9bc9d8615ad4d12216e9140d83981821731ee8146ea7f40053216c
- Q169 (Jon, 24 Dec: agree): LAMBDA-001 intervening_class_param corrected to 11:24. LAMBDA-A re-frozen: 142399773c617c2243156f5fb23989cab834b3db37e63839293720aa4a7f6428
- Q170 (Jon, 24 Dec: "agree to recommendation"): LAMBDA-002 judges a qualified receiver only when every name before the method starts with a capital (`Outer.Inner.make(x)` yes, `System.out.println(x)` no). Supersedes Q165 item 4's "first name". CLS-A implementer (R-16) done; unsampled choices: CLS-005 judges enum constant bodies; CLS-006 judges anonymous classes and enum constant bodies, ignores private/static supertype methods, varargs as an array dimension, ignores type arguments.

## Q171 (Jon, 24 Dec: "agree - yes")

- CLS-A gets samples for the verifier's ~25 missing-sample survivors (CLS-004, 005, 006) and is re-frozen (approved). Implementer removes the two unreachable `_type_key` lines.
- LAMBDA-A verifier round 2 failed: code defect (anonymous creation as argument of an anonymous creation loses enclosing names) goes back to the implementer; reading Q172 (`new Type(...)` first-name-capital) open; ~14 survivors to sample after Q172.
- CLS-A re-frozen 24 Dec after Q171 (approved): e0b182dccbc00d05ee4bed65da2a21139f1bb5531b03af30d3ff5981b004a40f. Author's readings (consistent with Q166): indirect superclasses count; varargs and a single array of the same element type are the same parameter type (as built).
- R-16 CLS-001, 002, 004, 005, 006 merged 24 Dec; gate green. Verifier round 1 passed; survivors sampled (Q171), no second round.

## Q172 (Jon, 24 Dec: "agree to recommendation")

- LAMBDA-002 judges `new Type(...)` only when the first name starts with a capital (`new java.util.ArrayList<>(x)` and `new box(x)` not judged). LAMBDA-A gets samples for this and for the round-2 survivors, then is re-frozen.
- LAMBDA-A re-frozen 24 Dec after Q172: 90ec5643d03d1a33e929cd24bbccda25861a47f8948bbaec97170aa786c0d192. Author's reading: `Outer.new Inner(x)` / `holder.new Inner(x)` is not `new Type(...)`, not judged (as built).
- R-15 LAMBDA-001, 002 merged 24 Dec after verifier round 3 (pass). Accepted survivors: two at lambdas.py line 262 (non-empty outer anonymous body) covered by unit tests only. LAMBDA-002 and CLS-006 position rows still to add to the standard.

## Q173 (Jon, 24 Dec: "agree to recommendation")

- ERR-001: a body of only `;` is empty; only a no-argument call named `close` (with or without receiver) is exempt; a resource-header `try` is exempt too. ERR-002: only a method call with the bare caught variable as an argument counts as passing it (not `new Wrapper(e)` or concatenation); a throw or pass only inside a lambda or nested class does not exempt; only `public static void main(String[])` of the top-level type is exempt; a throw in an inner catch exempts the outer catch, the inner is judged on its own body.

## Q174 (Jon, 24 Dec: "agree to recommendation")

- ERR-004: `throws Exception, Throwable` is one finding per method (row to add to the once-per-definition table); a method of an anonymous class or enum constant body is judged. ERR-005: `new RuntimeException(...) {}` with a body is not judged; only the bare variable of the nearest enclosing catch counts as passed; a throw in a lambda or anonymous class in the catch body is not judged. ERR-006: constructor and initialiser count as a method, a lambda belongs to its holder, a `close()` anywhere in the finally block counts; a parameter is not a local variable, each declaration is its own variable. ERR-007: a throw in a try that has a catch is not judged, every other throw is; one finding per jump statement; a jump leaving only a lambda or anonymous-class method does not leave the finally.
- ERR position rows still to add to the standard: ERR-003 (first token of the receiver), ERR-007 (the jump keyword), ERR-004 once-per-definition.

## Q175 (Jon, 24 Dec: "agree to recommendation")

- OPT-001/002: a collection or Optional return type counts only as a JDK name (imported from java.util or fully qualified); a `List` from another package is judged by OPT-002. A `return null;` in an anonymous or local class belongs to that class's own method; a lambda's `return` is not counted. The simple or qualified annotation `@Nullable` or `@Override` on the method's modifiers exempts; a type-use annotation inside the type does not. Only the literal `return null;` is judged. OPT-002 judges arrays and `Map.Entry` as reference types. OPT-003: only `x != null ? x : d` and `x == null ? d : x` as written, at the first token of the conditional. OPT-004: one finding per chain at the first `!= null` test of the run; "built from" is the path only. OPT-005: only a variable declared `Map`; `this.field` counts as the same variable; a `null` on the left is reported at its first token. Positions OPT-003 to 005 are the standard's default (rows to add).

## Q176 (Jon, 24 Dec: "agree to recommendation")

- ERR-007: only the try block of an inner `try` that has a `catch` is protected; a throw in that inner try's catch clause or finally is judged like any other. OPT author's extra readings (consistent with Q175): a run of `!= null` tests cut by another operand is still a chain; `LinkedHashMap` not judged.
- ERR-A (ERR-001 to 007) frozen 24 Dec after Q173, Q174, Q176: 6946a294725137d0e350b3dbee8b6f1d41075f72f8420baeb39ef887be9ca420
- OPT-A (OPT-001 to 005) frozen 24 Dec after Q175: 48ddae499535193dd717c6a0c3762074e7e9efa019643ed6e21c1fad4247405d

## Q177 (Jon, 24 Dec: "agree to recommendation")

- API-001: only the signature of an `@Override` method is exempt; only the listed positions (declared type, `new`, `extends`/`implements`, type argument) are judged, an array by its element type; casts, `instanceof`, class literals, static access, `Vector::new` are not findings. API-002: the import line is not a use (import-form samples to add); `Calendar.getInstance()`, `Date.class`, `Date::new` are findings at the first token of the name. API-004: the call must be in the `main` declared directly in the top-level type, a lambda in `main` belongs to `main`, a method of an anonymous or local class is its own method; only the chained forms `Runtime.getRuntime().exit` and `.halt`. API-004 and 005: the JDK-name definition applies (a file-declared `System` or `Runtime` is not the JDK type; `java.lang.System.exit(1)` is judged). API-005: a variable counts by its written type `Runtime`, resolved file-wide, no `var` inference; `this.runtime.exec(...)` is a finding.

## Q178 (Jon, 24 Dec: "yes on recommendations")

- IMM-001: `--` counts like `++`; matched by name across the whole file; a lambda in a constructor counts as in the constructor; a field assigned twice in a constructor, or initialised and assigned in a constructor, is flagged as the text says. IMM-002/003: implicit modifiers count (interface fields are final). IMM-004: only the initialiser expression itself; an interface field counts as static final. IMM-005: static fields count, a record component does not; only a bare `field` or `this.field` returned by the method itself is direct; a lambda `return` is not counted; only initialiser and constructors judged; AMENDMENT: `Map.ofEntries` added to the exempt list (rule text change, changelog entry, standard-drafter). IMM-006: array or varargs judged by element type; lambda and enhanced-for variables not judged; one finding per declarator.

## Q179 (Jon, 24 Dec: "Agree on Q179")

- API-002 judges an array of the type, a type-variable bound and a pattern variable (as sampled).
- API-A (API-001 to 006) frozen 24 Dec after Q177, Q179: 715f43145df51acca8a658b0d6c40db131890f968117e5aa6f3460842120a66b
- Remaining-work plan recorded in docs/flavour-builds/java-remaining-work.md (24 Dec).

## Q180 (Jon, 24 Dec: "Yes to 180")

- IMM-006: `Optional<String> a, b;` is one finding per declaration, at the type token (the standard's row is unchanged). Replaces the per-declarator part of Q178 item 9.
- IMM-A (IMM-001 to 006) frozen 24 Dec after Q178, Q180: 7d6cf749deaf1132cbf17f513e69222cb65389602ddd112ee19254fc64672df0. IMM-005 pass samples for Map.ofEntries contradict the approved text until the amendment batch is applied.

## 24 Dec: status after the four verifier rounds (no merge yet)

- ERR-A (R-17, worktree agent-a1d69158562ed723b): verifier pass, ~25 missing-sample survivors; Q181 open (varargs `main` exempt, recommended yes).
- OPT-A (R-19, worktree agent-a31227fa71db627e8): verifier fail on OPT-004 run cutting, fixed by implementer (code only); ~14 missing-sample survivors; implementer readings to put to Jon: OPT-005 file-wide set of Map names; OPT-004 `null != a` and a bracketed operand are not tests; OPT-003 `a.b.c` counts as x.
- API-A (R-20, worktree agent-a6a4682f872845c8f): verifier fail on API-001 excluding a type-variable bound (Q182 open: API-001 judges `<T extends Vector>`? API-002 does by Q179); ~30 missing-sample survivors (qualified chains, non-name roots).
- IMM-A (R-18, worktree agent-a145dde098a0fb1e9): verifier pass, ~15 missing-sample survivors (IMM-005 most). IMM-005's `return (names);` not flagged (clause 48). Added shared helper `javacheck/jdktypes.py` and rows in `tests/test_architecture_table.py`.
- Next: Jon answers Q181, Q182, OPT readings; approve survivor samples and re-freeze per family; then merge each. DOC, CMT and CONC not started.

## Q181 (Jon, 24 Dec: "yes")

- ERR-002 exempts a varargs `public static void main(String... args)` as well as `String[]` and `String args[]`. ERR-A gets a sample for it and samples for the verifier's ~25 survivors, then is re-frozen (approved by the pattern of Q143 and Q150; confirm if wanted).

## Q182 (Jon, 24 Dec: "Judge the bound.")

- API-001 judges a legacy type used as a type-variable bound (`<T extends Vector<String>>`), as API-002 does (Q179). Code change in api.py plus a sample; API-A gets samples for the verifier's ~30 survivors and is re-frozen.
- ERR-A re-frozen 24 Dec after Q181 (survivor samples added): 2c33c41fbb90c9946758b89dd405449a7949d7fe351d8a5aeed8344b7f34520f. Author's reading consistent with the text: a local with no initialiser assigned a closeable `new` later, with a finally close, is a finding (declarator_without_initialiser).
- API-A re-frozen 24 Dec after Q182 (survivor samples added): 11d59bbe71c9f4c7406ecaf28a73655baf6b6eee066a950a538e52ca1f4926e2
- R-17 ERR-001 to 007 merged 24 Dec; gate green. Verifier round 1 passed; survivors sampled (Q181). Implementer reading accepted: Scanner is java.util, Socket and ServerSocket are java.net (JDK-name definition). Three modules: errors.py, errors_flow.py, errors_resources.py.
- R-20 API-001 to 006 merged 24 Dec; gate green. Verifier round 1 failed on the type bound (Q182) and ~30 survivors; fixed and sampled, no second round.

## Q183 (Jon, 24 Dec: "yes")

- OPT-005: a name counts as a Map if any declaration of it in the file has the type `Map` (file-wide, no scoping). OPT-004: `null != a` and a bracketed operand are not tests; only `a != null` with `null` on the right counts. OPT-003: `x` may be a chain of field accesses from a name or `this`.

## Q184 (Jon, 24 Dec: "Yes on Q184")

- OPT-A re-frozen after Q183 and the verifier's survivors: d69d1db9fa2aa1d52ea52f9b3b151d0ce1ef84cdeed28574c33a25c18040e607
- IMM-A re-frozen after the verifier's survivors: e5e0a5851b90a32307785a25f45d186f35aaadebfc04f88e0199c3d106733d1f
- R-18 IMM-001 to 006 merged 24 Dec; gate green. Verifier round 1 passed; survivors sampled (Q184), no second round. New shared helper javacheck/jdktypes.py; two modules immutability.py and immutability_types.py.
- R-19 OPT-001 to 005 merged 24 Dec; gate green. Verifier round 1 failed on OPT-004 run cutting (fixed in code, Q175/Q183) and survivors (sampled, Q184); no second round.
- Q185 (DOC readings, group 1) agreed 25 Dec: (1) a Javadoc comment attaches to the next declaration if no other token lies between; blank lines, `//` and `/* */` comments and annotations before the modifiers do not break it; of two Javadoc comments in a row the first dangles (DOC-001, DOC-005). (2) `public int a, b;` is one finding per declared name, at each name token. (3) `@java.lang.Override` counts as `@Override`. (4) `/**/` is an empty ordinary comment; `/*** x */` is a Javadoc comment. (5) DOC-002 judges every `/** */` comment, so an empty dangling comment gets a DOC-002 and a DOC-005 finding.
- Where we are, 25 Dec: R-1 to R-20 merged (about 97 of 108 rules). DOC-001 to 005 clause author finished, checks passed, samples untracked and unfrozen. Waiting on Jon: Q186 (DOC readings, group 2). Then: add samples for Q185 and Q186, commit, freeze DOC-A, brief R-21 (documentation.py), implementer, verifier, merge. R-22 (CMT-001 to 004, CONC-001 to 002) has no clause author yet. Resume by reading CLAUDE.md, the last entries here, then docs/flavour-builds/java-remaining-work.md.
- Q186 (DOC readings, group 2) agreed 25 Dec: DOC-002 judges only @param, @return, @throws (not @exception), HTML-only first sentence is not empty; DOC-003 compact-constructor parameters are the record components, a receiver parameter is not a value parameter; DOC-004 any non-void return type is a value (Void and annotation elements included), inline {@return} counts; DOC-005 only package, type, field, constructor, method, enum constant and annotation element may take a Javadoc comment; the six confirmed assumptions stand. DOC author asked to add samples for Q185 and Q186.
- DOC-A frozen 25 Dec after Q187 (Javadoc between annotation and modifiers still attaches): 82ab97cf095a2073643a499834dcd81a0528b2a538e0635e6aea60c6900744ba (565 files)
- 25 Dec: CMT-001 to 004 and CONC-001 to 002 clause authors finished, all four checks passed, samples committed unfrozen. Readings to put to Jon: CONC (6, first is Q188), CMT (15). R-21 DOC implemented, verifier running.
- R-21 DOC-001 to 005 merged 25 Dec; gate green. Verifier round 1 passed; survivors were only the detail word in DOC-001 (unit-test territory) and an unreachable DOC-004 case, accepted. Shared fact javadoc.attach changed: a comment between an annotation and the modifiers attaches (Q187); only documentation.py uses it.
- Q188 agreed 25 Dec: CONC-001 exempts only the written hook forms (addShutdownHook(new Thread(...)) and addShutdownHook(new C()) where the file declares C extends Thread); a thread held in a variable is not followed.
- Q189 agreed 25 Dec: CONC-001 judges addShutdownHook by name on Runtime.getRuntime() (JDK-name definition, java.lang.Runtime accepted); a Thread subclass is exempt per class even if created elsewhere; innermost method decides for newThread (lambda inside counts, local/anonymous class method is its own); Thread::new not judged. CONC-002: the modifier decides, any public synchronized method is a finding in any enclosing type incl. local and anonymous. CONC author asked to add samples.
- Q190 agreed 25 Dec (CMT-001): a run of adjacent comment lines is joined and parsed as one text; only a complete parse counts as code (fragments like '// if (x) {' not judged; the '{' in the rule text is to be dropped in the standard amendment batch); a run mixing prose and code is judged as one text and passes; a trailing comment after code is not judged; Javadoc and /// are not judged, a leading * on block-comment lines is stripped; import and package count as declarations.
- Q191 agreed 25 Dec (CMT-002): TODO, FIXME and XXX each keep their own name with a ticket; a ticket matches [A-Z][A-Z0-9]*-[0-9]+; only whole upper-case words are judged (todo, TODOS, XXXL are not); the form is word, ticket, colon, wherever the word stands in any comment, text after the colon may be empty.
- Q192 agreed 25 Dec: CMT-003 one finding per comment at its first character; marker counts anywhere in the comment; substring match, any letter case, no space inside a marker. CMT-004 judges a qualified name by its last part (as Q185); one finding per annotation at the @. CMT author asked to add samples for Q190 to Q192.
- CMT-A frozen 26 Dec: bc39562c2ac953467cdd0e1d75212f3dc367419f6b2d85b5e662f9668567025b (466 files). CONC-A frozen 26 Dec: 07fd1a645f99c1eb5c7ddf353450ecb5559722e95211629137d0475d5e6d2c10 (406 files).
- Q193 agreed 26 Dec: CONC-001 fail/hook_variable.expected corrected 7:29 to 7:27 (author's column slip). CONC-A re-frozen: e60228ed0b674da4f8c63c953996303dca0750cb71554e53475902c231ec1e11. CMT implementer done (gates green), CMT verifier running.
- Q194 agreed 26 Dec: CMT verifier round 1 passed; 12 missing-sample survivors (CMT-001 five, CMT-002 seven) to be sampled, then CMT-A re-frozen. CONC verifier round 1 passed with 14 missing-sample survivors; to be put as Q195.
- CMT-A re-frozen 26 Dec after Q194 survivor samples: bde022b5a98fb1168f4526895ed68540cdcfac0e3c69c82a40fea44f167b96df (498 files).
- R-22 CMT-001 to 004 merged 26 Dec; gate green. Verifier round 1 passed; 12 survivors sampled (Q194), no second round. New shared helper syntax/snippet.py (reads_as_code). The plan's R-22 row covers CMT and CONC: CONC is NOT merged yet (verifier passed, 14 survivors waiting on Q195).
- Q195 agreed 26 Dec: CONC survivor samples (14) to be added, then CONC-A re-frozen. Remaining after that: CONC implementer sync, merge CONC, full branch gate, then hardener A-1 to A-6, release prep B, validation V-1 V-2, sign-off.
- CONC-A re-frozen 26 Dec after Q195 survivor samples: 7d3bd92eba48c4bd96d2af26a1bc7e1dc6feb5679cc9ef7217f4a8f34c24877f (436 files). Jon said 26 Dec: do Part 1 and Part 2 (the approved additions), but first plan what he must approve so it can be done in one batch.
- R-22 CONC-001 and 002 merged 26 Dec; gate green (2812 tests). Verifier round 1 passed; 14 survivors sampled (Q195), no second round. All 108 rules of Part 1 are now merged. Next: full gate java branch (about 6 minutes), then Part 2 as one approval batch (see Jon's 26 Dec message).
- **Standing approval (Jon, 26 Dec, approval 4):** for every Part 2 family (the approved additions), the orchestrator may freeze after the clause author's checks pass, and re-freeze to add samples for the verifier's survivors, without asking each time; each freeze is reported afterwards with its SHA-256. Still stops for Jon: a re-freeze that changes a reading he approved, a re-freeze that fixes a wrong sample position, and any change to approved rule text. Approval 5 (Part 2 first, no separate 108-rule release) not yet answered.
- Jon 26 Dec approved the approval-2 proposal: the three remaining edge cases (IMP-004 block-comment blank line, NAME-011 in anonymous classes, IMP-003 repeated java.lang and wildcard imports) are answered in the Part 2 document with approval 1. Standard-drafter started on java/docs/design/java-part2-proposal.md (proposal only; rules-approved.json and java-standard.md untouched until Jon approves). Jon's 'do 1 and 2' read as Part 2 first (approval 5).
- Approval 5 (Jon, 26 Dec): agreed. Part 2 is done and implemented first; the release question (and any 108-rule release) is decided after Parts 1 and 2 are complete and implemented.
- Full gate java branch, 26 Dec, after all 108 rules: coverage not yet 100 per cent: 29 of 9724 lines and 25 of 2373 arcs missed. Pre-existing files (__main__, catalogue, cli, literals) plus unreached branches in api.py, concurrency.py, errors.py, errors_flow.py, errors_resources.py, immutability.py (mostly defensive branches the verifiers called unreachable or unit-test territory). For the hardener (A-1 to A-6). Part 2 proposal drafted: java/docs/design/java-part2-proposal.md (941 lines), commit 3b1ee5ce; waiting on Jon.
- Approval 1 (Jon, 27 Dec): approved all six items of the Part 2 proposal as recommended (amendments 1.1 to 1.17, edge cases as built, new rules incl. NAME-012 narrowed, ANN-001 without fields, SEC narrowed, Random-for-tokens dropped, TYPE-001 adds ArrayDeque and PriorityQueue, CMT-002 word boundary as built). Order: researcher registers sources, standard-drafter writes up, proxy test on candidates, architect updates plan, family cycle under standing approval 4.
- 27 Dec: researcher registered 28 Part 2 sources (commit b75e2caa; source_register check passed). Readings for Jon: ANN-001 no-modifier method case, MD2/MD4 in SEC-002, FLOW-010 exemption wording, formatter flag named (2.5). The drafter rewords 16 'why' claims the pages do not bear out.
- Jon 27 Dec agreed four source readings: ANN-001 does not judge a leading annotation on a method with no modifier (stricter than Google and Checkstyle, says so); SEC-002 keeps MD2 and MD4 as labelled house additions; FLOW-010 loop exemption stays while-only, Checkstyle claim corrected; the flag --skip-sorting-imports is named (2.5). Next: standard-drafter write-up (stage: write up), then proxy test.
- 27 Dec: Part 2 candidates (8bea4d08) and proxy test 5 done. Jon has not yet answered the six candidate readings (ANN-001 type/ctor, IDIOM-006 why, qualified Override in NAME-012/DOC-007, CLS-001/002 Q168, author-only readings, 1.17 read-through) nor the proxy results.
- Jon 28 Dec agreed (all as recommended): proxy test 5: drop FLOW-011, NAME-012, TYPE-005; narrow FLOW-010 (while with parenthesised assignment compared with any operator, joined by &&; do-while of same shape exempt), API-010 (getBytes only on a string literal or a name declared String; keep new FileReader/FileWriter/String forms), API-007 (only print calls on System.out/System.err and printStackTrace(System.out)); keep the rest, LAMBDA-005 stays 6. Also: ANN-001 judges type/constructor with no modifier; IDIOM-006 why reworded; @java.lang.Override accepted in NAME-012 (dropped) and DOC-007; CLS-001/002 Q168 clauses added; author-only readings and the 61 amended texts to be shown to Jon. Count now 135 rules in 21 families (108 + 27). Next: drafter revises candidates.
- Jon 28 Dec: approved the four drafter choices (FLOW-008 to 011 renumbered without gap; API-007 print list; FLOW-010 exemption wording; CLS-002 amended) and the write-up of 27 new rules and 62 amended texts into rules-approved.json and java-standard.md. Candidates: java/docs/design/java-part2-candidates.json (revised). 135 rules, 21 families.
- 28 Dec: Part 2 standard written up (c97b726a): 135 rules in 21 families; rules.json has the 62 amended texts (not the 27 new rules). Gate test has 4 expected failures (counts 108 vs 135, 18 vs 21 families, pinned TYPE-001 list lacks ArrayDeque/PriorityQueue): for the Part 2 core task. Existing families whose texts changed need clause author checks for samples that no longer match, then TYPE-A re-freeze. Next: architect updates the delivery plan with Part 2 tasks.
- Jon 28 Dec approved: CLS-007 overload reading (an overload's own declaration is not a use; one finding per name at the first overload); K-9 corpus (27 failing files + 6 near-misses, 215 corpus files, 221 with comfort); standing approval 4 covers the R-23 to R-25 re-freezes (TYPE-A, IMP-A, NAME-B, samples only). FLOW-008 reads stray semicolons from tokens (raise if unsound). P-0 implemented in worktree agent-ac3079876a4103d38 (not merged; gate red until R-23 changes TYPE-001 pass/not_on_the_list.java).
- 28 Dec: P-0 merged (4 count tests, TYPE-001 list; gates green, 2815 tests). R-23 TYPE-001, R-24 IMP-003/004, R-25 NAME-011 samples added (existing code passes all, no code change); R-26 FLOW-008 to 011 clauses done. All clause checks passed. Freezes (standing approval 4): TYPE-A a01c310e6de8539fa1d5e25c41077a052a2df3ce2208648f9b2a719cff381b32; IMP-A c4d886d79230311ec080d2030cf8efcc73d230727c20387a5cbb68ba3c3a9673; NAME-B 6ac11996a28b0cf2063d770fcd7b94d07690aa7e2ce80fbf3ebda11038573c19; FLOW-B acfc53f65cc7d7d5a5b7fd95434b5464ec44b56182cc47399ff0ac55872f734a. FLOW-B implementer NOT started: 9 FLOW readings (and 1 TYPE-001 import shadowing, 1 IMP-004, NAME-011 notes) wait on Jon. Clause authors running: CLS (R-27), CONC (R-29), DOC (R-30), LAMBDA (R-32).
- 28 Dec: R-27, R-29, R-30, R-32 clause authors finished; checks passed; committed 74e37321, NOT frozen. Open readings (30) in java/docs/design/java-part2-readings.md wait on Jon; FLOW-B and TYPE-A/IMP-A freezes above may be re-frozen after his answers (samples added only).
- Jon 28 Dec approved all 30 readings in java-part2-readings.md as recommended (samples already follow them; no sample change). Re-saved all manifests from one commit (standing approval 4, no change to any sample): TYPE-A ac43b16adcd154e213f2e1ea3007527c367e00e7e404949b5b5253ef59611032; IMP-A 044750a1fca4070bf26a45a8ca051fa2c311dc65965271a56cc283dc2421b66d; NAME-B 963e8b281ae8b07ae91969c50e04e4060b496f4b74d0785b43dc3fc391632219; FLOW-B 26e628ec319623b728b6ec41c953da8c0277107e39616675fc80a6b01369334b; new: CLS-B b5a4b18f35115ce8b26affc77a753851186c4d4fd4f15aaa8d9c50e6c0cd0d0f; CONC-B 02d2d55e26903a1dd775cba0257eb7bfd8d90f433b8417e212e1ee9f297a0e37; DOC-B 94643175abae22d716e6669ac43db38fff344c4a3ae7545a20b15483b111baff; LAMBDA-B 83feaeeda6c0f438e607107aab28749769d010bdcb59bcf58cc713267e60ea1c. Next: implementers R-26, R-27, R-29, R-30.
- 28 Dec: R-30 DOC-006/007 merged (verifier pass; one survivor sample added, DOC-B re-saved 531c8d133d85b7bc9d224447c5066d99852ce9aa46900b6974b0c380534c6cc2; five gates green, 2841 tests). Raised for Jon: CLS-007 three small readings; FLOW-009 same constant names in two enums.
- 28 Dec: R-32 LAMBDA-005 merged (verifier pass; survivors only covered by unit tests, accepted; LAMBDA-B 83feaeed… unchanged; gates green, 2867 tests).
- 28 Dec: R-29 CONC-003/004 merged (verifier pass; 6 survivor samples added, CONC-B re-saved d60f036afe297cc2d4694c53bb9c5d308622b126cc388f8da11c9c0548144ba3; gates green).
- Jon 28 Dec approved (all as recommended): CLS-007 a non-private/annotated overload that calls a private overload counts as a use; a private field named only in its own initialiser is reported; one finding per name per type and kind; FLOW-009 with two enums sharing constant names passes when any fitting enum is fully named; FLOW-008 text amended to say 'after the last import' (a ';' between imports is not judged). Samples for these to be added; standard-drafter amends FLOW-008 text.
- 28 Dec: R-26 FLOW-008 to 011 merged (verifier: samples added for survivors; FLOW-B f3e3cd4f650d52744275ca87842c39b48d4102cf8a1d83813186be9afa4bcf77; new facts switch_labels, declared_types; gates green). FLOW-008 text amended to 'after the last import' (Jon).
- 28 Dec: R-27 CLS-007/008 merged (verifier pass, 2 survivor samples added; CLS-B 4750a85124c5c75430b78d8d98d7c0b8a7b57d1a942ab6821f31c600026c727f; gates green). CLS-A needed no re-freeze.
- Jon 28 Dec approved readings 1 to 17 as recommended: ANN-004 default value reported at the `{` once per default; ANN judgement calls (types incl. local, compact constructor, `@interface` keyword, comment before annotation, method with no modifier not judged, `@Override( )` fails, `value = {..}` fails); TEST-001 named `value=` counts, text block is a string literal, white space judged on the value; TEST-002 static import `sleep(10)` not judged; API-007 to 011 readings (static import `out` not judged, qualified `new` at first part, `new Integer[3]` and `Integer::new` not judged, API-010 detail, API-011 text block/parenthesised/`formatted` position at the literal, API-007 library only); IDIOM-011 (for-header variable, `var` and bracketed targets not judged, arrow case is a finding, JDK `String`, for update and enhanced-for variable pass).
- 28 Dec freezes under standing approval 4: ANN-A 6f536eefd7380b142f74fdd5e167579d3b5c8dcac384c066f555a7a598718c8a; TEST-A 91a9214b1eeb1230ede926cc6d83e9906d88338c21aed16936af9bf7ebce4d60; API-B d8be4a653bcb64d2b5062c2fafcee634e1bd6e47441a71ad0e36b9d7f7399139; IDIOM-C 545fb566824ba1a2f9cb46ae477c92ece10cdbbbf126510b01c6c1b11795f642. SEC clauses still being written.
- 28 Dec: re-saved manifests (SEC clauses added to the tree; ANN-004 default-value samples added, approved reading): ANN-A 7ab5e61174a669c6087eea76bf3b8630198db5f0718e0c9ad9f0a5d37c44d61b; TEST-A ea815d0826ea5f1779b727e4cebc6d10d74d910548ea5000b6b5fed0298b3dee; API-B 2e7c76bc5fab6cd985d57bb64b5b2ab9db91c537b90a4f0bd8761f1e12583a5a; IDIOM-C 0805f3a6002cb5a80988936e9cfcb784f039f292294b70511715aa20502e2a9c. SEC clauses committed (86a05c12), not frozen: nine readings (18 to 26) wait for Jon.
- 28 Dec: R-31 IDIOM-011 merged (verifier pass; 7 survivor samples added; IDIOM-C afcb0d17b6c3354e995b5b4f3b29f3dd1610a38924407089dd20a7ad3d9076d5; gates green).
- 28 Dec: R-33 ANN-001 to 004 merged (verifier pass; ANN-001 survivor samples added; ANN-A a3318ec8069e497621952b86cb4aa19856ed29b084ee21a609c5f95e3554ca2e) and R-35 TEST-001/002 merged (verifier fail on unstated behaviour fixed to the approved text, survivor samples added; TEST-A 879d07c6ba82b17a970d34bc4fc7650cff52f43aaefbcaf61e2bed9cfb4677b6); gates green, 3221 tests.
- Jon 28 Dec approved readings 18 to 26 (SEC) as recommended: SEC-002 and SEC-003 qualified forms reported at the first token (java); anonymous ObjectInputStream subclass is a finding (text says 'a named class'); SEC-004 formatted receiver counts as an operand; every call of executeQuery etc. judged with or without a receiver; text block counts as a string literal (SEC-001, 002, 004); number literal operand is a finding; trailing underscore fails; only the first argument of the query call is judged; SEC-001 trim().getBytes() passes. Standard-drafter amends SEC-001 to 004 text/position rows; clause author adds samples for the unsampled forms.
- 28 Dec: SEC samples for readings 18 to 26 committed (99806b55); SEC-A frozen, SHA-256 93c91bba64ec47d197c349520657666f421c5ec4c137db373b344c62f7f8f1fb. R-28 (API-007 to 011, api_output, api_text, built_text, jdk_use) merged; gates green (test 3325). Next: R-34 SEC implementer, then verifier.
- 28 Dec: Jon agreed K-9 (27 failing files, 6 near-misses; corpus plan section 2 updated) and R-36 run by a general-purpose agent, read-only except java/docs/design/java-part2-amended-check.json (clause-author guard cannot read java/docs/design). R-34 implemented (worktree agent-ac27c7d462a85e33d), verifier running.
- 28 Dec: K-9 done (corpus_lint passes, 215 files). K-10 (run checker on all corpus files; fix 2 near-misses and 8 failing files that now break new rules, add API-007 to 2 legacy files' breaks) waits for the SEC merge. R-36 done (58 covered, 4 gaps; samples being added). SEC verifier failed on missing samples; readings 27 and 28 (SEC-002 text block with line end, SEC-004 this.X constant) with Jon.
- 28 Dec: Jon approved (yes agree to recommendation): IMP-004 white space = space, tab, form feed (not U+00A0); reading 27 SEC-002 exact value, text block ending in a line end is NOT a finding, and ' MD5' is not; reading 28 SEC-004 this.SQL.formatted is a finding. Gap samples (IMP-004, CLS-005, CLS-006, ERR-002) committed 5a0167fc, pass on merged code. SEC-002 pass samples being added, then SEC-B freeze.
- 28 Dec: R-34 (SEC-001 to 004, security.py) merged after SEC-A re-freeze ed14f259..., verifier survivors covered by samples and unit tests; gates green (test 3394). All 135 rules implemented. Next: K-10 (run checker over corpus and comfort files), then acceptance A-1 to A-6.
- 28 Dec: K-9, K-10 and R-36 done: all 215 corpus files and 6 comfort files match the 135-rule checker. Next: acceptance A-1 to A-6 (hardener).
- 28 Dec: R-23 to R-25 marked done: their samples were committed (5dedcab9), pass on the merged code (golden_one passes for TYPE-001, IMP-003, IMP-004, NAME-011); no separate verifier round, the A-5 mutate run covers all 135 rules.
- 28 Dec: A-1 merged (test_comfort.py, make py-run); gates green (test 3403). Nine rules apply to no comfort file (observation only). Branch gate 30 lines and 26 arcs short: A-5. Next: A-2 brief; A-3 and A-4 running.
- 28 Dec: A-3 merged (test_determinism, test_safety, test_safety_waivers, test_system_support). Reading 29 (stdout UTF-8 whatever the locale; __main__.py does not reconfigure; recommendation: reconfigure as Markdown does) put to Jon.
- 28 Dec: A-2 merged (make_corpus.py, test_corpus.py, test_make_corpus.py, corpus/expected.json, make py-corpus); gates green (test 3519). Notes for B-4/doc tidy: corpus plan section 4 says LAY-004 failure has trailing spaces and bytes.json has a lone CR; the files have a blank last line and no lone CR entry. A-4 running; A-5 next.
- 28 Dec: A-4 merged (test_encoding.py, test_limits.py). Readings put to Jon: 29 (stdout UTF-8 in every locale; A recommended), 30 (five-second limit: 5,000-branch else-if chain and 20,000-line file give exit 3; A = add a performance task sharing one tree walk, no change to results), 31 (one column per undecodable byte in LAY-001/002; A = keep and add a sentence to the standard's positions section). Next: A-5 and A-6 after Jon answers.
- 28 Dec: Jon approved readings 29, 30, 31 as recommended. 29 (stdout and stderr UTF-8 in __main__.py) goes to A-5; 30 is new plan task A-7 (rules share one tree walk; five-second limit held at full size); 31 is one sentence in the standard's position section (standard-drafter amend: one column for each undecodable byte in a file that is not UTF-8).
- 28 Dec: A-7 merged (shared tree walk: nodes.py, rules/base.py, rules/optional.py; test_limits runs all 135 rules at full size). 5,000-branch else-if chain 1.1 s (was 5.3 s, exit 3), 20,000-line file 1.1 s; corpus record unchanged; gates green (test 3606). Next: A-5 (coverage, mutate, Python standard, reading 29 UTF-8 stdout), then A-6.
- 28 Dec: A-5 part 1 merged (reading 29 UTF-8 stdout and stderr in __main__.py with test_main.py; coverage tests test_branches_*.py; newer.find_in_tokens removed); agent reports 100 per cent lines and arcs; gates green (test 3634). Branch gate to be re-run on main. Observation for a reading: a step or assignment in a package annotation (@A(x++)) counts as a change outside construction for IMM-001 and a creation there is judged by CONC-001 as outside a factory. Mutation (A-5 part 2) running; Python-standard clean-up next.
- 28 Dec: A-5 part 2 (mutation, 132 of 135 rules; TYPE-004, STRUCT-007, STRUCT-009 cannot be mutated: tool defects) done; samples for survivors committed 69f8be4c; SEC-002 text-block backslash continuation fixed (SEC-C freeze 72fea708...); branch gate on main passed with 0 lines and 0 arcs missed before that fix (re-run at the end). Open readings for Jon: 32 (FLOW-008 class A { ; }, recommend finding), LAMBDA-005 position of a bracketed receiver, package-annotation corner (IMM-001/CONC-001). A-5c Python-standard clean-up running.
