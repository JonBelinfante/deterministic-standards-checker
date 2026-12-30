# Java checker: corpus plan

<!-- toc -->

- [1. Purpose](#1-purpose)
- [2. Sets and sizes](#2-sets-and-sizes)
- [3. The intent file and the record](#3-the-intent-file-and-the-record)
- [4. How the files are written](#4-how-the-files-are-written)
- [5. The files, by name](#5-the-files-by-name)
- [6. Real public files](#6-real-public-files)
- [7. Order of work](#7-order-of-work)
- [8. Open points](#8-open-points)
- [References](#references)

<!-- tocstop -->

Version 0.1, 22 December 2026. **Agreed by Jon on 22 December 2026** (188 whole files); the corpus files exist. Owner and approver: Jon Belinfante.

The corpus is written from the [standard](../java-standard.md) alone, by the corpus author, before the checker exists (guide, phase K). It follows the Python and Markdown corpus plans. `CLAUDE.md` says a whole file is added only when Jon agrees, so Jon's agreement to this plan and to the 188 whole files below is a separate stop (delivery plan, K-1).

## 1. Purpose

1. Show that the standard can be met, by whole files that pass every rule that applies to their kind.
2. Show that each rule fires, by a file that breaks it.
3. Guard against a rule that fires too often, by files that look like a fault and are not. The rules that the standard lists as untested or thinly tested (its section "Not tested on real code") each have a near-miss.
4. With no compiler to compare with (Java decision 007), give the parser whole files of the shapes real code has, beside the authored tests of its grammar.

## 2. Sets and sizes

| Set | Folder | Count | Must |
| --- | --- | --- | --- |
| Comfort reference files | `java/testdata/comfort/` | 6 | Pass every rule that applies to their kind (AC13): two applications, three libraries (a class, a sealed interface with records and a pattern `switch`, an enum) and a test. Authored whole files. The standard has no examples yet (its section 1), so these are not word for word from it. |
| Good | `java/corpus/good/` | 18 | Pass every rule. Six applications, six libraries and six tests, each with a different job. |
| Near-miss | `java/corpus/near-miss/` | 40 | Pass every rule. Each looks like a fault of one rule and is not. |
| Failures | `java/corpus/failures/` | 112 | Break the rule the intent names: one for each of the 108 rules, and a second for LAY-001 (a byte order mark, and bytes that are not UTF-8), STRUCT-001 (a syntax error, and a `module` declaration), STRUCT-002 (an unnamed `_` variable, and a string template) and LAY-007 (an escape in code, and in a comment). |
| Poor | `java/corpus/poor/` | 6 | Fail, with every rule the intent lists. Untidy whole files with several faults. |
| Legacy | `java/corpus/legacy/` | 6 | Fail, with every rule the intent lists. Code in the style of older Java. |

182 corpus files and 6 comfort files.

**Part 2 (28 December 2026), agreed by Jon on 28 December 2026.** The standard now has 135 rules, so every rule still needs a failing file. The delivery plan (K-9) proposes 27 more failures, one for each new rule (the failures set becomes 139), and 6 more near-misses, for the exceptions of CLS-007, FLOW-010, API-010, API-011, SEC-004 and ANN-001 (the near-miss set becomes 46). That makes 215 corpus files and 221 whole files with the comfort files. Jon agreed the numbers on 28 December 2026. The 182 and 188 above are the numbers Jon agreed on 22 December 2026 and are not changed.

**Only `.java` files** are samples under `corpus/` and `testdata/comfort/`. There is no `README.md` or manifest there: `corpus_lint` and the tests treat every `.java` file there as a sample, and records are `.json`.

## 3. The intent file and the record

`java/corpus/intent.json` is written by the corpus author and never generated:

```json
{
  "files": [
    {"path": "good/com/example/orders/OrderPricer.java", "set": "good",
     "purpose": "A library that prices an order."},
    {"path": "near-miss/com/example/names/VerbExemptions.java", "set": "near-miss",
     "rule": "JAV-NAME-011", "purpose": "Record accessors, an override and a builder type."},
    {"path": "failures/com/example/lay/Lay003TabInIndent.java", "set": "failures",
     "rule": "JAV-LAY-003", "breaks": ["JAV-LAY-003"],
     "purpose": "One tab in an indent."},
    {"path": "failures/com/example/struct/Struct003NoKind.java", "set": "failures",
     "rule": "JAV-STRUCT-003", "breaks": ["JAV-STRUCT-003"], "declares_kind": false,
     "purpose": "No kind on line 1."},
    {"path": "poor/com/example/poor/RushedOrders.java", "set": "poor",
     "breaks": ["JAV-FUNC-001", "JAV-NAME-011", "JAV-NUM-001"],
     "purpose": "An order loader written in a hurry."}
  ]
}
```

- `path` is relative to `corpus/`; `set` is one of the five; `rule` names the rule a failing file breaks or a near-miss guards, as `corpus_lint` requires; `breaks` lists every rule a failing, poor or legacy file is meant to break; `purpose` is one line.
- A failing file should break only its own rule. Where a fault cannot be shown alone (an unused import needs an import), `breaks` lists the others, as Jon accepted for Python on 2 December 2026.
- `declares_kind: false` marks a file whose first line is not a bare kind line, on purpose (the STRUCT-003 failures, and the file with a byte order mark, which `corpus_lint` sees as bytes before the line). `corpus_lint` demands a `// java-kind:` line within the first two lines of every other file, and is extended to honour this field (delivery plan, T0-5). It reads bytes and never decodes, so the file with invalid UTF-8 keeps its kind line on line 1 and carries the bad bytes after it, with no exemption.
- A near-miss guards several rules in the table of section 5, but `corpus_lint` takes one: `rule` is the first rule of the "Guards" column, and the others are named in `purpose`.
- `tools/make_corpus.py` (delivery plan, A-2) runs the checker with `--root corpus` and writes `corpus/expected.json`, the record of what each file gives. `tests/test_corpus.py` fails if the record differs from the tool's output, if a good, near-miss or comfort file has a finding, or if a failing, poor or legacy file does not break exactly the rules in its `breaks`.
- `corpus_lint java` checks the form before the checker exists: every file listed once, the sets, every rule named, a failing file for every rule, and the kind line.

## 4. How the files are written

- **By hand, one at a time, from the standard alone.** The corpus author reads the standard, this plan and the corpus and comfort folders, and nothing else.
- **Each file is in the folders of its package.** STRUCT-008 and STRUCT-009 judge the path (Java decision 009), so every file is `corpus/<set>/<package folders>/<Type>.java`, declares that package and one top-level type of that name. The root of a corpus run is `corpus/`, so the folders above the package (`good/`) are ignored, as any source root is. A failing file for STRUCT-008 and STRUCT-009 has the wrong name or folder on purpose. The type names are unique across the corpus, and each is in UpperCamelCase: a failure for LAY-003 is `Lay003TabInIndent`, in `com/example/lay/`.
- **Every file but the STRUCT-003 failures opens with its `// java-kind:` line,** and ends with exactly one LF, with spaces for indentation, lines of at most 100 characters and a brace on every body, unless that is the fault it shows. A good file has Javadoc on its public API.
- **Original and short,** 15 to 90 lines (a STRUCT-010 failure has 501), so the licence is ours. Nothing is copied from the real files of the proxy test or the held-back set.
- **Bytes that text cannot hold** (Java decision 011): the byte order mark, the invalid UTF-8, a CR LF file, and a control character and a bidirectional-override character in two comments are listed in `corpus/bytes.json` and written by `make py-bytes`. The tab of the LAY-003 failure is written as text, and so is the LAY-004 failure, which ends with a blank last line (two final newlines; trailing spaces do not survive the writing tool); the corpus test shows whether they survived.
- **Git keeps the bytes.** `java/.gitattributes` marks `corpus/**` and `testdata/**` as `-text`.
- **Hostile inputs are not corpus files.** A null byte, deep nesting, a very long chain and very large files are made by the tests (`test_encoding`, `test_limits`).
- **No `// java-kind:` is guessed.** Test files are kind `test` and end in `Test`; a fixture is a `library`.

## 5. The files, by name

Near-misses, each with the rule it guards (all are in `near-miss/com/example/<topic>/`, except where the path says):

| File | Guards | Why it passes |
| --- | --- | --- |
| `info/package-info.java` | STRUCT-007, STRUCT-008 | A `package-info.java` with a package and no type |
| `main/MainVarargs` | STRUCT-004 | `public static void main(String... args)` |
| `main/MainLoop` | STRUCT-005 | A library with a method `mainLoop`, not `main` |
| `types/NestedTypes` | STRUCT-007 | One top-level type, with nested types and a local record |
| `src/main/java/com/example/deep/DeepSourceRoot` (under `near-miss/`) | STRUCT-009 | Folders above the package are ignored |
| `overloads/AdjacentOverloads` | STRUCT-011 | Overloads side by side, with another method between two names |
| `lines/UrlLongLine` | LAY-005 | A long line that is only a URL, a long import, a long text-block line |
| `escapes/EscapeInLiterals` | LAY-007 | `\u0041` in a string, a character and a text block |
| `lines/ArrowCaseOneLine` | LAY-008 | `case A -> count = 1;` on one line |
| `lines/ForHeaderTwoVars` | LAY-009 | `for (int i = 0, n = size; ...)` |
| `lines/LongLiteralUpper` | LAY-010 | `10L`, and a name `elapsedLong` |
| `lines/ModifierOrder` | LAY-011 | `public static final`, `private static synchronized`, `non-sealed` |
| `names/UnderscoreTestNames` | NAME-002, NAME-010 | A test with `returnsZero_whenEmpty` names |
| `names/ConstantsOfOtherTypes` | NAME-004 | `static final Logger log` and a `static final List` in camel case |
| `names/SingleLetterNames` | NAME-009, NAME-007 | `i` in a `for`, `e` in a catch, a lambda `x`, `T` and `RequestT` |
| `names/VerbExemptions` | NAME-011 | Record accessors, an `@Override`, `onClick`, `newBuilder`, a `*Builder` type |
| `types/ConcreteLookalikes` | TYPE-001, TYPE-002, TYPE-003 | A same-file class named like a collection, `Map<String, ?>`, `ConcurrentHashMap`, the diamond |
| `imports/JavadocOnlyImport` | IMP-002 | An import used only in `{@link}` and `@throws` |
| `forms/NewerLookalikes` | STRUCT-002 | `int module`, `a_b`, `_` inside a name, `\{` in a comment |
| `numbers/BitAndHexLiterals` | NUM-001 | Hex and binary literals, a bit operand, a `case` label, an enum argument, a subscript |
| `methods/ComplexityEight` | FUNC-001 | A method of exactly 8 with a multi-constant `case` and a lambda |
| `methods/NestingThree` | FUNC-004 | Three levels and an `else if` chain that adds none |
| `methods/FourReturns` | FUNC-005 | Exactly 4 returns, and an `equals` with more |
| `flow/ElseIfChains` | FLOW-001, FLOW-007, IDIOM-007 | `else if` with braces; a three-branch chain on one name |
| `idioms/ArrowSwitches` | IDIOM-001, IDIOM-006 | An arrow `switch` over an int with `default`, and over an enum of another file |
| `idioms/SwitchSideEffects` | IDIOM-002, IDIOM-003 | Arms that do more than return or assign |
| `idioms/InstanceofBinding` | IDIOM-004 | A pattern, and a cast of a different variable |
| `idioms/NewlineStrings` | IDIOM-005 | A concatenation in which only one literal ends in `\n` |
| `lambdas/CallbackWithThis` | LAMBDA-001 | An anonymous class that uses `this`, and one with two methods |
| `lambdas/OverloadedReference` | LAMBDA-002 | A lambda that calls a method declared twice, and `x -> x.name()` |
| `classes/CountedMembers` | CLS-001, CLS-002, CLS-004 | 15 distinct names beside many accessors; a record with many components; `Pricer` |
| `errors/RethrowingCatch` | ERR-001, ERR-002, ERR-005 | `catch (Exception e)` that rethrows; a `try` of one `close()`; a cause passed |
| `errors/OtherResources` | ERR-006 | A `Scanner` in try-with-resources; a closeable not on the list |
| `state/FieldAssignedLater` | IMM-001, IMM-002 | A private field assigned in a method; an annotated public field |
| `state/CopiedCollections` | IMM-004, IMM-005 | `List.copyOf`, and a field built by `Collections.unmodifiableList` |
| `nulls/NullableReturns` | OPT-001, OPT-002, OPT-003 | `@Nullable`, `@Override` and a lambda that return null |
| `apis/ExitInMain` | API-003, API-004, API-005 | `System.exit` in `main`; a method named `finalizeOrder` |
| `threads/VirtualThreads` | CONC-001, CONC-002 | `Thread.ofVirtual()`, a `newThread` method, a shutdown hook |
| `docs/InheritedDocs` | DOC-001, DOC-003, DOC-004, DOC-005 | `@Override`, enum constants, `{@inheritDoc}`, a `///` comment |
| `comments/ProseComments` | CMT-001, CMT-002, CMT-003, CMT-004 | Prose ending in `;`, `TODO(ABC-123): text`, a method named `suppressWarnings` |

Failures, one for each rule, named `<family>/<Family><number><Fault>`, such as `lay/Lay003TabInIndent`, plus the four second files above. Good: six applications, six libraries and six tests (an order report, a log filter, a cache, a parser, a retry policy, an event bus, and the tests of six of them). Poor: `RushedOrders`, `HalfFinishedClient`, `CopiedUtilities`, `OneBigMethod`, `UntidyTest`, `StringlyTyped`. Legacy: `OldDataAccess`, `OldThreadPool`, `OldDateHandling`, `OldCollections`, `OldSwitches`, `OldServlet`. Comfort: `LineCounter`, `ReportRunner`, `OrderPricer`, `Shape`, `Currency`, `OrderPricerTest`. Each of the 12 poor and legacy names is a class with its folders under its set.

## 6. Real public files

The authored corpus carries our biases. The parser is also exercised on the **proxy** set of `java/docs/design/real-files.json` (1,332 files from spring-petclinic, jsoup, langchain4j-core and Tomcat, commit b8eff30a for Tomcat), by `make py-real`, and the finished checker is validated on the **held-back** set (207 files from Helidon webserver and gson), which no agent has read (delivery plan, V-1). The files stay in `.agent/real-files/`, which git ignores; only the manifest is committed, with the source, commit and licence of each file. No real file is copied into the corpus or into a test.

## 7. Order of work

1. After the scaffold (T0-1, T0-2, T0-5) and Jon's agreement: the comfort files and the good files (K-1), then the near-misses (K-2 and K-3).
2. After `tools/write_bytes.py` exists (C-8): the failures (K-4 to K-7), then the poor and legacy files, `corpus/bytes.json` and the complete `corpus/intent.json` (K-8). The orchestrator runs `make py-bytes`, then `corpus_lint java`.
3. After the rules: `tools/make_corpus.py` and `tests/test_corpus.py` (A-2). A conflict between a rule and a file is settled by a change to the file, or by a reading for Jon.

## 8. Open points

- **Jon's agreement** to this plan and to the 188 whole files (182 corpus files and 6 comfort files): given on 22 December 2026.
- **The comfort files** are authored whole files, not the standard's own examples, because the standard has none yet. Whether the standard's section 1 should later show them is Jon's.
- **`corpus_lint`** must honour `declares_kind: false` (T0-5), a small change to a shared tool.

## References

- Standard: [java-standard.md](../java-standard.md)
- Test strategy: [java-checker-test-strategy.md](java-checker-test-strategy.md), section 6
- Design: [java-checker-solution-design.md](java-checker-solution-design.md)
- Python corpus plan: `python/docs/design/python-checker-corpus-plan.md`; Markdown corpus plan: `markdown/docs/design/markdown-checker-corpus-plan.md`
