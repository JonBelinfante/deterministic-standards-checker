# Java standard, version 2: the edits to `java-standard.md`

Status: **approved by Jon on 30 December 2026** (every proposal and every recommendation in `java-0.2.0-amendments.md`, as written). This document lists the edits that the build applies to `java/docs/java-standard.md`, because that file is generated: `make py-docs` rewrites the rule tables from `java/docs/rules-approved.json`, which is already at version 2, and the prose is edited by hand. The decisions are Java decisions 020 to 025.

Nothing in `java-standard.md`, `javacheck/data/rules.json`, a golden sample, the code or a test has been changed by this document. Until the build imports the rule data, `rules.json` differs from `rules-approved.json`, and the test that compares them fails. That is expected.

Where an edit gives old text, it is the text now in `java-standard.md`. Where it gives new text, it is exact.

## What does not change

- The number of rules (135) and of families (21), and the principle table. No principle link of any rule changes.
- The count table, "Reported once per". No rule moves in it. ERR-004 is already once per method.
- The position table, except one remark in the STRUCT-001 row (edit 10). The twelve rules report where they reported before.
- "What every Java file must do" keeps its rows, with two changed words (edits 2 and 3).
- The paired formatter, Open questions, Dropped rule IDs and the intros of the IMP, ERR, IMM and API sections, which do not conflict with the new texts.

## The edits

### 1. The status paragraph

Replace the start of the paragraph, "Status: **version 1**, approved by Jon Belinfante on 22 December 2026 after he read it.", with:

```text
Status: **version 2**, approved by Jon Belinfante on 30 December 2026, for checker 0.2.0. Version 1 was approved on 22 December 2026 after he read it, and was released with checker 0.1.0.
```

Also delete two sentences of the same paragraph, which are out of date because the checker is built and released and the PRD amendment is applied (Jon, 30 December 2026: he will see this in the diff):

```text
The first release of the checker is planned as 0.1.0.
```

```text
The checker, `javacheck`, is not built yet, and the PRD amendment for Java (decision A1) is a separate step: until it is applied, nothing here changes the PRD.
```

The rest of the paragraph stays.

### 2. The row for STRUCT-001 in "What every Java file must do"

Old:

```text
| Parse as Java 21, with no newer or preview syntax | STRUCT-001, STRUCT-002 |
```

New:

```text
| Parse as Java 21, with no newer or preview syntax (a file named `module-info.java` is read as a module declaration) | STRUCT-001, STRUCT-002 |
```

### 3. The row for the test rules in "What every Java file must do"

The old row says "do not sleep", which TEST-002 no longer says.

Old:

```text
| In a test, give each disabled test a reason and do not sleep | TEST-001, TEST-002 |
```

New:

```text
| In a test, give each disabled test a reason and do not sleep for longer than 100 milliseconds | TEST-001, TEST-002 |
```

### 4. "Every rule runs on every file of the kind it names"

Old:

```text
The one exception is a file that does not parse: it is judged by STRUCT-001 only, and every other rule is not applicable to it, except that LAY-001 judges the bytes of every file, whether or not it parses (Jon's decisions Q117 and Q121).
```

New:

```text
There are two exceptions. A file that does not parse is judged by STRUCT-001 only, and every other rule is not applicable to it. A file named exactly `module-info.java` that reads as a module declaration (STRUCT-001) is judged by LAY-001, and by STRUCT-002 for a newer form in it such as `import module`: every other rule, STRUCT-001 included, is not applicable to it (Java decision 020). A `module-info.java` that does not read so is a file that does not parse. LAY-001 judges the bytes of every file, whether or not it parses (Jon's decisions Q117 and Q121).
```

### 5. Applicability

Old:

```text
A file without a valid kind line is judged only by the rules for every kind (STRUCT-003).
```

New:

```text
A file without a valid kind line is judged only by the rules for every kind (STRUCT-003). A `module-info.java` that reads as a module declaration has no kind line and needs none: STRUCT-003 does not judge it, and only LAY-001 (and STRUCT-002, for a newer form) does. A pass says only that the file is UTF-8 and is a module declaration, because the standard has no rule for the directives of a module.
```

### 6. Definitions, Kind

Add this sentence at the end of the first paragraph, after "A file without a valid declaration fails STRUCT-003, and only the rules for all kinds are judged on it.":

```text
The one exception is a file named exactly `module-info.java` that reads as a module declaration (STRUCT-001): it needs no kind line, and only LAY-001 (and STRUCT-002, for a newer form) judges it (Java decision 020).
```

### 7. Definitions, Kind: the rules that do not apply to a test file

API-002 leaves the test kind, so its profiles are now A and L (the rule table is regenerated).

Old:

```text
API-006, CONC-001, CONC-002, DOC-001,
```

New:

```text
API-002, API-006, CONC-001, CONC-002, DOC-001,
```

In the paragraph, "API-006, CONC-001, CONC-002, DOC-001, DOC-003" becomes "API-002, API-006, CONC-001, CONC-002, DOC-001, DOC-003". Nothing else in the paragraph changes.

