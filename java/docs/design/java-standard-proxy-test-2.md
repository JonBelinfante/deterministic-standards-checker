# Java standard: proxy rule test, second run

Status: run on 21 December 2026 (task java-proxy-2, seed 1, sample 20). It re-runs the 23 rules the draft narrowed, after Jon's decisions (`docs/flavour-builds/java-state.md`, "Standard decisions taken"). The first run is `java/docs/design/java-standard-proxy-test.md`. This note recommends; Jon decides. Where Jon has already decided a rule (D2, D7, D8, D14), the verdict follows the decision and any new evidence is a reading.

## Method

- The detectors are throwaway and rough (regex and brace counting, no parser). They are copies of the first run's detectors, changed to follow the narrowed rule texts. The shared code is `java/docs/design/proxy/rerun_core.py`. Five small files load it and name the keys to run: `rerun_a.py` to `rerun_e.py`. `rerun_f.py` and `rerun_g.py` hold comparison variants (below). Each batch holds 3 to 7 rules, because output over about 30 KB cannot be read.
- Each run covered the 1,332 files of the proxy set (Tomcat coyote and catalina, jsoup, langchain4j-core, spring-petclinic), seed 1, sample 20. Every run printed `files_run` 1332, `problems` empty and `unreadable` empty. No held-back file was opened.
- A file with a JUnit or TestNG import, or `@Test`, is a test; one with `public static void main` is an application; the rest are libraries. Rules for applications and libraries return nothing on a test. No file has a `// java-kind:` line.
- The 20 sampled hits of a key span all four repositories and are listed by path. I read each sampled hit at its line. "Read" below is how many I read; a verdict rests on those only.
- Keys with a suffix are **sampling aids or comparison runs, not rules**: `-first` (only the first hit in each file, so 20 samples are 20 different files), `-none`, `-override`, `-dimexempt`, `-copy`, `-bits`, `-case`, `-table`.
- A detector gets only the text, never the path. STRUCT-008 (file name equals type name) needs the path, so it was **not tested**. A `package-info.java` is recognised by content (no type, a `package` line).

## Results

"Now" is the second run; "First" is the first run (STRUCT-008 was not in it). Hits are totals, with the number of files in brackets.

