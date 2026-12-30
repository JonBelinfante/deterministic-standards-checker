# Java standard: rewrite of the reasons shown to users

Status: proposal of 30 December 2026. **Approved and applied by Jon on 30 December 2026:** the 22 reasons below are now in `rules-approved.json`, `rules.json` and the generated standard, as written. The questions and the proposed changes to rule text or fix at the end are not applied and are still open for Jon.

## Why this proposal exists

The `why` field of a rule is shown to every user whose file fails that rule. Some reasons carry notes about how the standard was built (proxy tests, the source register, a name, a date, "house rule") that mean nothing to a user, and some are far too long. This document proposes a new reason for each of 22 rules. Only the `why` changes. The `text`, `fix`, `id`, principle links, tiers and profiles of every rule stay as they are.

## How the reasons were chosen and counted

A rule is in this proposal if its reason matches at least one of four tests:

- It is one of the nine rules named in the brief for build notes.
- It has more than 80 words. Four rules do: FLOW-008, FLOW-009, CLS-008 and DOC-007, besides the named ones. The other reasons were counted by eye, and none is near 80: the longest of them is JAV-FLOW-011, with 64 words.
- It says "house rule" or "house number": DOC-006, TEST-001 and LAMBDA-005.
- It carries a note about what a source does not say, or how the standard differs from a source: IDIOM-011, API-011, SEC-001, SEC-003, SEC-004 and ANN-002.

Each new reason is written for a developer who sees it under a failed file and has not read the standard. Each is in short sentences and has 63 words or fewer. None needs the allowance of up to 80 words for a rule with two distinct harms.

This is the second version. A fresh developer rated the first reasons with only the rule, the fix and the new reason in front of them, and seven scored 3 of 5. The reasons were revised on that evidence, with two limits kept: no new claim, and no harm dropped that the old reason gave. The questions that this left for Jon are in the section "Questions for Jon". Limits of the checker that read as excuses were moved out of the reasons and into the final section.

Counts are of whitespace-separated tokens, so `if (ready = check())` counts as four words. They were made by hand, because the commands open to this task did not include a script. The count of FLOW-010 (189) agrees with the brief. The counts should be checked by script before the proposal is applied.

The Markdown check of this file was not run: the commands open to this task did not include it. The file was written by hand to the Markdown standard, and should be checked before it is relied on.

## The rules changed

| Rule | Title | Test met | Old words | New words |
| --- | --- | --- | --- | --- |
| JAV-NAME-011 | A method name starts with a verb | Named in the brief | 151 | 49 |
| JAV-FLOW-010 | No assignment inside a condition | Named in the brief | 189 | 38 |
| JAV-IMM-006 | No `Optional` as a field or parameter | Named in the brief | 59 | 46 |
| JAV-API-007 | A library does not print to the standard streams | Named in the brief | 93 | 38 |
| JAV-API-008 | No `new` of a boxed primitive class | Named in the brief | 76 | 62 |
| JAV-API-010 | A character set is named where text and bytes meet | Named in the brief | 134 | 37 |
| JAV-ANN-001 | Annotations stand on a line of their own | Named in the brief | 166 | 35 |
| JAV-SEC-002 | No weak digest in `MessageDigest.getInstance` | Named in the brief | 101 | 31 |
| JAV-TEST-002 | No `Thread.sleep` in a test | Named in the brief | 33 | 20 |
| JAV-FLOW-008 | No stray semicolon | Over 80 words | 85 | 37 |
| JAV-FLOW-009 | A `switch` statement over an enum or strings has a `default` | Over 80 words | 95 | 60 |
| JAV-CLS-008 | A serialisable class declares `serialVersionUID` | Over 80 words | 92 | 46 |
| JAV-DOC-007 | Javadoc has a `@throws` for each type in the `throws` clause | Over 80 words | 91 | 20 |
| JAV-DOC-006 | No `@author` tag | House rule | 61 | 19 |
| JAV-TEST-001 | A disabled test gives a reason | House rule | 73 | 18 |
| JAV-LAMBDA-005 | A stream pipeline has at most 6 calls | House number | 48 | 22 |
| JAV-IDIOM-011 | No `+=` on a `String` in a loop | Note on a source | 63 | 45 |
| JAV-API-011 | A format string is not built from a value | Note on a source | 56 | 63 |
| JAV-SEC-001 | No key, password or initialisation vector in the file | Note on a source | 75 | 53 |
| JAV-SEC-003 | No `new ObjectInputStream(...)` | Note on a source | 74 | 24 |
| JAV-SEC-004 | A query is not built from a value | Note on a source | 63 | 45 |
| JAV-ANN-002 | A marker annotation has no parentheses | Note on a source | 65 | 30 |

