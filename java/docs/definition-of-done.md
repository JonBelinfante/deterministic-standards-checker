# Java checker: definition of done

<!-- toc -->

- [Objective](#objective)
- [1. Scope delivered](#1-scope-delivered)
- [2. Quality gates](#2-quality-gates)
- [3. Requirements](#3-requirements)
  - [Functional requirements](#functional-requirements)
  - [Acceptance criteria](#acceptance-criteria)
  - [Product integrity checks (PRD section 17)](#product-integrity-checks-prd-section-17)
- [4. The test strategy, level by level](#4-the-test-strategy-level-by-level)
- [5. Open items and accepted gaps](#5-open-items-and-accepted-gaps)
- [6. Sign-off](#6-sign-off)

<!-- tocstop -->

Signed by Jon on 29 December 2026. Checker 0.1.0, Java standard version 1, not yet released (no tag). Evidence gathered on 29 December 2026, on commit `02f8cfdf`, with `python3 -B -m tools.agent_tools.dod_evidence java`. Owner and approver: Jon Belinfante.

## Objective

This document checks that the Java checker delivers the **scope** that was expected, at the **quality** that was expected. It walks the [requirements](../../docs/prd-deterministic-standards-checker.md) (PRD version 1.9: F1 to F11 and AC1 to AC24) and the levels of the [test strategy](design/java-checker-test-strategy.md), and for each one gives the evidence, the command that re-checks it and the result. A line is **Met** only when the evidence exists and passes. Anything else is named in "Open items", with what would close it. The checker is done when every line is Met or Not applicable (with its reason), and the owner has accepted each open item in writing.

Re-check everything with `make py-release` from `java/` (about 8 minutes), then the commands named below. Every `make` command is run from `java/`. `python3 tools/complexity.py` is run from the root of the repository. The results below are those of one run of all these commands, all with exit 0.

## 1. Scope delivered

| Expected | Delivered | Evidence |
| --- | --- | --- |
| A Java standard with rules grouped by family, each with an ID, principle, reason and fix | 135 rules in 21 families, all in `javacheck/data/rules.json`; the tables of [java-standard.md](java-standard.md) are generated from it. Part 1 (108 rules) was approved by Jon on 22 December 2026 and Part 2 (27 rules and 62 amended texts) on 28 December 2026. | `tests/test_catalogue.py`, `tests/test_registry.py`, `tests/test_standard.py`, `tests/test_standard_docs.py`, `tests/test_import_family.py`; `make py-docs` leaves no diff |
| Every rule proved on examples | 3,732 clauses, each with a passing and a failing golden sample (4,118 sample files in 135 rule folders) | `tests/test_golden.py`, `tests/test_clauses.py`, `tests/test_bytes.py` |
| Whole files that conform | Six reference files (two applications, one test and three libraries) pass all 135 rules | `tests/test_comfort.py`; `make py-run` |
| A parser for Java 21 with no compiler | The checker's own lexer and parser (`javacheck/syntax/`), tested from the grammar, with a matrix of every production, random input and a digest of the trees; no compiler or Java tool is ever run (Java decision 007) | `tests/test_syntax_grammar_matrix.py`, `tests/test_syntax_lexer.py`, `tests/test_syntax_random.py`, `tests/test_syntax_digest.py`, `tests/test_syntax_lossless.py` |
| Newer syntax and bad bytes fail under their own rules | Java 22 and later syntax fails STRUCT-002 only; a file that is not UTF-8 is judged by LAY-001 and LAY-002 on its bytes; a file that does not parse fails STRUCT-001 alone | `tests/test_syntax_newer.py`, `tests/test_encoding.py`, `tests/test_syntax_decode.py` |
| A command line and verdict contract | `check`, `rules`, `explain`, `version`; text and JSON; exit codes 0, 1, 2 and 3; the only configuration is three numeric thresholds | `tests/test_cli.py`, `tests/test_verdict.py`, `tests/test_config.py`, `tests/test_main.py` |
| Safe on hostile input | A 5-second limit per file (exit 3, no verdict); nesting beyond the parser limit is a finding; a file is never compiled, run, loaded or followed | `tests/test_limits.py`, `tests/test_safety.py`, `tests/test_syntax_parse_limits.py` |
| Findings that name no value | No value from a file is printed back in any output or error | `tests/test_no_secret_in_output.py` |
| A corpus with recorded verdicts | 215 files (good, near-miss, failing for every rule, poor, legacy) behave as their intent says | `tests/test_corpus.py`, `tests/test_make_corpus.py`; the corpus record is checked by `make py-release` |
| One file to ship, with a checksum | `javacheck.pyz` and its checksum, reproducible | `tests/test_build.py`; `make py-build` |
| A Claude plugin | `java-standard`: two skills (`java-standard`, `java-check`), a wrapper that carries the checker with its checksum, and a hook that is off unless switched on; no rules of its own | `tests/test_plugin.py`, `tests/test_plugin_install.py`, `tests/test_plugin_skills.py` |
| A repeatable release | The release command (`tools/release.py`), the release pack, the version bump, `java-test.yml` and `java-release.yml` | `tests/test_release_tools.py`, `tests/test_release_run.py`, `java-test.yml`, `java-release.yml`; the whole sequence is `make py-release`. `java-test.yml` has run green on GitHub (pull request 48); `java-release.yml` has never run (item 14 of section 5) |
| Validation on real files | 1,332 proxy files parse and are judged by every rule with no failure (task A-6, state file of 29 December 2026); 207 held-back files exit 0 or 1, never 2 or 3 (task V-1; see open item 1). Both were recorded when run and were not re-run in this audit, because the real files are git-ignored and not in the repository. | [java-checker-validation.md](design/java-checker-validation.md) |

## 2. Quality gates

| Gate | Required | Result (29 December 2026) | Command |
| --- | --- | --- | --- |
| The whole suite | Every test passes | 3,769 tests pass, 0 failures, 0 errors (the gate does not report skipped tests; the strategy forbids a test that skips itself) | `make py-test` |
| Line and branch coverage of `javacheck/` | 100 per cent of both | 12,426 of 12,426 lines and 2,733 of 2,733 arcs | `make py-branch` |
| Comfort files | No findings | every comfort file conforms | `make py-run` |
| Oracle agreement | There is none: no compiler or Java tool is run (Java decision 007) | Not applicable | none |
| Code complexity | No function over 8 | no function over 8 | `python3 tools/complexity.py` |
| Rule tables current | The standard matches the data | no diff | `make py-docs` |
| Reproducible build | The same bytes twice | identical, SHA-256 `dd33991936078dd33186a4d2ad84e64a16063a9dc6d4d62f3f523f7da4b7d665` | `make py-build` |
| Release gate | Every level, in order, on this machine | exit 0 (`py-test`, `py-branch`, `py-complexity`, `py-run`, `py-build`, `release-check`, `plugin-build`, the Python checker on the flavour's own Python, the standard's tables and the corpus record); on this machine only, see open item 3 | `make py-release` |

## 3. Requirements

Status: **Met** (automated), **N/A** (with the reason), **Open**.

### Functional requirements

| ID | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| F1 | Accept declared input files and a configuration, and run the rules | `tests/test_cli.py`, `tests/test_sources.py`, `tests/test_config.py` | Met |
| F2 | Rules read a parsed tree, not text | The rules read the tree of the checker's own parser; `tests/test_architecture.py` keeps the layering and bans `re` outside `javacheck/syntax/`; the parser tests | Met |
| F3 | A structured verdict and a human rendering of the same findings | `tests/test_verdict.py`, `tests/test_cli.py` | Met |
| F4 | No warning tier; a file that does not parse fails under its own rule | STRUCT-001 golden samples; `tests/test_verdict.py`, `tests/test_orchestrator.py` | Met |
| F5 | No inline waivers | `tests/test_safety_waivers.py`; golden CMT-003 and CMT-004 | Met |
| F6 | Construct-level and file-level rules | golden FUNC, FLOW, IDIOM and ERR (constructs) and STRUCT, IMP and LAY (file); `tests/test_golden.py` | Met |
| F7 | A file declares its own kind (`// java-kind:` on line 1) | `tests/test_syntax_kind.py`; STRUCT-003 golden samples; `tests/test_rules_structure.py` | Met |
| F8 | Checker and constitution version in every verdict | `tests/test_verdict.py`, `tests/test_cli.py`, `tests/test_version.py` | Met |
| F9 | Never execute, source or evaluate input; no referenced file is followed | `tests/test_safety.py` | Met |
| F10 | Each rule carries its ID, principle, reason and fix in the binary | `tests/test_catalogue.py`, `tests/test_registry.py`, `tests/test_standard_docs.py`, `tests/test_import_family.py` | Met |
| F11 | An optional trail | not built for Java in 0.1.0 | N/A |

### Acceptance criteria

| ID | Criterion in brief | Evidence | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, shuffled files, a file named twice, another working folder and a separate process (met on this machine); and the same bytes on at least two operating systems and every interpreter, 3.12 to 3.14 (shown on GitHub) | `tests/test_determinism.py` and `tests/test_syntax_digest.py` passed on this machine; the four-cell `compare` job passed on GitHub (`java-test.yml` run 52619150186, pull request 48, 29 December 2026): the verdict on the corpus is byte-identical on Ubuntu 3.12, 3.13 and 3.14 and on macOS 3.12 (macOS runs on 3.12 only, item 3 of section 5) | Met |
| AC2 | Unchanged by locale, folder, environment (including a `JAVA_HOME` that does not exist and a `PATH` with no `java`), host and time | `tests/test_determinism.py` (including that the output has no time and no host); `tests/test_architecture.py` (bans the clock and the host name outside the deadline) | Met |
| AC3 | No network; no file outside the inputs; no writes | `tests/test_safety.py`; `tests/test_architecture.py` (no network or process module) | Met |
| AC4 | Line endings and encodings handled on purpose | `tests/test_encoding.py`, `tests/test_syntax_decode.py`, `tests/test_rules_layout_bytes.py`; golden LAY-001 and LAY-002 | Met |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `tests/test_catalogue.py`, `tests/test_cli.py` (`rules`, `explain`: 135 rules) | Met |
| AC6 | A passing and a failing case for every clause of every rule | `tests/test_golden.py`, `tests/test_clauses.py` | Met |
| AC7 | Structure rules enforced; a missing element fails with the right rule | golden STRUCT-003 (no kind), STRUCT-004 (no `main`), STRUCT-006 (no package); `tests/test_rules_structure.py` | Met |
| AC8 | No suppression from a file or the configuration | `tests/test_safety_waivers.py`, `tests/test_config.py` | Met |
| AC9 | Every finding complete, in two forms | `tests/test_verdict.py` | Met |
| AC10 | Versions in every verdict | `tests/test_verdict.py`, `tests/test_cli.py` | Met |
| AC11 | "conforms to the Java standard, version 1", no correctness claim | `tests/test_verdict.py` | Met |
| AC12 | Input is never run, compiled, sourced or evaluated | `tests/test_safety.py`, `tests/test_architecture.py` | Met |
| AC13 | The comfort files and the good corpus pass in full | `tests/test_comfort.py`, `tests/test_corpus.py`; `make py-run` | Met |
| AC14 | The checker meets its own standard | Not applicable: the PRD says AC14 does not apply to the Java checker, and the Java standard is not a standard for Python. The Python checker is run on the checker's own Python by `py-own` in `make py-release` (Java decision 012) | N/A |
| AC15 | Runs on a clean machine with only Python | `tests/test_build.py` and `tests/test_release_run.py` (the built file runs alone) passed; the `clean` job of `java-test.yml` passed on a fresh runner (`java-test.yml` run 52619150186, pull request 48, 29 December 2026) | Met |
| AC16 | The plugin runs the checker after a file is written, adds no rules, and gives the same verdict as a plain command line | `tests/test_plugin.py` (the plugin's `bin/check.py` gives the checker's own bytes for a conforming and a failing file; the hook checks a written file and gives the checker's own text, and does nothing unless `JAVACHECK_HOOK=1` is set), `tests/test_plugin_install.py`, `tests/test_plugin_skills.py`; the comparison with a released file cannot be made before a release (open item 11) | Met |
| AC17 | A checksum a user can verify | `tests/test_build.py`, `tests/test_plugin.py`; `make py-build` | Met |
| AC18 | A changed golden result needs a changelog entry | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` and tested in `tools/test_changelog_check.py`. `changelog-check.yml` passed on pull request 48 (run 52619150207, 29 December 2026) and `python3 -B tools/changelog_check.py --base origin/main` exits 0 with the Java folder in its list | Met |
| AC19 | A `RUN` beyond simple limits | Not applicable: Dockerfile only | N/A |
| AC20 | Nested location | Not applicable: no embedded code | N/A |
| AC21 | Comfort Dockerfiles pass | Not applicable: Dockerfile only (AC13 covers this flavour) | N/A |
| AC22 | The optional trail | not built for Java in 0.1.0 | N/A |
| AC23 | A file declares its own kind; the checker never infers it; no valid declaration fails under its own rule | `tests/test_syntax_kind.py`, `tests/test_rules_structure.py`; golden STRUCT-003 | Met |
| AC24 | Newer syntax fails the same way on every interpreter | `tests/test_syntax_newer.py` and golden STRUCT-002 passed on Python 3.12, 3.13 and 3.14 on Ubuntu and on 3.12 on macOS in `java-test.yml` (`java-test.yml` run 52619150186, pull request 48, 29 December 2026), and the `compare` job passed | Met |
| PRD section 10 | A file over five seconds ends the run with exit 3 and no verdict | `tests/test_limits.py`, `tests/test_deadline.py` | Met |

### Product integrity checks (PRD section 17)

| Check | Required | Evidence | Result |
| --- | --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests found none on this machine. Across systems and interpreters the `compare` job found none (`java-test.yml` run 52619150186, pull request 48, 29 December 2026) | Zero |
| Network or out-of-scope file access | zero | AC3 tests | zero |
| Findings with no rule, principle or reason | zero | `tests/test_verdict.py`, `tests/test_catalogue.py` | zero |
| Comfort corpus pass rate | 100% | AC13 | 100% |
| Releases that change a golden result without a changelog entry | zero | AC18 (the CI check passed on pull request 48, and the tool exits 0 on the branch) | Zero |

## 4. The test strategy, level by level

| Level of the [test strategy](design/java-checker-test-strategy.md) | Planned | Done |
| --- | --- | --- |
| Unit (section 13) | each module and every error branch | 100 per cent line and branch coverage; `test_syntax_*`, `test_standard`, `test_nodes`, `test_names`, `test_jdk`, `test_publicity`, `test_members`, `test_complexity`, `test_literals`, `test_imports`, `test_javadoc`, `test_shapes`, `test_sources`, `test_config`, `test_catalogue`, `test_rules_*`, `test_branches_*` |
| Rule, golden (section 2) | every clause of 135 rules | 3,732 clauses, 4,118 sample files; `test_golden`, `test_clauses`, `test_bytes` |
| Parser, with no oracle (section 5) | grammar matrix, ambiguities, lossless, random input | `test_syntax_grammar_matrix`, `test_syntax_ambiguities`, `test_syntax_lossless`, `test_syntax_random`, `test_syntax_digest` |
| Integration | the rules with the orchestrator, verdict and registry | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard_docs`, `test_import_family`, `test_cli` |
| System | encodings, limits, determinism, safety, comfort files, corpus | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_comfort`, `test_corpus`, `test_make_corpus` |
| Delivery | the single file, release tools, plugin | `test_build`, `test_release_tools`, `test_release_run`, `test_plugin`, `test_plugin_skills` |
| Gates | layering, complexity at most 8, full coverage | `test_architecture`, `python3 tools/complexity.py`, `make py-branch` |
| Real files (section 7) | proxy files parse and are judged; held-back files reviewed once | Done as a development tool, not a test, because the files are not in the repository (task A-6 for the proxy files, task V-1 for the held-back files); recorded in [java-checker-validation.md](design/java-checker-validation.md), not re-run here; the review of the held-back files is by sampling (open item 1) |
| Release acceptance | the built file runs on a clean machine with only the interpreter | `test_build`, `test_release_run`; `make py-release`; the CI `clean` job passed on GitHub (pull request 48) |

## 5. Open items and accepted gaps

These are open items for Jon. None is a pass.

| # | Item | What would close it |
| --- | --- | --- |
| 1 | **Validation on the held-back files was by sampling.** All 207 held-back files (87 gson, 120 Helidon) were run and exit 0 or 1, none 2 or 3, and none fails to parse apart from the two `module-info.java` files (STRUCT-001 by design). The 2,354 findings in 54 rules were reviewed by sampling, not one by one, and the independent probes for misses are textual. All 207 files were judged as `library`, because none has `static void main(` or lies in a folder named `test` or `tests`, so the application and test rules (STRUCT-004, TEST-001, TEST-002 and the test exemptions) were not exercised on the held-back files. | **Accepted by Jon, 29 December 2026,** with this limit recorded: the sampling and the single kind stand, and the application and test rules have not been shown on real files. A later release can add unseen files that include applications and tests, because the held-back files were opened once (V-1). Showing the application and test rules on unseen real files needs new files that include applications and tests, because the held-back files were opened once (V-1). |
| 2 | **Two behaviours of the standard for Jon to see** (V-1): FUNC-006 flags `return value ? A : B;`, and LAY-007 flags a Unicode escape in a Javadoc comment, both as the rule texts say. | **Accepted by Jon, 29 December 2026:** both rules stand as written, with no rule change. |
| 3 | **Platforms and interpreters. Closed on 29 December 2026.** `java-test.yml` ran green on GitHub (run 52619150186 on pull request 48): Ubuntu on Python 3.12, 3.13 and 3.14, macOS on 3.12, `compare` and `clean`. macOS runs on 3.12 only, because GitHub's macOS runners queued for 15 minutes and failed three jobs; the macOS cell passed on its third attempt. Windows is out of scope. | Closed. The macOS runner review is a retrospective to-do (`docs/flavour-builds/java-remaining-work.md`). |
| 4 | **AC18. Closed on 29 December 2026.** `changelog-check.yml` passed on pull request 48 (run 52619150207) and the tool exits 0 on the branch with Java in its list. | Closed. |
| 5 | **The GitHub rule "Release tags are fixed"** does not yet name `java-v*`. | **Done, 29 December 2026:** `java-v*` was added to the rule at Jon's request (rule 28353725, enforcement active, the three protections unchanged). |
| 6 | **DYN-003 cleared by form.** A few tests clear the Python-standard rule DYN-003 by the form of the code (`attrgetter`, `__setattr__`) and not by a change of what they test (A-5). | **Accepted by Jon, 29 December 2026:** the tests stand as they are. |
| 7 | **The mutation check was incomplete; now closed.** `mutate` ran on 132 of 135 rules. It could not run on TYPE-004, STRUCT-007 and STRUCT-009 because of defects in the shared tool. | **Accepted by Jon, 29 December 2026,** as a recorded gap, and **closed on 30 December 2026.** The shared tool is fixed (`golden_one` and `mutate` judge a sample under its `paths.json` path; a checker report that is not JSON gives no answer). STRUCT-009: no unreached line and no survivor. TYPE-004 and STRUCT-007 had gaps; Jon agreed new samples (11 and 3), written by the clause author, frozen again as GAPS, and every golden test passes. Seven breaks still survive (six in TYPE-004, one in STRUCT-007): each changes a token index by one where the token cannot be a `[` or the rest of the path is unchanged, so no sample can tell it from the original. |
| 8 | **Two readings, both answered by Jon.** The state file of 28 December 2026 lists three readings for Jon from A-5. Reading 32 (FLOW-008) was answered and the standard amended. The position of a LAMBDA-005 finding with a bracketed receiver was answered by Jon on 29 December 2026: the built behaviour stands, at the first token inside the brackets (Java decision 015). The package-annotation reading was answered on 29 December 2026: the behaviour as built stands, with no exemption (Java decision 015). It is a step or assignment in a package annotation (`@A(x++)`), which IMM-001 counts as a change outside construction and CONC-001 judges as outside a factory. | **Both answered by Jon, 29 December 2026.** Nothing changes. |
| 9 | **`SECURITY.md` is stale** (line 15). It names old Bash and Python versions, and it says the Markdown checker has no release, although `markdown-v0.4.0` is released. Found in B-4 and left alone. | A tidy of `SECURITY.md` outside this task. |
| 10 | **The plugin has not been run live** in Claude Code. It is tested as files and by its bytes. | Jon installs `java-standard` and runs a check in Claude Code. |
| 11 | **AC16 against a released file.** The plugin's bytes equal the plain command line's in `tests/test_plugin.py`; the comparison with a released checker file (as for Compose) cannot be made before a release. | A byte comparison of the installed plugin with the GitHub Release file after the first `java-v` release. |
| 12 | **Gaps of the test strategy, section 11,** that no later work has closed: over-acceptance is invisible with no compiler; a plausible wrong tree where the grammar is ambiguous; thin Java 21 syntax in the real files; the FUNC-001 count is not compared with Checkstyle; the clause lists were written by an agent; the corpus is authored; rules the standard marks untested or thin on real code; a path named two ways is two inputs; fix wording is not machine-checked; the comfort files are authored. | Accepted by Jon, or each closed as the strategy says. |
| 13 | **Branch coverage counts the arcs of each `if`, `for`, `while`, `try`** but not the parts of a boolean expression or the paths of an exception. Coverage is not run in CI; `java-release.yml` runs it on a tag. | A tool that counts those would report differently. |
| 14 | **`java-release.yml` has never run** on GitHub. | A release run, made only when Jon asks. |

## 6. Sign-off

| | |
| --- | --- |
| Verified against | checker 0.1.0, Java standard version 1, commit `02f8cfdf`, 29 December 2026 (not yet released) |
| Result | every requirement is Met or Not applicable (AC1, AC15, AC18, AC24 and the two lines of section 17 were closed on 29 December 2026 by a green GitHub run) |
| Owner's decision on the open items | Decided by Jon on 29 December 2026: items 1 to 4, 6 and 8 accepted, item 5 kept as built (Java decision 015), item 7 accepted as open until a green GitHub run, item 9 done. Section 5 records each answer. |
| Signed | Jon Belinfante, 29 December 2026 (signed with the AC1, AC15, AC18, AC24 and section 17 lines still Open, as accepted in item 7) |

## 7. Amendment of 30 December 2026

After Jon signed, the checker was audited against the design and the constitution, and the findings were decided by Jon and applied (`java/CHANGELOG.md`, Unreleased). The lines signed above are left as they were, and this section records what changed. Evidence gathered on 30 December 2026, on commit `a8196536` (the wording of 13 rules was changed afterwards, with no change of behaviour: the tests were run again, 3,840 pass, and the checksum below is of the build after it), with `python3 -B -m tools.agent_tools.dod_evidence java`; every command passed and every cited file exists.

| Point | Signed on 29 December 2026 | Now |
| --- | --- | --- |
| F11, the optional trail | N/A (not built) | **Met.** `check --trail FILE` (Java decision 016); `test_cli_trail`, `test_cli_trail_files`, `test_cli_trail_lineage`, `test_trail_support` |
| AC22, the optional trail | N/A (not built) | **Met**, by the same tests: the verdict is byte-identical with and without the trail, two trails of one run are identical, and a trail that cannot be written is exit 2 |
| AC3, no writes | No file is written | No file is written, except the trail file named by `--trail` (Java decision 016) |
| The whole suite | 3,769 tests | 3,840 tests, 0 failures, 0 errors |
| Line and branch coverage | 12,426 lines, 2,733 arcs | 12,622 of 12,622 lines and 2,758 of 2,758 arcs |
| Reproducible build | SHA-256 `dd33991936078dd33186a4d2ad84e64a16063a9dc6d4d62f3f523f7da4b7d665` | SHA-256 `9bc8376b01a39e6dede79245c6e7783be2bd554fce99b61f49fa86580c60c4f7` |
| The verdict | Names no kind | The text form and the JSON name the kind of each file (`kind`, Java decision 002) |
| Exits | A parser fault was a traceback with exit 1; a link loop was exit 1 on 3.12 | A parser fault is exit 3 with no verdict; a link loop is exit 2 |
| Principle links | 135 rules | Seven links corrected. P7 has one rule and P8 nine (Java decision 018) |
| Reasons and fixes | | The reasons of 22 rules and the fixes of three were rewritten, and the wording of 13 more was settled (the MD2 and MD4 reason rests on RFC 6149 and RFC 6150). A sentence that described how a rule was built was deleted from the text of five rules. No rule's behaviour changed |
| Fix examples | | Of 159 pieces of code in backticks in the fix texts, 100 were run through the checker. 55 bare words or fragments were **not tested**, and 4 are "not this" examples |
| Import order | | IMP-004 differs from google-java-format and stays (Java decision 019) |
| Syntax-error location | | Line 1, column 1, a recorded exception to P8 for 0.1.0 (Java decision 017) |
| Mutation | 7 surviving mutants judged equivalent by reading | Unchanged: not proven |
| "No Java on the clean runner" | Stated as shown | Not shown on a machine known to have no Java. The `clean` job runs the file with only the interpreter |
| Cell count | Four | Four, as in the solution design, the test strategy and Java decision 006 |

## 8. Amendment of 1 January 2027

The evidence was gathered again on 1 January 2027 on commit `ab0f5b49`, with `dod_evidence java`. Every command passed. The lines signed above and in section 7 are left as they were.

| Point | Section 7 | Now |
| --- | --- | --- |
| The whole suite | 3,840 tests | 3,987 tests, 0 failures, 0 errors |
| Line and branch coverage | 12,622 lines, 2,758 arcs | 13,100 of 13,100 lines and 2,863 of 2,863 arcs |
| Reproducible build | SHA-256 `9bc8376b01a39e6dede79245c6e7783be2bd554fce99b61f49fa86580c60c4f7` | SHA-256 `a3a7b5fb3c4ec67c0f8780315f8fa02c0a8fcdd4294402376e64eb4c7ccb9459` |
| Mutation | 7 surviving mutants, judged equivalent by reading | 4 survive, all in TYPE-004. The other three were removed by simpler code with the same behaviour. The four move a scan bound by one token, to a token that the grammar never makes a `[`, so they are equivalent by the grammar, not proved by a run |
| Fix examples | 100 of 159 run through the checker | Unchanged. The 55 others are single words or fragments that cannot be made into a file |
| The plugin on a live session | Not shown | Tried in Claude Code (Jon, 1 January 2027) |
| "No Java on the clean runner" | Not shown on a machine known to have no Java | Tested (Jon, 1 January 2027) |
