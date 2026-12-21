# Markdown checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Argument in six steps](#1-argument-in-six-steps)
- [2. Golden tests (the specification)](#2-golden-tests-the-specification)
- [3. Determinism tests](#3-determinism-tests)
- [4. Safety tests](#4-safety-tests)
- [5. Parser tests](#5-parser-tests)
- [6. The sample corpus as a test](#6-the-sample-corpus-as-a-test)
- [7. The oracle](#7-the-oracle)
- [8. Limits](#8-limits)
- [9. Requirement mapping](#9-requirement-mapping)
- [10. CI](#10-ci)
- [11. Known gaps](#11-known-gaps)
- [12. Coverage: lines and branches](#12-coverage-lines-and-branches)
- [13. Test pyramid and release readiness](#13-test-pyramid-and-release-readiness)
- [References](#references)

<!-- tocstop -->

Version 0.2, 18 December 2026. Written before any code and approved by Jon on 17 December 2026; updated after the build so that the tests it names are the tests that exist. Owner and approver: Jon Belinfante.

This follows the Python test strategy (`python/docs/design/python-checker-test-strategy.md`). The design is [markdown-checker-solution-design.md](markdown-checker-solution-design.md) and the rules are in [markdown-standard.md](../markdown-standard.md). Pass or fail only: there are no warnings in the tests. All tests use `unittest`, run with `python3.12 -B -m unittest discover -s tests -t .` (`make py-test`).

## Overview

The tests prove six things.

1. Every rule judges correctly on examples, at the positions and counts of the standard's "How findings are reported".
2. The output is byte-identical on every run, interpreter (3.12 to 3.14) and operating system.
3. The checker never renders, runs or follows what it reads.
4. The parser reads a file as CommonMark 0.31.2 does, checked against cmark.
5. Every byte-level fault is a finding, never a crash.
6. The sample corpus behaves as its intent file says.

Test names and data use the full rule identifiers (`MKD-HEAD-001`); the standard writes them without the prefix.

## 1. Argument in six steps

1. The Product Requirements Document (PRD) says a file conforms only if no rule has a violation (section 11).
2. So the 17 rule results decide the verdict.
3. Each rule's text is split into **clauses** in `markdown/tools/clauses/`, written by the clause author from the approved text alone.
4. Each clause has a **passing sample**, where the rule reports nothing, and a **failing sample**, where it reports exactly the recorded lines and columns.
5. The rules are independent and all run on every file, so proving every clause proves the verdict.
6. Whole-file tests check the argument: the comfort files conform, the corpus gives its intended results, and a whole run agrees with each rule run alone.

The weakest link is step 3 (section 11, gap 1). The separation of duties narrows it: the clause author never sees the code, and the verifier breaks the rules on purpose with `mutate`.

## 2. Golden tests (the specification)

```text
markdown/testdata/golden/MKD-HEAD-001/
  clauses.txt                # clause identifier, text, passing sample, failing sample
  pass/titled.md
  pass/titled.expected       # empty: the rule reports nothing
  fail/no_title.md
  fail/no_title.expected     # one line:column per finding of this rule
  bytes.json                 # only where a sample's bytes text cannot hold (Markdown decision 011)
```

- A sample is a whole `.md` file. Only `pass/*.md` and `fail/*.md` are samples; no other `.md` file may be under `testdata/golden/`, and a test fails on one.
- `tests/test_golden.py` judges the named rule alone and checks that a whole run gives the same result. It fails on a missing `.expected`, a passing sample with findings, a failing sample without, and a folder that is not an approved rule.
- `tools/make_clauses.py` writes each `clauses.txt`. `tests/test_clauses.py` checks that every clause belongs to a rule in `docs/rules-approved.json`, that every built rule has clauses, and that every named sample exists.
- `tests/test_bytes.py` runs `tools/write_bytes.py --check`, so a sample written from hexadecimal equals its entry.
- A change to a golden result needs a `markdown/CHANGELOG.md` entry (AC18), checked on every pull request by `tools/changelog_check.py`.

Each family also has unit tests, `tests/test_rules_<module>.py` (`files`, `dialect`, `headings`, `body`), with edge cases, look-alikes and applicability (a file that is not UTF-8, nothing to check).

## 3. Determinism tests

`tests/test_determinism.py`: repeat runs, shuffled file order, a file named twice, another working folder, another locale, environment, `HOME` and `PYTHONHASHSEED`, and a separate process, all give the same bytes in text and JSON.

Across interpreters and systems, the `compare` job of `markdown-test.yml` requires the corpus verdicts of six cells (Ubuntu and macOS, each on 3.12, 3.13 and 3.14) to be the same bytes. `tests/test_architecture.py` bans the calls that read Unicode data (design 4.5), the cause of any difference between interpreters.

## 4. Safety tests

| What is proved | Test |
| --- | --- |
| Nothing in a file is rendered or run; links, images and URLs are never opened or fetched (AC12, F9). | `test_safety` |
| No file is created, changed or deleted, only the named files are read, and there is no network use (AC3). | `test_safety`, `test_architecture` |
| A comment that names a rule or switches a linter off, in each common form, changes nothing and is a DIALECT-003 finding (F5, AC8). | `test_safety_waivers` |
| No value is printed back, in any output or error message. | `test_no_secret_in_output` |
| A byte order mark, a CR, a lone CR, a null byte, invalid UTF-8, a missing final newline and an empty file each give a verdict (AC4). | `test_encoding` |
| A missing file, a file outside the root, and a root that is not a folder give exit 2. | `test_cli`, `test_sources` |
| The layering holds, with no banned import or call. | `test_architecture` |
| Output is UTF-8 whatever the locale or output encoding, for names that are not ASCII too; the output-encoding cases are in `test_determinism`, the byte-level input cases in `test_encoding`. | `test_determinism` |

## 5. Parser tests

| File | What it proves |
| --- | --- |
| `test_syntax_ascii` | The ASCII character sets and the fold of A to Z, and that no other character is folded. |
| `test_syntax_decode` | UTF-8, the byte order mark, CR LF to LF, a lone CR kept, the first CR's place, invalid UTF-8 never raising. |
| `test_syntax_tree` | Every node kind is built and is immutable. |
| `test_syntax_blocks` | Each leaf block and CommonMark's precedence between them, at the positions of C3. |
| `test_syntax_containers` | Block quotes, list items and lists; lazy continuation; fences and indented code inside containers. |
| `test_syntax_inlines` | Escapes, code spans, autolinks, raw HTML, links and images inline and by reference (Markdown decision 009), with positions of C4. |
| `test_syntax_parse` | The one entry point, and the state of each kind of file. |
| `test_syntax_random` | Seeded random bytes and mutated samples give a result and never an exception. |
| `test_compare_cmark` | The oracle tool's projection, on cmark output written by hand (section 7). |

## 6. The sample corpus as a test

The corpus is in `markdown/corpus/`, as the [corpus plan](markdown-checker-corpus-plan.md) describes: 39 files in five sets, with the author's intent in `corpus/intent.json`. `tools/make_corpus.py` runs the checker and writes `corpus/expected.json`. `tests/test_corpus.py` fails if the record differs from what the tool writes, or if a file does not behave as its intent says: a good or near-miss file has no finding; a failing file breaks its named rule; a poor or legacy file fails.

The comfort files in `testdata/comfort/` must conform (`tests/test_comfort.py`, `make py-run`); the first is the standard's own example, word for word.

## 7. The oracle

`tools/compare_cmark.py` (`make py-reference`) compares the parser's tree with cmark 0.31.2's on the comfort files, the corpus, the golden samples and the specification's 652 examples (Markdown decision 007). Any difference not in its list of known differences fails. It needs cmark and the downloaded examples, so it runs by hand and in `make py-release`, not in `make py-test` or CI. Its unit test uses cmark output written by hand, never the specification's examples, which are CC BY-SA 4.0 and never committed.

## 8. Limits

`tests/test_limits.py`: 10,000 nested block quotes, 10,000 nested list items and 10,000 nested brackets are parsed and judged with no `RecursionError` (Markdown decision 010); a file of 20,000 lines is judged; a file that takes more than five seconds gives exit 3 and no verdict, with a clock the test controls.

## 9. Requirement mapping

| Requirement | What it says | Test or check |
| --- | --- | --- |
| F1 | Accept declared input files and run the configured rules. There is no configuration. | `test_cli`, `test_sources` |
| F2 | Parse into a tree; rules are functions over it. FILE-001, FILE-002 and FILE-004 are the byte and text rules the PRD allows. | `test_architecture` (no `re` outside `syntax/`; rules get the tree), parser tests |
| F3 | A structured verdict and a human-readable rendering. | `test_verdict`, `test_cli` |
| F4 | Pass or fail only. | `test_verdict`, `test_orchestrator` |
| F5 | No inline waivers. DIALECT-003 bans every HTML comment. | `test_safety_waivers`, golden `MKD-DIALECT-003` |
| F6 | Construct-level and file-level rules. | Golden DIALECT and BODY (constructs); FILE and HEAD (file) |
| F7 | A file declares its kind. | Not applicable: one kind of file, nowhere to declare it (A4, Markdown decision 002). Rests on the draft PRD amendment. |
| F8 | Checker and constitution version in every verdict. | `test_verdict`, `test_cli` |
| F9 | Never execute or follow referenced files. | `test_safety` |
| F10 | Rule ID, principle, reason and fix in the binary. | `test_catalogue`, `test_standard_docs`, `test_registry`, `test_import_family`, `rules_lint markdown` |
| F11 | The optional trail. | Not applicable: not built in version 1. |
| AC1 | Byte-identical across runs, file orders, interpreters and systems. | `test_determinism`, the CI `compare` job |
| AC2 | Locale, folder, environment, host and time do not change the output. | `test_determinism` |
| AC3 | No network, no files outside the inputs. | `test_safety`, `test_architecture` |
| AC4 | Line endings and encodings by a documented rule. | `test_encoding`, `test_syntax_decode`, golden FILE-001 and FILE-002 |
| AC5 | Every rule has an ID, principle, reason and fix, and the binary lists them. | `test_catalogue`, `test_cli` (`rules`, `explain`) |
| AC6 | A passing and a failing golden case for every rule. | `test_golden`, `test_clauses` |
| AC7 | Structure rules enforced; a missing required element fails with the right rule. | Golden `MKD-HEAD-001` (a file with no title) |
| AC8 | No suppression from inside a file; no configuration. | `test_safety_waivers`, `test_safety_waivers` (`NoConfigurationExists`) |
| AC9 | Every finding has ID, principle, location, reason, fix and result, in JSON and text. | `test_verdict` |
| AC10 | Checker and constitution version in every verdict. | `test_verdict` |
| AC11 | "Conforms to the Markdown standard, version 1"; no correctness claim. | `test_verdict` |
| AC12 | Never executes or evaluates input. | `test_safety`, `test_architecture` |
| AC13 | The comfort files pass. | `test_comfort`, `test_corpus` (good set), `make py-run` |
| AC14 | The checker meets its own standard. | Not applicable: the checker is Python, outside the Markdown standard. The Python checker is run on it once (Markdown decision 012). |
| AC15 | Runs on a clean machine with only Python 3.12 or later. | `test_build`, the CI `clean` job |
| AC16 | The plugin adds no rules, and a plain hook gives the same verdict. | `test_plugin`, `test_plugin_skills`, the byte-for-byte comparison in `test_plugin` |
| AC17 | A checksum a user can verify. | `test_build`, `test_plugin` |
| AC18 | A changed golden result needs a changelog entry. | `tools/changelog_check.py` and `changelog-check.yml` |
| AC19 | A `RUN` beyond simple limits. | Not applicable: Dockerfile only. |
| AC20 | Nested location. | Not applicable: no embedded code, so no nested location. |
| AC21 | Comfort Dockerfiles pass. | Not applicable: Dockerfile only (AC13 covers this flavour). |
| AC22 | The optional trail. | Not applicable: not built. |
| AC23 | A file declares its profile. | Not applicable: Python only, and one kind here (A4). |
| AC24 | Newer syntax fails the same way on every interpreter. | Not applicable: Python only. The checker does not parse with the interpreter; `test_architecture` and the `compare` job guard the same property. |
| Section 17 | Zero determinism violations, zero network or out-of-scope access, zero unexplained findings, 100 per cent comfort pass, zero golden changes without a changelog entry. | The CI `compare` job; `test_safety`; `test_verdict` and `test_catalogue`; `test_comfort`; `changelog_check` |
| Coverage | 100 per cent of lines and branches of the package. | `make py-branch` |

## 10. CI

`.github/workflows/markdown-test.yml` runs on pull requests and pushes that touch `markdown/`, `vendor/` or the workflow.

1. Job `test`, on Ubuntu and macOS, each with Python 3.12, 3.13 and 3.14: `make py-test`, and the corpus verdict uploaded. On Ubuntu with 3.12 only: `make py-complexity`, `make py-run`, `make py-docs` followed by `git diff --exit-code`, and `make py-build` twice with the checksum compared.
2. Job `compare`: the six corpus verdicts are the same bytes.
3. Job `clean`: a fresh runner with no Python setup checks the checksum and runs the built file with `python3 -I` on the comfort files.

Coverage and the oracle are not run in CI. `markdown-release.yml` runs `make py-branch` on a `markdown-v*.*.*` tag, rebuilds and compares the checksum. Nothing is pushed during the build (the branch `build/markdown` stays local), so CI first runs when Jon pushes.

## 11. Known gaps

1. **The clause lists are written by an agent.** A missing clause is a missing test; the verifier's `mutate` run and Jon's review of the readings narrow this.
2. **The corpus is authored,** with our biases. Validation on the held-back real files (delivery plan, V-2) is the check.
3. **Rules not tested on real code before approval:** FILE-001 to FILE-004, DIALECT-001, DIALECT-002, HEAD-003, BODY-002 and BODY-003 (the standard's list).
4. **Known differences from CommonMark:** labels with non-ASCII letters (decision 009) and lone CRs (decision 008), both only in files that already fail.
5. **The oracle runs by hand,** not in CI.
6. **Platforms.** Ubuntu and macOS; Windows is not covered.
7. **Fix wording is not machine-checked** against what the rule accepts.

## 12. Coverage: lines and branches

`make py-branch` runs the suite once under the vendored `covtrace` (Repository decision 004) and requires 100 per cent of lines and branch arcs of `markdowncheck`. Coverage shows a path was walked, not that the result is right.

## 13. Test pyramid and release readiness

| Level | What it proves | Where |
| --- | --- | --- |
| Unit | Each module on small inputs | `test_syntax_*`, `test_outline`, `test_standard`, `test_sources`, `test_catalogue`, `test_rules_*` |
| Rule (golden) | Each rule judges each clause | `test_golden`, `test_clauses`, `test_bytes`, `testdata/golden/` |
| Integration | Rules run together; data and texts agree | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard_docs`, `test_import_family`, `test_cli` |
| System | The program as a user runs it | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_comfort`, `test_corpus` |
| Delivery | The single file, release tools, plugin | `test_build`, `test_release_*`, `test_plugin`, `test_plugin_skills` |
| Gates | Layering, complexity at most 8, full coverage | `test_architecture`, `make py-complexity`, `make py-branch` |

`make py-release` must pass before a release: `py-test`, `py-branch`, `py-complexity`, `py-run`, `py-build`, `release-check`, `plugin-build`, `py-reference`, then a check that the standard's tables (`tools.standard_docs --check`) and the corpus record (`tools.make_corpus --check`) are unchanged.

## References

- Design: [markdown-checker-solution-design.md](markdown-checker-solution-design.md)
- Corpus plan: [markdown-checker-corpus-plan.md](markdown-checker-corpus-plan.md)
- Standard: [markdown-standard.md](../markdown-standard.md)
- Python test strategy: `python/docs/design/python-checker-test-strategy.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