## The rewrites

### JAV-NAME-011: A method name starts with a verb

- Words: old 151, new 49.

Old reason:

> A method does something, so a name that starts with a verb says what, and a reader can tell a method from a field or a type at a glance. This is a house rule. The Java Language Specification (6.1) says method names should be verbs or verb phrases, the Java Tutorials say the same as a convention, and the Google guide says they are typically verbs. None of them makes it mandatory, and the compiler accepts any identifier: the standard hardens that "should" into a "must" so that one style holds across the code. A method with no parameters that returns a value is not judged, because it is named for what it returns (`name()`, `value()`): noun-named accessors of that kind were a large part of the plain-noun hits of the first proxy test. The verb list is a proxy: it cannot tell a good verb from a poor one.

New reason:

> A method does something, so a name that starts with a verb tells the reader what it does. A name with no verb, such as `account`, could belong to a field or a type as well as a method, so the reader cannot tell them apart by the name.

Removed: "this is a house rule", the three sources and the account of "should" and "must", the proxy-test note on accessors, "one style holds across the code", and the limit of the verb list ("it cannot tell a good verb from a poor one"). The accessor exemption is in the rule's `text`. The limit of the list is a limit of the checker, not a reason, so it is proposed for the `fix` in the final section. Jon should know that the user-facing text no longer says the rule goes beyond what the sources require.

### JAV-FLOW-010: No assignment inside a condition

- Words: old 189, new 38.

Old reason:

> An assignment inside a condition reads like a comparison (`if (ready = check())` for `==`) and hides a side effect in a test. Checkstyle's `InnerAssignment` gives the same reason: each assignment should be a statement of its own, so that a reader sees where a variable gets its value. Reading until the end of a stream is an everyday loop, and the other forms (`for` with the read twice, or `while (true)` with a `break`) are worse, so that one form is exempt in a `while` and a `do`-`while`. The standard is narrower than Checkstyle in two places only: Checkstyle also exempts the form in a `for` condition, and this standard does not; and it judges conditions only, where Checkstyle also judges call arguments and returned values. The Checkstyle page names a comparison with a value such as `null` or `-1` and does not list the operators or a join by `&&`, so the six operators and the `&&` join are this standard's reading of the idiom, taken from the proxy test, where `>= 0`, `> 0` and a second test joined by `&&` are common in read loops.

New reason:

> An assignment inside a condition can be mistaken for a comparison: `if (ready = check())` looks like `==`. It also hides a side effect in the condition, so a reader can miss where a variable gets its value.

Removed: the Checkstyle comparison, the case for the read-loop exemption, the two narrowings and the proxy-test note. The exemption itself is in the rule's `text`. Jon should know that the reason no longer explains why a read loop is exempt.

### JAV-IMM-006: No `Optional` as a field or parameter

- Words: old 59, new 46.

Old reason:

> The JDK documentation says `Optional` is meant mainly as the return type of a method, and says nothing about fields or parameters. Keeping it out of them is the house reading of that intent: a field or parameter of that type can itself be null, which defeats the point of the type, and every caller must wrap its argument.

New reason:

> `Optional` is meant mainly as the return type of a method, to say that there may be no result. A field or parameter of that type can itself be null, so a null check is still needed, and every caller must wrap its argument in `Optional`.

