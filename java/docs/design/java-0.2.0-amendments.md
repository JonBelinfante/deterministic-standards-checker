# Java standard, version 2: proposed amendments for checker 0.2.0

Status: **approved by Jon on 30 December 2026**, every proposal and every recommendation as written. The 12 rules are written into `java/docs/rules-approved.json` (standard version 2), as Java decisions 020 to 025, and the edits to the generated `java/docs/java-standard.md` are in `java/docs/design/java-0.2.0-standard-edits.md`. The reasons of IMM-006, API-007 and TEST-002 in `rules-approved.json` differ from the candidates file: IMM-006 and API-007 keep the reason approved on 30 December 2026 and add the new sentence, because the candidates file was drafted from the version 1 reasons, and TEST-002 leaves out the sentence "This is a house rule: no registered source speaks of waiting in tests". The rest of this document is the proposal as it was put to Jon. The full proposed wording of the 12 rules, with `why`, `fix`, profiles, sources and a short reason, is in `java/docs/design/java-0.2.0-candidates.json` (checked with `rules_lint java --draft`). This document explains it and lists what Jon decides.

Input: `java/docs/design/0.2.0/requests.md` and `prototype.diff`. Jon's decisions so far: the 12 changes are to be drafted; JAV-ERR-001, JAV-CONC-002 and JAV-OPT-002 are left out (the prototype diff holds changes for those three, and none of them is drafted here); JAV-NAME-011 is an exact-name exemption for `flatMap`, `andThen` and `orElse`.

## What the evidence is, and is not

The trial of 0.1.0 on 493 real Java files, and the count of findings each prototype change cleared, are given only as numbers in the requests file. The files and the findings are not in the repository, so this drafter has **not seen which findings each change cleared**. Where this document narrows a prototype shortcut, it cannot say that the narrower wording still clears the same findings. Every such rule is marked a proxy candidate below, and the first recommendation is to re-run the 493 files on the narrowed wording before Jon approves it. Where a narrowing is a real choice, the requested (wider) form is given as the alternative.

## Summary

| Rule | Change in the proposal | Principle link | Differs from the prototype | Risk of passing what it should not |
| --- | --- | --- | --- | --- |
| STRUCT-001 | A file named exactly `module-info.java` is read as a module declaration | unchanged (P1) | Yes: the module body is parsed, so a broken one fails | Medium |
| ERR-004 | `throws Throwable` (without `Exception`) on a method that is not public or protected, and on the abstract method of a `@FunctionalInterface` | unchanged | Yes: methods only, abstract method only | Medium |
| IMP-005 | Imports from the package `com.sun.net.httpserver` | unchanged | Yes: the package itself, not its subpackages | Low |
| API-002 | A use in a method that converts to or from `java.time`; a test file is not judged | unchanged | Yes: method scope instead of a `java.time` import anywhere | Medium |
| API-006 | A call in a method that calls `getRecordComponents()` | unchanged | Yes: method scope instead of any mention in the file | Medium |
| ERR-002 | A `catch` of a `try` that only calls `close()` | unchanged | No | Low |
| TEST-002 | `Thread.sleep` with one literal of 0 to 100 | unchanged | Slightly: the literal is defined; the why is reworded | Medium |
| API-007 | A call inside a top-level type whose last word is `Logger` | unchanged | Slightly: a word, not a string suffix | Medium (a name is a proxy) |
| FUNC-003 | A record constructor whose whole body is `this(...)` | unchanged | Yes: a `this(...)` call, not any `this` token | Low |
| IDIOM-008 | A public class whose constructor is private | unchanged | No | Low |
| IMM-006 | A type written `Optional<?>` | unchanged | No | Low |
| NAME-011 | The exact names `flatMap`, `andThen`, `orElse` | unchanged | Not in the prototype | Low |

**No principle link changes** in any of the 12, so the principle counts in the standard do not move. **No rule is added or removed**: 135 rules in 21 families. **Every change only loosens.** A file that conforms to version 1 conforms to version 2: each change removes findings, and none adds one. (API-002 leaves the test kind, and STRUCT-001 passes a `module-info.java` that fails today.)

## How findings are reported

No position and no count changes for any of the 12 rules. Each keeps its row in the position table and its place in the count table. Two points are worth saying so the code and sample writers do not guess:

- **STRUCT-001** on a broken `module-info.java` is reported at line 1, column 1, as for any file that does not parse. On a good one it reports nothing.
- **ERR-004** is still once per method (or constructor), and a clause that lists `Exception` is still judged however many other names it lists.

## The rules