### 8. Definitions, Pinned lists

- **Date types** (API-002). Old: "**Date types** (API-002): `Date`, `Calendar`, `GregorianCalendar`." New: "**Date types** (API-002): `Date`, `Calendar`, `GregorianCalendar`. **Conversion calls** (API-002): a call of `toInstant` or `toZonedDateTime` (any receiver), of `Date.from` or of `GregorianCalendar.from`; a method or constructor that makes one of them may use the three types."
- **Exception types** (ERR-002, ERR-004, ERR-005). Add a sentence: "ERR-004 also names `FunctionalInterface`, which must be a JDK name."
- **Internal packages** (IMP-005). Old: "**Internal packages** (IMP-005): `sun.`, `com.sun.`, `jdk.internal.`." New: "**Internal packages** (IMP-005): `sun.`, `com.sun.`, `jdk.internal.`, except a type of the package `com.sun.net.httpserver` itself (`import com.sun.net.httpserver.HttpServer;`). The part of the name after `httpserver.` decides: an upper-case first letter is a type, which is not judged, and a lower-case first letter is a package inside it, such as `com.sun.net.httpserver.spi`, which is judged."
- **Verbs** (NAME-011). At the end of the bullet, after "so a noun-named method that NAME-011 judges is a finding.", add: "Three exact method names are exempt and are not verbs: `flatMap`, `andThen` and `orElse` (`orElseGet`, `orElseThrow` and `flatMapToInt` are judged, and `flat`, `and` and `or` are not on the list)."
- A new bullet: "**Logger types** (API-007): a top-level type whose last word is `Logger`. A word ends at an upper-case letter, a digit or an underscore, as CLS-004 reads it."

### 9. Definitions, Thresholds

Add a row after the one for LAMBDA-005:

```text
| Short pause in a test | 100 milliseconds | TEST-002 | no |
```

The sentence "Three are tunable ... Every other number is fixed in the checker." is unchanged, because 100 milliseconds is fixed.

### 10. How findings are reported: the STRUCT-001 row

Old, the end of the first row of the table of positions:

```text
(STRUCT-001 is always there, and is the file's only finding except for LAY-001, which judges every file).
```

New:

```text
(STRUCT-001 is always there, on a `module-info.java` that does not read as a module declaration too, and is the file's only finding except for LAY-001, which judges every file).
```

A `module-info.java` that reads as a module declaration gets no finding from STRUCT-001. No other position and no count changes. ERR-004 keeps its row, once per method, and a clause that lists `Exception` is still judged however many other names it lists.

### 11. Known gaps

Replace these bullets, and add the new ones at the end of the list.

- **API-006.** Old: "**Reflective containers cannot conform to API-006** (decision D9), and an unavoidable generic cast needs a typed helper because CMT-004 allows no `@SuppressWarnings` (decision D15)." New: "**Reflection other than reading the components of a record cannot conform to API-006** (decision D9, narrowed by Java decision 022: a method that itself calls `getRecordComponents()` may call `setAccessible`), and an unavoidable generic cast needs a typed helper because CMT-004 allows no `@SuppressWarnings` (decision D15)."
- **`module-info.java`.** Old: "**`module-info.java`** fails STRUCT-001 and is out of scope (decision C11)." New: "**`module-info.java`** is read as a module declaration and judged by LAY-001, and by STRUCT-002 for a newer form such as `import module` (Java decision 020, which supersedes decision C11 for this file). A pass says only that the file is UTF-8 and is a module declaration: the standard has no rule for the directives, and LAY-002 to LAY-006 do not judge it, so a tab or a long line in it is not reported."
- **NAME-011.** At the end of the bullet add: "The exact names `flatMap`, `andThen` and `orElse` are not judged, but `orElseGet`, `orElseThrow` and `flatMapToInt` are."
- **API-007.** In "Files that cannot conform to some of the 28 December rules", old: "API-007 cannot be met by a library whose job is to print, such as a console helper." New: "API-007 cannot be met by a library whose job is to print and whose type is not named for a logger. A top-level type whose last word is `Logger` is not judged, and that name is a proxy: a type called `PaymentLogger` that logs nothing passes."
- New bullet, **the exemptions of version 2**: "ERR-004 does not judge `throws Throwable` on a non-public method or on the abstract method of a `@FunctionalInterface`, but still judges `throws Exception` there (the wider type is exempt and the narrower is not: Java decision 021). TEST-002 passes any `Thread.sleep` of one literal from 0 to 100, which includes a short sleep that stands in for waiting for an event (Java decision 023). API-002 does not judge a test file, and a file that imports `java.time` is judged unless a method converts (Java decision 022). IDIOM-008 does not judge a public class with a private constructor, and still judges a package-private class with one. IMM-006 does not judge `Optional<?>`, and still judges `Optional<? extends T>` and `java.util.Optional<?>`."

### 12. Not tested on real code

Add one bullet at the end of the section, after the one on the 62 amended texts:

