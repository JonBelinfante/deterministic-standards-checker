# Java standard: proxy rule test

Status: run on 21 December 2026 (task java-proxy, seed 1, sample 20). Model: `python/docs/design/python-standard-proxy-test.md`. A proxy rule is kept only if it flags no acceptable code. This note recommends; Jon decides.

## Method

- Throwaway detectors (regex and brace counting, no parser) are in `java/docs/design/proxy/`. They were run in nine batch files: `batch1.py`, `batch2.py`, `batch3a.py`, `batch3b.py`, `batch4.py`, `batch5.py`, `batch6.py` and `batch7.py`. A batch holds 3 to 12 rules, because the tool saves any output over about 30 KB where an agent cannot read it. Running all rules at once printed 147 KB, and a first batch of 14 rules printed 38 KB. Neither output was read or used. `batch3.py` is the 14-rule batch, run again as 3a and 3b. `detectors.py` holds all the detectors in one file and was only run in the unreadable full run.
- Each batch ran over the 1,332 files of the proxy set (Tomcat coyote and catalina, jsoup, langchain4j-core, spring-petclinic) with seed 1 and sample 20. Every run had `problems` empty. No file in the held-back set was read.
- Per the drafter's note, no file has a `// java-kind:` line. A file with a JUnit or TestNG import or `@Test` is a test, one with `public static void main` is an application, any other is a library. Rules for applications and libraries only return nothing on a test. STRUCT-003 was not judged.
- I read about 100 sampled hits in their files, at the hit line. For each rule I read between 0 and 7 hits. Hit counts are the totals the tool printed. The sample is 20 hits at most, taken in file order, and is not a random draw across the repositories.
- Lines in hits from IMM-001, IMM-002 and IMM-003 are the start of the white space before the declaration, so they can be a few lines early. This does not change a verdict.
- STRUCT-009 needs the file path. `proxy_run` passes a detector only the text, so it was not tested.

## Results

Hits are the totals printed, with the number of files in brackets. "Read" is how many sampled hits I read.