### JAV-STRUCT-001: a module declaration in `module-info.java`

- **Request.** Do not report a module declaration in a file named `module-info.java`. 6 findings cleared.
- **Prototype.** A file whose path ends in `module-info.java` and whose parse error is of kind `module` passes. The parser stops at the `module` keyword, so a broken module body also passes, and a file named `x-module-info.java` passes too.
- **Problem.** The constitution and the PRD (F4) say unparseable input fails under its own rule. A module body that passes unread is a silent pass. It also leaves open which other rules judge the file: STRUCT-003 (a kind line), STRUCT-006 (a package) and STRUCT-007 (a top-level type) would all fail a `module-info.java`.
- **Proposed text.** Add to the rule: a file named exactly `module-info.java` is read as a modular compilation unit (JLS 7.3: imports, then one module declaration). When it reads so, STRUCT-001 reports nothing and **no other rule judges it, except LAY-001**. When it does not read so, it fails STRUCT-001 like any unparseable file. A module declaration in any other file name fails. The why gains a sentence; the fix gains a sentence.
- **What a pass means.** A passing `module-info.java` is only a UTF-8 file that is a module declaration. The standard has no rule for the module declaration, so nothing else is judged. This must be said in the standard so that no one reads more into the pass.
- **Knock-on edits.** The Known gaps line "`module-info.java` fails STRUCT-001 and is out of scope (decision C11)" is replaced. Java decision C11 is superseded for `module-info.java`; `package-info.java` stays as it is. The Applicability paragraph names this file beside the unparsed-file rule. The "Not tested on real code" note gains it.
- **Cost.** The checker needs a small grammar for the module directives (`requires`, `exports`, `opens`, `uses`, `provides`; JLS 7.7). The register's JLS chapter 7 summary names the modular unit but not the directives, so a source for them is wanted.

### JAV-ERR-004: `throws Throwable` that passes something on

- **Request.** Do not report `throws Throwable` (never `Exception`) on a method that is not public or protected, or on the method of a `@FunctionalInterface`. 26 findings cleared.
- **Prototype.** No exemption when the clause names `Exception`. Otherwise, for a method of an interface annotated `@FunctionalInterface`, any method passes (a `default` or `static` one too); for any other owner, a method or constructor with neither `public` nor `protected` passes. A `private` method of a non-functional interface is judged.
- **Proposed text.** Two more cases are not judged, and in each the clause names `Throwable` and does not name `Exception`: (1) a method, never a constructor, with a non-public, non-protected access: `private`, or no access modifier in a class, enum, record or enum constant body (an interface method with no access modifier is public, so it does not qualify); (2) the one abstract method of an interface annotated `@FunctionalInterface` (its `default`, `static` and `private` methods are judged as before). `FunctionalInterface` must be a JDK name. The why gains two sentences. The fix is unchanged.
- **Narrowing.** The request says "a method", but the prototype also exempted a non-public constructor; the text keeps constructors judged. It limits the interface case to the abstract method, which is the one the reason (a lambda may throw what its body throws) fits.
- **Odd asymmetry.** The wider type is exempt and the narrower is not. That is the request ("never `Exception`"), and it is a question for Jon below.
- **Knock-on edits.** Pinned list "Exception types (ERR-002, ERR-004, ERR-005)" is unchanged. The `@FunctionalInterface` name is a new JDK-name use (Definitions, JDK name).

### JAV-IMP-005: `com.sun.net.httpserver`

- **Request.** Do not report imports from `com.sun.net.httpserver`. 11 findings cleared.
- **Prototype.** Any import whose name starts `com.sun.net.httpserver.`, so a subpackage (`.spi`) also passes.
- **Proposed text.** The rule bans `sun.`, `com.sun.` and `jdk.internal.` as before. Not judged: an import of a type of the package `com.sun.net.httpserver` itself, or of a member of such a type. An import from a package inside it is judged. The why gains a sentence.
- **Knock-on edits.** Pinned list "Internal packages (IMP-005)" gains the exception. This also supersedes the sentence in the Q139 amendment that says IMP-005 bans every `com.sun` import.
- **Source.** No registered source says that `com.sun.net.httpserver` is a supported API. The why states it as a fact about the JDK; a source (the Java SE 21 API page of the package, in module `jdk.httpserver`) must be added by the researcher before the why is approved.

### JAV-API-002: the old date types where they are converted