```text
- **Version 2 (30 December 2026).** None of the twelve changed rules has been run in its new wording on real files: STRUCT-001, ERR-002, ERR-004, IMP-005, API-002, API-006, API-007, TEST-002, FUNC-003, IDIOM-008, IMM-006 and NAME-011. The requests came from a trial of checker 0.1.0 on 493 real files, whose files and findings are not in the repository. Eight rules differ from the prototype that cleared the findings, and may not clear all of them: STRUCT-001 (the module body is parsed), ERR-004, IMP-005, API-002, API-006, API-007, TEST-002 and FUNC-003. **Proxy candidates:** API-002, API-006, API-007, ERR-004, STRUCT-001 and TEST-002. TEST-002 and the new names of NAME-011 cannot be shown on the proxy set, which has few test files and rare names, and the module parse of STRUCT-001 has no real-file evidence at all.
```

In the NAME-011 bullet of the same section, add: "The exact-name exemption of 30 December 2026 (`flatMap`, `andThen`, `orElse`) was not run." In the bullet on TEST-001 and TEST-002, nothing changes.

### 13. Version history

Add at the end of the list:

```text
  Amended on 30 December 2026, after the release of checker 0.1.0, on Jon's approval of twelve changes (no rule added or removed, 135 rules in 21 families, no rule's principle changed): **the standard is version 2**, for checker 0.2.0 (Java decision 025). Every change removes findings and adds none, so a file that conforms to version 1 conforms to version 2. The changes are: **STRUCT-001** reads a file named exactly `module-info.java` as a module declaration, parses its body, and lets only LAY-001 judge it when it reads so, with STRUCT-002 for a newer form such as `import module` (Java decision 020, which supersedes C11 for that file); **ERR-004** does not judge `throws Throwable` (without `Exception`) on a method that is not public or protected (a method with no access modifier in a class, enum, record, anonymous class or enum constant body counts), nor on the abstract method of a `@FunctionalInterface`, and still judges constructors; **ERR-002** does not judge a `catch` of a `try` that only calls `close()` (Java decision 021); **IMP-005** does not judge a type of `com.sun.net.httpserver` itself (a part after `httpserver.` that starts with an upper-case letter is a type); **API-002** does not judge a method that converts between the old date types and `java.time`, and no longer judges a test file; **API-006** does not judge a method that calls `getRecordComponents()` (Java decision 022); **API-007** does not judge a call inside a top-level type whose last word is `Logger`; **TEST-002** does not judge `Thread.sleep` of one literal from 0 to 100, which is a new fixed threshold, and its reason is reworded (Java decision 023); **FUNC-003** exempts a record constructor whose whole body is one `this(...)` call; **IDIOM-008** does not judge a public class with a private constructor; **IMM-006** does not judge `Optional<?>`; **NAME-011** does not judge a method named exactly `flatMap`, `andThen` or `orElse` (Java decision 024). Q139's sentence that IMP-005 bans every `com.sun` import no longer holds. The reasons of IMM-006, API-007 and TEST-002 keep the wording of the rewrite of 30 December 2026 and add the new sentence, and those of NAME-011, API-007, ERR-004 and IMM-006 are 63 words or fewer.
```

### 14. The rule tables

Regenerated by `make py-docs`, not edited. The row of API-002 shows the profiles A and L. The rows of the other eleven rules show their new text, reason and fix. The Principle column of every row is unchanged.

## Other documents that name what changed

For the build to bring up to date, outside the standard:

- `java/CHANGELOG.md`: a new entry, 0.2.0, with the changes of edit 13. A change to a golden result needs an entry of its own.
- The version "1" in `java/README.md` (the sentence "version 1, 135 rules in 21 families" and the two sample outputs "conforms to the Java standard, version 1"), `README.md` and `CLAUDE.md` (the Java line), the checker's version "0.1.0" in the same places and in the sample outputs, the plugin's skills, the solution design, the test strategy and the definition of done. Search for "version 1" and "0.1.0".
- `java/docs/design/java-standard-decisions.md` and `docs/flavour-builds/java-state.md`: decision C11 is superseded for `module-info.java` by Java decision 020.
- `java/docs/design/java-checker-validation.md` names the two `module-info.java` files of the held-back set as STRUCT-001 failures by design: they now read as module declarations and pass.

## Samples that the amendments change

Not listed here: this needs the checker run on the frozen samples. The build lists the samples whose result changes, and asks Jon before any is changed or re-frozen (amendments, decision 16). Expect these groups: a failing sample of STRUCT-001 that is a `module-info.java`; failing samples of ERR-002 that wrap a `close()`; ERR-004 samples that declare `throws Throwable` on a non-public method; IMP-005 samples that import `com.sun.net.httpserver`; API-002 samples of kind test, and samples that use `Date` in a method that converts; API-006 samples that call `setAccessible` beside `getRecordComponents`; API-007 samples inside a type named for a logger; TEST-002 samples with a short sleep; and samples for FUNC-003, IDIOM-008, IMM-006 and NAME-011 that match the new clauses. New passing and failing samples are needed for every new clause of every rule (AC6).