| Rule | Hits (files) | Read | Verdict | Reason |
| --- | --- | --- | --- | --- |
| STRUCT-007 | 27 (27) | 3 | **Narrow** | 18 of the 20 sampled are `package-info.java`, which declares no type. Exempt `package-info.java` and `module-info.java`. `ToolSource.java` (one interface with nested records) was also flagged, which I put down to the detector. |
| STRUCT-009 | not run | 0 | **Not tested** | Needs the file path; a detector gets only the text. |
| STRUCT-010 | 143 (143) | 0 | **Keep** (reading 1) | Fires on exactly the files over 500 lines: 11 per cent of the set, including `Request.java`, `Connector.java` and `AccessLogValve.java`. A numeric choice, not a false positive. Hits not read. |
| LAY-005 | 14,890 (1,076) | 3 | **Keep** (reading 1) | The three read are long Javadoc and code lines, true findings. 81 per cent of files fail, because Tomcat and jsoup wrap at 120. A choice of limit, not an error. |
| NAME-004 | 245 (128) | 4 | **Narrow** | The Tomcat hits read are `private static final long serialVersionUID`. Java serialisation fixes that name. Exempt it. jsoup's `charsetPattern` (a `static final Pattern` in lowerCamelCase) is a true finding. |
| NAME-009 | 1,357 (374) | 4 | **Keep** | All four are real one-letter names (`BufferedWriter w`, `Manager m`, `char[] c`). Some are parameters named by the interface they override, so the finding is low value but not wrong. |
| IMP-002 | 11 (10) | 3 | **Keep** (provisional) | I read only the import lines. I could not confirm in the file whether the names are used in Javadoc outside the forms the rule counts. |
| IMP-004 | 1,048 (710) | 4 | **Keep** (reading 1) | Two kinds of hit. langchain4j files put the static block after, or among, the others, which is a true finding. Tomcat and jsoup group imports with blank lines (`java.*`, then `org.*`), which this rule bans. That is 53 per cent of files. |
| TYPE-001 | 88 (52) | 3 | **Narrow** | `LinkedHashSet<String>` returned from a private helper (`CookieUtil`) is a choice of order. The fix text offers no ordered interface. Java 21 has `SequencedSet` and `SequencedMap`: name them in the fix, or leave out `LinkedHash*`. |
| TYPE-002 | 0 (0) | 0 | **Keep** (no evidence) | No hit in 1,332 files. The proxy set is free of raw types or my detector is wrong. It tests nothing. |
| FUNC-002 | 645 (252) | 0 | **Keep** | Hits not read. A length count. |
| FUNC-003 | 65 (43) | 1 | **Keep** | `appendEscaped` with 6 parameters: true. |
| FUNC-004 | 1,971 (195) | 1 | **Keep** | `AuthenticatorBase` has `if`, `if`, `if`, `if` four deep: true. The count is high because each over-deep block is a hit, not each method. |
| FUNC-005 | 200 (105) | 1 | **Narrow** | `AttributeRange.equals` is a chain of `if (...) return false;` with 5 returns, the usual way to write `equals`. Exempt `equals` and `compareTo`. |
| FUNC-006 | 146 (86) | 1 | **Keep** | `spaceAsPlus` chooses between `'+'` and `"%20"`: true. |
| NUM-001 | 1,774 (235) | 2 | **Narrow** | `fields[19] = new HeaderField("accept", null)` in `Hpack` (the numbers are the RFC 7541 table indexes) and `maxPostSize = 2 * 1024 * 1024` in an instance field are acceptable. Naming every table index is noise. Exempt array indexes and instance-field initialisers, and judge only literals in conditions and arithmetic. If that cannot be decided, drop. |
| FLOW-007 | 14 (9) | 2 | **Keep** | `Catalina` argument parsing: true. `HtmlTreeBuilderState` was a detector artefact (my detector let a non-literal branch sit in the chain; the rule text does not). |
| IDIOM-001 | 946 (46) | 1 | **Keep** (reading 3) | `case ascii: return ...;` has no fall-through, so the harm the rule names is absent, but it is a plain style rule. Concentrated in parsers (jsoup `TokeniserState`). |
| IDIOM-002 | 5 (4) | 1 | **Keep** | `CssMatching`: every arm returns: true. |
| IDIOM-003 | 1 (1) | 1 | **Keep** | `QueryParser`: every arm assigns `nodeType`: true. |
| IDIOM-004 | 377 (129) | 2 | **Keep** | Cast after `instanceof` in `Element` and `ContainerBase`: true. Common in code that predates Java 16. |
| IDIOM-008 | 3 | 1 | **Keep** (unproven) | The one hit read, `Image.java`, has a private constructor that takes a `Builder`, so it does not fit the rule. My detector does not check the constructor, so this is the detector's fault, and I could not show a real false positive in three hits. |
| IDIOM-009 | 13 (11) | 2 | **Keep** | `Elements.forms` and `DeltaSession`: true. |
| IDIOM-010 | 5 (5) | 1 | **Keep** | `StringUtil.inSorted`: true. |
| LAMBDA-001 | 0 (0) | 0 | **Keep** (no evidence) | No hit in 1,332 files. It tests nothing. |
| LAMBDA-002 | 1 (1) | 1 | **Keep** | `name -> isNotNullOrBlank(name)`: true. |
| LAMBDA-003 | 2 (2) | 2 | **Drop** | Both are acceptable. `Regex.Matcher` has `boolean find()`, a domain interface that only has the shape of `BooleanSupplier`. `Heartbeat` has `void heartbeat()`, the shape of `Runnable`, which my detector wrongly counted as a `java.util.function` type. A shape match does not show the author should have used the standard type. |
| LAMBDA-004 | 61 (58) | 3 | **Drop** (or narrow) | `ChatMessage`, `Heartbeat` and `PromptTemplateFactory` are single-method interfaces that are meant to be implemented by classes, not written as lambdas. 58 files of 1,332 flag a design choice. If kept, narrow to an interface that is already used as a lambda target in the same file. |
| CLS-001 | 153 (144) | 3 | **Narrow** | The hits are jsoup facade classes with many overloads and `Elements`, a collection wrapper. Count distinct method names, not overloads, and say what the rule does for a wrapper that implements `List`. The rest of the hits I did not confirm. |
| CLS-002 | 95 (92) | 3 | **Keep** (reading 5) | `CharacterReader`, a tokeniser with many state fields, is the typical hit. The rule text says it is "a proxy and proves nothing", so it flags real cohesive classes by design. Jon should confirm the limit. |
| CLS-003 | 223 (206) | 3 | **Drop** | 15 per cent of files. jsoup `Comment.java` is a tiny, cohesive class of overrides and is flagged, because the measure ignores state held in the parent class. The count tests inheritance, not cohesion. |
| CLS-004 | 56 (56) | 3 | **Narrow** | The list finds real utility classes (`RequestUtil`, `FilterUtil`, `StructuredPrompt.Util`), but also Tomcat's domain type `Manager` (the session manager, `DeltaManager`). Drop `Manager` (and probably `Helper`) from the list of banned suffixes. |
| CLS-006 | 40 (13) | 3 | **Keep** | Mostly langchain4j filter classes (`IsEqualTo` and others) whose `equals`, `hashCode` and `toString` lack `@Override`: true. `ChatExecutor.build()` was a detector artefact. |
| ERR-001 | 200 (100) | 2 | **Narrow** | `catch (IOException ignored) {}` around `reader.close()` (jsoup) and `catch (Exception e) { // Failed to check version - ignore }` (Tomcat) are deliberate. Exempt a `try` whose body is only a `close()` call. The comment-does-not-count clause is a house choice; Jon should confirm it. |
| ERR-002 | 466 (147) | 1 | **Narrow** | `Connector.pause` catches `Exception` and calls `log.error(msg, e)`. That is handling. The rule allows only a `throw` or `main`, yet ERR-003's fix says to log with the exception. Allow a body that passes the caught variable to a call. |
| ERR-004 | 129 (42) | 1 | **Keep** | `writeVMState ... throws Exception`: true. |
| ERR-005 | 1 (1) | 1 | **Keep** | `ExpiresFilter` throws `RuntimeException` without the cause: true. |
| ERR-006 | 7 (6) | 2 | **Keep** | `AbstractCatalinaTask` and `DefaultServlet` close a stream in `finally`: true findings. My detector also counts a variable assigned after its declaration, whereas the rule text needs `new` at the declaration, so `DefaultServlet` may be outside the real rule. |
| IMM-001 | 8 (8) | 1 | **Keep** | `StringBuilder accum` never reassigned: true. |
| IMM-002 | 62 (15) | 2 | **Keep** | `Tag.Known` and the other public static non-final flags: true. |
| IMM-003 | 42 (17) | 2 | **Keep** | `AprLifecycleListener.tcnMajor` and other mutable statics: true. |
| IMM-004 | 18 (15) | 1 | **Keep** | `Entities.multipoints = new HashMap<>()`: true. |
| IMM-005 | 153 (117) | 1 | **Narrow** (unconfirmed) | `ChoiceQuestion.options()` returns its field, but the field may already hold a copy made in the constructor. The rule looks only at the declaration. Also exempt a field assigned from `copyOf` or `unmodifiable...` in a constructor. I did not open the constructor. |
| OPT-001 | 20 (12) | 1 | **Narrow** | `@Nullable ArrayList<...> copyCustomizers` in jsoup states in its signature that null is possible. Exempt a method annotated `@Nullable`. |
| OPT-002 | 438 (151) | 3 | **Narrow** | `@Nullable Element aboveOnStack` (jsoup) is declared; `getCombinedPath` (Tomcat) is a true finding; `jmxExecute ... return null;` is a hook of a base class declared elsewhere. Exempt `@Nullable`. |
| OPT-004 | 27 (10) | 2 | **Drop** | `options != null && options.invocationId() != null ? ...` and `ra != null && ra.getContent() != null` are short guards, and an `Optional` chain is longer and no clearer. |
| OPT-005 | 143 (58) | 1 | **Narrow** | `String val = map.get(name); if (val != null) return val;` is one lookup and acceptable. Keep only the same-expression form (`map.get(k) != null`), which is a double lookup that `containsKey` replaces. |
| API-001 | 20 (13) | 6 | **Narrow** | 5 of 6 are forced by an API: Servlet `getRequestURL()` returns `StringBuffer`, `javax.naming` returns `Hashtable`, `MessageFormat.format(..., StringBuffer, ...)`. Only `ToolCallBuilder.arguments` is a free choice. Drop `StringBuffer` from the list, or exempt a signature that overrides. |
| API-002 | 68 (24) | 0 | **Keep** (unread) | Hits not read. Servlet and JDK APIs that take or return `Date` may force the type in the same way as API-001. |
| API-004 | 5 (2) | 1 | **Keep** | `Catalina` calls `System.exit(1)` outside `main`: true by the rule. |
| API-006 | 23 (2) | 1 | **Narrow** | `DefaultInstanceManager` calls `trySetAccessible()` to invoke `@PostConstruct` methods: reflection is the job of that code. The other file hit, `WebappClassLoaderBase`, I did not read. Exempt a call on a `Method` or `Field` obtained by reflection in the same method, or accept that a container fails here. |
| CONC-001 | 13 (10) | 2 | **Narrow** | `TcclThreadFactory.newThread` has to call `new Thread(...)`, and `CatalinaShutdownHook extends Thread` exists to be passed to `addShutdownHook`, which takes a `Thread`. Exempt a `newThread` method and a thread given to `addShutdownHook`. |
| CONC-002 | 123 (41) | 1 | **Keep** | `public synchronized void addValve`: true. |
| DOC-001 | 1,284 (277) | 7 | **Keep** (reading 5) | All seven read are true by the text: a public constructor, accessor or builder method with no `/** */`. 21 per cent of files fail. Petclinic's `Person` getters and setters and jsoup's `quirksMode()` are typical. `equals` without `@Override` (`IsLessThanOrEqualTo`) is also a CLS-006 finding. A true count, not an error, but it is a large policy choice. |
| DOC-003 | 890 (274) | 8 | **Narrow** | The one-line comments (`CssMatching.isQuirksMode`, `StringUtil.trimAsciiWhitespace`, `Range.sourceRange`) and `ScaleQuestion.from` (only `@since`) are true by the text. But `RealmBase.hasRole`, `JarWarResourceSet.getArchiveEntry` and `InterceptorSF.storeChildren` are `@Override` methods whose comment is `{@inheritDoc}` plus an extra paragraph. The text exempts only a comment that is only `{@inheritDoc}`. Exempt any comment that contains `{@inheritDoc}`, and consider limiting the rule to the methods DOC-001 covers. |
| DOC-004 | 985 (268) | 7 | **Narrow** | True by the text: `Attributes.visibleIndex` (private, one-line comment), `AiMessage.Builder.attributes` (only `@since`), `ApplicationHttpRequest.getRequestDispatcher` (`@param`, no `@return`), `RoutingStreamingChatModel.route` (a fluent builder method). But `SSIFsize.process` and `CoyoteWriter.clone` are `@Override` methods with a one-sentence comment. Limit the rule to the methods DOC-001 covers and exempt `@Override`, or accept that every documented method needs a `@return`. |
| CMT-001 | 34 (17) | 3 | **Keep** | Commented-out statements in `HtmlTreeBuilderState` and `ChannelData`: true. `Strftime` keeps `// translate.put("s","seconds since epoch");` to record a gap: arguably acceptable, but it is code. |
| CMT-004 | 80 (54) | 3 | **Keep** (reading 1) | `@SuppressWarnings("unused")` on `Connection` is a true finding. `("unchecked")` on `(WeakReference<List<Element>>) userData.get(...)` is unavoidable; on `(AbstractReplicatedMap<K,V>) o` in `equals` it is avoidable with `<?,?>`. |