- **Request.** Do not report date and calendar types in a test file, or in a file that imports from `java.time`. 8 findings cleared.
- **Prototype.** A file of kind test, or any file whose tokens hold `import java . time`, is not judged at all. A file that imports one `java.time` type may then use `Date` anywhere. A `import static java.time...` does not match.
- **Proposed text.** (1) The profiles change from all kinds to **A, L**: a test file is not judged, as for API-006 (a profile is cleaner than an exemption sentence). (2) Not judged: a use of the name in the signature or the body of a method or constructor that itself converts, by a call of `toInstant` or `toZonedDateTime` (any receiver), or of `Date.from` or `GregorianCalendar.from` (JDK names). A lambda in it belongs to it, and a method of a local or anonymous class is a method of its own. A use in a field or an initialiser is judged. The why gains a sentence.
- **Why narrower.** The stated purpose is conversion at an API boundary. A file that imports `java.time` for any reason should not get a free pass for every `Date` in it.
- **Knock-on edits.** The Definitions list of rules that do not apply to a test file gains API-002. The Profiles column of the API table says "A, L". The "What every Java file must do" table is unchanged.
- **Alternative (the request).** A file that has an import of `java.time` or any of its types is not judged. Simpler to read and to implement; wider.
- **Source.** The register states `Date.from`, `toInstant()` and the equivalence of `Instant` with `Date`; it does not list `toZonedDateTime` or `GregorianCalendar.from`.

### JAV-API-006: access overrides when reading a record

- **Request.** Do not report access overrides in a file that calls `getRecordComponents`. 3 findings cleared.
- **Prototype.** If the file's tokens hold `getRecordComponents`, no call in the file is reported.
- **Proposed text.** Not judged: a call of `setAccessible` or `trySetAccessible` in a method or constructor that itself calls `getRecordComponents()`. A lambda in it belongs to it; a method of a local or anonymous class is a method of its own. The why gains a sentence on why a record's accessors need it.
- **Why narrower.** One file that reads a record by reflection should not be allowed to open the access of everything else it reflects on.
- **Knock-on edits.** The Known gap "Reflective containers cannot conform to API-006 (decision D9)" says that record readers can. The rule stays in the A, L profiles.
- **Alternative (the request).** The whole file.
- **Source.** No registered source speaks of `getRecordComponents` or the access of a record's accessors (the cited page says only that final fields of records stay unwritable). A source is wanted.

### JAV-ERR-002: a `catch` around a `close()`

- **Request.** Do not report a general `catch` of a `try` that only calls `close()`, as ERR-001 already allows. 1 finding cleared.
- **Prototype.** The helper ERR-001 uses is added to ERR-002.
- **Proposed text.** Not judged: a `catch` of a `try` whose body is only one call of `close()` with no arguments, with or without a receiver, as ERR-001 reads it. ERR-001's other clause (a `try` with a resource header) is **not** copied, because the request does not name it. The why gains a sentence.
- **Knock-on edits.** None. Position and count rows are unchanged.

### JAV-TEST-002: a short sleep

- **Request.** Do not report `Thread.sleep` of a literal 100 ms or less. 2 findings cleared.
- **Prototype.** One argument token that is all digits and whose value is at most 100. It reads `0100` as 100 although Java reads it as octal 64; a suffix (`100L`) or an underscore is judged.
- **Proposed text.** A call is not judged when it has one argument that is a decimal integer literal from 0 to 100: digits only, no underscore, no suffix, no leading zero other than the literal `0`. `Thread.sleep(100L)` and `Thread.sleep(50, 0)` are judged. 100 ms is a new fixed threshold, added to the Thresholds table (not tunable).
- **The why contradicts the exemption, and Jon should know.** The version 1 why says a sleep is "slow when it is long and unreliable when it is short". An exemption for short sleeps removes the very case it calls unreliable. The proposed why says a sleep is unreliable when it stands in for waiting for an event, and that a pause of 100 ms or less adds little to the run. The unreliability remains for a short sleep that waits for an event; the exemption trades it for the cost of the findings. That is a house choice.
- **Alternative.** A short literal only inside a `while` or `do` polling loop. It fits the idea of a pause between polls and exempts less; it also exempts the pattern the fix argues against. It would not clear the two findings unless they were in loops, which is not known.
- **Not tested on real code.** TEST-002 is untested (the proxy set has few test files), and the 493 files are the only evidence.

### JAV-API-007: a logger type