Removed: "says nothing about fields or parameters", "the house reading", and the phrase "defeats the point of the type". The JDK is no longer named as the source of the first sentence. See the question for Jon on this rule: the phrases "to say that there may be no result" and "so a null check is still needed" spell out the old figure of speech, and the old reason did not spell it out.

### JAV-API-007: A library does not print to the standard streams

- Words: old 93, new 38.

Old reason:

> A library cannot know where its caller wants output to go, so one that prints decides for every program that uses it, and its output cannot be redirected, kept or silenced by the caller. A caller can pass the destination in. PMD's `SystemPrintln` is a check of this kind. The rule is narrower than the plain ban on the two names: the proxy test found that a library which saves, wraps or restores the standard stream (`System.setOut(new Handler(System.out))`, `PrintStream out = System.out;`) cannot conform without a redesign, and those uses print nothing themselves.

New reason:

> A library cannot know where its caller wants output to go. One that prints decides for every program that uses it, and the caller cannot redirect, keep or silence the output. A caller can pass the destination in.

Removed: the PMD reference and the proxy-test account of why saving or wrapping a stream is not judged. That narrowing is in the rule's `text` ("Not judged: ...").

### JAV-API-008: No `new` of a boxed primitive class

- Words: old 76, new 62.

Old reason:

> The JDK's list of deprecated API shows the constructors of all eight wrapper classes deprecated since Java 9 and marked for removal. The page of `Integer` names `Integer.valueOf` as the replacement and says it can give much better space and time, because it caches the values -128 to 127 where a constructor always allocates a new object. The register read the class page for `Integer` only, and the other seven are taken to be the same.

New reason:

> The constructors of all eight wrapper classes (`Integer`, `Long` and the rest) have been deprecated since Java 9 and are marked for removal (a later release may remove them). `Integer.valueOf` is the replacement for the `Integer` constructor, and it can use much less space and time, because it caches the values -128 to 127 where a constructor always allocates a new object.

Removed: the register note. Added: the gloss "a later release may remove them", which is what "marked for removal" means and goes no further. The old reason did not say that code will stop compiling, and nor does the new one. Jon should know that the better space and time is documented for `Integer` only, and the new reason says it of `Integer` only. It does not claim it for the other seven classes. The deprecation covers all eight.

### JAV-API-010: A character set is named where text and bytes meet

- Words: old 134, new 37.

Old reason:

> The call says which character set the bytes use, so the code does not rely on a default. From Java 18 the default is UTF-8 on every platform unless the `file.encoding` property is set to `COMPAT`, so this rule is about saying it in the code and not about a platform default that differs. Naming the charset in code is the advice of an Oracle engineer's article on JEP 400 (the JEP itself could not be read), and the JDK `String` page says that `getBytes()` and `new String(bytes)` use the default charset. A `getBytes()` with no argument is judged only on a receiver that one file shows to be a `String`: other classes have a method of that name that has nothing to do with a character set (`ByteChunk.getBytes()`), as proxy test 5 found.

New reason:

> This code turns text into bytes, or bytes into text, without naming the character set. It relies on the default character set, which the code does not show, so a reader cannot see which one is meant.

Removed: the Java 18 detail (UTF-8 is the default on every platform unless `file.encoding` is set to `COMPAT`), the article and the note that the JEP could not be read, the JDK `String` page, and the proxy-test note about `ByteChunk.getBytes()`. The limit on `getBytes()` receivers is in the rule's `text`. Jon should know that two supports for the rule are no longer visible to the user: the article by an Oracle engineer and the JDK page that says `getBytes()` and `new String(bytes)` use the default charset. The old reason opened by describing the correct call, which is false under a finding. The new one describes the failing code. The reader test asked for "the result depends on a platform default". The old reason said the opposite: this rule is "not about a platform default that differs". So the new reason does not say it. See the question for Jon on this rule.

### JAV-ANN-001: Annotations stand on a line of their own

- Words: old 166, new 35.

Old reason:

