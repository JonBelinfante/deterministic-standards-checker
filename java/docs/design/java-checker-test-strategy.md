# Java checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Argument in six steps](#1-argument-in-six-steps)
- [2. Golden tests (the specification)](#2-golden-tests-the-specification)
- [3. Determinism tests](#3-determinism-tests)
- [4. Safety tests](#4-safety-tests)
- [5. Parser tests, with no oracle](#5-parser-tests-with-no-oracle)
- [6. The sample corpus as a test](#6-the-sample-corpus-as-a-test)
- [7. The real files](#7-the-real-files)
- [8. Limits](#8-limits)
- [9. Requirement mapping](#9-requirement-mapping)
- [10. CI](#10-ci)
- [11. Known gaps](#11-known-gaps)
- [12. Coverage: lines and branches](#12-coverage-lines-and-branches)
- [13. Test pyramid and release readiness](#13-test-pyramid-and-release-readiness)
- [References](#references)

<!-- tocstop -->

Version 0.1, 22 December 2026. Written before any code, as a proposal for Jon; Jon approved it on 22 December 2026. Owner and approver: Jon Belinfante.

This follows the Python and Markdown test strategies. The design is [java-checker-solution-design.md](java-checker-solution-design.md) and the rules are in [java-standard.md](../java-standard.md). Pass or fail only: there are no warnings in the tests. All tests use `unittest`, run with `python3.12 -B -m unittest discover -s tests -t .` (`make py-test`). A test either runs or is deleted; none skips itself.

## Overview

The tests prove six things.

1. Every rule judges correctly on examples, at the positions and counts of the standard's "How findings are reported".
2. The output is byte-identical on every run, on every interpreter (3.12 to 3.14) and on both operating systems, and does not depend on a Java installation.
3. The checker never compiles, runs, loads or follows what it reads.
4. The parser reads Java 21 as the specification says. With no compiler to compare with (Java decision 007), this rests on tests written from the specification, structural checks, the corpus and the real files, and section 11 says what that cannot show.
5. Every byte-level fault is a finding, never a crash.
6. The sample corpus behaves as its intent file says.

Test names and data use the full rule identifiers (`JAV-DOC-001`); the standard writes them without the prefix.

## 1. Argument in six steps

1. The Product Requirements Document (PRD) says a file conforms only if no rule has a violation (section 11).
2. So the 135 rule results decide the verdict (the 108 rules of 22 December 2026 and the 27 of Part 2, 28 December 2026).
3. Each rule's text is split into **clauses** in `java/tools/clauses/`, written by the clause author from the approved text alone.
4. Each clause has a **passing sample**, where the rule reports nothing, and a **failing sample**, where it reports exactly the recorded lines and columns.
5. The rules are independent and all run on every file, so proving every clause proves the verdict, **provided the tree is right**.
6. Whole-file tests check the argument: the comfort files conform, the corpus gives its intended results, and a whole run agrees with each rule run alone.

The weakest links are step 3 (the clause lists are written by an agent) and the proviso of step 5: a tree that is wrong in a way that still looks like Java makes a rule judge the wrong thing, and no golden sample shows it. The parser tests (section 5) and the real files (section 7) are the answer, and they are weaker than a compiler would be.

## 2. Golden tests (the specification)

```text
java/testdata/golden/JAV-STRUCT-009/
  clauses.txt                  # clause identifier, text, passing sample, failing sample
  pass/matching_folder.java
  pass/matching_folder.expected
  fail/wrong_folder.java
  fail/wrong_folder.expected   # one line:column per finding of this rule
  paths.json                   # only where the rule judges the path (Java decision 011)
  bytes.json                   # only where a sample's bytes text cannot hold
```

- A sample is a whole `.java` file with its own `// java-kind:` line (except the STRUCT-003 failing samples). Only `pass/*.java` and `fail/*.java` are samples; no other `.java` file may be under `testdata/golden/`, and a test fails on one.
- `tests/test_golden.py` judges the named rule alone, under the path of `paths.json` or the sample's own name, and checks that a whole run gives the same result. It fails on a missing `.expected`, a passing sample with findings, a failing sample without, and a folder that is not an approved rule.
- `tools/make_clauses.py` writes each `clauses.txt`. `tests/test_clauses.py` checks that every clause belongs to a rule in `docs/rules-approved.json`, that every built rule has clauses, and that every named sample exists.
- `tests/test_bytes.py` runs `tools/write_bytes.py --check`, so a sample written from hexadecimal equals its entry.
- A change to a golden result needs a `java/CHANGELOG.md` entry (AC18), checked by `tools/changelog_check.py`.

Each family module also has unit tests, `tests/test_rules_<module>.py`, with edge cases, thresholds (at the limit and one beyond: 500 and 501 lines, 40 and 41 lines, 5 and 6 parameters, complexity 8 and 9, nesting 3 and 4, 4 and 5 returns, 100 and 101 columns, 15 and 16 method names, 10 and 11 fields), look-alikes and applicability (another kind, no kind, each of the four states of a file, nothing to check). The rules that the standard lists as untested or thinly tested (its section "Not tested on real code") each have extra look-alike cases in their unit tests and a near-miss file in the corpus.

## 3. Determinism tests

`tests/test_determinism.py`: repeat runs, shuffled file order, a file named twice, another working folder (for the same root), another locale, environment (including `JAVA_HOME` set to a folder that does not exist, and a `PATH` with no `java`), `HOME` and `PYTHONHASHSEED`, and a separate process, all give the same bytes in text and JSON. The output encoding is UTF-8 whatever the locale, for names that are not ASCII too.

Across interpreters and systems, the `compare` job of `java-test.yml` requires the corpus verdicts of the three Ubuntu cells (3.12, 3.13 and 3.14) to be the same bytes, and compares the macOS cell (3.12 only) when it ran. The macOS cell does not block: when its runner never arrives, the job warns that the second system was not shown (1 January 2027). The macOS cells of 3.13 and 3.14 were dropped on 30 December 2026, because macOS runners queue for a long time. `tests/test_syntax_digest.py` compares a digest of the tokens and the tree of each authored fixture with a recorded one, on whichever Python runs the suite. `tests/test_architecture.py` bans the calls that read Unicode data and interpreter behaviour (design 4.5).

## 4. Safety tests

| What is proved | Test |
| --- | --- |
| Nothing in a file is compiled, run, loaded or evaluated; a file that imports a class, extends one defined in the next file, or names a path, opens nothing (AC12, F9). | `test_safety` |
| No file is created, changed or deleted, only the named files and the configuration file are read, and there is no network use (AC3). The one exception is the trail file, which is written only when `--trail FILE` is given (Java decision 016). | `test_safety`, `test_architecture`, `test_cli_trail_files` |
| A comment (`NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `noinspection`, `@formatter:off`) and an annotation (`@SuppressWarnings`, `@SuppressFBWarnings`) change nothing and are each a finding (F5, AC8). | `test_safety_waivers`, golden CMT-003 and CMT-004 |
| The configuration accepts only the three names, refuses a rule identifier and a repeated or malformed line, and cannot change a rule (AC8, F10). | `test_config`, `test_cli` |
| No value is printed back, in any output or error message. A planted marker in an identifier, a string and a comment appears nowhere. | `test_no_secret_in_output` |
| A byte order mark, a CR, a lone CR, a CR LF, a null byte, a control character, a bidirectional character, invalid UTF-8, a missing final newline and an empty file each give a verdict (AC4). | `test_encoding` |
| A missing file, a file outside the root, a link out of the root and a root that is not a folder give exit 2. | `test_cli`, `test_sources` |
| The layering holds, with no banned import or call. | `test_architecture` |

## 5. Parser tests, with no oracle

No compiler or Java tool is run (Java decision 007). The parser is judged by what follows. Every test snippet is written by the test author in their own words from the grammar; no text of the specification is copied, and nothing from a real file is copied into a test.

| File | What it proves |
| --- | --- |
| `test_syntax_ascii` | The ASCII character sets and the fold of A to Z, and that no other character is folded. |
| `test_syntax_decode` | UTF-8, the byte order mark, CR, LF and CR LF, a lone CR, the first CR's place, a null byte, and invalid UTF-8 never raising. |
| `test_syntax_escapes` | JLS 3.3: any number of `u`, four hexadecimal digits, an odd run of backslashes, a malformed escape, and the raw offset of each translated character. |
| `test_syntax_lexer` | Every token class: identifiers (`$`, `_`, a code point from U+0080 up), keywords, each literal form (decimal, hexadecimal, octal and binary integers with underscores and `L`; decimal and hexadecimal floating point; character and string escapes including `\s`; text blocks with `\` and a line end), operators and separators, the single `>`, and every comment form, each at its raw position. |
| `test_syntax_lossless` | The tokens, comments and white space rebuild the original text byte for byte, on every authored fixture and every golden and corpus file. |
| `test_syntax_tree` | Every node kind is built and is immutable. |
| `test_syntax_grammar_*` (types, expressions, patterns, statements, declarations) | A table of cases for every production of the grammar, accepted, and a table that must be refused. See below. |
| `test_syntax_ambiguities` | The hard places of the grammar, each with its own cases: a cast against a parenthesised expression, a lambda against a parenthesised expression, a declaration against an expression statement (`a < b > c;`), the contextual keywords (`var`, `record`, `sealed`, `permits`, `yield`, `when`) as ordinary names and as keywords, `non-sealed`, generic and array creators, `>>` and `>>>` against closing generics, explicit constructor calls, labelled statements, `case` labels with patterns, guards, `null` and `default`, and annotations on types. |
| `test_syntax_newer` | Each of the six forms of STRUCT-002 is found by name, and each look-alike of Java 21 is not (`_` as part of a name, `\{` in a text block comment, a `module` identifier). |
| `test_syntax_kind` | The declaration is read from line 1 and nowhere else; the exact form (Java decision 002); a byte order mark; CR LF (AC23). |
| `test_syntax_parse` | The one entry point and the four states of a file. `module-info.java` content is refused by what it says, whatever the file is called. |
| `test_syntax_layout` | The same file with extra blank lines and white space between tokens, with CR LF line ends, or with comments added gives the same tree except for positions. |
| `test_syntax_random` | Seeded random bytes, random token sequences and mutated corpus files (a token deleted, doubled or swapped) give a result and never an exception. |
| `test_syntax_digest` | The same facts on every interpreter (AC1, AC24). |
| `test_parse_files` | The development tool `tools/parse_files.py` on authored fixtures. |

**The grammar matrix.** `tests/data/jls-productions.txt` lists, by name, every production of the Java 21 syntactic grammar that the parser reads (the names only, written by hand, with no text of the specification). A test fails when a production has no accepted case and no refused case in `test_syntax_grammar_*`. A new production in a later Java release is a tool release.

**The real files.** The proxy files must parse with no failure (section 7).

**What this cannot prove** is in section 11: chiefly that the parser does not accept too much, and that a tree that is wrong in a plausible way is noticed.

## 6. The sample corpus as a test

The corpus is in `java/corpus/`, as the [corpus plan](java-checker-corpus-plan.md) describes: 182 files in five sets (215 with the 33 files for Part 2, delivery plan K-9, which Jon agreed on 28 December 2026), with the author's intent in `corpus/intent.json`. `tools/make_corpus.py` runs the checker with `--root corpus` and writes `corpus/expected.json`. `tests/test_corpus.py` fails if the record differs from what the tool writes, or if a file does not behave as its intent says: a good or near-miss file has no finding; a failing file breaks its named rule; a poor or legacy file fails, with the rules its entry lists.

The comfort files in `testdata/comfort/` must conform (`tests/test_comfort.py`, `make py-run`).

## 7. The real files

The real files are in `.agent/real-files/`, which git ignores, so they are never in CI and an agent in a worktree cannot read them. They are used by a development tool, not by a test (a test that skips when the files are absent is not allowed).

| Set | Files | Use |
| --- | --- | --- |
| Proxy: spring-petclinic, jsoup, langchain4j-core, Tomcat `coyote` and `catalina` | 1,332 | `make py-real` parses every file. **There must be no parse failure.** A failure is a false failure of the parser until shown otherwise: it gets a new JLS-derived test first, then a fix. The same run, with a kind line added to a copy of each file by the tool (the checker never guesses a kind), runs every rule, and the run must end in exit 0 or 1, never 3 and never a rule that raises. The counts of findings per rule are compared by hand with the proxy tests of the standard, as a sanity check and not as an assertion. |
| Held-back: Helidon webserver and gson | 207 | Opened once, at validation (delivery plan, V-1), after the checker is finished. Each finding is reviewed for a false positive or a miss, in a written report. A rule change that follows is a reading for Jon. |

## 8. Limits

`tests/test_limits.py`: nesting at 64 and 65 levels (Java decision 008), on every interpreter; a 10,000-term string concatenation, a 5,000-branch `else if` chain and a 10,000-call member chain are parsed and judged; a literal of 64 and 65 characters; hostile inputs that would make a backtracking parser slow (thousands of nested `(` and `<`) end within the limit; a file of 20,000 lines is judged; a file that takes more than five seconds gives exit 3 and no verdict, with a clock the test controls.

## 9. Requirement mapping

| Requirement | What it says | Test or check |
| --- | --- | --- |
| F1 | Accept declared input files and a configuration, and run the rules. | `test_cli`, `test_sources`, `test_config` |
| F2 | Parse into a tree; rules are functions over it. The layout, comment and byte rules are the stated exceptions. | `test_architecture` (no `re` outside `syntax/`; rules get the tree), parser tests |
| F3 | A structured verdict and a human-readable rendering. | `test_verdict`, `test_cli` |
| F4 | Pass or fail only. A file that does not parse fails under its own rule. | `test_verdict`, `test_orchestrator`, golden STRUCT-001 |
| F5 | No inline waivers. | `test_safety_waivers`, golden CMT-003 and CMT-004 |
| F6 | Construct-level and file-level rules. | Golden FUNC, FLOW, IDIOM, ERR (constructs); STRUCT, IMP, LAY (file) |
| F7 | A file declares its kind. | `test_syntax_kind`, golden STRUCT-003 |
| F8 | Checker and constitution version in every verdict. | `test_verdict`, `test_cli` |
| F9 | Never execute or follow referenced files. | `test_safety` |
| F10 | Rule ID, principle, reason and fix in the binary. | `test_catalogue`, `test_standard_docs`, `test_registry`, `test_import_family`, `rules_lint java` |
| F11 | The optional trail. | Built (Java decision 016): `test_cli_trail`, `test_cli_trail_files`, `test_cli_trail_lineage`, `test_trail_support`. |
| AC1 | Byte-identical across runs, file orders, interpreters and systems. | `test_determinism`, `test_syntax_digest`, the CI `compare` job |
| AC2 | Locale, folder, environment, host, time and Java installation do not change the output. | `test_determinism` |
| AC3 | No network, no files outside the inputs. | `test_safety`, `test_architecture` |
| AC4 | Line endings and encodings by a documented rule. | `test_encoding`, `test_syntax_decode`, golden LAY-001 and LAY-002 |
| AC5 | Every rule has an ID, principle, reason and fix, and the binary lists them. | `test_catalogue`, `test_cli` (`rules`, `explain`) |
| AC6 | A passing and a failing golden case for every rule. | `test_golden`, `test_clauses` |
| AC7 | Structure rules enforced; a missing required element fails with the right rule. | Golden STRUCT-003 (no kind), STRUCT-004 (no `main`), STRUCT-006 (no package) |
| AC8 | No suppression from inside a file; configuration cannot disable a rule. | `test_safety_waivers`, `test_config` |
| AC9 | Every finding has ID, principle, location, reason, fix and result, in JSON and text. | `test_verdict` |
| AC10 | Checker and constitution version in every verdict. | `test_verdict` |
| AC11 | "Conforms to the Java standard, version 1"; no correctness claim. | `test_verdict` |
| AC12 | Never executes or evaluates input. | `test_safety`, `test_architecture` |
| AC13 | The comfort files and the good corpus pass. | `test_comfort`, `test_corpus`, `make py-run` |
| AC14 | The checker meets its own standard. | Not applicable: Python, outside the Java standard. The Python checker is run on it at acceptance (Java decision 012). |
| AC15 | Runs on a clean machine with only Python 3.12 or later. | `test_build`, the CI `clean` job (no Java) |
| AC16 | The plugin adds no rules, and a plain hook gives the same verdict. | `test_plugin`, `test_plugin_skills`, the byte-for-byte comparison in `test_plugin` |
| AC17 | A checksum a user can verify. | `test_build`, `test_plugin` |
| AC18 | A changed golden result needs a changelog entry. | `tools/changelog_check.py` and `changelog-check.yml` |
| AC19 | A `RUN` beyond simple limits. | Not applicable: Dockerfile only. |
| AC20 | Nested location. | Not applicable: no embedded code. |
| AC21 | Comfort Dockerfiles pass. | Not applicable: Dockerfile only (AC13 covers this flavour). |
| AC22 | The optional trail. | `test_cli_trail`, `test_cli_trail_files` and `test_cli_trail_lineage`: the verdict is byte-identical with and without the trail, two trails of one run are identical, and a trail that cannot be written is exit 2. |
| AC23 | A file declares its own kind; the checker never infers it; no valid declaration fails under its own rule. | `test_syntax_kind`, golden STRUCT-003, `test_rules_structure` (no kind: only the all-kind rules are judged) |
| AC24 | Newer syntax fails the same way on every interpreter. | `test_syntax_newer`, `test_syntax_digest`, golden STRUCT-002, the CI `compare` job |
| Section 17 | Zero determinism violations, zero network or out-of-scope access, zero unexplained findings, 100 per cent comfort pass, zero golden changes without a changelog entry. | The CI `compare` job; `test_safety`; `test_verdict` and `test_catalogue`; `test_comfort`; `changelog_check` |
| Coverage | 100 per cent of lines and branches of the package. | `make py-branch` |

## 10. CI

`.github/workflows/java-test.yml` runs on pull requests and pushes that touch `java/`, `vendor/` or the workflow.

1. Job `test`, on Ubuntu with Python 3.12, 3.13 and 3.14 and on macOS with 3.12 only: `make py-test`, and the corpus verdict uploaded. On Ubuntu with 3.12 only: `make py-complexity`, `make py-run`, `make py-docs` followed by `git diff --exit-code`, and `make py-build` twice with the checksum compared.
2. Job `compare`: the corpus verdicts of the three Ubuntu cells are the same bytes, and so is the macOS verdict when it ran.
3. Job `clean`: a fresh runner with no Python setup step (no Java is installed on any runner; the file was not run on a machine known to have none) checks the checksum and runs the built file with `python3 -I` on the comfort files.

Coverage is not run in CI. `java-release.yml` runs `make py-branch` on a `java-v*.*.*` tag, rebuilds and compares the checksum. The real files are not available in CI.

## 11. Known gaps

These are stated so that the claim "validated" is no larger than the evidence.

1. **Over-acceptance is invisible.** With no compiler, nothing shows that the parser accepts a file Java 21 rejects. The refused-case tables show only the refusals the author thought of. A file that is not Java may get a verdict. Under-acceptance (a false parse failure) is what the real files test.
2. **A plausible wrong tree.** Where the grammar is ambiguous (a cast, a lambda, a generic call), the parser may choose a reading that is valid but not the one Java has, and a rule then judges the wrong construct. The ambiguity tests and the real files narrow this; they do not close it.
3. **Java 21 syntax is thin in the real files.** Pattern `switch`, record patterns, text blocks and `var` appear little in the proxy set (the standard's own list), so they rest on authored tests.
4. **The FUNC-001 count is not compared with Checkstyle.** It is built from the page that the standard names (Checkstyle 14.5.0), whose label and publication date the standard notes may not match the released behaviour. No Checkstyle is run.
5. **The clause lists were written by an agent.** A missing clause is a missing test; the verifier's `mutate` run and Jon's review of the readings narrow this.
6. **The corpus is authored,** with our biases. Validation on the held-back real files (delivery plan, V-1) is the check, and it can be done once: after it, those files are no longer unseen.
7. **Rules that the standard marks untested or thin on real code:** STRUCT-002, STRUCT-003, STRUCT-008, STRUCT-009, NAME-010 and every rule or exemption of kind `test`; no evidence: TYPE-002, LAMBDA-001, IDIOM-008, ERR-006; thin: IDIOM-003, IDIOM-005 to IDIOM-007, LAMBDA-002, CLS-001, CLS-002, CLS-004, IMM-005, IMP-002, API-006; NAME-011 after its tidy-up was not re-run. They rest on golden samples and corpus near-misses alone.
8. **The path.** A file named two ways, or with different letter case on a case-insensitive file system, is two inputs, and STRUCT-008 judges the name as given (Java decision 009).
9. **Platforms.** CI covers Ubuntu and macOS. Windows is not covered.
10. **Fix wording is not machine-checked** against what the rule accepts.
11. **The comfort files** are authored whole files, not examples from the standard, which has none yet (its section 1). A change to the standard's examples would be a change to the standard.

## 12. Coverage: lines and branches

`make py-branch` runs the suite once under the vendored `covtrace` (Repository decision 004) and requires 100 per cent of lines and branch arcs of `javacheck`. Coverage shows a path was walked, not that the result is right.

## 13. Test pyramid and release readiness

| Level | What it proves | Where |
| --- | --- | --- |
| Unit | Each module on small inputs | `test_syntax_*`, `test_standard`, `test_nodes`, `test_names`, `test_jdk`, `test_publicity`, `test_members`, `test_complexity`, `test_literals`, `test_imports`, `test_javadoc`, `test_shapes`, `test_sources`, `test_config`, `test_catalogue`, `test_rules_*` |
| Rule (golden) | Each rule judges each clause | `test_golden`, `test_clauses`, `test_bytes`, `testdata/golden/` |
| Integration | Rules run together; data and texts agree | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard_docs`, `test_import_family`, `test_cli` |
| System | The program as a user runs it | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_comfort`, `test_corpus` |
| Delivery | The single file, release tools, plugin | `test_build`, `test_release_*`, `test_plugin`, `test_plugin_skills` |
| Gates | Layering, complexity at most 8, full coverage | `test_architecture`, `make py-complexity`, `make py-branch` |

`make py-release` must pass before a release: `py-test`, `py-branch`, `py-complexity`, `py-run`, `py-build`, `release-check`, `plugin-build`, the Python checker on the flavour's Python, then a check that the standard's tables (`tools.standard_docs --check`) and the corpus record (`tools.make_corpus --check`) are unchanged. There is no oracle step.

## References

- Design: [java-checker-solution-design.md](java-checker-solution-design.md)
- Corpus plan: [java-checker-corpus-plan.md](java-checker-corpus-plan.md)
- Delivery plan: [java-checker-delivery-plan.md](java-checker-delivery-plan.md)
- Standard: [java-standard.md](../java-standard.md)
- Python test strategy: `python/docs/design/python-checker-test-strategy.md`; Markdown test strategy: `markdown/docs/design/markdown-checker-test-strategy.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
