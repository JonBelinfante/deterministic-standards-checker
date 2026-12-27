# Java standard: proxy test 5 (the Part 2 candidate rules)

Task java-proxy-part2. Seventeen candidate rules from `java/docs/design/java-part2-candidates.json` (key `new_rules`): JAV-FLOW-009, FLOW-010, FLOW-011, CLS-007, NAME-012, TYPE-005, API-007, API-009, API-010, SEC-002, SEC-003, SEC-004, IDIOM-011, DOC-006, DOC-007, LAMBDA-005 and ANN-001 (ANN-001 is in the brief but missing from the file's `proxy_candidates`). The proxy set only (1,332 files in spring-petclinic, jsoup, langchain4j-core and tomcat), seed 1, sample size 20. No held-back file was opened. `problems`, `unreadable` and the `ERRORS` key were empty or zero in every run. The detectors are throwaway and are in `java/docs/design/proxy/` (`part2_core.py` holds them; `part2_a.py`, `part2_b.py`, `part2_c.py`, `part2_d.py` give the base keys, and the other `part2_*.py` files give variants, controls and the reading aids). Each rule is run on its own Fails and Passes example when the file loads. Nothing in the standard, the candidate file or a rule text was edited.

Kind is not declared in the proxy files, so a detector treats a file as a test when it imports JUnit or TestNG or has `@Test`, as an application when it has `public static void main`, and as a library otherwise. The proxy set holds almost no test files (API-007 and API-009 found none in them).

## Results

I read the sampled hits in their files where the table says so. Three classes: **true** (the code is what the rule is for), **acceptable** (the rule should not flag it, or the file cannot conform), **detector error**. A rule that is stricter than the Google Java Style Guide is not acceptable code by that fact alone.

| Rule | Hits | Files | Sample read | True | Acceptable | Detector error | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FLOW-009 | 8 | 5 | 8 of 8 | 8 | 0 | 0 | keep (reading for Jon) |
| FLOW-010 | 30 | 16 | 20 of 20 | 8 | 11 | 1 (fixed) | narrow |
| FLOW-011 | 62 | 32 | 20 of 20 | 6 | 14 | 0 | drop |
| CLS-007 | 1 | 1 | 1 of 1 | 1 | 0 | 0 | keep |
| NAME-012 | 310 | 115 | 40 of 310 (two samples) | 11 | 29 | 0 | drop |
| TYPE-005 | 21 | 10 | 19 of 20 | 3 | 16 | 0 | drop |
| API-007 | 13 | 5 | 13 of 13 | 7 | 6 | 0 | narrow |
| API-009 | 1 | 1 | 1 of 1 | 1 | 0 | 0 | keep |
| API-010 | 39 | 25 | 18 of 20 | 4 | 14 | 0 | narrow |
| SEC-002 | 1 | 1 | 1 of 1 | 1 | 0 | 0 | keep |
| SEC-003 | 1 | 1 | 1 of 1 | 0 | 1 (cannot conform) | 0 | keep |
| SEC-004 | 0 | 0 | none to read | | | | keep (thin evidence) |
| IDIOM-011 | 0 | 0 | none to read | | | | keep (thin evidence) |
| DOC-006 | 36 | 36 | 6 of 20 | 6 | 0 | 0 | keep |
| DOC-007 | 6 | 5 | 6 of 6 | 6 | 0 | 0 | keep (reading for Jon) |
| LAMBDA-005 | 0 | 0 | none to read | | | | keep at 6 |
| ANN-001 | 123 | 24 | 20 of 20 | 20 | 0 | 0 | keep |

The FLOW-010 row counts the 20 sampled hits of the first run: one of them, a second hit at `StreamParser.java:269`, came from a ternary scan that did not stop at a `}` (see the detector notes) and is the one detector error. After the fix the rule has 30 hits in 16 files, not 32 in 17.

## Rule by rule

### JAV-FLOW-009 (a `switch` statement over strings or a same-file enum has a `default`)

8 hits in 5 files, all in string switches: jsoup `HtmlTreeBuilder.java:107, 850`; tomcat `NamingContextListener.java:376`, `StandardWrapper.java:444`, `StatusManagerServlet.java:331, 340`, `SSIServletExternalResolver.java:264, 351`. Controls: 29 string switch statements, 21 with a `default`; 4 switches over part of a same-file enum (all with a `default`, so 0 hits); 6 over every constant of a same-file enum; 56 over other identifiers (not judged).

All 8 are the pattern the rule is for: a value no `case` names passes through with no word. None hides a bug. In each the code intends to ignore the other values (`StandardWrapper` fills an `allow` set from the methods it knows, `StatusManagerServlet` reacts to three MBean types). One line makes the intent plain (`default -> { }` or `default: break;`). Keep.

### JAV-FLOW-010 (no assignment in a condition)

Per kind after the fix: `if` 14, `while` 15, `do` 1, `for` 0, `?:` 0. The `while` exemption in the text (a parenthesised assignment compared with `null` or a literal by `!=` or `==`) already removes 20 more `while` conditions (16 files). Without it there would be 50 hits.

Sample of 20 (before the fix): 11 acceptable, 8 true, 1 detector error.

- Acceptable (11): read-until-the-end loops that the text's exemption does not reach. `NamespaceBindings.java:36` compares with a name (`!= ScopeMarker`). `WebappClassLoaderBase.java:1025`, `IOTools.java:50, 83`, `XMLWriter.java:276`, `BufferedInputFilter.java:99`, `ChunkedInputFilter.java:197` use `>= 0`, and `NioReplicationTask.java:212` uses `> 0`. `StreamParser.java:269`, `CGIServlet.java:1472` and `IOTools.java:104` join the read to a second test with `&&`.
- True (8): `QueryParser.java:617` (`else if ((stepM = NthOffset.matcher(arg)).matches())`, which is the text's own failing example), five conditions of one `else if` chain in `DefaultInstanceManager.java:354, 369, 412, 415, 419`, `DefaultServlet.java:2352` (an assignment inside a long `&&` chain) and `Stream.java:1557` (`(canRead = isActive() && !isInputFinished())`).

The exemption is too narrow. A wider exemption was tried as a variant: any `while` whose assignments are each a parenthesised `(x = call)` compared (`!=`, `==`, `<`, `<=`, `>`, `>=`) with a value, the terms joined by `&&`. It leaves 18 hits (14 `if`, 1 `do`, 3 `while`). The `do` is `QueryParser.java:249`, the same read idiom in a `do ... while`, which is acceptable. Of the 3 `while` hits, `Stream.java:1557` is true and `CGIServlet.java:1472` is the idiom behind a double parenthesis, which my variant missed. About 15 of the remaining 18 are true. Recommendation: narrow the exemption as above; the `do ... while` form should be exempt too.

### JAV-FLOW-011 (no empty block as the body of `if`, `else`, a loop, `try`, `finally` or `synchronized`, or standing alone)

62 hits in 32 files: `if` 54, `else` 3, `while` 3, `for` 1, `do` 1. 61 of the 62 hold a comment; the one with no comment is the `do {} while (stepParser());` of jsoup `TreeBuilder.java:134`, which has its comment after the block.

Sample of 20: 14 acceptable, 6 true.

- Acceptable (14): a branch of an `if` / `else if` chain that holds a comment which says the case is deliberately a no-op (`// NO-OP - hasAuthConstraint remains true`, `// No command == list`, `// cool your heels, we're complete`, `// it's a comment, ignore it`): `AuthenticatorBase.java:560`, `NamingResourcesImpl.java:1182`, `HTMLManagerServlet.java:117`, `HTMLHostManagerServlet.java:81`, `HtmlTreeBuilderState.java:1566, 1601`, `WebdavServlet.java:2367`, `StandardSession.java:1349`, `ContextConfig.java:2896`, `RewriteValve.java:794`, `AbstractProtocol.java:1422`. Also loops whose work is in the header: `CharacterReader.java:336` (a scanning `for`), `TreeBuilder.java:134` (`do {} while (stepParser())`) and `CGIServlet.java:1511` (a drain loop with `// NOOP - just read the data`).
- True (6): `CGIServlet.java:1029` (`if (a || b) { // NOOP } else { ... }`, which is the negated condition), `StaticMembershipProvider.java:180` (an `if` with a comment and nothing else, dead), and four unfinished branches marked FIXME (`ResolverImpl.java:171, 216`, `RewriteValve.java:769, 772`).

The text says a comment does not make the block non-empty. In this code the comment is what says the case is deliberate. Recommendation: drop. If Jon prefers to keep it, the only narrowing that fits the evidence is to let a comment count, which leaves 1 hit and so no rule.

### JAV-CLS-007 (an unused private field or method)

1 hit: `TokenQueue.java:533`, `private static final char[] CssIdentifierChars = {'-', '_'};`, the name appears nowhere else in the file. True. The detector looked at 4,384 private fields and 1,280 private methods in 1,332 files. 324 fields and 436 methods appear exactly twice (declaration and one use) and are correctly not reported. No annotated unused member exists. The detector can see the pattern, and well-kept code rarely has it. Keep. The proxy set has no JSON-bound plain fields of the kind the candidate note worries about, so the framework case is not shown.

### JAV-NAME-012 (a no-parameter `boolean` method starts with `is`, `has`, `can`, `should` or `try`)

310 hits in 115 files, of 698 `boolean` methods with no parameters in non-test files. 227 hits (73 per cent, 77 files) have the first word `get` (`getAutoDeploy()`, `getSoKeepAlive()`); 83 do not.

Two samples read: 20 of the whole key and 20 of the 83 non-`get` hits (seed 1 each).

- First sample: 16 `getX()` accessors (Context, Host, Manager, `RequestFacade`, `StandardContext`, the `*MBean` interfaces, valves), 2 predicates (`ignoreHttpErrors()`, `matchesWord()`), 2 actions that return a success flag (`listenerStart()`, `validateUpgradeToken()`).
- Second sample: 7 predicates with no verb (`followRedirects()`, `usingRe2j()`, `expired()`, `wantsNodes()`, `preserveWhitespace()`, `matchesWhitespace()`) and 13 actions that return a success flag (`consumeWhitespace()`, `checkByteBufferEof()`, `filterStart()`, `doListen()`, `disable()`, `fill()`, `skipCRLF()`, `asyncError()` and others).

Over the 40: 11 are true (a yes-or-no question named without a prefix), 16 are `getX()` bean getters that a framework binds by name (Tomcat's attribute and JMX binding; I take that from the interface names and did not check the binding code), and 13 are actions that return a flag, which the text calls findings and its own reason calls shaky. 29 of 40 (72 per cent) are acceptable or doubtful. Exempting `get` leaves 83 hits of which 13 of the 20 read are actions. Recommendation: drop.

### JAV-TYPE-005 (a declared type whose last word is `Impl`)

21 hits in 10 files, all tomcat. Of the 20 sampled, 19 read (`StandardContext.java:2074` was not read).

- Acceptable (16): 14 are `NamingResourcesImpl` (`Context.java:483, 491`, `Server.java:47, 55`, `StandardServer.java:107, 238, 244`, `FailedContext.java:631, 636` and others). `NamingResourcesImpl` is a class with no `NamingResources` interface in the files I saw, so the `Impl` suffix does not mark an implementation of an interface, which the rule's reason assumes. 2 are `AsyncContextImpl` (`Request.java:422, 1722`), an internal type whose methods the caller needs. 1 is `McastServiceImpl impl` (`McastService.java:57`), a class with no interface of that name.
- True (3): `MemberImpl` in `McastService.java:66`, `McastServiceImpl.java:85, 176`; a `Member` interface exists. I did not check whether the code needs `MemberImpl`-only methods.

Recommendation: drop. It is a name proxy, and the one repository that has the suffix uses it for classes with no interface. Locals are not judged by the rule (18 more `Impl`-typed locals exist in 10 files).

### JAV-API-007 (a library does not use `System.out` or `System.err`)

13 hits in 5 library files (jsoup 2, tomcat 11). 42 uses in 11 files of any kind; 29 are in application files. Read all 13.

- True (7): `Regex.java:89` and `QueryCompat.java:91` (warnings to `System.err` from a library), `AbstractReplicatedMap.java:1412, 1413, 1417, 1424, 1426` (`printMap` debug dump).
- Acceptable (6): `StandardWrapper.java:749, 946` (`PrintStream out = System.out;` to restore the stream after capturing servlet output), `Catalina.java:1030, 1031` (`System.setOut(new SystemLogHandler(System.out))`, wrapping the stream), `Catalina.java:884, 1020` (`printStackTrace(System.out)` and the usage text of a launcher class that has no `main`).

The 4 stream-as-value hits are code that cannot conform without a redesign. Recommendation: narrow to calls of print methods on `System.out` and `System.err` (`System.out.println(...)`, `printStackTrace(System.out)`), and not to `System.out` passed or stored as a value. That leaves 9 hits, 7 of them true. The launcher output of `Catalina` stays a doubtful case.

### JAV-API-009 (`toLowerCase()` and `toUpperCase()` with no locale)

1 hit: `PetController.java:204`, `message.toLowerCase().contains("unique_owner_pet_name")`. True: a lookup on a fixed ASCII key that changes under a Turkish locale. 89 calls with an argument exist in 41 files, so the code base already conforms and the detector does see the calls. Keep. The evidence is one hit.

### JAV-API-010 (name the character set)

39 hits in 25 files, by form: `getBytes()` 30, `new FileWriter(...)` 5, `new FileReader(...)` 2, `new String(byte[])` 2. All tomcat. 18 of the 20 sampled hits were read.

- True (4): `SSIServletExternalResolver.java:673` (`new String(bytes)`), `Catalina.java:733` and `ContextConfig.java:668, 714` (`new FileWriter(File)`).
- Acceptable (14): `getBytes()` on something that is not a `String` and has nothing to do with a character set: `ByteChunk.getBytes()` (`CoyoteAdapter.java:1173`, `AjpMessage.java:186`, `AjpProcessor.java:747, 848, 880`, `SavedRequestInputFilter.java:53`), the Tribes `XByteBuffer` and `UniqueId` (`GzipInterceptor.java:123`, `NonBlockingCoordinator.java:1124` twice, `StaticMembershipInterceptor.java:156, 163`, `TwoPhaseCommitInterceptor.java:152`, `NioSender.java:244`, `ParallelNioSender.java:307`).
- Not read: 2 (`TwoPhaseCommitInterceptor.java:223`, `ContextConfig.java:756`).

The rule reads the method name and not the receiver, as its text says. By receiver, the 30 `getBytes()` hits are: 2 on a string literal (`Constants.java:45, 46`, a `main` that prints the bytes of `"TRIBES-B"`), 0 on a name declared `String`, 18 on a name declared with another type, 10 on the result of a call. So at most 2 of 30 are shown to be `String.getBytes()`. Recommendation: narrow `getBytes()` to a string literal, or a name that every declaration in the file types as `String`; keep the `new FileReader`, `new FileWriter` and `new String` forms. That leaves 2 + 5 + 2 + 2 = about 11 hits, mostly true.

### JAV-SEC-002 (no `MD2`, `MD4`, `MD5`, `SHA-1` in `MessageDigest.getInstance`)

1 hit: `CloudMembershipProvider.java:118`, `MessageDigest.getInstance("MD5")` in a documented `digest(byte[])` helper (its comment says it is kept in step with Tomcat's `ConcurrentMessageDigest`, and a catch comment says newer JVMs need not support MD5). True by the text. Whether it is a security use I cannot tell from the file, which is the rule's own known gap. 3 `getInstance` calls and 10 `MessageDigest` tokens exist in 3 files, so the other two calls use an allowed name. Keep. One hit.

### JAV-SEC-003 (no `new ObjectInputStream(...)`)

1 hit: `XByteBuffer.java:735`, `new ObjectInputStream(instream)` in `deserialize`, which reads cluster replication messages and has a second branch that creates a `ReplicationStream`. The file cannot conform, because the cluster protocol is Java serialisation (the known gap in the rule). 34 `ObjectInputStream` tokens in 15 files; 2 classes extend it (not judged). Keep. One hit; no evidence about true findings beyond a case that cannot conform.

### JAV-SEC-004 (a query is not built in the call from a value)

0 hits. Control: 55 calls with an argument in 4 files, all tomcat `DataSource*` classes (`DataSourceRealm`, `DataSourcePropertyStore`, `DataSourceStore`, `DataSourceUserDatabase`); a looser match on the method names found 95, the other 40 being declarations or calls the position filter skipped. I read 7 of the 55 (`DataSourceRealm.java:442`, `DataSourcePropertyStore.java:186, 206`, `DataSourceUserDatabase.java:930, 1325, 1330`, `DataSourceStore.java:390`): every one passes a variable or a field. Keep. The test shows the rule flags none of 55 acceptable calls and shows nothing about its true findings. The known gap, a query put in a variable first, is the usual form here: `DataSourceUserDatabase.java:1320` builds the statement with a `StringBuilder` from configured column names and then passes the variable.

### JAV-IDIOM-011 (no `String +=` in a loop)

0 hits. Control: a looser detector (any `+=` in a loop on a name with a `String` declaration) finds 9 statements in 2 files; I read three (`WebdavServlet.java:1069, 2473`, `RewriteValve.java:513`): each target is declared inside the loop body and is rebuilt on each pass, which the text exempts. So the zero is real for this set. Keep. The rule's true findings are not shown; no loop that grows a `String` across passes is in the set.

### JAV-DOC-006 (no `@author` tag)

36 hits in 36 files: petclinic 22, jsoup 13, langchain4j 1, tomcat 0. 14,909 Javadoc comments in 1,269 files. Read 6 of the 20 sampled (`Jsoup.java:20`, `DataNode.java:5`, `Evaluator.java:992`, `VirtualThreadUtils.java:12`, `PetClinicApplication.java:23`, `BaseEntity.java:25`), each a Javadoc comment with an `@author` line or a header that precedes one. The other 14 sampled hits were not opened. All 36 are true under the text. Keep. The rule is a house rule and Spring-derived code carries the tag in bulk, so it will flag most of petclinic.

### JAV-DOC-007 (a `@throws` tag for each type in a `throws` clause)

6 hits in 5 files, from 562 documented public or protected methods with a `throws` clause in 184 files (556 of them have a tag for at least one type). Read all 6.

- `ControllableInputStream.java:156, 244` (`throws IOException`, no tag), `NioReceiver.java:520` (`throws Exception`; the Javadoc has `@throws IOException` and so does not name `Exception`).
- `ToolSpecifications.java:109`, `VetRepository.java:46`, `SSLAuthenticator.java:141` name unchecked types (`IllegalArgumentException`, `DataAccessException`, `IllegalStateException`) in the `throws` clause with no tag. `ToolSpecifications` says it in prose in the comment.

All 6 are true under the text. 3 of 6 name only an unchecked type, which the rule cannot tell from a checked one (a variant with a list of well-known unchecked names leaves 4 hits, because it did not know Spring's `DataAccessException`). Keep. Reading for Jon: the unchecked types in a `throws` clause.

### JAV-LAMBDA-005 (a stream chain has at most 6 calls)

0 hits. 107 chains in 58 files (98 in langchain4j-core, 4 each in jsoup and tomcat, 1 in petclinic). Distribution of the calls after the starting call, the terminal call counted:

| Calls after the start | 0 | 1 | 2 | 3 | 4 | 5 | 6 or more |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chains | 6 | 19 | 57 | 21 | 3 | 1 | 0 |
| Share | 5.6% | 17.8% | 53.3% | 19.6% | 2.8% | 0.9% | 0 |

So 98 per cent of chains have 3 or fewer calls, and the longest has 5. A limit of N flags the chains longer than N: limit 3 flags 4 chains (4 files), limit 4 flags 1, limit 5 and above flag none. I read all four of the chains with 4 or more calls (`ToolSpecifications.java:83`, `DocumentLoader.java:61`, `GuardrailResult.java:135`, `ReRankingContentAggregator.java:186`): each is a readable filter-sort-map pipeline, so a limit of 3 or 4 would flag acceptable code. Recommendation: keep 6. The set shows no chain that needs the rule, so 6 is safe and its value is unproved; 5 would also flag nothing. Do not go below 5.

### JAV-ANN-001 (each leading annotation of a type, method or constructor on its own line)

123 hits in 24 files, all in jsoup: 108 are `@Override` on the line of `public ...` (`@Override public void remove() {`), 15 are other annotations (`@Override @Nullable` has both annotations on one line, which is two findings, so `@Nullable` is the partner of an `@Override` in most of them). Types 0, constructors 0, methods 123. Tomcat, langchain4j and petclinic have 0, because their annotations are already on their own lines. The detector saw 6,037 leading annotations in 913 files, so the zero is real.

All 20 sampled hits are true under the text (`AuthenticationHandler.java:82`, `HttpConnection.java:467, 726, 777, 822, 1446`, `ControllableInputStream.java:268`, `LeafNode.java:59`, `ProcessingInstruction.java:126`, `Range.java:303, 521, 532`, `Evaluator.java:352, 924, 1020, 1141`, `HasEvaluator.java:34, 54`, `StructuralEvaluator.java:47`, `Token.java:558`). All of them are code that the Google Java Style Guide accepts (one annotation without parameters may share a line), so every hit is the rule being stricter than Google, which the rule says. Keep.

## What the detectors got wrong

- Ternary conditions (FLOW-010): the scan for the start of the condition treated `}` as a bracket and ran back through earlier statements, so it found assignments in unrelated lines (`Normalizer.java:25`, `StreamParser.java:269`). I fixed it (`part2_fix.py`, a `}` at depth 0 ends the scan). The 2 hits it gave are gone and every FLOW-010 count in this report is from the fixed detector; the sample was read before the fix. The fixed detector found no `?:` condition with an assignment in 1,332 files.
- A pattern over the text, not a parser. Local-variable declarations, `var`, generics and nested types are read loosely. The `Impl` rule leaves out locals; the `String +=` rule needs every declaration of the name in the file to be `String`.
- CLS-007 counts a name that appears once; a name used only in a Javadoc `{@link}` counts as unused, because comments are blanked. None of the hits is of that kind.
- Where a rule reads a method name only (API-009, API-010), the detector does the same.

## What this test does not prove

- Whether a checker with a real parser gives these counts.
- That four public repositories (a Spring demo, an HTML parser, an LLM library core and an application server) stand for the code the standard will be used on. Tomcat supplies most of the hits in nearly every rule; Spring and langchain4j supply few. A rule with 0 or 1 hits (SEC-004, IDIOM-011, LAMBDA-005, CLS-007, API-009, SEC-002, SEC-003) has no proved true-positive rate.
- Test files: the proxy set has almost none, so the test side of every rule is untested. TEST-001, TEST-002, CONC-003, CONC-004, CLS-008, API-008, API-011, FLOW-008, FLOW-012, SEC-001 and ANN-002 to ANN-004 were not in the brief and were not run.
- My classification of hits as true or acceptable is a judgement about intent. The notable cases: FLOW-009 (8 of 8 intentional ignores), FLOW-011 (comments that say the case is deliberate), SEC-002 (an MD5 that may not be a security use), and the `getX()` and flag-returning methods of NAME-012.
- Hits not opened: 14 of the 20 sampled `@author` hits, `StandardContext.java:2074`, `ContextConfig.java:756` and `TwoPhaseCommitInterceptor.java:223`.
- Kind was inferred (test by imports, application by `main`), not read from a `// java-kind:` line.

## Reading for Jon

1. FLOW-009: a `switch` statement that deliberately handles a subset. All 8 hits are code that means to ignore the other values. Options: keep the rule (the `default` makes the intent explicit, P2) or exempt a `switch` whose arms are all one call or assignment. Recommendation: keep; the cost is one line.
2. DOC-007: a `throws` clause that names an unchecked type. Options: keep as written, or require a tag only for a type that is not an unchecked exception (cannot be decided from one file). Recommendation: keep as written.
3. LAMBDA-005: the number. The data cannot choose between 5, 6 and higher (none flagged); it only shows 3 and 4 would flag readable code. Recommendation: 6.

## Files

In `java/docs/design/proxy/`: `part2_core.py` (all detectors, self-test), `part2_a.py`, `part2_b.py`, `part2_c.py`, `part2_d.py` (base keys with samples), `part2_av.py`, `part2_bv.py`, `part2_cx.py`, `part2_dx.py` (variants and controls, count only), `part2_cv.py` (CLS-007 controls), `part2_ex.py`, `part2_fix.py` (FLOW-010 widened exemption and the ternary fix), `part2_nw.py`, `part2_ng.py` (NAME-012 words and non-`get` sample), `part2_gb.py` (API-010 by receiver), `part2_i.py` (IDIOM-011 controls), `part2_l.py` (LAMBDA-005 chains). The detectors load `rerun_core.py` from the same folder once, when the file loads.