> An annotation on its own line keeps a declaration's line for the declaration, and a diff that adds or removes an annotation touches one line. This is a house rule, stricter than the Google Java Style Guide (section 4.8.5), which lets a method or constructor with a single annotation without parameters keep it on the signature line, and stricter than Checkstyle's `AnnotationLocation`, whose defaults let one annotation without parameters share its element's line. It agrees with the layout that google-java-format gives to the annotations of a type, a method and a constructor, as the register reads that tool's source. A method with no modifier is not judged because one file cannot tell a declaration annotation from a type annotation, and the formatter may keep a type annotation on the return type's line. A type or a constructor has no return type, so a leading annotation of one is a declaration annotation whether or not it has a modifier, and both are judged (Jon, 28 December 2026).

New reason:

> When an annotation shares a line with the declaration, adding or removing the annotation changes the declaration's line as well. On its own line, a diff that adds or removes it touches that one line.

Removed: the comparison with the Google guide and Checkstyle, the formatter agreement, the register note, Jon's name and the date, and the account of why a method with no modifier is not judged. Those exemptions are in the rule's `text`. Jon should know that the only support left for the rule is the two reasons of the first sentence.

### JAV-SEC-002: No weak digest in `MessageDigest.getInstance`

- Words: old 101, new 31.

Old reason:

> NIST deprecated SHA-1 in 2011 and disallowed it for digital signatures from the end of 2013, citing a published collision attack. RFC 6151 says collision attacks on MD5 are fast and that it should not be used where collision resistance is needed, such as digital signatures. The same RFC accepts MD5 as a plain error-checking checksum, so this rule is stricter than it: one file cannot tell a checksum from a signature, so the rule bans the name. `MD2` and `MD4` are house additions: no registered source names them. The JDK `MessageDigest` page says nothing on the strength of any algorithm.

New reason:

> Someone can build two different inputs that give the same SHA-1 or MD5 digest (a short fingerprint of the input). That is why neither should be used for a digital signature.

Removed: NIST and its dates, RFC 6151 and its acceptance of MD5 as a checksum, the admission that `MD2` and `MD4` are house additions with no source, the JDK page note, and the sentence that one file cannot tell a checksum from a signature, so the rule flags the name either way. That sentence is a limit of the checker, so it is proposed for the `text` or `fix` in the final section. Until it is applied, a user who only uses a digest as a checksum is not told why the rule flags it. The reason is stated without naming its sources. Jon should know the gap: no reason is given for `MD2` and `MD4`, in the old reason or the new one, and none is invented here. The user who gets a finding for `MD2` is told no reason that names it. See the final section.

### JAV-TEST-002: No `Thread.sleep` in a test

- Words: old 33, new 20.

Old reason:

> A sleep of a fixed time makes a test slow when it is long and unreliable when it is short. This is a house rule: no registered source speaks of waiting in tests.

New reason:

> A sleep of a fixed time makes a test slow when it is long and unreliable when it is short.

Removed: the "house rule" sentence, which was a build note. Jon should know that the rule has no source, and the reason is the only support it has.

### JAV-FLOW-008: No stray semicolon

- Words: old 85, new 37.

Old reason:

> A stray semicolon does nothing and is usually a typing slip. Checkstyle's `EmptyStatement` reports stray semicolons because they often hide a bug; its examples are a lone semicolon in a class body and one straight after an `if` or `for` header (that last case is FLOW-001's here). Reporting one inside a block, after the last import and after a top-level type is a house addition: the Checkstyle page does not speak of them, and the Java grammar has a production for each (JLS chapter 19).

New reason:

> A stray semicolon does nothing, and is usually a typing slip. Such a slip can hide a bug: a semicolon after `if (done)` ends the `if` there, so the line meant to depend on it always runs.

Removed: the Checkstyle account, the reference to FLOW-001, and the note that three of the cases (inside a block, after the last import, after a top-level type) are house additions that no Checkstyle page speaks of. The cases are in the rule's `text`. Jon should know that "often hide a bug" became "can hide a bug", which is the weaker form, because the Checkstyle attribution that backed "often" is gone. The example is one of the two that the old reason took from Checkstyle. The case itself is reported by FLOW-001 and not by this rule, as the old reason also said, so the example shows how a stray semicolon hides a bug in general.

