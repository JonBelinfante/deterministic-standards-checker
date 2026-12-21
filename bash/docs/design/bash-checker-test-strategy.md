# Bash checker: test strategy

<!-- toc -->

- [1. Purpose](#1-purpose)
- [2. The argument in six steps](#2-the-argument-in-six-steps)
- [3. Levels of testing](#3-levels-of-testing)
- [4. Testing one rule: positive and negative cases](#4-testing-one-rule-positive-and-negative-cases)
  - [4.1 The principle](#41-the-principle)
  - [4.2 How a rule is proved, step by step](#42-how-a-rule-is-proved-step-by-step)
  - [4.3 What each kind of sample must show](#43-what-each-kind-of-sample-must-show)
  - [4.4 What the suite enforces about the proof](#44-what-the-suite-enforces-about-the-proof)
  - [4.5 Changing a rule](#45-changing-a-rule)
- [5. From rules to the whole script](#5-from-rules-to-the-whole-script)
  - [5.1 Why rule results add up to a script result](#51-why-rule-results-add-up-to-a-script-result)
  - [5.2 Positive tests on whole files](#52-positive-tests-on-whole-files)
  - [5.3 Negative tests on whole files](#53-negative-tests-on-whole-files)
  - [5.4 What a whole-file test cannot show](#54-what-a-whole-file-test-cannot-show)
- [6. Verifying the acceptance criteria](#6-verifying-the-acceptance-criteria)
  - [Product integrity checks (PRD section 17)](#product-integrity-checks-prd-section-17)
- [7. Verifying the constitution](#7-verifying-the-constitution)
  - [7.1 Rules express the principles](#71-rules-express-the-principles)
  - [7.2 The five conditions for admitting a rule](#72-the-five-conditions-for-admitting-a-rule)
  - [7.3 The checker obeys the principles that apply to it](#73-the-checker-obeys-the-principles-that-apply-to-it)
- [8. Other tests the strategy relies on](#8-other-tests-the-strategy-relies-on)
  - [8.1 Why the limits are tested the way they are](#81-why-the-limits-are-tested-the-way-they-are)
  - [8.2 Testing the optional trail](#82-testing-the-optional-trail)
  - [8.3 Testing the rules that judge names and promises](#83-testing-the-rules-that-judge-names-and-promises)
  - [8.4 Testing the runtime library (decision 023: built, standard version 6)](#84-testing-the-runtime-library-decision-023-built-standard-version-6)
  - [8.5 Testing the run log and signals (decision 024)](#85-testing-the-run-log-and-signals-decision-024)
- [9. Known gaps](#9-known-gaps)
- [10. When the checker counts as validated](#10-when-the-checker-counts-as-validated)
- [11. Running the tests](#11-running-the-tests)

<!-- tocstop -->

Status: current for version 1.1.0 · checked against the code on 7 December 2026 · Owner: Jon Belinfante. The requirement-by-requirement verification, with the open items, is in [definition-of-done.md](../definition-of-done.md).

Read with: the [solution design](bash-checker-solution-design.md), the [product requirements (PRD) v1.7](../../../docs/prd-deterministic-standards-checker.md), the [constitution](../../../docs/deterministic-standards-constitution.md) and [decision 010](../decisions/010-contract-proof-and-rule-amendment.md).

## 1. Purpose

The strategy shows how we know the checker meets the requirements. It answers three questions:

1. How is each **rule** proved to be right?
2. How does proving every rule prove the **whole script** is judged correctly?
3. What evidence covers the **acceptance criteria** (AC) and the **constitution**?

The checker judges how code is written, never whether it works. The tests follow suit: they check verdicts on the shape of scripts, and they never run a script.

## 2. The argument in six steps

1. The PRD says a file conforms **only if no rule has a violation** (section 11).
2. So the verdict on a whole script is fully decided by the 177 rule results. There is nothing else to test at that level.
3. Each rule's text is split into **clauses**: single, separately checkable statements. There are 1,355 clauses at present; `tools/clause_report.py` lists them.
4. Each clause has a **positive case** and a **negative case**. The positive case is a script that satisfies the clause, so the rule reports nothing. The negative case is a script that breaks it, so the rule reports the exact line and column.
5. The rules are independent and all run on every file. If every clause of every rule is proved this way, the whole-script verdict is correct by construction.
6. Whole-file tests then check the argument itself: complete compliant scripts must pass, and the full run must agree with each rule on its own.

The weakest link is step 3, because a person decides what the clauses are. The strategy therefore relies on the owner of the standard reviewing the clause lists (section 9).

## 3. Levels of testing

| Level | What it proves | Where |
| --- | --- | --- |
| Clause | One part of one rule behaves as its text says. | `testdata/golden/BSH-<ID>/pass`, `fail`, `clauses.txt` |
| Rule | A rule class handles edge cases, applicability and positions. | `tests/rules/test_<family>.py` |
| Shared fact | The parser, layout, tier and header facts are right. | `tests/outline/`, `tests/test_foundations.py` |
| Whole file | A full run agrees with the rules, and everyday scripts pass. | `tests/test_golden.py`, `tests/test_cli.py`, `testdata/comfort/` |
| Contract | Verdict, catalogue and configuration keep their promises. | `tests/test_verdict.py`, `test_catalogue.py`, `test_config.py` |
| Product | Determinism, safety, encodings, delivery | `tests/test_determinism.py`, `test_safety.py`, `test_build.py` |
| Structure | Modules import only what they may, and only the allowed modules read the clock or the environment. | `tests/test_architecture.py`, `tests/test_architecture_determinism.py` |
| Portability | The reference scripts run on the supported platforms. | `tests/portability/` |

All tests use the standard library only (`unittest`). `make py-test` runs every level in about a minute (1,625 tests on 10 December 2026).

```mermaid
flowchart BT
    C["Clause: golden pass and fail samples"] --> R["Rule: tests/rules/"]
    F["Shared fact: tests/outline/, test_foundations.py"] --> R
    R --> W["Whole file: golden whole runs, comfort corpus"]
    W --> K["Contract and product: verdict, determinism, safety, build"]
    K --> G["Gates: architecture, coverage, portability"]
```

## 4. Testing one rule: positive and negative cases

### 4.1 The principle

A rule is trusted when it is shown to do two things:

- **Accept what the text allows.** Positive cases show it raises no false alarm. They keep rules from becoming stricter than their text.
- **Reject what the text forbids, at the right place.** Negative cases show it finds the fault, and reports the correct line and column. They keep rules from missing faults.

Both are needed. A rule that always passes satisfies every positive case. A rule that always fails satisfies every negative case. Only the pair, for every clause, pins the behaviour.

### 4.2 How a rule is proved, step by step

1. Read the rule text in `rules.json` and list its clauses in `tools/clauses/`. A clause is one condition, for example "the value is a whole Internet Protocol version 4 (IPv4) address" or "a later `shopt -u nullglob` cancels an earlier `-s`".
2. For each clause, write a **positive sample** and a **negative sample** as small `.sh` files under `testdata/golden/BSH-<ID>/pass` and `fail`. Each has a `.expected` file listing the `line:col` of every finding (empty for a positive sample).
3. `tools/make_clauses.py` writes `clauses.txt` for the rule, linking each clause to its two samples.
4. Write a test class in `tests/rules/` for edge cases that the samples do not cover: boundaries, unusual spellings, applicability, and positions.
5. Run `make py-test`. The suite fails if any step above is missing (section 4.4).

```mermaid
flowchart LR
    Text["rule text in rules.json"] --> Clauses["tools/clauses/"]
    Clauses --> Samples["pass/ and fail/ .sh with .expected"]
    Clauses -->|"tools.make_clauses"| Man["clauses.txt"]
    Samples --> Golden["test_golden: rule result at the recorded positions"]
    Man --> TC["test_clauses: both samples for every clause"]
    Golden --> Whole["rules for every tier: also through the whole checker"]
```

### 4.3 What each kind of sample must show

| Kind | Must show |
| --- | --- |
| Positive | The rule reports nothing. It may be **not applicable** (nothing for it to check) or **applicable and clean**. |
| Negative | The rule reports exactly the recorded positions, and nothing more. |
| Boundary | Values on either side of a threshold, for example a line of exactly 100 and of 101 characters. |
| Look-alike | Text that resembles a fault but is not one, for example a forbidden word inside a quoted string. |
| Applicability | A file with nothing for the rule to check is *not applicable* and cannot fail. |

Golden samples are fragments of scripts. A positive result means only that **the named rule** reports nothing. It does not mean the fragment is a complete compliant script.

### 4.4 What the suite enforces about the proof

| Check | Test |
| --- | --- |
| Every rule has a class and a catalogue entry. | `test_registry.py`, `test_catalogue.py` |
| Every rule has at least one positive and one negative sample (AC6). | `test_golden.py::EveryRuleHasPassAndFailCases` |
| Every positive sample records no finding, and every negative sample records some. | the same class |
| Every rule gives the recorded result on every sample. | `test_golden.py::EveryCaseGivesTheRecordedResult` |
| Every clause has a description, a positive and a negative sample. | `test_clauses.py` |
| No sample exists that belongs to no clause. | `test_clauses.py` |
| Every finding from every negative sample is complete. | `test_golden.py::EveryFindingIsComplete` (four classes, `PartOne` to `PartFour`, so the workers share the work) |

### 4.5 Changing a rule

A rule's behaviour changes only by amending its text, with the owner's approval and a `CHANGELOG.md` entry (decision 010, AC18). The clause list changes with the text, and the suite fails until the samples match.

## 5. From rules to the whole script

### 5.1 Why rule results add up to a script result

| Property needed | How it is guaranteed | Test |
| --- | --- | --- |
| Every rule runs on every file. | The orchestrator has no skip other than "not applicable." | `test_orchestrator.py` |
| One rule cannot stop or alter another. | Rules cannot import each other or read each other's results. | `test_architecture.py::test_rules_do_not_depend_on_each_other` |
| A failure in one rule does not hide others. | The orchestrator collects all findings. | `test_orchestrator.py` |
| The full run adds no findings and drops none. | The orchestrator only orders and explains. | `test_golden.py::test_the_whole_run_agrees_with_every_rule_for_a_rule_of_every_tier` |
| An error in a rule is never read as a pass. | A raised error is exit 3. | `test_cli.py::test_a_rule_that_raises_exits_3_and_says_so` |
| Unparseable input fails and is never "unknown." | PRS-001 | `tests/rules/test_prs.py` |

### 5.2 Positive tests on whole files

- **The comfort corpus** (AC13) has five complete, everyday scripts: one small, three medium and one large (`whole-script-proof.sh`). It also holds `runtime.sh`, the library that the medium and large ones import (decision 023). Each file must pass every rule with no finding. `rotate-logs.sh` is the standard's reference script. A test requires that it equals the example printed in the standard.
- **A rule that fails a corpus script is wrong until shown otherwise.** This guards the PRD's comfort requirement: a legitimate script can comply without contortion.

### 5.3 Negative tests on whole files

- Every golden sample, positive and negative, of every rule that applies to all tiers (157 of the 170) is also run through the **whole checker**, not only the rule. The whole run must report that rule at exactly the recorded positions. This shows that the verdict is `fail` where it should be. It also shows that nothing in the full run adds or hides a finding.
- Every finding from every negative sample must carry its reason and fix (`EveryFindingIsComplete`).
- The corpus scripts are reformatted in 24 ways (`testdata/mangled`). Each variant must be flagged by some rule (`test_golden.py::ReformattedCorpus`), which shows that damaging a compliant script's layout does not go unnoticed.
- Hand-written awkward files have their full reviewed verdicts recorded as snapshots (`tools/snapshot.py`, `test_snapshots.py`), so any change of behaviour shows as a failing test.

### 5.4 What a whole-file test cannot show

Thirteen rules are limited to the medium or large tier (OBS-001, 002, 004, 005 and 008, ERR-004 and 007, SUB-004, CLI-002 to 004, and the large-only OBS-006 and REQ-004). Their samples are fragments too small to select that tier, so they are proved at rule level only and left out of the whole-run comparison above. Their whole-file evidence is the three medium corpus scripts. For the large-only rules (OBS-006 and REQ-004), it is the large script `whole-script-proof.sh`.

## 6. Verifying the acceptance criteria

Status: **A** automated, **D** documented check run by hand, **N** not yet.

| AC | Criterion in brief | How it is tested | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, with shuffled files, on two systems and interpreters | `SameBytes` repeat and order tests; continuous integration (CI) with Python 3.9 on Ubuntu and macOS (`main` and on demand); Python 3.9 to 3.14 by hand (decision 013); the build compared twice | A, and D |
| AC2 | Unchanged under other locale, folder, environment, host, time | `SameBytes`: working directory, root spelling, locale, time zone, hash seed | A |
| AC3 | No network; no file outside the inputs (and the one named trail file) | `NothingIsRun`: only declared files are opened. There is no network, and no process is started. `test_architecture_determinism.py` bans the modules. | A |
| AC4 | Line endings and encodings handled on purpose | `LineEndingsAndEncodings`: carriage return and line feed (CRLF), byte-order mark, invalid 8-bit Unicode Transformation Format (UTF-8), no final newline | A |
| AC5 | Every rule has an identifier (ID), a principle, a reason and a fix, and can be listed. | `test_catalogue.py`; `test_cli.py` for `rules` and `explain` | A |
| AC6 | Passing and failing case for every rule | `EveryRuleHasPassAndFailCases`; `test_clauses.py` | A |
| AC7 | Construct and structure rules; a missing element fails. | Negative samples for each structure rule (HDR, STX, TIR, REQ) | A |
| AC8 | No suppression from a script or the configuration | `test_cli.py` (a configuration cannot name a rule); `test_config.py`; `test_safety.py` | A |
| AC9 | Every finding complete, in two forms | `EveryFindingIsComplete`; `test_verdict.py`; `test_cli.py` JSON and text | A |
| AC10 | Versions in every verdict | `test_verdict.py`; `test_cli.py` `version` | A |
| AC11 | Wording "conforms to standard X, version Y" | `test_verdict.py` | A |
| AC12 | Input is never run, sourced or evaluated. | `NothingIsRun`: scripts that would write files or contact a host if run, in process and in a separate process; sourced files not followed | A |
| AC13 | Comfort corpus passes in full. | `ComfortCorpus`; `make py-run` | A |
| AC14 | The checker meets its own standard, or this is recorded as not applicable. | Recorded as not applicable (Python is outside the Bash standard) | D |
| AC15 | Runs on a clean machine with only Python | The single file run in clean `python:3.9` and `python:3.13` containers (decision 013) | D |
| AC16 | Plugin adds no rules and gives the same verdict as a hook. | `tests/test_plugin.py` (the build, the digest, the wrapper's bytes against the command line, the hook), run live in Claude Code, and the plugin route and the plain route compared byte for byte with the checker file of the GitHub Release on 29 November 2026 (output and exit codes identical on every run). | A, and D |
| AC17 | Checksum a user can verify | `test_build.py`: identical bytes, a checksum file, sorted and dated entries | A |
| AC18 | A changed golden result needs a changelog entry. | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` (`tools/test_changelog_check.py`). | A |
| AC22 | The optional trail has a record for every rule on every file, agrees with the verdict, holds nothing machine-dependent and never changes the verdict. | Section 8.2; `tests/test_trail.py`, `tests/test_trail_*.py` | A |
| v1.4, section 10 | A file over five seconds ends the run with exit 3 and no verdict. The limit never changes a verdict. | `tests/test_limits.py` (section 8.1); `test_architecture_determinism.py` allows only `deadline.py` to read a clock | A |
| Decision 016 | More than 64 levels of nesting fails under PRS-001, and the checker never prints a traceback. | `tests/test_limits.py` (section 8.1) | A |

AC19 to AC21 belong to the Dockerfile checker.

### Product integrity checks (PRD section 17)

| Check | Required | Evidence |
| --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests |
| Network or out-of-scope file access | zero | AC3 tests |
| Findings without rule, principle or reason | zero | `EveryFindingIsComplete` |
| Comfort corpus pass rate | 100% | AC13 test |
| Golden change without a changelog entry | zero | AC18 (`tools/changelog_check.py`, run on every pull request) |

## 7. Verifying the constitution

The constitution is satisfied in two ways. **The standard's rules express each principle**, and **the checker itself obeys the principles that apply to it**.

### 7.1 Rules express the principles

| Principle | Rules citing it | Mainly in families | Evidence |
| --- | --- | --- | --- |
| P1 Fail predictably | 63 | ERR, SEC, FLO, ARR, CLI | Rule-level positive and negative cases; reference script has strict mode and traps |
| P2 Explicit over implicit | 24 | QUO, ARR, REQ, CFG | The same; negative cases for each undeclared or implicit form |
| P3 Readable by the next person | 38 | LAY, FMT, CLI, FLO, UNU | The same; layout cases check exact positions |
| P4 Consistent across the codebase | 51 | FMT, BAN, WSP, CLI, NAM | The same; canonical blocks compared with the reference text |
| P5 Simple over clever | 26 | BAN, LAY, OPT, SUB, PIP | The same; limits on length, nesting and chains have boundary cases |
| P6 Local and self-contained | 14 | BAN, SEC, PLT | The same; no fetching, no `eval`, no following of `source` |
| P7 Separate configuration from code | 11 | CFG | The same; secrets and addresses in code are negative cases |
| P8 Observable | 12 | OBS | Log, trace and final-status shape checked at the right tiers |

A rule may cite more than one principle, so the counts overlap.

**What is tested.**

- Every rule cites at least one principle, and every principle is cited by at least one rule (`test_catalogue.py`). A principle with no rule would be untested.
- Each principle's rules carry the normal rule-level proof (section 4). The whole-file corpus is written to be good against all eight principles. Together, the two are the evidence that the standard expresses each principle.
- Every finding names its principle, and a test requires it (`EveryFindingIsComplete`).

### 7.2 The five conditions for admitting a rule

The constitution says a rule belongs only if five things hold. Each has a check.

| Condition | Check |
| --- | --- |
| It cites its principle. | `test_catalogue.py` |
| It states why. | `test_catalogue.py` requires a reason |
| It says how to fix, where a fix exists. | `test_catalogue.py` requires a fix |
| It is decided from the syntax tree, with no execution or guessing. | `test_architecture_determinism.py` and `test_safety.py` |
| A legitimate everyday script can comply. | The comfort corpus |

The fix wording must itself pass the standard. That is checked at rule review and is not yet automated (section 9).

### 7.3 The checker obeys the principles that apply to it

| Principle | What it means for the checker | Evidence |
| --- | --- | --- |
| P1 Fail predictably | An internal fault is loud (exit 3). Unparseable input fails. No "cannot determine" | `test_cli.py`; `tests/rules/test_prs.py` |
| P2 Explicit over implicit | The caller names the files and the root. The tool never guesses a file type. A script declares its own kind. | `test_cli.py`; HDR-002 cases |
| P3 Readable by the next person | One class per rule, named modules, comments for maintainers | `code-quality-review.md` (review, not automated) |
| P4 Consistent | One verdict contract and one rule shape | `test_verdict.py`; `test_registry.py` |
| P5 Simple over clever | Standard library only, no framework | `test_architecture_determinism.py` (imports) |
| P6 Local and self-contained | No network, no process, no file outside the inputs and the packed data | `NothingIsRun`; `test_architecture_determinism.py` |
| P7 Separate configuration from code | Configuration holds eleven numbers and cannot name a rule. | `test_config.py`; `test_cli.py` |
| P8 Observable | Every finding names rule, principle, location and reason. No run log in the verdict. With the optional trail (decision 017), every rule execution is recorded. | `EveryFindingIsComplete`; `SameBytes`; section 8.2 |

The constitution version is stamped in every verdict, and a test checks it (`test_verdict.py`, `test_cli.py`).

## 8. Other tests the strategy relies on

| Test | Purpose |
| --- | --- |
| Parser cases against `shfmt` (`tools/parse_cases.py`, `test_parse_cases.py`) | The parser reads constructs as a mature parser does, and every difference is explained. |
| Names and effects (`tests/test_names_and_effects.py`) | The two shared-fact modules behind NAM-006, NAM-007 and FUN-004: the word lists, the words of a name, what a function visibly does, and a **drift guard** that the lists equal the words printed in the rule texts (decision 018) |
| The repository's own scripts (`tests/test_repo_scripts.py`) | Every shell file outside the golden samples (reference scripts, reformatted copies, canonical blocks, the portability harness, parser inputs) is clean under NAM-006, NAM-007 and FUN-004. The portability harness is also held to the whole standard (`ThePortabilityHarnessIsWrittenToTheStandard`): it had 354 findings and was converted on 12 November 2026 |
| Parser components (`tests/outline/test_parser_components.py`) | Each parser module on its own, every rejection message and place, and the extension point of the command dispatcher. Line coverage of `bashcheck/outline` was measured at 100% over the whole suite (Python 3.14; 3.9 differs only in four `break`/`pass` lines it does not trace). |
| Limits (`tests/test_limits.py`) | Nesting at and beyond 64 levels on eight constructs, through the whole checker, with every rule run on a file at the limit. The five-second limit is tested with a clock the test controls, between tokens and between rules, and gives exit 3 with no verdict. One realistic large input is inside the limit (decisions 015 and 016). |
| Architecture (`test_architecture.py`, `test_architecture_determinism.py`) | Only allowed imports, no banned modules, no mutable module state |
| Build (`test_build.py`) | The single file is reproducible and gives the same output as the source tree |
| Portability (`tests/portability/run-corpus.sh`) | The corpus scripts run on macOS, Debian, Alpine and Bash 5.0, the baseline (results in `tests/portability/README.md`). |
| Continuous integration (`.github/workflows/ci.yml`) | With Python 3.9: the tests, the comfort corpus and the build twice, compared. Ubuntu on a branch; Ubuntu and macOS on `main` and on demand. No coverage in CI (decision 027). |

### 8.1 Why the limits are tested the way they are

**Intent.** The five-second limit and the nesting limit (decisions 015 and 016) exist so that a hostile or huge file cannot hang the checker or crash it with a traceback. The tests must prove the behaviour at the boundary *without depending on how fast the machine is*, and must keep one early warning for real slowness. They must not become a source of the flakiness the checker exists to avoid.

**A clock the test controls.** A test that waited five real seconds would be slow, and its result would depend on the machine. The thing under test is a comparison, "has more than five seconds passed since this file started". The tests therefore give the deadline scripted readings of the clock, and they prove the comparison exactly. The real clock is used in one place only (below).

| What must be true | How it is proved |
| --- | --- |
| A file under the limit gets its verdict, unaffected by the clock. | `FakeClock` with small steps; the same bytes on repeat runs are covered by `SameBytes` |
| Exactly five seconds is allowed, and just over is not. | `TheDeadline`: scripted readings of 0 and 5, then 0 and 5.001 |
| Over the limit gives no verdict, exit 3, a message naming the file and "5 seconds", and nothing on standard output. | A command-line test that replaces `time.monotonic` with readings ten seconds apart |
| It is reported as the time limit, not as a rule failing. | The message must not contain "failed on" |
| It is checked while parsing, between tokens, and between rules. | A checkpoint that raises after a few tokens; an orchestrator run whose clock jumps past the limit |
| Each file gets its own time. | A count of how many deadlines the orchestrator makes for two files |
| The default clock is looked up when a deadline is made, so it can be replaced in a test. | `test_the_default_clock_is_looked_up_when_a_deadline_is_made` |
| Only `deadline.py` reads a clock. | `test_architecture_determinism.py`: `time` stays banned everywhere else |
| A realistic large input fits well inside the limit. | `TheTimeTarget`, below |
| More than 64 levels of nesting fails under PRS-001, whatever the construct. | Eight constructs, at the deepest accepted level and one beyond, and at 5,000 levels |
| The nesting limit does not depend on Python's recursion limit. | A test that raises the recursion limit and still gets the same refusal |
| Nested parsers (here-document bodies, backticks) start at the level they sit in. | A file whose nesting is split across a substitution and a here-document |
| No rule fails on a file at the limit. | Every rule is run on the deepest accepted file of each construct; a `RecursionError` would be the failure. |
| The whole checker never prints a traceback on nested input. | `main` is run on 3,000 levels of each construct; it must return exit 1 with a PRS-001 finding and an empty standard error. |

**`TheTimeTarget` is the one test that uses real time, and it is a canary.** It checks a file of about 2,000 lines and requires a verdict, not exit 3. On the development machine that takes about 0.7 seconds, about a seventh of the limit. It is meant to fail only if checking becomes several times slower, for example when a rule grows with the square of the file. That is what happened with WSP-007 before it was fixed. The margin is wide on purpose: a slow build machine should not fail it, and a real regression should. If it fails, the check ran out of time and the cause is a slow rule, not a wrong threshold.

**What the tests do not do.**
- They do not assert an absolute speed. The figures in the [design](bash-checker-solution-design.md), section 12.4, are measured by hand, dated, and not repeated by the suite.
- They do not prove that the cost grows in step with the size of the file (gap 8).
- They do not limit or test the total time of a run over many files, because only one file has a limit.
- They do not interrupt a single slow step. The overrun is bounded by the slowest rule on that file, which is measured, not tested.

### 8.2 Testing the optional trail

*Status: built and passing. These are the acceptance tests (decision 017, design section 8.3, PRD F11 and AC22), in `tests/test_trail.py` and `tests/test_trail_*.py`: 57 tests. The architecture test lists the only modules that may import `hashlib`, and names `trail.py` and its imports.*

**Intent.** The trail is worth having only if it can be trusted. The tests prove four things. The trail is **complete**, so no rule execution is missing. It is **true**, so it says what the verdict says. It is **deterministic**, so it can be compared and audited. It is **harmless**, so asking for it changes nothing else. The tests also use the trail as evidence about the checker. That evidence is the point of keeping it: it proves behaviour.

| Property | What must be true | How it is proved |
| --- | --- | --- |
| **Complete** | For every file there is exactly one `file` record and exactly one `rule` record for each of the 177 rules, in ID order, each rule once. | Run the checker with a trail on each golden sample and each comfort script; count and order the records |
| **True** | The trail and the verdict agree: the rules with outcome `findings` or `clean` are exactly `rulesApplied`, those `not-applicable` are exactly `rulesNotApplicable`, and the finding counts and positions are equal | Parse both outputs of one run and compare them rule by rule |
| **Reasons are right** | A tier-limited rule on a small file says `outside-tier`; a tree rule on a file that does not parse says `no-tree`; a rule with nothing to check says `nothing-to-check`. The three are never confused. | One sample for each reason, taken from the existing golden and tier cases |
| **Lineage** | `sha256` and `bytes` equal the hash and length of the input; `catalogueSha256` equals the hash of the packed `rules.json`; the versions and thresholds equal those in the verdict header. `verdictSha256` equals the hash of the verdict rendered as JavaScript Object Notation (JSON). | Recompute each independently in the test. |
| **Deterministic** | The same inputs give the same trail byte for byte: on repeat, with the files given in another order, from another working directory, under another locale, time zone and environment | Reuse the `SameBytes` harness on the trail. |
| **No forbidden content** | No time or date, no host or user, no absolute path, no environment value, no timing | Scan the trail for each class of value. Run twice with a changed clock and environment, and compare. |
| **Harmless** | With `--trail`, the verdict on standard output and the exit code are byte-identical to the run without it, for pass, fail, and unparseable files | Run both and compare. |
| **Optional** | Without `--trail`, no file is created or written anywhere | The safety test: only the named inputs and the rule data are opened, and nothing is opened for writing. |
| **One file only** | With `--trail FILE`, exactly one file is opened for writing, and it is `FILE` | The safety test is changed to allow that one write and nothing else. |
| **Not written for a stopped run** | After exit 3 (a rule that raises, or the time limit) and after exit 2, no trail file exists | Run with a failing rule and with the clock controlled past the limit. Check the path. |
| **Unwritable is loud** | A trail path that cannot be written, or that is one of the inputs, gives exit 2 with a message, even for a passing file | A path in a missing folder; a path equal to an input |
| **Written whole** | The file is complete or absent, never half-written. | A write that fails midway leaves no file. |

**How the golden cases are used.** The golden cases are fragments too small to select a tier, and `test_golden.py` runs a rule on them directly. The trail tests do the same through the real orchestrator and the real trail renderer. The one change is a copy of the rule catalogue in which every rule is open to every tier, so the tier gate is not what is being tested. Each case keeps its own file name, because some rules look at it. Over more than 500 failing and 500 passing cases the trail must say what the `.expected` file says: `findings` at exactly the recorded line and column for a failing case, never `findings` for a passing one.

**What the trail showed that nothing else had.** One rule can never be reported as `clean`: FLO-006 (`$?` is not tested) counts as applicable only when it has a finding, so a permitted use of `$?` leaves it not applicable rather than applied and clean. That is how the rule is written. Changing it would change its behaviour (decision 010), so the test names it in `NEVER_CLEAN` with the reason. The test fails if the list is wrong in either direction, so a change to FLO-006, or a second rule like it, is noticed.

**The trail as proof of behaviour.** Once the trail exists the suite can ask questions about the checker that need no knowledge of any one rule:

- **Every rule can run.** Over the comfort corpus and the golden samples, each of the 177 rules appears at least once as `clean` and at least once as `findings`. A rule that is only ever `not-applicable` is dead code, or it has a sample that never reaches it.
- **No rule is silently skipped.** For every file the count of `rule` records is 170. This replaces trust in the orchestrator's loop with a check of its output.
- **The comfort corpus is proved to be exercised.** The six reference scripts together must show every rule as `clean` or `not-applicable` for a stated reason, and none as `findings` (AC13).

**Release evidence.** For each release the trail of the comfort corpus is generated, checksummed and kept with the release (the `.pyz` checksum already is). An auditor can then see which rules ran on which reference scripts and that all of them passed, without running anything. The trail is also uploaded as a build artefact in CI, so every run of the pipeline leaves one. This answers the earlier gap that test runs leave no record (gap 9).

**What this does not prove.** It does not prove a rule is *right*; the clause tests do that. It shows that a rule ran and what it reported. It is not a signature, so it shows what was judged, not who ran the checker.

### 8.3 Testing the rules that judge names and promises

*Decision 018. NAM-006, NAM-007 and FUN-004; 23 clauses; standard version 3.*

*Decision 020 (standard version 4): the baseline is Bash 5.0 and `log` writes milliseconds. VER-001 gained two clauses, CFG-005 one. `tests/test_log_time.py` runs the canonical `log` block in Bash 5 and reads the line back. It checks Coordinated Universal Time (UTC) and three digits, and it checks that neither a time zone nor a decimal-comma locale changes the output.*

**Intent.** These rules can go wrong in a way most rules cannot: not by missing a fault, but by reporting a good name. A rule that flags `extension_of` or `check_directory` would be worse than none. Each of the 177 rules must pass the reference scripts (AC13). A writer who is wrongly refused loses trust in the standard. So the tests look at false positives first, then at missed faults, then at drift between the text and the code.

| What must be true | How it is proved |
| --- | --- |
| Every part of each text has a case that passes it and a case that fails it. | The golden samples: 7 clauses for NAM-006, 5 for NAM-007 and 11 for FUN-004, each pair named in `clauses.txt` (decision 010) |
| The edges are exact | Unit tests check the boundary. Three letters pass and two fail. Each of the fifteen short words passes, and other two-letter words fail. `sha256` passes and `x1` fails. Each of the sixteen vague words is reported, and `utilities` is not. Each of the thirteen read verbs counts, and `checkout_files` does not. |
| The reference scripts and the converted `pg-replication` scripts still conform | The comfort corpus run (AC13) and a run over the converted project; neither changed |
| A good idiom is not refused | `kill -0 "${pid}"` (is the process there?), `kill -l`, `command -v tool`, `find ... -exec wc` and a noun-first helper all pass; each was a false positive in the first prototype or a case thought of while writing the rule. |
| Calls are followed, and only once | Chains of three functions, a circle of calls, a function calling itself, a read-verb function called from another (reported once, in its own body) |
| The word lists and the printed rule texts are the same words | A drift guard: the short words, the vague words, the read verbs and each deleting, stopping and unseen-code command named in the rule text are compared, as sets, with the constants in `names.py` and `effects.py` |
| The rule is not applicable when it has nothing to check. | A file with no function (NAM-006, NAM-007) and a file with no read-verb function (FUN-004) |
| Nothing else changed | The 1,179 clauses of the other rules still pass unchanged; the reviewed snapshots are byte-identical; the verdict of the earlier rules on the 1,672 sample scripts is unchanged. |

**Evidence that came before the rules.** A prototype was run on three sets of real names before any rule was written: the five reference scripts (23 names), the converted `pg-replication` scripts (54) and their originals (14). It showed that the bad names (`q`, `hr`, `_ts`, `_log_footer`, `_stamp_and_tee`) are caught cleanly, and that a rule demanding a verb first would flag `extension_of`, `used_percent`, `largest_files` and `sql_in_recovery`. That is why the rules do not demand a verb first (decision 018). The rules as built give no finding on the reference corpus or the converted scripts, and on the originals they find `hr`, `_ts`, `_stamp_and_tee` and `_log_footer`.

**What the tests do not prove.**
- That a well-formed name is the *right* name. `get_total` for something that counts files passes.
- Anything an external program does. `check_round_trip` in the converted `verify.sh` inserts a row through `psql`, and FUN-004 does not report it. This is the stated gap in the standard, section 6.
- That the word lists suit every team's vocabulary. They are a starting point, fixed by the standard; a word that is wrong for a project is changed by a release, not by a setting.

### 8.4 Testing the runtime library (decision 023: built, standard version 6)

*Status: built and passing on 14 November 2026 (1,361 tests in all, 1,278 clauses). The work was done step by step, each step with its golden samples and tests written first and `make py-test` passing before the next.*

**Intent.** The change moves the standard's own functions out of each script. The tests show three things. The checker judges the new shapes correctly. The checker has not started to follow, read or trust any file it is not given. A script that imports `runtime.sh` behaves like one that carries the functions.

| Level | What was added or changed |
| --- | --- |
| Clause | A passing and a failing sample for every new and amended clause: LIB-003 (10 clauses), LIB-004 (1) and LIB-005 (8); and for the amended rules BAN-013 (4 new), OBS-001 (rewritten), REQ-002, REQ-004 (rewritten), ERR-004, ERR-005, HDR-004, STX-004, TIR-002, OBS-002, ERR-007, ARR-003, UNU-001, CFG-005, STX-101, STX-103 and FLO-006. Amended clauses are in the v2 tables (`tools/clauses/`); the new rules are in `v6_01_runtime_library.py`. |
| Rule | `tests/rules/test_lib.py` has a class each for LIB-003, LIB-004 and LIB-005 and one for the other rules' view of an import. LIB-004 keys on the file name, which a golden sample shares. So the golden pair is the one `runtime.sh` in `pass/` and in `fail/`. Its other cases (another folder, comments and blank lines, another name, a changed line, a missing function, an extra line, the wrong kind, the exemptions in other rules) are rule tests with an explicit path. `tests/rules/test_ban.py`, `test_obs.py`, `test_req.py` and `test_err.py` cover BAN-013, OBS-001, REQ-004 and ERR-004. |
| Whole file | `testdata/comfort/` holds the libraries `runtime.sh` and `interactive.sh` and the six reference scripts: `hello.sh` (small) keeps its own `log` and `die`; the other five import `runtime.sh`, and `clear-cache.sh` is the interactive one. All pass every rule (`make py-run`), and `runtime.sh` is checked in the same run. The example in the standard stays self-contained and still passes. The repository's own scripts (`tools/release.py`, `tests/portability/run-corpus.sh`) carry the blocks themselves and pass too. |
| Behaviour | `tests/test_runtime_library.py` (17 tests, needing Bash 5.0 or later; signals are in `test_runtime_signals.py`, 5 tests) runs one small script twice: once importing `runtime.sh`, and once with its text pasted in. For a normal run, the two agree on exit status, standard error, standard output, the run log and what is left on disk. Times, line numbers and temporary names are replaced first, and the `mktemp -d` directory is removed. The two also agree for `die`, for `die` inside a command substitution and for a failing command inside a function. It also shows `--help` and a usage error working when a required tool is missing. A missing `runtime.sh` stops the script at the import with status 1 and no log. A script started through a soft link looks for the library beside the link. |
| Product | The existing determinism, safety and every-rule-input suites run the new samples. The checker never opens an imported file (`test_library_import.py`, `test_safety.py`). |
| Contract | The counts of rules (168), the standard version (6) and the generated tables are updated in the tests; snapshots were refreshed and read. |
| Portability | The 33-check corpus was re-run with the rewritten scripts on macOS (Bash 5.3.20), Bash 5.0.18, Debian 13 (5.2.37) and Alpine 3.24 (5.3.9) on 14 November 2026: 33 passed on each. Git Bash is still covered by reasoning. |
| Structure | `tests/test_architecture.py` allows exactly the new imports of `libraries.py` and `tier.py`. |

**What the tests cannot show.** The checker cannot show that the `runtime.sh` a script loads is the one that was checked. That is the project's duty (decision 023), covered by the project's own CI step, not by this suite. `tests/test_repo_scripts.py` and `make py-run` are the model: the files are listed and checked together.

**Traceability.** F9 and AC12: the safety tests and the missing-library test. F7: `runtime.sh` declares `script-kind: library`. F10 and AC5: every new rule has an ID, principle, reason and fix in `rules.json`. AC6: a passing and a failing sample for every clause. AC13: the corpus passes. AC18: a CHANGELOG entry for every golden result that changed.

### 8.5 Testing the run log and signals (decision 024)

*Status: built and passing. The tests were written in the commits that built each part, so that every commit left the suite green, and each commit was also run in a clean checkout before the branch was pushed.*

**Intent.** The checker can only check the text of `runtime.sh` and the call in each script (PRD F9). What the log holds when a script really runs is shown by running real scripts, with the same method as section 8.4: a small script that imports `runtime.sh`, run under Bash 5.0 or later.

| Level | What is tested |
| --- | --- |
| Behaviour: the file | The name ends in `.log` and holds the script name, a UTC stamp and the process ID. Two runs make two files. The file is private (mode 600). The directory is `RUN_LOG_DIR`. No `.XXXXXX` file is left behind. |
| Behaviour: the trace | The first lines name the process, user, host, directory and script path. The options are listed by name with a count of the other arguments. A value given as `--token SECRET` appears nowhere in the log, and a positional argument does not either. |
| Behaviour: the end | A normal run, `die` and a failing command each end with `finished with status N after S seconds` as the last line. The path line appears on standard error. The temporary files and directories of the run are gone, and the log is kept. A failure while removing a temporary path is logged as a WARN and the ending is still written. A failure before `start_run_log` removes the temporary files and writes nothing else. |
| Behaviour: signals | A real signal is sent from Python to a running script. SIGTERM, SIGINT and SIGHUP each give a last line `interrupted by SIG...`, then `finished with status 143, 130 or 129`, the right exit status, and no temporary files. SIGINT is sent so that it is not ignored (a background job ignores it). SIGKILL leaves no `finished` line. A script sent SIGTERM alone while a foreground command runs ends when that command ends, and the test says so. |
| Rule and clause | A passing and a failing sample for each changed or new clause: OBS-001 (the call with `"$@"`), OBS-004 and SUB-004 (the three trap statements), OBS-005, CLI-006 (`>&2` in `end_run_log`), STX-004, and the new OBS-008. The LIB-004 pair holds the new text. |
| Whole file | The reference scripts are regenerated by the migration tool and still pass every rule; `runtime.sh` is checked with them. |
| Migration | `tests/test_use_runtime.py` (21 tests, built first so the later rewrites were mechanical) shows the tool converting a script. `--refresh` replaces a block or a copy of `runtime.sh` that is exactly an earlier version's text, leaves an edited block alone, and does nothing the second time. The earlier texts come from `tools/runtime_history.py`, so the tests do not change when the current text does. The steps that edit a call (`start_run_log "$@"`, the `trap_signals` line) are added, with their tests, in the commits that change those calls. |
| Documentation | `tests/test_docs_current.py` checks the rule count, the clause count, the family count, the standard version and the checker version in the documents against the data. It also checks that every link resolves. So a commit that changes a count without its documents fails. |
| Portability | The 33-check corpus is re-run on macOS, Bash 5.0, Debian and Alpine; its expectations about the log file names are updated. |

**What the tests cannot show.** They cannot show that a deployed script loads the `runtime.sh` that was checked (decision 023), or what happens when the system kills a script with SIGKILL beyond the absence of an end line.

**How each commit is held to it.** Before every commit the full suite, `make py-run` and `tools.bump_version --check` are run. Before the push, `git rebase main --exec "cd bash && make py-test"` runs the suite on every commit of the series. A clean clone of the branch is tested too, so no commit in the middle is red and no file exists only on one machine. CI on the branch must be green before the merge.

### 8.6 Testing the crash sweep, rule failure, cleanup rules, interactive scripts and the report layout (decisions 028 to 031)

| Test | What it proves |
| --- | --- |
| The crash sweep (`tests/test_crash_sweep.py`) | Every rule runs, with a full header, on a walk through every ordered pair of 37 statement kinds (each followed once by each kind) at the top level, in a function body and in an `if` body, and none raises (F4). It was added after BSH-ERR-004 crashed on a `mktemp` followed by a compound statement. |
| Rule failure (`tests/test_orchestrator.py`, `test_cli.py`, `test_trail.py`) | A rule forced to raise gives `incomplete`, exit 3, the failure on standard error, no trail, and the other rules' findings are still reported (decision 028). |
| Temporary files (`tests/test_temporary_cleanup.py`, the ERR-004 and SEC-001 goldens) | An addition in a subshell, a substitution, a pipeline or a background job is reported; an `unset` or reset is reported; `mktemp -u` is reported (decision 029). |
| Interactive scripts (INT-001 to INT-005, LIB-006, LIB-007 goldens; `tests/rules/test_interactive.py`) | Each clause has a passing and a failing sample; the two branches a sample cannot reach (a library with the wrong kind, a `case` with no `--yes`) have unit cases. The reference script `clear-cache.sh` and the library `interactive.sh` pass all rules (AC13), and the standard's example still applies to every rule. |
| Report layout (`tests/test_verdict.py`, `testdata/verdict/sample.txt`) | Groups run P1 first with counts, the order inside a group is kept, and the JSON order is unchanged (decision 031). |

## 9. Known gaps

These are stated so that the claim "validated" is not larger than the evidence.

1. **Clause lists are written by the author of the tests.** The owner has reviewed every rule's clause list, in eight rounds, and the behaviour it settled is in the baseline of `CHANGELOG.md`. Step 3 of the argument in section 2 therefore rests on the owner's reading, not only on the author's.
2. **Few whole compliant scripts.** The corpus has six. Rules are strongly tested one by one, but few complete scripts show them working together. A wider corpus of real scripts would strengthen section 5.2. Generated scripts were declined.
3. **One large script.** The large tier is proved by rule-level samples and by one whole script.
4. **Platforms.** Windows with Git Bash has not been run. The owner accepted reasoning as cover for it. Python 3.9 to 3.14 were run on 12 November (decision 013). CI runs 3.9 only: Ubuntu on a branch, Ubuntu and macOS on `main` and on demand. `tests/test_every_rule_input.py` passes one passing and one failing sample of every rule through the side-effect and encoding guards (AC4, AC12).
5. **AC16 and AC18.** The plugin is built and tested (`tests/test_plugin.py`: the build, the digest check, the wrapper's bytes against the command line, the hook). It has been run live (13 and 14 November 2026). The installed skill loads, the installed wrapper conforms a reference script, and the hook delivered the checker's findings to the model in a nested `claude -p` run with `BASHCHECK_HOOK=1`. The plugin route and a plain command-line route were compared byte for byte on 29 November 2026 and were identical. The changelog check runs in CI (`changelog-check.yml`). `tools/release.py` is Python (Bash decision 026). It is tested against fakes in `tests/test_release_tools.py`. Its tag, push and Release steps were first run by hand against a throwaway clone, with a local remote and a stand-in `gh`. They were then run for real for `v0.2.0` to `v0.4.1`. `.github/workflows/release.yml` (rebuild on a tag, check or create the Release) ran successfully for `v0.4.1`. It checked the Release that `release.sh` (the earlier shell tool) had made. Its path that creates the Release itself passed a test run on 29 November 2026. The later change that aligned the title and attachments with `release.py` has not been run end to end.
6. **Fix wording is not machine-checked** against the standard.
7. **Appendix A of the standard** (the portability table) is mostly unverified on real systems. It does not change any verdict, but it is advice the standard gives.
8. **Growth with the size of the file is not tested.** `TheTimeTarget` would catch a slowdown of several times at 2,000 lines. It would not catch a rule that grows with the square of the file, which is slow only on files of 5,000 lines or more. The figures in the design are measured by hand. An automatic check would compare the time for a file and for the same file doubled. It is not written, because the ratio of two real timings is itself machine-dependent.
9. **Test runs are recorded only on a developer's machine.** `make py-test` prints to the terminal and keeps nothing. `make py-test-log` runs the same tests with each test named and keeps the output, with the time it started, in `bash/logs/py-test-<UTC time>.log` (not in git); `tools/test_log.py`, tested by `tests/test_test_log.py`. That log is a developer's record, with a clock in it. It is not the checker's trail, which records what the *checker* did on its inputs and holds no times. The release pack is built by `tools/release_pack.py` and attached to each Release, but CI still does not keep a test log.

10. **The name rules are checked against three small sets of real names.** The reference corpus (23 names), the converted project (54) and its originals (14). A larger, independent set of everyday scripts could show a good name that the rules refuse, or a bad one that they accept. The lists can be changed only by a release (decision 018).
11. **A library's behaviour is not judged.** The checker checks the import line of a script and `runtime.sh` as a file of its own, and never follows an import (PRD F9). A script that passes has a correct import, not a proven `log`. The behaviour tests in section 8.4 compare a script that imports `runtime.sh` with one that carries the functions. They cannot show which file a deployed script loads.

12. **A tool a test needs is a requirement in CI, and a skip only on a developer's machine.** A test either runs or is deleted. None skips itself because of the state of the product. On 15 November 2026, one such test was replaced by two that always run, because every rule now has code. The tools the tests need beyond Python are: *Bash 5.0 or later* (every test that runs a real script), *shfmt 3.14.1* (the two tests in `tests/outline/test_outline.py` that compare the parser with it, an independent check) and *a locale with a decimal comma*, `de_DE.UTF-8` (one `test_log_time` case). They are installed in `.github/workflows/ci.yml` and `release.yml`, shfmt at the pinned version, so all of them run there. `tests/helpers.py` (`need`, `needs`, tested in `tests/test_needs.py`) makes a missing tool a skip with its reason on a developer's machine. In CI it is a failure, because GitHub sets `CI=true`. The pipeline therefore cannot go green by skipping. Before this, CI skipped 3 tests on macOS and 4 on Ubuntu without anyone noticing. The one skip that remains is a test run as root. Root can remove a path that nobody else can remove. CI does not run as root. `bash/README.md` ("Develop") lists how to install each tool.

## 10. When the checker counts as validated

The Bash checker is validated when all of the following hold:

1. `make py-test` passes with no failure and no unexplained skip.
2. `make py-run` reports every comfort script as conforming, with 170 of 177 rules checked.
3. Every AC in section 6 is **A** or **D**, or has a recorded reason (AC14).
4. The owner of the standard has reviewed the clause lists for all rules, and every change that came out of the review is in `CHANGELOG.md`.
5. The gaps in section 9 are closed or accepted in writing. For version 1.0.0 that record is [Repository decision 005](../../../docs/decisions/005-version-1-0-0.md) and section 5 of [definition-of-done.md](../definition-of-done.md): the platform runs, the file-size growth test, more whole scripts and the fix-wording check are deferred, and Windows is out of scope.

## 11. Running the tests

From `bash/`:

```bash
make py-test     # every test
make py-test-log # the same, each test named, output kept in logs/py-test-<UTC time>.log
make py-run      # check the comfort corpus
make py-docs     # regenerate the rule tables in the standard
make py-branch   # line and branch coverage, 100 per cent (JOBS=4 workers)
make py-build    # the single file and its checksum
make py-release  # the release gate
```

**Coverage.** `make py-branch` runs the suite once under the vendored `covtrace` (Repository decision 004) and requires 100 per cent of lines and branch arcs. It runs in the release gate, not in CI. Coverage shows that a path was walked, not that the result is right. The test classes are shared among the workers using the timings in `tools/class_seconds.json`.

```mermaid
flowchart LR
    T["tools/class_seconds.json"] --> S["share test classes among 4 workers"]
    S --> W["each worker: traced run"]
    W --> M["merge lines and arcs"]
    M --> G{"100 per cent?"}
    G -- no --> Fail["stop the release gate"]
    G -- yes --> Pass["continue"]
```

**The release gate.**

```mermaid
flowchart LR
    A["py-test"] --> B["py-branch"] --> C["py-run"] --> D["py-build"] --> E["release-check"] --> F["plugin-build"]
```
