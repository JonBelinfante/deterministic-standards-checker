# Markdown checker: definition of done

<!-- toc -->

- [Objective](#objective)
- [1. Scope delivered](#1-scope-delivered)
  - [Which Markdown constructs the rules cover](#which-markdown-constructs-the-rules-cover)
- [2. Quality gates](#2-quality-gates)
- [3. Requirements](#3-requirements)
  - [Functional requirements](#functional-requirements)
  - [Acceptance criteria](#acceptance-criteria)
  - [Product integrity checks (PRD section 17)](#product-integrity-checks-prd-section-17)
- [4. The test strategy, level by level](#4-the-test-strategy-level-by-level)
- [5. Open items and accepted gaps](#5-open-items-and-accepted-gaps)
- [6. Sign-off](#6-sign-off)

<!-- tocstop -->

A draft for Jon Belinfante's sign-off (task V-3 of the [delivery plan](design/markdown-checker-delivery-plan.md)). Version 0.1.0, released as `markdown-v0.1.0` on 19 December 2026 after Jon's sign-off. Markdown standard version 6 (decided by Jon on 18 and 19 December 2026). Evidence gathered on 18 and 19 December 2026 on the local branch `build/markdown`, on macOS with Python 3.12. **Version 0.2.0 (21 December 2026) added FILE-005, no two blank lines in a row (Markdown decision 017), and was Markdown standard version 7. Version 0.3.0 (21 December 2026) adds bare email addresses to BODY-004 and the new rule BODY-005, a blank line around every table (Markdown decision 018), and is Markdown standard version 8 with 18 rules. Version 0.4.0 (21 December 2026) adds BODY-006 (a column style for every table) and BODY-007 (the cells of the header) (Markdown decision 019) and is Markdown standard version 9 with 20 rules.** The rows below count 20 rules; the record of evidence further down is that of 0.1.0. Owner and approver: Jon Belinfante.

## Objective

This document checks that the Markdown checker delivers the **scope** that was expected, at the **quality** that was expected. It walks the [requirements](../../docs/prd-deterministic-standards-checker.md) (PRD v1.8: F1 to F11 and AC1 to AC24) and the levels of the [test strategy](design/markdown-checker-test-strategy.md), section 9 of which maps each requirement to its test. For each one it gives the evidence, the command that re-checks it and the result. A line is **Met** only when the evidence exists and passed in the evidence run named below. Anything else is named in "Open items", with what would close it. The checker is done when every line is Met or Not applicable (with its reason), and the owner has accepted each open item in writing.

The results below come from one run of `python3 -B -m tools.agent_tools.dod_evidence markdown` on 18 December 2026, which ran each command named in these tables once, each with exit 0, and found every cited test file. Re-check everything with `make py-release` from `markdown/`, then the commands named below.

## 1. Scope delivered

| Expected | Delivered | Evidence |
| --- | --- | --- |
| A Markdown standard with rules grouped by family, each with an ID, principle, reason and fix | 20 rules in 4 families (FILE, DIALECT, HEAD, BODY), prefix `MKD-`, in `markdowncheck/data/rules.json`, imported from the approved rows of [rules-approved.json](rules-approved.json); the rule tables of [markdown-standard.md](markdown-standard.md) are generated from the data. Version 1 was approved by Jon on 17 December 2026 and the amended standard is version 3, decided on 18 December 2026 (version 2 was never released). | `test_catalogue`, `test_registry`, `test_standard`, `test_standard_docs`, `test_import_family`; `make py-docs` (compares only) |
| Every rule proved on examples | A passing and a failing golden sample for every clause of every rule, in `testdata/golden/`; bytes that text cannot hold come from `bytes.json` (Markdown decision 011) | `test_golden`, `test_clauses`, `test_bytes`; `make py-test` |
| Its own CommonMark 0.31.2 parser, standard library only, no Unicode data (Markdown decision 001) | `markdowncheck/syntax/`, checked against cmark 0.31.2 on the comfort files, the corpus, the golden samples and the specification's examples (Markdown decision 007) | `test_syntax_blocks`, `test_syntax_containers`, `test_syntax_inlines`, `test_syntax_parse`, `test_syntax_random`, `test_compare_cmark`; `make py-reference` |
| Whole files that conform | The comfort files in `testdata/comfort/` pass all 20 rules | `test_comfort`; `make py-run` |
| A sample corpus that behaves as its intent says | `corpus/`, with `corpus/intent.json` and the record `corpus/expected.json` | `test_corpus`; `make py-release` (its corpus-record check) |
| A command line and verdict contract | `check`, `rules`, `explain`, `version`; text and JSON; exit codes 0, 1, 2, 3; no configuration | `test_cli`, `test_verdict`, `test_main`; `make py-test` |
| Safe on hostile input | Nothing rendered, run or followed; a 5-second limit per file (exit 3, no verdict); deep nesting with no recursion error (Markdown decision 010) | `test_safety`, `test_limits`, `test_encoding`; `make py-test` |
| One file to ship, with a checksum | `dist/markdowncheck.pyz` and its SHA-256, reproducible: `6ded913d024f48d3d927f9ea1eac1d6454e87d57fd6ef9b3744197abe11729ed` in the evidence run, the same file the validation report ran | `test_build`; `make py-build` |
| A Claude plugin | `markdown-standard`: two skills, a wrapper that verifies the checker's checksum, an optional hook switched on by `MARKDOWNCHECK_HOOK=1`, and a fixer (`fix.py`) for the mechanical findings; no rules of its own. Built, installed and run live on 19 December 2026. | `test_plugin`, `test_plugin_skills`; `make py-release` (its plugin build) |
| A repeatable release | The release tools, `make py-release`, the test and release workflows. No release has been made. | `test_release_tools`, `test_release_run`, `markdown-test.yml`, `markdown-release.yml`; `make py-release` |
| Validation on held-back real files (V-2) | 134 held-back files run through the built checker; findings reviewed by hand and recorded in [markdown-checker-validation.md](design/markdown-checker-validation.md). Recorded by hand, not re-checked by this run. | the validation report |

### Which Markdown constructs the rules cover

Version 9 has 20 rules, and it is narrow on purpose (dry run, [rule families](design/markdown-standard-rule-families.md)). A construct with "no rule" is not judged: any text there passes. This lists each construct, the rules that judge it, and what is left alone and why. Adding a rule is a new standard version, so a gap here is closed only by Jon's decision.

| Construct | Judged by | Not judged (and why) |
| --- | --- | --- |
| Tables | BODY-005 (a blank line before and after, Markdown decision 018), BODY-006 (one column style, decision 019) and BODY-007 (the cells of the header, decision 019), all 21 December 2026. The parser reads a table as a paragraph of pipes (Markdown decision 013: Jon removed the ban on 18 December 2026), so BODY-003, BODY-004, FILE-003 and FILE-004 still judge what is in it (corpus: `good/service-catalogue.md`, `near-miss/table_cells_that_conform.md`, `near-miss/emails_and_tables_that_conform.md`, `failures/body_005_table_no_blank_lines.md`, `failures/body_006_table_style.md`, `failures/body_007_table_cells.md`, `poor/table_*.md`; `TheTables` in `test_corpus_constructs`; the specification examples in `test_syntax_tables`) | Table form beyond the rows and their cells: the text of a header row, the hyphens and colons of a delimiter row, the alignment a colon asks for; a table whose delimiter row starts with `- `, which CommonMark reads as a list |
| Links | DIALECT-004 (no reference links or definitions), BODY-004 (no bare `http://` or `https://` URL and no bare email address), DIALECT-003 (no inline HTML link) | Empty links `[text]()` (rare, a renderer shows it plainly); descriptive link text (needs a word list); link fragments (depend on a renderer and on other files); `www.` without a scheme |
| Code blocks | DIALECT-002 (backtick fences only, no indented or tilde block), BODY-001 (language named), FILE-003 (tabs allowed only inside a fence) | A closed list of languages; fence length; inline code spans |
| Images | BODY-003 (alternative text not empty or blank), DIALECT-004 (inline form only), DIALECT-003 (no HTML image) | Whether the text describes the image (intent); the destination and the title |
| Headings | DIALECT-001 (ATX only), HEAD-001 to HEAD-004 (title first, one title, no skipped level, no duplicate sibling) | Trailing punctuation; spacing and closing `#`s (`#Title` is not a heading in CommonMark) |
| Lists | BODY-002 (`-` for a bullet list) | Ordered-list numbering (two honest styles, decision B5); nesting depth and indentation; task lists |
| Whole file | FILE-001 to FILE-005 (UTF-8, LF, no tab, no trailing space, one final newline, no two blank lines in a row outside fenced code) | Line length (decision B10); blank lines around blocks other than tables (decision A9) |
| Raw HTML and comments | DIALECT-003 bans all of it, so there are no inline waivers (F5) | Nothing to judge |
| Emphasis and strong | No rule | Style needs CommonMark's flanking rules, which depend on Unicode categories (decision A5) |
| Block quotes, thematic breaks, hard breaks | No rule | Not a candidate in the rule families; no decision records a reason |
| GFM extensions other than tables (strikethrough, footnotes, task lists, extended autolinks) | No rule: the checker parses CommonMark 0.31.2 only | They are read as plain text; BODY-004 is the one rule that names an extended autolink (a bare email address; `www.` without a scheme is not judged) |
| YAML front matter | Allowed (Markdown decision 015, version 5): the lines between the two `---` at the top are read as blank lines, and only the byte rules see them | Nothing |

The held-back validation (134 real files) found no false positive in these rules, but it cannot show what the missing rules would have found.

## 2. Quality gates

| Gate | Required | Result | Command |
| --- | --- | --- | --- |
| The whole suite | Every test passes, none skipped | Met: 1,380 tests, 0 failures, 0 errors | `make py-test` |
| Line coverage of `markdowncheck/` | 100 per cent | Met: 2,272 of 2,272 lines | `make py-branch` |
| Branch coverage of `markdowncheck/` | 100 per cent | Met: 408 of 408 arcs | `make py-branch` |
| Comfort files | No findings | Met: exit 0 | `make py-run` |
| Oracle agreement | The parser's tree matches cmark 0.31.2, apart from the listed known differences | Met: exit 0 | `make py-reference` |
| Code complexity | No function over 8 | Met: the gate passed (exit 0) | `python3 tools/complexity.py` (for this flavour the gate runs the flavour's own complexity target, Markdown decision 006; `make py-release` runs it too) |
| Rule tables current | The standard matches the data | Met: no difference | `make py-docs` (the gate compares and never rewrites) |
| Reproducible build | The same bytes twice | Met: one SHA-256 for both builds | `make py-build` (the gate builds twice and compares) |
| Release gate | Every level, in order, including the oracle, the release check, the plugin build and the corpus record | Met: exit 0 | `make py-release` |
| CI on Ubuntu and macOS, Python 3.12, 3.13 and 3.14 | The test matrix, the `compare` job and the `clean` job pass | Met on 19 December 2026: every job of `markdown-test.yml` passed on pull request 38 and on `main`, on Ubuntu and macOS with Python 3.12, 3.13 and 3.14 (open item 3). The first run found two faults, both fixed | `markdown-test.yml` |

## 3. Requirements

Status: **Met** (passed in the evidence run), **N/A** (with the reason), **Open** (with what would close it, in section 5).

### Functional requirements

| ID | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| F1 | Accept declared input files and run the rules. There is no configuration. | `test_cli`, `test_sources`; `make py-test` | Met |
| F2 | Rules read a parsed tree, not text. FILE-001, FILE-002 and FILE-004 are the byte and text rules the PRD allows. | `test_architecture`, `test_architecture_bans` (`re` only inside `syntax/`; rules get the tree; banned calls), `test_syntax_parse`; `make py-test` | Met |
| F3 | A structured verdict and a human rendering of the same findings | `test_verdict`, `test_cli`; `make py-test` | Met |
| F4 | Pass or fail only; no warning tier | `test_verdict`, `test_orchestrator`; `make py-test` | Met |
| F5 | No inline waivers. DIALECT-003 bans every HTML comment. | `NoWaiverWorks` in `test_safety_waivers`; golden MKD-DIALECT-003 in `test_golden`; `make py-test` | Met |
| F6 | Construct-level and file-level rules | golden DIALECT and BODY samples (constructs), FILE and HEAD samples (file), in `test_golden`; `make py-test` | Met |
| F7 | A file declares its own kind | One kind of Markdown file, and nowhere to declare it, since HTML comments are banned (Markdown decision 002, standard A4). **Jon decided on 18 December 2026 that F7 is not applicable to Markdown:** one kind of file, no declaration, and the `.md` suffix is used only by the caller to choose the checker. The PRD amendment, once applied, records it (open item 1). | N/A |
| F8 | Checker and constitution version in every verdict | `test_verdict`, `test_cli`; `make py-test` | Met |
| F9 | Never execute, render or follow input; links and images never opened | `test_safety` (audit hook); `make py-test` | Met |
| F10 | Each rule carries its ID, principle, reason and fix in the binary | `test_catalogue`, `test_registry`, `test_standard_docs`, `test_import_family`; `make py-test` | Met |
| F11 | The optional trail | Not built in version 0.1.0 | N/A |

### Acceptance criteria

| ID | Criterion in brief | Evidence | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, shuffled files, every interpreter and at least two operating systems | Exists and passed: `test_determinism` (repeat runs, shuffled order, a file named twice, separate processes) on this machine, Python 3.12; `make py-test`. Missing: the CI `compare` job over six cells in `markdown-test.yml`, never run. | Open |
| AC2 | Unchanged by locale, folder, environment, host and time | `test_determinism`; `make py-test` | Met |
| AC3 | No network; no file outside the inputs | `test_safety` (file and socket access traced by an audit hook), `test_architecture` (no network or process module); `make py-test` | Met |
| AC4 | Line endings and encodings handled by a documented rule | `test_encoding`, `test_syntax_decode`, golden FILE-001 and FILE-002 in `test_golden`; `make py-test` | Met |
| AC5 | Every rule has an ID, principle, reason and fix, and the binary lists them | `test_catalogue`, `test_cli` (`rules`, `explain`), `test_registry`; `make py-test` | Met |
| AC6 | A passing and a failing golden case for every rule | `test_golden`, `test_clauses`, `test_bytes`; `make py-test` | Met |
| AC7 | Structure rules enforced; a missing required element fails with the right rule | golden MKD-HEAD-001 (a file with no title) in `test_golden`; `make py-test` | Met |
| AC8 | No suppression from inside a file; no configuration | `NoWaiverWorks` and `NoConfigurationExists` in `test_safety_waivers` (comments, settings files, environment variables and options change nothing); `make py-test` | Met |
| AC9 | Every finding has ID, principle, location, reason, fix and result, in JSON and text | `test_verdict`; `make py-test` | Met |
| AC10 | Checker and constitution version in every verdict | `test_verdict`, `test_cli`; `make py-test` | Met |
| AC11 | "conforms to the Markdown standard, version 9"; no correctness claim | `TheWording` in `test_verdict`; `make py-test` | Met |
| AC12 | Input is never run, rendered, followed or evaluated | `test_safety`, `test_architecture`; `make py-test` | Met |
| AC13 | The comfort files pass in full | `test_comfort`, `test_corpus` (good set); `make py-run` | Met |
| AC14 | The checker meets its own standard, or not applicable | Not applicable: the checker is Python, outside the Markdown standard (PRD AC14 allows this to be recorded). Markdown decision 012 has the Python checker run on the flavour's own Python; task A-5 required that run and the delivery plan records A-5 done. That run is not re-checked here. | N/A |
| AC15 | Runs on a clean machine with only Python 3.12 or later | Exists and passed: `test_build` (the built file run from another folder, isolated with the -I flag); `make py-build`. Missing: the CI `clean` job in `markdown-test.yml`, never run. | Open |
| AC16 | The plugin adds no rules, and a plain hook gives the same verdict | Exists and passed: `test_plugin` (the wrapper's output is the built checker's own bytes, for a conforming and a failing file; the hook's text is the checker's own; the checksum is verified), `test_plugin_skills`; `make py-release` builds the plugin. `make plugin-compare` (the plugin and the checker file agree on 35 sample folders, byte for byte). `make plugin-install` on 19 December 2026: the plugin built, installed from its marketplace, `claude plugin list` shows `markdown-standard@markdowncheck` installed and enabled, and the installed `check.py` says "conforms" on the reference file. The installed folder holds `check.py`, `fix.py`, the checker file and its checksum. | Met |
| AC17 | A checksum a user can verify | `test_build`, `test_plugin` (the wrapper refuses a checker whose checksum does not match); `make py-build` | Met |
| AC18 | A changed golden result needs a changelog entry | Exists: `tools/changelog_check.py` and its test `tools/test_changelog_check.py`, run by `changelog-check.yml` on every pull request. Missing: no pull request has run it for this flavour, and this evidence run does not run it. | Open |
| AC19 | A `RUN` beyond simple limits | Dockerfile only | N/A |
| AC20 | Nested location | No embedded code, so no nested location | N/A |
| AC21 | Comfort Dockerfiles pass | Dockerfile only (AC13 covers this flavour) | N/A |
| AC22 | The optional trail | Not built in version 0.1.0 | N/A |
| AC23 | A file declares its profile | Python only, and one kind of file here (A4) | N/A |
| AC24 | Newer syntax fails the same way on every interpreter | Python only. The checker does not parse with the interpreter; `test_architecture` bans the calls that read Unicode data. | N/A |
| PRD section 10 | A file over five seconds ends the run with exit 3 and no verdict | `test_limits` (a clock the test controls); `make py-test` | Met |

### Product integrity checks (PRD section 17)

| Check | Required | Evidence | Result |
| --- | --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests on this machine passed; `make py-test`. Cross-machine comparison: the CI `compare` job, never run. | Open: zero on this machine; no cross-machine result |
| Network or out-of-scope file access | zero | `test_safety` (traced runs); `make py-test` | Met: zero |
| Findings with no rule, principle or reason | zero | `test_verdict`, `test_catalogue`; `make py-test` | Met: zero |
| Comfort pass rate | 100% | `test_comfort`; `make py-run` | Met: 100% |
| A golden change with no changelog entry | zero | AC18: `changelog-check.yml`, never run for this flavour | Open |

## 4. The test strategy, level by level

| Level of the [test strategy](design/markdown-checker-test-strategy.md) (section 13) | Planned | Done |
| --- | --- | --- |
| Unit | Each module on small inputs | `test_syntax_ascii`, `test_syntax_decode`, `test_syntax_tree`, `test_syntax_blocks`, `test_syntax_containers`, `test_syntax_inlines`, `test_syntax_parse`, `test_syntax_cursor`, `test_outline`, `test_standard`, `test_sources`, `test_catalogue`, `test_rules_files`, `test_rules_dialect`, `test_rules_headings`, `test_rules_body`; passed in `make py-test` |
| Rule, golden | Each rule judges each clause | `test_golden`, `test_clauses`, `test_bytes`; passed in `make py-test` |
| Integration | Rules run together; data and texts agree | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard_docs`, `test_import_family`, `test_cli`; passed in `make py-test` |
| System | The program as a user runs it | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_safety_waivers`, `test_no_secret_in_output`, `test_comfort`, `test_corpus`; passed in `make py-test` |
| Delivery | The single file, release tools, plugin | `test_build`, `test_release_tools`, `test_release_run`, `test_plugin`, `test_plugin_skills`; passed in `make py-test` |
| Gates | Layering, complexity at most 8, full coverage | `test_architecture`, `test_architecture_bans`; `make py-branch` (100 per cent of lines and arcs), `python3 tools/complexity.py`; all passed |
| Oracle (section 7) | The parser agrees with cmark 0.31.2 | `test_compare_cmark`, `test_compare_cmark_tree`, `test_compare_cmark_run`; `make py-reference` passed |
| CI (section 10) | Six cells, `compare`, `clean` | `markdown-test.yml` written; never run (open item 3) |
| Validation (V-2) | Held-back real files, each finding reviewed | Recorded by hand in [markdown-checker-validation.md](design/markdown-checker-validation.md): rerun on 19 December 2026 on the built 0.1.0 under standard version 6: exit 1 on 134 files, never 2 or 3, 656 findings, no false positive found; not re-checked by this run |

## 5. Open items and accepted gaps

| # | Item | What would close it |
| --- | --- | --- |
| 1 | **The PRD amendment** is applied: Jon agreed it on 18 December 2026, as PRD v1.8 and [Repository decision 009](../../docs/decisions/009-markdown-flavour.md) (the [draft](design/markdown-prd-amendment-draft.md) is kept). It gives the flavour its place in PRD sections 1, 4.3, 8, 11, 14, 16 and 18, and records F7 and AC14 as not applicable. | None. |
| 2 | **The standard's version number.** Version 1 was approved on 17 December 2026 and its texts were amended since (D2, D5). Closed on 18 December 2026: Jon decided it is version 2, then version 3 when he removed the ban on tables, and the standard, the data and the changelog say so. | None. |
| 3 | **Closed on 19 December 2026.** The branch was pushed and pull request 38 opened. The first CI run found two faults (a file name outside ASCII under a non-UTF-8 file system, and untested hook and tool edges); both were fixed and every job passed, on the pull request and on `main`. | None. |
| 4 | **Closed on 19 December 2026.** The plugin was installed with `make plugin-install` and works (see AC16). | None. |
| 5 | **FILE-004 and CR LF blank lines at the end of a file.** Closed on 18 December 2026: three golden samples (`crlf_final_newline`, `crlf_blank_line_at_end`, `crlf_blank_lines_at_end`) pin Jon's reading. They were added after the FILE freeze. Jon decided on 18 December 2026 to leave the freeze as it is. | None. |
| 6 | **YAML front matter** dominates the failures on real files (validation report, section 4.1). The findings are correct under A10. Closed on 19 December 2026: Jon decided that YAML front matter is allowed (decision 015, version 5). The findings on real files for front matter no longer apply. | None. |
| 7 | **The clause lists are written by an agent** (strategy section 11, gap 1). A missing clause is a missing test; the `mutate` run at A-5 and Jon's review of the readings narrow it. | Accepted or not by Jon. |
| 8 | **The corpus is authored** (gap 2). The held-back validation is the check, and it was reviewed from what was reported, so a miss in a rule not checked independently would not show. | Accepted or not by Jon. |
| 9 | **Known differences from CommonMark** (gap 4): labels with non-ASCII letters (Markdown decision 009) and lone CRs (Markdown decision 008), both only in files that already fail. | Accepted or not by Jon. |
| 10 | **The oracle runs by hand,** not in CI (gap 5). It needs cmark 0.31.2 and the specification's examples. | Accepted or not by Jon. |
| 11 | **Platforms** (gap 6): Ubuntu and macOS only; Windows is not covered. | Accepted or not by Jon. |
| 12 | **Fix wording is not machine-checked** against what the rule accepts (gap 7). | Accepted or not by Jon. |
| 13 | **Branch coverage counts the arcs** of each `if`, `for`, `while` and `try`, not the parts of a boolean expression or the paths of an exception. | A tool that counts those would report differently. |
| 14 | **Closed on 19 December 2026.** The release `markdown-v0.1.0` was made with `make release`: the tag, the GitHub Release with the checker file, its checksum, the plugin archive and the release pack, and `markdown-release.yml` rebuilt the checker on a clean runner with the same checksum. The tag protection rule for `markdown-v*` is Jon's to add in the repository settings. | None. |
| 15 | **Closed on 19 December 2026.** V-2 was rerun on the built 0.1.0 under standard version 6: exit 1, 656 findings (940 before), 68 of 134 files conform (34 before), no false positive. | None. |

## 6. Sign-off

| | |
| --- | --- |
| Verified against | Branch `build/markdown` at `9fa41286`, built file `db1fc1e1…37762`, standard version 6 |
| Result | All rows met. The tests, coverage, release checks, the V-2 rerun and the live plugin install passed. |
| Owner's decision on the open items | Items 1 to 15 closed or accepted. Left for the release: merge to `main`, the `markdown-v*` tag rule, `make ship-release`. |
| Signed | Jon Belinfante, 19 December 2026 ("I sign off definition of done - so far"), recorded by Claude from his message in the session |