### JAV-FLOW-009: A `switch` statement over an enum or strings has a `default`

- Words: old 95, new 60.

Old reason:

> A value that no `case` names passes through a `switch` statement without a word. Unlike a `switch` expression, a statement over an enum or a string need not cover every value, so the compiler says nothing when a constant is added to the enum later. A `default` says what happens to the rest. With IDIOM-006 the pair settles it: a statement that names every constant has no `default`, and when a constant is added later it no longer names them all, so this rule reports it. PMD's `NonExhaustiveSwitch` and Checkstyle's `MissingSwitchDefault` ask for the same.

New reason:

> A `switch` statement over an enum or strings does not have to cover every value. A value that no `case` names is ignored, and the program carries on with no error. The same happens when a constant is added to the enum later, because the compiler does not report it. A `default` says what to do with every other value.

Removed: the comparison with a `switch` expression, the pairing with IDIOM-006 and the PMD and Checkstyle references. The case of a statement that names every constant is in the rule's `text`. Jon should know that the user-facing text no longer explains why such a statement must have no `default`: that is IDIOM-006's reason.

### JAV-CLS-008: A serialisable class declares `serialVersionUID`

- Words: old 92, new 46.

Old reason:

> If a class does not declare it, the serialisation runtime computes a default from details of the class, and the JDK page says that computation is highly sensitive to details that can vary between compiler implementations, so an unexpected `InvalidClassException` can follow. The page strongly recommends that every serialisable class other than an enum declare the value explicitly, and advises `private`. The exemption of a record, an interface, an anonymous class and a class that is serialisable only through a supertype is the standard's own narrowing: the page exempts an enum only.

New reason:

> Without a declared `serialVersionUID`, the runtime works one out from details of the class, and those details can differ between compiler implementations. Data written by a class built with one compiler can then fail to read back in a class built with another, with an `InvalidClassException`.

Removed: the attribution to the JDK page, "highly sensitive" and "unexpected", the strong recommendation to declare the value and the advice on `private` (the `fix` has `private`), and the note that the exemptions are the standard's own narrowing. The exemptions are in the rule's `text`. Added: the case of data written by one build and read back by another, which the reader test asked for. The old reason said only that an `InvalidClassException` can follow, so this is the mechanism of that failure and not a new harm. Jon should know that the claim now stands without the JDK page named as its source.

### JAV-DOC-007: Javadoc has a `@throws` for each type in the `throws` clause

- Words: old 91, new 20.

Old reason:

> A caller learns from the documentation what can fail and why, without opening the code. This is a house rule: the Javadoc specification recommends `@throws` and says a tag names an exception the method might throw and says when, but does not require a tag for each exception of the `throws` clause (the standard doclet lists a checked exception that has no tag, with no description). One file cannot tell whether a name is checked (`IOException` is, `IllegalStateException` is not), so the rule uses the `throws` clause as it is written.

New reason:

> Without a `@throws` tag, a caller must open the code to learn why the method can fail with that exception.

Removed: "this is a house rule", the account of the Javadoc specification and the doclet, and the reason that the rule asks for a tag for every type in the clause, checked or not. Jon should know that the last of these is a limit a user may need: see the final section. The old reason described the documentation once it is written. The new one describes the failing file, which has no tag.

### JAV-DOC-006: No `@author` tag

- Words: old 61, new 19.

Old reason:

> A name in a comment goes stale when people move on, and version control already records who wrote what. CMT-002 says the same of to-dos. This is a house rule: the Javadoc specification does not forbid the tag, it says only that `@author` is shown in the output when the tool is run with the `-author` option and not by default.

New reason:

> A name in a comment goes stale when people move on, and version control already records who wrote what.

Removed: the cross-reference to CMT-002 and the "house rule" account of the Javadoc specification.