- **Request.** Do not report printing in a file whose type name ends in `Logger`. 1 finding cleared.
- **Prototype.** A file where any top-level type name ends in the string `Logger` reports nothing.
- **Proposed text.** Not judged: a call inside a top-level type whose last word is `Logger` (`ConsoleLogger`; a word ends at an upper-case letter, a digit or an underscore, as CLS-004 reads it). The why says so, and says plainly that a name is a proxy for a fact the checker cannot see: a type called `PaymentLogger` that logs nothing passes, and a console helper called `Console` cannot conform.
- **Knock-on edits.** The Known gap "API-007 cannot be met by a library whose job is to print" says that a type named for a logger can.
- **Alternative.** None narrower is available from one file's syntax tree. Dropping the exemption leaves the finding.

### JAV-FUNC-003: a record constructor that delegates

- **Request.** Do not report a record constructor whose whole body is `this(...)`. 1 finding cleared.
- **Prototype.** A constructor of a record whose body is one statement that begins with the token `this`. That also matches `this.x = y;`, which only a canonical constructor can have, and the canonical constructor is exempt already, so the practical effect is nil. The text still says what is meant.
- **Proposed text.** A constructor of a record whose whole body is one call `this(...)` is exempt, as the explicit canonical constructor is. The why gains a sentence.
- **Knock-on edits.** None.

### JAV-IDIOM-008: a public class with a private constructor

- **Request.** Do not report a public class with a private constructor, which a public record cannot have. 1 finding cleared.
- **Prototype.** A class that is public and has any constructor that is private.
- **Proposed text.** A `public` class whose constructor is `private` is not judged. The why gains a sentence: a record's canonical constructor is as accessible as the record, so the class cannot become one without giving up the private constructor.
- **Source.** No registered source states that access rule (JLS 8.10.4); the cited page does not. A source is wanted.
- **Alternative (the general form).** A constructor less accessible than its class is not judged: also a package-private class with a private constructor, and a public class with a package-private or protected one. The reason is the same, and it is the wording a reader will expect. It goes beyond the request and the evidence, so it is not proposed.

### JAV-IMM-006: `Optional<?>`

- **Request.** Do not report a type written `Optional<?>`. 1 finding cleared.
- **Prototype.** A written type whose tokens are exactly `Optional`, `<`, `?`, `>`, in a field, component or parameter.
- **Proposed text.** A type written `Optional<?>`, with the simple name and an unbounded wildcard, is not judged. `Optional<? extends T>`, `java.util.Optional<?>`, any other argument and the three primitive forms are. An array of it is judged by its element type, so it is not judged either. The why gains a sentence: an `Optional<?>` names no element type, so it can only be tested for a value; that is the standard's reading, not the JDK's.
- **Knock-on edits.** None.

### JAV-NAME-011: `flatMap`, `andThen`, `orElse`

- **Request (Jon).** Allow `flatMap`, `andThen` and `orElse`, as an exact-name exemption like `builder(...)`, not an addition to the verb list.
- **Proposed text.** Not judged: a method named exactly `flatMap`, `andThen` or `orElse`, with any parameters. `orElseGet`, `orElseThrow` and every other name are judged as before, and `flat`, `and` and `or` are not verbs. The why gains a sentence: these are the JDK's own names for chaining `Optional` and `Function` values.
- **Knock-on edits.** The Pinned list of verbs says that the three exact names are exempt and are not verbs. The Known gap on NAME-011 notes it. The untested note on NAME-011 says that this change was not run.
- **Observation.** The standard still fails `orElseGet`, `orElseThrow` and `flatMapToInt`, which a type offering the same chain would also use. Jon asked for three names only.
- **Source.** The register's Optional summary names `orElse` and `flatMap`. No registered source names `andThen`.

## Does the standard's version rise from 1 to 2?

**Yes, recommended.** Version 1 was released with checker 0.1.0 (`java-v0.1.0`), and the verdict reads "conforms to standard Java, version Y". The same version number must not give different verdicts for the same file, so a change of rule text after a release is a new version. The other flavours follow this (Bash 9, Markdown 9, Python 2). Because every change loosens, a file that conforms to version 1 conforms to version 2. The checker's own `rules.json` must equal the approved file, so `rules-approved.json` takes `"version": 2` when Jon approves. The candidates file already says 2.

The standard's own edits when approved: the status paragraph and the version history entry (a dated entry that names each of the 12 changes and Jon's decisions), the Definitions (the Kind list of rules that do not apply to a test file, the Pinned lists, the Thresholds table with 100 ms), the Known gaps, the Not tested list, and the Applicability paragraph. The rule tables and the profiles for API-002 are regenerated from `rules-approved.json`.

## Decisions for Jon

One question each, with a recommendation.