## Readings for Jon

1. **LAY-005, STRUCT-010 and IMP-004** are numeric or layout choices that many real files fail (81, 11 and 53 per cent). They flag no wrong code; they decide how much of the corpus conforms. Jon should confirm 100 columns, 500 lines and one unbroken import block.
2. **API-006, CONC-001, API-001 and ERR-002** flag code whose job is reflection, thread creation or an API's own types. Each has a narrowing above. Without it a container or framework cannot conform.
3. **OPT-004, LAMBDA-003 and CLS-003** are drops. For OPT-004 the readable form is the one the rule bans. LAMBDA-003 flags an interface that only has the shape of a standard one. CLS-003 flags small cohesive classes, because it cannot see state in a parent class. **LAMBDA-004** is a drop or a narrowing to interfaces used as lambda targets.
4. **CMT-004 and the no-waiver principle**: some `unchecked` casts have no workaround except a typed helper that needs the cast itself. Jon should say whether a generic cast from `Object` is acceptable.
5. **DOC-001, DOC-003 and DOC-004** are true by their text on about one file in five. They would fail the one-sentence Javadoc that jsoup writes, a petclinic getter with no comment, and an `@Override` with an inherited comment. Jon should decide whether the standard wants a `@param` and `@return` on every documented method (as written), or only on the public API that DOC-001 covers, with `@Override` and `{@inheritDoc}` exempt.
6. **CLS-002 and CLS-001** say in their own text that they are proxies. They flag real, cohesive classes (`CharacterReader`, `Elements`). Jon should confirm that is accepted, or that the count of overloads and the wrapper case are narrowed.