### JAV-TEST-001: A disabled test gives a reason

- Words: old 73, new 18.

Old reason:

> A disabled test with no reason is forgotten, and no one can tell whether its cause was fixed. The JUnit user guide makes the reason optional, recommends a short explanation and says that some teams require an issue-tracker number in it; this standard makes the reason required, which is a house rule. `@Ignore` is the JUnit 4 annotation, and the page does not mention it: the rule judges it by name beside `@Disabled`.

New reason:

> A disabled test with no reason is forgotten, and no one can tell whether its cause was fixed.

Removed: the JUnit guide, the "house rule" note that the standard requires what JUnit leaves optional, and the note on `@Ignore`. Jon should know that the user is no longer told that `@Ignore` is judged by its name alone: that is in the rule's `text`.

### JAV-LAMBDA-005: A stream pipeline has at most 6 calls

- Words: old 48, new 22.

Old reason:

> A long pipeline hides which step does what. The JDK's page on streams advises that the functions passed in are stateless and side-effect free and that a reduction is preferred to a mutable accumulator; it says nothing about length, so the limit of 6 is a house number.

New reason:

> A long chain of stream calls is hard to follow: a reader must read every step to see which one does what.

Removed: the JDK advice, which is about other matters than length, and the admission that 6 is a house number. Jon should know that the limit of 6 is a house limit with no further reason, as the old reason admitted, and the new reason gives none. It gives only the reason why a long chain is hard to follow.

### JAV-IDIOM-011: No `+=` on a `String` in a loop

- Words: old 63, new 45.

Old reason:

> A `String` cannot be changed once it is created, so each `+=` makes a new `String`, and the JDK `String` page points to `StringBuilder` for text that changes. The page does not give the cost of repeated concatenation, and this rule makes no claim about it. A loop of many steps is the case where building with a `StringBuilder` is the clearer form.

New reason:

> A `String` cannot be changed once it is created, so each `+=` in a loop makes a new `String` instead of changing the old one. A `StringBuilder` is made for text that changes, and in a loop of many steps it is the clearer form.

Removed: the JDK page reference and the sentence that the rule makes no claim about cost. The new reason makes no claim about cost either. Jon should know that the disclaimer is now only implied by the silence. The reader test found that the reason says "clearer" where a reader expects the harm to be cost. The old reason named no cost, and said so, so the new reason does not. See the question for Jon on this rule.

### JAV-API-011: A format string is not built from a value

- Words: old 56, new 63.

Old reason:

> A format string is fixed text with format specifiers, and a value joined into it is read as format text, so a `%` in the value can make the call throw `IllegalFormatException` or print something else (JDK `Formatter` page; the page does not speak of concatenation by name). `formatted` uses the string itself as the format.

New reason:

> A format string is fixed text in which `%` marks where a value goes, as in `%s`. A value joined into that text is read as part of the format, so a `%` in the value can make the call throw `IllegalFormatException` or give a different result. The same holds for `formatted`, which uses the string it is called on as the format.

Removed: the page reference and the note that the page does not name concatenation, and the phrases "format specifiers" and "print something else". The new reason is longer than the old one, by seven words, because it explains the `%` marker.

### JAV-SEC-001: No key, password or initialisation vector in the file

- Words: old 75, new 53.

Old reason:

> A key in the source goes into every copy of the program and of its history, and cannot be changed without a release. PMD has two checks of this kind, `HardCodedCryptoKey` and `InsecureCryptoIv`, and its guidance is to keep keys outside the code or generate them randomly, and to generate the initialisation vector randomly. The choice of these three constructors is the standard's: the PMD page does not say which constructors its checks look at.

New reason:

> A key in the source goes into every copy of the program and of its history, so anyone with a copy can read it, and it cannot be changed without a release. Keep keys outside the code or generate them randomly, and generate an initialisation vector (the starting value of a cipher) randomly.