1. **STRUCT-001, a broken module body.** Parse the module declaration (proposed, F4-compliant), or pass any `module-info.java` that has a module declaration without reading its body (the prototype)? *Recommend: parse it.* The prototype lets broken input pass, which F4 forbids, and the grammar is small.
2. **STRUCT-001, the other rules.** Is a passing `module-info.java` judged by LAY-001 only? *Recommend: yes.* STRUCT-003, 006 and 007 would otherwise fail every such file, and the standard has no module rule. Say so in the standard.
3. **ERR-004, the asymmetry.** Is it right that `throws Throwable` is exempt in the two cases and `throws Exception` is not? *Recommend: confirm it with the requester.* It is the request as written, but the wider type is the one let through.
4. **ERR-004, constructors.** Should a constructor with a non-public access also be exempt? *Recommend: no.* The request says "method".
5. **IMP-005, the subpackage.** Exempt `com.sun.net.httpserver.spi` too? *Recommend: no.* Name the one package until the 11 findings show a use of the subpackage.
6. **API-002, the scope.** A method that converts (proposed), or a file that imports `java.time` (the request)? *Recommend: the method.* A whole-file pass for one import is wider than the stated reason, but it may not clear the 8 findings; re-run.
7. **API-002, test files.** Drop the T profile (proposed), or keep it and add an exemption sentence? *Recommend: drop T,* as API-006 does.
8. **API-006, the scope.** The method that calls `getRecordComponents()` (proposed), or the whole file (the request)? *Recommend: the method.*
9. **ERR-002, the resource-header clause.** Copy only the `close()` clause (proposed), or also ERR-001's resource-header clause? *Recommend: only the `close()` clause,* as requested.
10. **TEST-002, the why.** Accept that the exemption trades away the "unreliable when short" half of the version 1 why, and approve the reworded why? And the form: any single literal from 0 to 100 (proposed) or only inside a polling loop? *Recommend: the single literal,* with the reworded why.
11. **API-007, a name as a proxy.** Accept the exemption by the name of the top-level type, knowing a name is not a fact? *Recommend: yes,* narrowed to the type's last word `Logger`, and listed as a proxy candidate.
12. **IDIOM-008, how general.** A public class with a private constructor (proposed), or any constructor less accessible than its class? *Recommend: as proposed.* The general form is correct in principle but not shown by the evidence.
13. **IMM-006, where.** `Optional<?>` in a field, a component and a parameter alike (the prototype), or in a parameter only? *Recommend: all three,* because the one finding is not visible to this drafter. Is the qualified form `java.util.Optional<?>` also exempt? *Recommend: no.*
14. **Version.** Raise the standard to 2? *Recommend: yes,* for the reason above.
15. **Evidence.** Re-run the 493 files on the proposed wording before approval? *Recommend: yes,* for the nine rules that differ from the prototype (STRUCT-001, ERR-004, IMP-005, API-002, API-006, TEST-002, API-007, FUNC-003, and the NAME-011 addition, which has no prototype).
16. **Golden samples.** Which frozen failing samples now pass? A change to any golden result needs a changelog entry, and a re-freeze needs Jon's approval. This drafter has touched no sample. *Recommend: list the affected samples at the build step, then ask.*

## Proxy candidates, and not tested on real code

Rules most likely to pass code the standard would want to flag, or whose narrowed wording differs from what was tried: **JAV-API-002, JAV-API-006, JAV-API-007, JAV-ERR-004, JAV-STRUCT-001, JAV-TEST-002.** None of the 12 has been tried in its proposed wording. The prototype itself had no tests.

Not tested on real code in this form: all 12. TEST-002 and NAME-011's new clause cannot be shown on the proxy set (few test files; the new names are rare). STRUCT-001's module parse has no real-file evidence at all.

## Raised

- **Sources.** The register lacks a source for: `com.sun.net.httpserver` as a supported API (IMP-005); `getRecordComponents` and a record accessor's access (API-006); a record's canonical constructor being as accessible as the record, JLS 8.10.4 (IDIOM-008); the module directives, JLS 7.7 (STRUCT-001); and `andThen` (NAME-011). The candidates cite the nearest registered page and say so in `reason`. TEST-002 already had no real source. Researcher to add sources before Jon approves the wording.
- **ERR-001 text and code.** ERR-001's text exempts a `catch` of a `try` that has a resource header. The code of `Err001.check_node` that this drafter read tests only the `close()`-only body. Not checked further; not part of this task.
- **Parser.** The statement that the parser stops at the `module` keyword is taken from the requests file. This drafter did not read the grammar that raises it.
- **Progress tool.** The hook refused `progress init`; no progress file was written. The same hook refuses `report_check`, so the report was not saved with it.