## What this does not prove

- STRUCT-009 was not tested: a detector does not receive the path.
- Hits were read in 0 to 8 samples a rule, taken in file order, so the first files in the set dominate. Rules with more than 100 hits (NAME-009, NUM-001, FUNC-004, IMP-004, IDIOM-001, LAY-005, DOC-001, DOC-003, DOC-004, CLS-001, CLS-003) were read for only a few hits. CLS-001, CLS-002, CLS-003, CLS-004, LAMBDA-004 and ERR-006 were read for two or three hits each, so a verdict of drop or narrow rests on little.
- The detectors are rough. TYPE-002 and LAMBDA-001 found nothing and I cannot tell whether that is the code or the detector. FLOW-007, STRUCT-007, IMM-005, IDIOM-008, CLS-006 and ERR-006 each had a hit I put down to the detector.
- The DOC-001 detector looks only for an explicit `public` or `protected`, so it does not see an interface method that is public by default. It also does not look at records' components or at an overriding method with no `@Override`. The count is therefore low, not high.
- Tomcat supplies most of the sampled hits and is written in the Java 17 style, so this says little about code in Java 21 idioms. langchain4j and petclinic are the modern part, and few hits came from them. Test files, applications and the kind line were guessed.
- Rules judged on one file cannot see overrides, forced API types, or the constructor of a field in another file. That is the main cause of narrowing here.