Removed: the PMD reference and the note that the choice of the three constructors is the standard's own. Added: "so anyone with a copy can read it", which is what "goes into every copy" means for a reader. Jon should know two gaps, both inherited from the old reason. First, it never says why a fixed initialisation vector is harmful, and none is added. Second, it speaks of a key only, while the rule also judges a password and an initialisation vector. The new reason keeps both.

### JAV-SEC-003: No `new ObjectInputStream(...)`

- Words: old 74, new 24.

Old reason:

> The JDK's page on serialisation filters warns that deserialising untrusted data is inherently dangerous and should be avoided, and says that where it cannot be avoided the data is to be validated, for example with a filter. One file cannot show that the bytes it reads are trusted, so this rule bans the constructor. That is stricter than the JDK, which allows it with a filter, and the page does not forbid the class.

New reason:

> Turning bytes back into objects (deserialising) is inherently dangerous when the bytes come from a source that is not trusted, and should be avoided.

Removed: the attribution to the JDK page on serialisation filters, the advice to validate with a filter, the sentence that one file cannot show that the bytes are trusted, so the rule bans the constructor, and the admission that the rule is stricter than the JDK, which allows the class with a filter. The sentence on the checker is proposed for the `text` or `fix` in the final section. Jon should know that the new reason no longer tells the user that a filter is the JDK's own answer, so a user may wonder why a filter does not satisfy the rule. It also names no concrete harm: the old reason named none either, only "inherently dangerous". See the question for Jon on this rule.

### JAV-SEC-004: A query is not built from a value

- Words: old 63, new 45.

Old reason:

> SQL injection happens when untrusted input is merged into the text of a query and so changes what the query does. The OWASP cheat sheet names the parameterised query, with placeholders for the data values, as the first primary defence: the database then receives the values apart from the SQL. The JDK page of `PreparedStatement` describes placeholders but does not speak of injection.

New reason:

> SQL injection happens when untrusted input is merged into the text of a query and so changes what the query does. A parameterised query keeps the data apart: it has placeholders for the data values, and the database receives the values separately from the SQL.

Removed: the attribution to the OWASP cheat sheet and its ranking of the parameterised query as the first defence, and the note that the JDK page does not speak of injection.

### JAV-ANN-002: A marker annotation has no parentheses

- Words: old 65, new 30.

Old reason:

> The language defines a marker annotation as an at sign and a type name with no parentheses, and `@Override()` is the longer form of the same annotation (JLS 9.7.2). One form means a reader and a search find every use the same way. Checkstyle's `AnnotationUseStyle` reports empty parentheses by default, and google-java-format's default cleanup removes them. The Google Java Style Guide says nothing on it.

New reason:

> The longer form `@Override()` means the same as `@Override`, so the parentheses add nothing. With one form, every use looks the same to a reader and to a text search.

Removed: the definition from the Language Specification, the Checkstyle and google-java-format references, and the note that the Google guide is silent.

## Rules with the same kind of note, left as they are

The tests above did not require these, because they only compare the rule with a tool. Jon decides whether to rewrite them:

- **JAV-CLS-007** (59 words). It names PMD and Checkstyle as having checks of this kind, and says "as for API-006". A user needs neither.
- **JAV-ANN-003** (40 words). It says that Checkstyle prefers the short form by default.
- **JAV-ANN-004** (40 words). It says that Checkstyle reports the braces and a trailing comma by default.

Noticed and left, because the reason is honest and short, or the note is not a build note:

- **JAV-CLS-001, CLS-002 and CLS-004** say "The count is a proxy and proves nothing" (the name, for CLS-004). This is a limit the user may need. The word "proxy" may be jargon: "The count only stands in for the real measure, and proves nothing" is an option.
- **JAV-NAME-004** puts a limit of the rule in its reason: "The list holds the types whose values cannot change; one file cannot prove that of any other type."
- **JAV-LAY-001** says that a byte order mark "breaks byte-identical output". That is a property of the checker, not of the user's code.
- **JAV-IDIOM-001** says "This is a style rule". It is honest and short.

## Questions for Jon

These are the places where a clearer reason would need a claim that the old reason did not make. The new reasons stay inside the old claims, except where a question says otherwise.