| Rule | Now | First | Read | Verdict | Reason |
| --- | --- | --- | --- | --- | --- |
| STRUCT-007 | 5 (5) | 27 (27) | 5 | **Keep** | The `package-info.java` exemption removed 22 hits. All 5 left are a second top-level type: the `LocalToolSource` record in `ToolSource.java`, `MemoryUserRule`, `WebdavStatus`, `SetDeployedFromServerXmlRule`, `MemoryGroupCreationFactory`. The first run put `ToolSource` down to the detector; that was wrong, it is a true finding. |
| STRUCT-008 | not run | not run | 0 | **Not tested** | Needs the file name. |
| NAME-004 | 173 (64) | 245 (128) | 12 | **Keep** | The `serialVersionUID` exemption removed 72 hits. All 12 read are true: `static final int timeout`, `static final String userAgent`, `static final Pattern charsetPattern`, `static final String Validator`, `static final int DefaultBufferSize`, `static final boolean aprStatusPresent` and so on, in lowerCamel or UpperCamel. |
| TYPE-001 | 88 (52) | 88 (52) | 10 | **Keep** | Unchanged. All 10 read are true (`LinkedHashSet<String>` return type, `ArrayList` and `HashMap` fields, `HashMap<String,String>` return). The new fix text (`SequencedSet`) covers the ordered case in `CookieUtil`. |
| FUNC-005 | 195 (102) | 200 (105) | 4 | **Keep** | The `equals` and `compareTo` exemption removed 5 hits. All 4 read are true: `ControllableInputStream.read`, `ExceptionMapper.mapHttpStatusCode` (7 returns), `matchDispatcher` (6), `RequestUtil.nextSlash` (5). |
| NUM-001 | 1,374 (209) | 1,774 (235) | 40 | **Narrow** | See "NUM-001" below. |
| ERR-001 | 175 (90) | 200 (100) | 12 | **Keep** | The `close()` exemption removed 25 hits. All 12 read are empty catches, so true by the text. 10 of them have a comment that says why (`// Ignore`, `// Not possible. NONCE_DIGEST uses an algorithm that JREs must support.`). By Jon's D13 a comment does not make the catch acceptable. |
| ERR-002 | 59 (32) | 466 (147) | 14 | **Keep** | Passing the caught variable to a call (a logger) removed 407 hits. All 14 read are true: `catch (Exception e)` that falls back, returns null or ignores. About half are deliberate fallbacks (reflection probes, `return false`), which the rule still flags. |
| IMM-005 | 131 (100) | 153 (117) | 10 | **Narrow** | The constructor exemption (`List.of`, `copyOf`, `unmodifiable`) removed 22 hits. Of 10 read: 2 are acceptable, because `ToolSpecification` and `BatchResponse` set the field with `copy(builder.x)`, a project helper that is not on the list; 2 are by design (`Element.ensureChildNodes` lazily creates its list, `InvocationParameters.asMap` is documented as a mutable view); 4 are true (`Owner.getPets`, `Vets.getVetList`, and the `@Override` accessors `HttpConnection.multiHeaders` and `ApplicationHttpRequest.getParameterMap`); 2 I could not judge (`UserMessage.attributes`, `Request.getParts`, where the name may be a local). With `copy...(`, `unmodifiable...(` and `immutable...(` also exempt, 78 (62) remain (variant `-copy`). |
| OPT-001 | 17 (10) | 20 (12) | 9 | **Keep** (Jon's D8) | The `@Nullable` exemption removed 3 hits. 7 of 9 read are true. 2 are `@Override` methods whose base contract allows null (`JacksonJsonCodec.findSubtypes`, `ApplicationContext.getResourcePaths`, the Servlet API). OPT-002 exempts `@Override` and OPT-001 does not; see reading 2. If OPT-001 exempted it too, 13 (7) would remain (variant `-override`). |
| OPT-002 | 381 (130) | 438 (151) | 28 | **Keep** (Jon's D8) | See "OPT-002" below. |
| OPT-004 | 27 (10) | 27 (10) | 9 | **Keep** (Jon's D2) | Unchanged evidence. All 9 read are short guards (`ra != null && ra.getContent() != null`, `options != null && options.invocationId() != null ? ...`) where an `Optional` chain is longer and no clearer, which is why the first run proposed a drop. Jon decided D2 (keep). |
| OPT-005 | 10 (5) | 143 (58) | 5 | **Keep** | The same-expression form leaves 10 hits. All 5 read are true: `children.get(name) != null` then another lookup, `postConstructMethods.get(clazz) != null`, `replacements.get(key) != null` then `get(key)` again. `containsKey` fits each. |
| API-001 | 14 (7) | 20 (13) | 8 | **Keep** (Jon's D14) | The `@Override` exemption removed 6 hits. Of 8 read, 3 are free choices (`ToolCallBuilder` field, `DefaultPromptTemplateFactory` local, `RequestUtil.getRequestURL` return type) and 5 are forced by a JDK or Servlet API: `Hashtable` passed to the `NamingContext` constructor, `Hashtable<?,?>` from JNDI `getEnvironment()` (2), `StringBuffer` passed to `MessageFormat.format`, `StringBuffer` from Servlet `getRequestURL()`. D14 says a forced type is not exempt, so those files cannot conform. |
| API-002 | 68 (24) | 68 (24) | 12 | **Keep** | Unchanged; the first run read none. All 12 read are true by the text: `new Date(...)` for logs and headers, `Calendar.getInstance()`, `Calendar.MONTH` constants, `SimpleDateFormat.parse` to `Date`. None was forced by a Servlet API (those take `long`). `TypeChecker` lists `Date.class` among the types a filter accepts, which is a domain need, but still a use. |
| CONC-001 | 9 (6) | 13 (10) | 7 | **Keep** | The `newThread` and `addShutdownHook` exemptions removed 4 hits. All 7 read are true by the text: 4 `extends Thread` classes, 3 `new Thread(...)`. One of the three, `ParallelNioSender`, is `new Thread(runnable, "Tribes-TLS-Sender")` inside a lambda that is a `ThreadFactory` but not a method named `newThread`. |
| DOC-003 | 385 (107) | 890 (274) | 9 | **Keep** | Restricting to the methods DOC-001 covers and exempting any `{@inheritDoc}` and `@Override` removed 505 hits. All 9 read are true: a Javadoc with a summary and no `@param` (`readToByteBuffer`, `trimAsciiWhitespace`, `StateJson.codec`, `addBooleanProperty`, `ChoiceQuestion.from`, `YesNoQuestion.from`), or only `@since` (`AiMessage.Builder.attributes`). |
| DOC-004 | 475 (123) | 985 (268) | 7 | **Keep** | Removed 510 hits. All 7 read are true: Javadoc with no `@return` (`CssMatching.hasClass`, `ParseSettings.normalizeAttribute`, `Selector.escapeCssIdentifier`, `ToolArgumentsParser.argumentsAsReadOnlyMap`, a builder `attributes`, `ChatModelRoutingRequest.chatRequest`, `DecisionModelInputUtils.transcript`). |
| CLS-001 | 66 (66) | 153 (144) | 4 | **Keep** (Jon's D7) | Counting distinct names and not counting `@Override` or one-statement getters and setters removed 87 hits. Of 4 read, 2 are cohesive large classes (`CharacterReader`, `W3CBuilder`) and 2 do more than one job (`Utils`, `DefaultInstanceManager`). The rule's own text says it is a proxy. |
| CLS-002 | 95 (92) | 95 (92) | 3 | **Keep** (Jon's D7) | Unchanged. The 3 read are data holders: `DefaultInvocationContext` (16 `final` fields), a builder with 11 fields, `CharacterReader`. They are cohesive, so the rule flags acceptable design, as its text says it may. |
| CLS-004 | 42 (42) | 56 (56) | 4 | **Keep** | Removing `Manager` removed 14 hits. All 4 read are bare utility classes (`CookieUtil`, `ServiceHelper`, `StructuredPrompt.Util`, `MigrationUtil`). |
| IDIOM-008 | 0 (0) | 3 (files not recorded) | 0 | **Keep** (no evidence) | With the constructor and accessor checks added to the detector, it finds nothing. The test shows nothing about the rule. |
| ERR-006 | 0 (0) | 7 (6) | 1 | **Keep** (no evidence) | The text now needs `Type name = new X(...)` at the declaration. The first run's hits (`AbstractCatalinaTask`: `InputStreamReader reader = null;` and later `reader = new InputStreamReader(...)`) are outside the text, so the detector finds nothing. See reading 6. |

## NUM-001

Rule as narrowed: a numeric literal other than -1, 0, 1 and 2 is allowed only in a `static final` initialiser, a `final` local, an enum constant argument, an annotation, an array subscript, or an instance-field initialiser. The detector implements each exemption.

- **Count now: 1,374 hits in 209 files** (16 per cent of the 1,332 files). First run: 1,774 in 235. The three new exemptions removed 400 hits.
- A literal that is an array *dimension* (`new byte[13]`) is not a subscript by the text, so it is a hit: 80 hits in 8 files. If dimensions are exempt too, 1,294 in 201 remain (variant `-dimexempt`). A literal in an interface field is treated as exempt (the field is implicitly `static final`); the text does not say so.
- **What I read.** 40 hits: 20 from the hit sample (weighted by hits, so a file with a table counts many times) and 20 from the first-hit-per-file sample (one per file). I sorted each into **acceptable** (a reviewer would not ask for a name: bit masks and shifts, table rows of a protocol, case labels that are a code table, JDBC parameter positions), **borderline** (a well-known value that has a name in an API: HTTP status, port numbers, `1024d * 1024d`, the length of a prefix string) and **true** (a name would help: `maxLength * 2 / 3`, `debug > 10`, `Thread.sleep(500)`, `1e-10`, `length < 8`, `data.length + 128`, `new byte[13]` for a frame, `padding(width, 30)`).

| Sample | Acceptable | Borderline | True | Total |
| --- | --- | --- | --- | --- |
| Hit sample (weighted by hits) | 11 | 3 | 6 | 20 |
| First hit of 20 files | 4 | 6 | 10 | 20 |
| Both | 15 (37.5 per cent) | 9 (22.5 per cent) | 16 (40 per cent) | 40 |

- **Share acceptable: 15 of the 40 hits read (38 per cent) are acceptable code; 24 of 40 (60 per cent) if the borderline ones count.** Weighted by files only, 4 of 20 (20 per cent) are acceptable and 10 of 20 (50 per cent) with borderline. A fifth of the hit sample is `HPackHuffman` table rows (4 of 20) and another tenth is bit shifts and masks in `ByteUtil`, so the hit-weighted figure leans toward acceptable code.
- **Which exemptions would remove the acceptable ones.** Of the 15 acceptable hits, 9 are a hex literal or a bit operand (`& 0xFF`, `<< 16`) or a `case` label, and 4 are table rows `codes[17] = new HuffmanCode(0xfffffee, 28)` (the hex literal is covered by the bit rule but the `28` is not). Variants on the proxy set (`rerun_g.py`):

| Variant | Hits (files) |
| --- | --- |
| NUM-001 as narrowed | 1,374 (209) |
| also exempt a hex or binary literal and a literal next to `&`, `\|`, `^`, `<<`, `>>`, `>>>` | 1,200 (196) |
| and a literal in a `case` label | 1,176 (194) |
| and a literal in a table row `a[i] = new T(...)` | 919 (194) |

- **The files barely move.** Under any of these narrowings about 194 files (15 per cent of the set) still fail. The table-row exemption removes 257 hits and no file, so it only tidies the count for table-driven files such as `HPackHuffman`; it makes no file conform.
- **Share left after narrowing** (my reading of which of the 40 each exemption would remove, not a re-run on those hits):

| Narrowing | Left of the 40 | Acceptable | Borderline | True |
| --- | --- | --- | --- | --- |
| bits and case | 31 | 6 (19 per cent) | 9 (29 per cent) | 16 (52 per cent) |
| bits, case and table rows | 27 | 2 (7 per cent) | 9 (33 per cent) | 16 (59 per cent) |

- **Recommendation: narrow** with the bits and case exemptions at least. They remove 198 hits and 15 files, and leave the rule at about half true and under a fifth acceptable. The table-row exemption is optional, and clears no file. The alternative is **drop**: even narrowed, about 194 files fail on a rule where two in five of the hits I read are borderline or acceptable.

## OPT-002

Rule: a method whose return type is a reference type other than a collection or `Optional` has no `return null;`, unless it is `@Override` or `@Nullable`. A `return` in a lambda is not counted.

| Exemption | Hits (files) |
| --- | --- |
| none (variant `-none`) | 765 (216) |
| `@Override` only (this is the first run's detector, and its 438 already had this exemption) | 438 (151) |
| `@Override` and `@Nullable` (the rule as decided, D8) | **381 (130)** |

- The `@Override` exemption removes 327 hits in 65 files; `@Nullable` removes 57 hits in 21 files more. The rule still flags about one file in ten (9.8 per cent).
- Of the 20 sampled hits, 17 are in Tomcat, which has no `@Nullable`, and 3 in langchain4j. Tomcat's style (return null for "not found", documented in the Javadoc) is the cause.
- **What I read.** 28 hits: 20 from the hit sample, and 8 of a first-hit-per-file sample (`-first`, 130 files). All 28 are `return null;` in a reference-returning method with no `@Override` and no `@Nullable`, so all are true by the text. At least 5 have a Javadoc that says null is returned (`ServiceHelper.loadFactory` "null if none", `Request.doGetSession`, `RequestFilter.getDeny`, `getExpression` "otherwise returns null", `JvmRouteBinderValve.getLocalJvmRoute` "or null"). One is acceptable code: `Document.expectForm` ends with `return null; // (not really)` after a call that always throws. Several others are getters of a property that may be unset (`getNoCompressionUserAgents`).
- **Recommendation: keep** as decided in D8. The count after the two exemptions is 381 in 130 files. The rule is correct by its text but flags the "null means not found" style that the proxy set uses widely, so conformance will mostly come from migrating Tomcat-style code.

## Readings for Jon

1. **NUM-001.** Choose between the narrowings above and a drop. See the section.
2. **OPT-002 is exempt for `@Override`, OPT-001 is not.** Two of nine OPT-001 hits read are overrides of an API that allows null (Jackson `findSubtypes`, Servlet `getResourcePaths`). D8 kept OPT-001 as drafted. Exempt `@Override` in OPT-001 as in OPT-002 (13 hits left instead of 17), or leave it.
3. **IMM-005.** A project helper `copy(...)` that the draft does not list sets the field in two of the ten hits read. Add a call whose name starts with `copy`, `unmodifiable` or `immutable` to the exemption (78 left instead of 131), or keep the list as it is.
4. **CONC-001.** A `ThreadFactory` written as a lambda (`runnable -> new Thread(runnable, "name")`) is flagged, but a method named `newThread` is not. One of seven hits read. Exempt a lambda that is the argument of a `ThreadPoolExecutor` or `Executors` call, or leave it.
5. **API-001.** 5 of 8 hits read are forced by a JDK or Servlet API, and D14 does not exempt them. Those files cannot conform. D14 stands unless Jon says otherwise.
6. **ERR-006.** The text needs `new` at the declaration, so the usual older pattern (declare `null`, assign inside the `try`, close in `finally`, as in `AbstractCatalinaTask`) passes. As written the rule finds nothing in the proxy set. Keep it as a rule for the newer style, or widen it to an assignment of `new` in the same method.
7. **Correction to the first run.** `ToolSource.java` was put down to the detector; it holds a second top-level type and is a true STRUCT-007 finding.

## What this does not prove

- STRUCT-008 was not tested.
- IDIOM-008 and ERR-006 have no hit from the detector. That is no evidence for either rule.
- I read between 0 and 40 hits a rule (for most, 4 to 14). The sample is 20 hits at most, drawn by the tool with seed 1. A verdict rests on what I read; for IDIOM-008, ERR-006 and STRUCT-008 there is none.
- The detectors are rough. They do not parse. They follow the narrowed texts but approximate some: ERR-001 finds the `try` for a `catch` by walking back over braces; CONC-001 treats a class that extends `Thread` as passed to `addShutdownHook` if the file calls that method and creates the class with `new`; DOC-003 and DOC-004 do not see an abstract interface method (no body) and apply the "covered" test of DOC-001 only roughly; IMM-005 looks up a field by name across all types of the file, so a local variable of the same name can be taken for a field (`Request.getParts` may be an example).
- The NUM-001 classification into acceptable, borderline and true is my judgement and Jon may draw the line differently. The first-hit-per-file sample favours the top of a file, where constants and fields are. The NUM-001 narrowings were counted on the whole set, but my share figures come from 40 hits.
- The variants (`-none`, `-override`, `-copy`, `-bits` and the rest) show counts only. I read 4 hits of IMM-005 `-copy` and none of the others.
- Test files and application files are guessed from imports, `@Test` and `main`. Tomcat supplies most hits and is in the Java 17 style; jsoup, langchain4j-core and petclinic are the more modern part.
- Rules judged on one file cannot see overrides in another file, forced API types, or a constructor in a parent class.