- **JAV-IMM-006.** The old reason said that a field or parameter of type `Optional` "defeats the point of the type". The new reason spells that out as "meant mainly as the return type of a method, to say that there may be no result" and "so a null check is still needed". Is that what the point of the type is, or should the old words stand? Recommend keeping the spelled-out version.
- **JAV-API-010.** The reader wanted the reason to say that the result depends on a platform default. The old reason said the opposite: from Java 18 the default is UTF-8 on every platform unless `file.encoding` is set to `COMPAT`, so the rule is about saying the character set in the code. The new reason says only that the code relies on a default that it does not show. If that is too weak to stand under a finding, the harm needs a new statement from Jon. Recommend leaving it as it is.
- **JAV-IDIOM-011.** The reader expected the harm to be cost. The old reason said that no source gives the cost of repeated concatenation and that the rule makes no claim about it. If Jon wants the reason to say that each `+=` copies the text so far, that is a new claim and needs a source or his decision. Recommend leaving it as it is.
- **JAV-SEC-003.** The old reason names no harm beyond "inherently dangerous". The reader wanted a concrete one, such as the running of an attacker's code. That is not in the old reason, so it is not used. Recommend that Jon decides whether to add one.
- **JAV-LAMBDA-005.** The limit of 6 is a house limit with no further reason. The new reason explains why a long chain is hard to follow and gives none for 6. Recommend leaving it so.
- **JAV-CLS-008.** The new reason adds that data written by a class built with one compiler can fail to read back in one built with another. This is the mechanism of the `InvalidClassException` that the old reason named, not a new harm. Recommend approving.
- **JAV-FLOW-008.** The new reason gives an example of how a stray semicolon hides a bug: a semicolon after `if (done)`. FLOW-001 reports that case, not this rule. The old reason also took it from Checkstyle. Recommend approving the example.
- **JAV-API-008.** The new reason adds "a later release may remove them", the meaning of "marked for removal". It does not say that code will stop compiling. Recommend approving.

## Needs a change to the rule text or fix

None of these is made here. Each is a proposal for Jon.

- **JAV-NAME-011, `fix`.** The `text` speaks of "the pinned list (Definitions)", which a user may never have seen. The `fix` could say that the first word must be a verb from the standard's list, and where the list is, and that the check uses that fixed list and so cannot tell whether the verb chosen is a good one. The old reason said the last of these. The new reason does not.
- **JAV-DOC-007, `fix`.** Say that every type in the `throws` clause needs a tag, a checked exception or not. The new reason no longer says why.
- **JAV-SEC-002, `text` or `fix`.** Say that a digest used only as a checksum is flagged too, because one file cannot tell a checksum from a signature, so the rule flags the name either way. The old reason said this. The new reason does not, because it reads as an excuse. A user with a checksum could also be told what to use: `SHA-256` is in the `fix` already.
- **JAV-SEC-002, reason for `MD2` and `MD4`.** No source names them, so no reason is given. Jon could choose one, or take the two names out of the rule.
- **JAV-SEC-001, reason.** It speaks of a key only, but the rule also judges a password and an initialisation vector. Jon could widen the first sentence, with the cause of the harm for each.
- **JAV-SEC-003, `text` or `fix`.** Say that one file cannot show that the bytes it reads are trusted, so the rule bans every use of the constructor. The old reason said this. The new reason does not. A user may also ask whether a serialisation filter satisfies the rule. It does not: the `fix` could say so.
- **Build notes in `text`.** These rules still carry build notes in the field that the user also sees:
  - **JAV-API-001 and JAV-API-002** end with "This is a house choice resting on the JDK's own advice."
  - **JAV-STRUCT-007** says "This is a house convention".
  - **JAV-ANN-001** compares the rule with the Google Java Style Guide and Checkstyle.
  - **JAV-FUNC-001** names Repository decision 003 and Checkstyle 14.5.0. The version of Checkstyle defines the count, so it may need to stay; the decision number can go.
