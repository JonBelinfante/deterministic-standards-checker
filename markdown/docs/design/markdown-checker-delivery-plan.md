# Markdown checker: delivery plan

<!-- toc -->

- [1. Rules for every task](#1-rules-for-every-task)
- [2. The rule task template](#2-the-rule-task-template)
- [3. Tasks](#3-tasks)
  - [Phase 0. Scaffold](#phase-0-scaffold)
  - [Phase 1. Parser (parallel with phases 2, 3 and K)](#phase-1-parser-parallel-with-phases-2-3-and-k)
  - [Phase 2. Shared facts](#phase-2-shared-facts)
  - [Phase 3. Core](#phase-3-core)
  - [Phase K. Corpus](#phase-k-corpus)
  - [Phase R. Rules](#phase-r-rules)
  - [Phase A. Acceptance](#phase-a-acceptance)
  - [Phase B. Build, CI, release tooling and plugin](#phase-b-build-ci-release-tooling-and-plugin)
  - [Phase V. Validation and sign-off](#phase-v-validation-and-sign-off)
- [4. Places outside the flavour's folder](#4-places-outside-the-flavours-folder)
- [5. Readings and open points for Jon](#5-readings-and-open-points-for-jon)
- [6. References](#6-references)
- [Status](#status)

<!-- tocstop -->

Version 0.2, 18 December 2026. Approved by Jon on 17 December 2026. Every task in the Status table at the end is done. It follows the Python delivery plan, cut to the smallest plan that still runs every agent (5 to 14) and every stage of the build once: this flavour is a dry run. Owner and approver: Jon Belinfante.

The standard is [markdown-standard.md](../markdown-standard.md) (version 1, 17 rules in 4 families) with its rows in [rules-approved.json](../rules-approved.json). The design is [markdown-checker-solution-design.md](markdown-checker-solution-design.md), the test strategy [markdown-checker-test-strategy.md](markdown-checker-test-strategy.md) and the corpus plan [markdown-checker-corpus-plan.md](markdown-checker-corpus-plan.md). The flavour decisions are in `markdown/docs/decisions/`.

The agent for each phase: phase 0 the scaffolder; phase 1 the parser builder; phase 2 the facts builder; phase 3 the rule implementer, checked by gates; phase K the corpus author; phase R the clause author, rule implementer and verifier for each family; phase A the hardener; phase B the release engineer; phase V the hardener (V-1, V-2) and the definition-of-done auditor (V-3). Every command in a row is run from the root of the repository unless it starts with `cd`.

## 1. Rules for every task

- **One task, one agent run, a tree ready to commit.** A task ends with `python3 -B -m tools.agent_tools.gate markdown test` passing, nothing skipped, and a report that lists the task ID and anything that differs from this plan. No task leaves a test failing or skipped, and no test is weakened or deleted to pass a gate.
- **No agent commits, pushes, tags, merges or releases.** The orchestrator makes checkpoint commits on the branch `build/markdown`. It was pushed and merged by Jon's decision on 19 December 2026.
- **Python 3.12.** The checker and its tests run on Python 3.12, 3.13 and 3.14: run them with `python3.12 -B -m ...` or `make` from `markdown/`. The repository tools in `tools/` stay on Python 3.9 and never import `markdowncheck`.
- **Only `markdown/` changes,** except the files outside it that the task's row names. Nothing under `bash/`, `docker-compose/`, `docker/` or `python/` changes.
- **The standard is fixed.** `markdown/docs/markdown-standard.md` and `markdown/docs/rules-approved.json` are not edited. Positions and counts of findings follow the standard's section "How findings are reported" (C1 to C15). A rule text that leaves a case open is written as a reading for Jon, with two readings and a recommendation; it is never settled silently. A change to a rule's text or behaviour needs Jon's approval and a changelog entry.
- **Rule words come from the approved file.** Rows reach `markdown/markdowncheck/data/rules.json` only through `(cd markdown && python3.12 -B -m tools.import_family FAMILY)`, and `python3 -B -m tools.agent_tools.rules_lint markdown` must pass.
- **No Unicode data** (`markdown/docs/decisions/001-own-commonmark-parser.md`). Nowhere in the package: `unicodedata`. In the modules that read a file's text (`markdown/markdowncheck/syntax/`, `sources.py`, `standard.py`, `outline.py` and `rules/`): no `str.splitlines`, `casefold`, `lower`, `upper`, `isspace`, `isalpha`, `isalnum`, `isdigit`, `isdecimal`, `isnumeric`, `isprintable`, `title`, `swapcase` or `capitalize`, and no `split`, `strip`, `lstrip` or `rstrip` without an argument. Lines are split on `"\n"` only; letter case is folded only with `markdown/markdowncheck/syntax/ascii.py`. `re` only inside `markdown/markdowncheck/syntax/`, always with `re.ASCII`.
- **The `.md` suffix.** Under `markdown/testdata/golden/` only `pass/*.md` and `fail/*.md` samples end in `.md`; under `markdown/testdata/comfort/` and `markdown/corpus/` only the comfort and corpus files do. Records and notes there are `.json` or `.txt`, never `.md`.
- **No configuration, rule switch, waiver, cross-file check, runtime dependency or network use.** The checker uses the standard library only. A need for any of these is stopped and raised.
- **Every Python file meets the Python standard,** starts with its `# python-kind:` line, and has no function over a cyclomatic complexity of 8 (Repository decision 003; `make py-complexity`).
- **Interfaces before implementations.** A task that adds a base class or a fact adds its test in the same task as its first user.
- **Held-back files are closed.** Nothing under `.agent/real-files/held-back/` is opened, except by task V-2.
- **British English** in documents and user-facing text.

## 2. The rule task template

Every task of phase R delivers these for the rules it names, through the clause author, the rule implementer and the verifier:

1. The clause list in `markdown/tools/clauses/`, one clause per separately checkable statement of the rule text.
2. A golden passing sample and a golden failing sample for every clause, in `markdown/testdata/golden/MKD-<ID>/pass/` and `fail/`, each with its `.expected` file; bytes that text cannot hold through a `bytes.json` in the rule's folder (`markdown/docs/decisions/011-byte-exact-samples.md`).
3. The rows in `markdown/markdowncheck/data/rules.json`, imported with `markdown/tools/import_family.py`.
4. The rule classes in the family's module, each on one base of `markdown/markdowncheck/rules/base.py`, one hook each, no override of `check`.
5. A test class for each rule in `markdown/tests/test_rules_<module>.py`: edge cases, look-alikes, and applicability (a file that is not UTF-8, nothing to check).
6. The registry entries, with `test_registry`, `test_architecture` and `test_golden` green.
7. `python3 -B -m tools.agent_tools.gate markdown docs` passes: the standard's tables are unchanged.

## 3. Tasks

### Phase 0. Scaffold

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| T0-1 | Move the record from `markdown/docs/design/flavour-record.json` into `tools/agent_tools/flavours.json` under the key `markdown` (`new_flavour` reads only that file), then run `python3 -B -m tools.agent_tools.new_flavour markdown --apply`, which also writes `.github/workflows/markdown-test.yml` and `.github/workflows/markdown-release.yml`; add the flavour to `tools/t.py`, `tools/changelog_check.py`, `tools/test_changelog_check.py`, `tools/ship_release.py` and `tools/test_tools.py`, and `markdown/testdata/golden/**` to the paths of `.github/workflows/changelog-check.yml`. Design: `markdown/docs/design/markdown-checker-solution-design.md`. | none | `python3 -B -m tools.agent_tools.gate markdown test architecture build` passes, and `python3 -B -m unittest tools.test_drift tools.agent_tools.tests.test_flavours tools.test_tools tools.test_changelog_check` passes. |
| T0-2 | The other shared files: `.gitignore` (`!markdown/plugin/bin/`, `markdown/logs/`, `markdown/.oracle/`), the paths of `.github/workflows/tools-test.yml` (`markdown/markdowncheck/**`, `markdown/tools/**`, `markdown/plugin/.claude-plugin/**`), the Markdown option in `.github/ISSUE_TEMPLATE/rule-concern.yml`, and `markdown/.gitattributes` marking `testdata/**` and `corpus/**` as `-text` | T0-1 | `git check-ignore markdown/.oracle/spec.json` prints the path, `git check-attr text markdown/corpus/good/x.md` reports `unset`, and `python3 -B -m unittest tools.test_tools` passes. |

### Phase 1. Parser (parallel with phases 2, 3 and K)

Design sections 4.10 and 5 of `markdown/docs/design/markdown-checker-solution-design.md` apply to every row.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| P-1 | `markdown/markdowncheck/syntax/decode.py`: bytes to text; flags for a byte order mark (removed), bytes that are not UTF-8, and the line and column of the first CR; each CR directly before an LF removed, a lone CR kept (`markdown/docs/decisions/008-carriage-returns.md`). And `markdown/markdowncheck/syntax/ascii.py`: the ASCII character sets and the fold of A to Z (`markdown/docs/decisions/001-own-commonmark-parser.md`) | T0-1 | `markdown/tests/test_syntax_decode.py` and `markdown/tests/test_syntax_ascii.py` cover each flag, case and character set, and invalid UTF-8 never raises; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-2 | `markdown/markdowncheck/syntax/tree.py`: frozen data classes for the document, the blocks and the inlines of design 4.10, each with the line and column of its first character | T0-1 | `markdown/tests/test_syntax_tree.py` builds every node kind; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-3 | `markdown/markdowncheck/syntax/blocks.py`: the leaf blocks of CommonMark 0.31.2 in a document with no containers: ATX and setext headings, thematic breaks, indented code, fenced code (backtick and tilde, info string, unclosed), the seven HTML block conditions, link reference definitions, paragraphs and blank lines, with tab stops of four and the positions of C3 in `markdown/docs/markdown-standard.md` (`markdown/docs/decisions/001-own-commonmark-parser.md`) | P-1, P-2 | `markdown/tests/test_syntax_blocks.py` has a table case for each construct and each precedence between two of them; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-4 | `markdown/markdowncheck/syntax/containers.py`: block quotes, list items and lists (bullet character, ordered start, lazy continuation, container indentation), each leaf of P-3 inside them, and the content lines of a fenced code block with the column each starts at; open blocks on an explicit stack (`markdown/docs/decisions/010-no-nesting-limit.md`) | P-3 | `markdown/tests/test_syntax_containers.py` covers each container, nesting and laziness; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-5 | `markdown/markdowncheck/syntax/inlines.py`: backslash escapes, code spans, autolinks, raw inline HTML (tags, comments, processing instructions, declarations, CDATA), links and images inline and by reference, and text; no emphasis; brackets on an explicit stack (`markdown/docs/decisions/001-own-commonmark-parser.md`, `markdown/docs/decisions/009-reference-link-labels.md`, `markdown/docs/decisions/010-no-nesting-limit.md`) | P-1, P-2 | `markdown/tests/test_syntax_inlines.py` covers each construct, the precedence of code spans, autolinks and HTML over links, label matching, and the positions of C4 in `markdown/docs/markdown-standard.md`; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-6 | `markdown/markdowncheck/syntax/parse.py`: the one entry point; returns `Parsed` with `decoded`, `document` and `error` (`encoding` for bytes that are not UTF-8), never raises, and nothing recurses over the depth of the input (`markdown/docs/decisions/005-a-file-that-is-not-utf-8.md`, `markdown/docs/decisions/010-no-nesting-limit.md`) | P-4, P-5, C-1 | `markdown/tests/test_syntax_parse.py` passes on every state of a file in design 4.10; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-7 | `markdown/tests/test_syntax_random.py`: seeded random bytes and mutated small documents always give a `Parsed`; 10,000 nested block quotes, list items and brackets parse with no `RecursionError` (`markdown/docs/decisions/010-no-nesting-limit.md`) | P-6 | The test passes with 10,000 random cases; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| P-8 | The oracle tool `markdown/tools/compare_cmark.py`, its pins `markdown/tools/oracle-pins.json` and the target `make py-reference` (`markdown/docs/decisions/007-cmark-oracle.md`): the projection of both trees, the list of known differences with reasons, exit 3 without cmark 0.31.2 or the pinned `markdown/.oracle/spec.json` | P-6 | `markdown/tests/test_compare_cmark.py` passes on cmark output written by hand (never the specification's examples); `(cd markdown && make py-reference)` exits 3 on a machine without cmark. |

### Phase 2. Shared facts

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| F-1 | `markdown/markdowncheck/standard.py`: the lists the rule texts quote (design 4.5 of `markdown/docs/design/markdown-checker-solution-design.md`), with `markdown/tests/test_standard.py` checking that each appears in its rule text in `markdown/docs/rules-approved.json` | T0-1 | The test fails when a list and its text disagree; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| F-2 | `markdown/markdowncheck/outline.py`: the headings of a document in order, with level, heading text as written, position and parent (design 4.6 of `markdown/docs/design/markdown-checker-solution-design.md`; Definitions in `markdown/docs/markdown-standard.md`) | F-1, P-2 | `markdown/tests/test_outline.py`, a table of at least 20 outlines built from tree nodes, passes; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |

### Phase 3. Core

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| C-1 | One kind of file (`markdown/docs/decisions/002-one-kind-of-file.md`): remove profiles from `markdown/markdowncheck/catalogue.py`, `markdown/markdowncheck/rules/base.py`, `markdown/markdowncheck/sources.py`, `markdown/markdowncheck/verdict.py` and the placeholder `markdown/markdowncheck/syntax/parse.py`, and the `profile` field from the verdict | T0-1 | `markdown/tests/test_catalogue.py` refuses an entry with a `profiles` key and accepts every row of `markdown/docs/rules-approved.json`; `python3 -B -m tools.agent_tools.gate markdown test architecture` passes. |
| C-2 | `markdown/tools/standard_docs.py` for five columns (`\| ID \| Rule \| Why \| How to fix \| Principle \|`) and the document `markdown/docs/markdown-standard.md`; the target `make py-docs` | C-1 | `markdown/tests/test_standard_docs.py` renders `markdown/docs/markdown-standard.md` with all 17 rows of `markdown/docs/rules-approved.json` loaded and gets it unchanged, and `python3 -B -m tools.agent_tools.gate markdown docs` passes. |
| C-3 | `markdown/tools/import_family.py`: copy the rows of a family or rule from `markdown/docs/rules-approved.json` into `markdown/markdowncheck/data/rules.json` unchanged, stages included (design 4.9 of `markdown/docs/design/markdown-checker-solution-design.md`), in the order of the approved file; run as `(cd markdown && python3.12 -B -m tools.import_family FAMILY)` | C-1 | `markdown/tests/test_import_family.py` imports each of FILE, DIALECT, HEAD and BODY into a temporary copy and each row equals its approved row, stage included; `python3 -B -m tools.agent_tools.rules_lint markdown` passes. |
| C-4 | `markdown/tools/write_bytes.py` and `make py-bytes` (`markdown/docs/decisions/011-byte-exact-samples.md`): write each file named in a `bytes.json` under `markdown/testdata/golden/` or `markdown/corpus/` from its hexadecimal; `python3.12 -B -m tools.write_bytes --check` reports a file that differs | T0-1 | `markdown/tests/test_bytes.py` covers writing, `--check` and a malformed entry; `(cd markdown && make py-bytes)` exits 0. |
| C-5 | `markdown/markdowncheck/rules/base.py`: `Rule`, `TreeRule`, `NodeRule` with the encoding guard, `judges_unparsed` and a walk without recursion; `Outcome`, `Finding`, `at_node`, `report`, `combine` (`markdown/docs/decisions/003-rule-bases.md`) | C-1, P-6 | `markdown/tests/test_base.py` runs a fake rule of each base, on a file that is not UTF-8 and on 10,000 nested block quotes; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| C-6 | `markdown/markdowncheck/sources.py` connected to `syntax.parse` under the deadline; `markdown/markdowncheck/verdict.py` with the wording "conforms to the Markdown standard, version 1" and no value printed back; `markdown/markdowncheck/orchestrator.py` with a raising rule as exit 3 (`markdown/docs/decisions/004-a-rule-that-raises.md`) | C-5 | `markdown/tests/test_sources.py`, `markdown/tests/test_verdict.py` and `markdown/tests/test_orchestrator.py` pass; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity` passes. |
| C-7 | `markdown/tests/test_architecture.py`: the full table of allowed imports and every ban of design 4.5 of `markdown/docs/design/markdown-checker-solution-design.md`, and the calls of the copied modules that the bans forbid removed | C-6, F-2 | A module or import outside the table, and each banned call, fails the test; `python3 -B -m tools.agent_tools.gate markdown architecture test` passes. |
| C-8 | `markdown/tests/test_golden.py`, `markdown/tests/test_clauses.py` and `markdown/tools/make_clauses.py` for `.md` samples, failing on any other `.md` under `markdown/testdata/golden/`; `markdown/tests/test_no_secret_in_output.py` with its marker | C-4, C-6 | `python3 -B -m tools.agent_tools.gate markdown golden test` passes with no rule built, and a stray `.md` file in a golden folder fails `markdown/tests/test_golden.py`. |

### Phase K. Corpus

The corpus author writes from `markdown/docs/markdown-standard.md` and `markdown/docs/design/markdown-checker-corpus-plan.md` only.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| K-1 | The two comfort files in `markdown/testdata/comfort/` (not listed in the intent file), and the 4 good files and the 13 near-misses in `markdown/corpus/` with their entries in `markdown/corpus/intent.json` (`markdown/docs/design/markdown-checker-corpus-plan.md`) | T0-2, Jon | `python3 -B -m tools.agent_tools.corpus_lint markdown` reports no problem except rules with no failing file. |
| K-2 | The 18 failures, `markdown/corpus/bytes.json`, the 2 poor and 2 legacy files, and the complete `markdown/corpus/intent.json` (`markdown/docs/design/markdown-checker-corpus-plan.md`, `markdown/docs/decisions/011-byte-exact-samples.md`) | K-1, C-4 | After `(cd markdown && make py-bytes)`, `python3 -B -m tools.agent_tools.corpus_lint markdown` passes. |

### Phase R. Rules

Each task is one family: clause author, frozen samples, rule implementer, verifier (`.claude/skills/build-flavour/SKILL.md`, section 7). The import command is `(cd markdown && python3.12 -B -m tools.import_family FAMILY)`. Bases and modules are those of design 4.2 of `markdown/docs/design/markdown-checker-solution-design.md`.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| R-1 | FILE-001 to FILE-004 in `markdown/markdowncheck/rules/files.py` (bases `Rule` and `TreeRule`), with byte samples through `markdown/testdata/golden/MKD-FILE-001/bytes.json` and `markdown/testdata/golden/MKD-FILE-002/bytes.json` (`markdown/docs/decisions/005-a-file-that-is-not-utf-8.md`, `markdown/docs/decisions/008-carriage-returns.md`, `markdown/docs/decisions/011-byte-exact-samples.md`) | C-2, C-3, C-7, C-8 | The rule template; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint markdown` pass; the verifier passes the family. |
| R-2 | DIALECT-001 to DIALECT-005 in `markdown/markdowncheck/rules/dialect.py` (base `NodeRule`; `markdown/docs/decisions/009-reference-link-labels.md`) | C-2, C-3, C-7, C-8 | The rule template; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint markdown` pass; the verifier passes the family. |
| R-3 | HEAD-001 to HEAD-004 in `markdown/markdowncheck/rules/headings.py` (base `TreeRule`), using `markdown/markdowncheck/outline.py` | C-2, C-3, C-7, C-8 | The rule template; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint markdown` pass; the verifier passes the family. |
| R-4 | BODY-001 to BODY-004 in `markdown/markdowncheck/rules/body.py` (base `NodeRule`), using `markdown/markdowncheck/standard.py` and `markdown/markdowncheck/syntax/ascii.py` | C-2, C-3, C-7, C-8 | The rule template; `python3 -B -m tools.agent_tools.gate markdown test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint markdown` pass; the verifier passes the family. |

### Phase A. Acceptance

The test strategy is `markdown/docs/design/markdown-checker-test-strategy.md`.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| A-1 | `markdown/tests/test_comfort.py` and the target `make py-run` over `markdown/testdata/comfort/*.md` | R-1 to R-4, K-1 | `python3 -B -m tools.agent_tools.gate markdown run test` passes (AC13). |
| A-2 | `markdown/tools/make_corpus.py` writing `markdown/corpus/expected.json`, the target `make py-corpus`, and `markdown/tests/test_corpus.py` against `markdown/corpus/intent.json` (section 3 of `markdown/docs/design/markdown-checker-corpus-plan.md`) | R-1 to R-4, K-2 | `markdown/tests/test_corpus.py` passes and `(cd markdown && python3.12 -B -m tools.make_corpus --check)` exits 0. |
| A-3 | `markdown/tests/test_determinism.py` and `markdown/tests/test_safety.py`, including a `markdownlint-disable` comment and links and images never opened (sections 3 and 4 of `markdown/docs/design/markdown-checker-test-strategy.md`) | R-1 to R-4 | Both pass (AC1 to AC3, AC8, AC12, F5, F9); `python3 -B -m tools.agent_tools.gate markdown test` passes. |
| A-4 | `markdown/tests/test_encoding.py` and `markdown/tests/test_limits.py` (sections 4 and 8 of `markdown/docs/design/markdown-checker-test-strategy.md`) | R-1 to R-4 | Both pass (AC4); `python3 -B -m tools.agent_tools.gate markdown test` passes. |
| A-5 | Coverage to 100 per cent with `markdown/tests/test_branches_*.py` where needed; `mutate` on all 17 rules, each survivor explained as a missing sample or a change nothing reports; the Python checker on the flavour's Python (`markdown/docs/decisions/012-python-standard-for-own-code.md`) | A-1 to A-4 | `python3 -B -m tools.agent_tools.gate markdown branch complexity test` passes; `python3 -B -m tools.agent_tools.mutate markdown` on the 17 rule IDs has every survivor in the hardener's report; the Python checker, run from `python/` as `python3.12 -B -m pythoncheck check --root .. FILE...` with every `.py` file under `markdown/markdowncheck/`, `markdown/tools/` and `markdown/tests/` named, exits 0. |

### Phase B. Build, CI, release tooling and plugin

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| B-1 | `markdown/tools/build_zipapp.py`, `make py-build`, and `markdown/tests/test_build.py`: two builds give the same bytes, and the file runs from another folder with `python3.12 -I` | A-5 | `python3 -B -m tools.agent_tools.gate markdown build test` passes (AC15, AC17). |
| B-2 | The full `.github/workflows/markdown-test.yml`: the matrix of Ubuntu and macOS on Python 3.12, 3.13 and 3.14, the `compare` job and the `clean` job (section 10 of `markdown/docs/design/markdown-checker-test-strategy.md`), actions pinned by SHA and a read-only token | B-1 | Each `run:` step of the workflow, run locally from the root of the repository on Python 3.12, exits 0. |
| B-3 | The release tools `markdown/tools/bump_version.py`, `markdown/tools/release.py`, `markdown/tools/release_pack.py`, `markdown/tools/release_check.py` and `markdown/tools/release_text.py` finished and tested against fakes; `tools/test_drift.py` extended to the Markdown copy; `.github/workflows/markdown-release.yml` completed; the target `make release-check` | B-1 | `python3 -B -m unittest tools.test_drift` passes and `(cd markdown && make release-check)` exits 0. |
| B-4 | The documents: `markdown/README.md`, `markdown/CHANGELOG.md`, `docs/releasing.md`, `README.md`, `CLAUDE.md`, `SECURITY.md` and `tools/README.md` | B-3 | `python3 -B -m tools.agent_tools.touchpoints --like python --new markdown` shows the flavour in each of these files, and `python3 -B -m tools.agent_tools.gate markdown test` passes. |
| B-5 | The Claude plugin in `markdown/plugin/` (skills `markdown-standard` and `markdown-check`, the wrapper `bin/check.py`, the hook switched on by `MARKDOWNCHECK_HOOK=1`), `markdown/tools/build_plugin.py`, `markdown/tools/plugin_install.py`, `make plugin-build`, and `markdown/tests/test_plugin.py` and `markdown/tests/test_plugin_skills.py`, including the byte-for-byte comparison of the plugin route with a plain command line | B-1 | Both tests pass and `(cd markdown && make plugin-build)` exits 0 (AC16). |
| B-6 | The target `make py-release`: the whole pyramid in order (section 13 of `markdown/docs/design/markdown-checker-test-strategy.md`), including `make py-reference` | B-2 to B-5, V-1 | `(cd markdown && make py-release)` exits 0 on a clean tree. |

### Phase V. Validation and sign-off

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| V-1 | Run the oracle on the specification's examples, after Jon installs cmark 0.31.2 and places `spec.json` in `markdown/.oracle/` (`markdown/docs/decisions/007-cmark-oracle.md`); each difference is fixed in the parser or added to the known differences in `markdown/tools/compare_cmark.py` with its reason, and a parser change passes phase R's gates again | P-8, A-5, Jon | `(cd markdown && make py-reference)` exits 0 and `python3 -B -m tools.agent_tools.gate markdown test golden` passes. |
| V-2 | Validation on the held-back real files of `markdown/docs/design/real-files.json`: run the built checker on each, review every finding for a false positive or a miss, and write `markdown/docs/design/markdown-checker-validation.md`; a rule change is a reading for Jon | B-1, Jon | The built `markdown/dist/markdowncheck.pyz` exits 0 or 1, never 2 or 3, on every held-back file, and the report lists each finding reviewed. |
| V-3 | The definition of done, `markdown/docs/definition-of-done.md`, in the Compose shape (`docs/new-flavour-guide.md`, section C9), from the requirement mapping of `markdown/docs/design/markdown-checker-test-strategy.md` | B-6, V-2 | `python3 -B -m tools.agent_tools.dod_evidence markdown` runs every command it cites with exit 0 and finds no missing test file. |

## 4. Places outside the flavour's folder

From `touchpoints --like python` and `touchpoints --like dockerfile`, run on 17 December 2026. Each place they list is changed by a task, or needs no change for the reason given.

| Place | Task, or why no change |
| --- | --- |
| `tools/agent_tools/flavours.json` (not listed: the tools read the proposed record until then) | T0-1 |
| `tools/t.py`, `tools/changelog_check.py`, `tools/test_changelog_check.py`, `tools/ship_release.py`, `tools/test_tools.py` | T0-1, because `test_flavours` compares them with the record |
| `.github/workflows/changelog-check.yml` | T0-1 |
| `.github/workflows/markdown-test.yml`, `.github/workflows/markdown-release.yml` (new) | Written by `new_flavour` at T0-1; finished at B-2 and B-3 |
| `.gitignore`, `.github/workflows/tools-test.yml`, `.github/ISSUE_TEMPLATE/rule-concern.yml` | T0-2 |
| `tools/test_drift.py` | B-3 |
| `README.md`, `CLAUDE.md`, `SECURITY.md`, `docs/releasing.md`, `tools/README.md` | B-4 |
| `.github/workflows/python-test.yml`, `.github/workflows/python-release.yml` | No change: the Markdown workflows are their own files, made from templates |
| `.github/workflows/bash-tests.yml`, `ci.yml`, `release.yml`, `docker-compose-test.yml`, `docker-compose-release.yml`, `dockerfile-test.yml`, `dockerfile-release.yml` | No change: other flavours' workflows, which name Python only to install it |
| `tools/complexity.py`, `tools/test_complexity.py` | No change: the shared ratchet measures only the folders it lists, and the flavour has its own on 3.12 (`make py-complexity`, Markdown decision 006); the listed line of the test is about `refactor_loop` |
| `tools/refactor_check.py`, `tools/refactor_loop.py` | No change: Python is not listed in them either |
| `tools/vendor_covtrace.py`, `vendor/python_code_coverage_check/` | No change: the vendored coverage tool (Repository decision 004) |
| `survey/` | No change: a report-only survey of Python code (Repository decision 007), not a flavour |
| `.gitleaksignore` | No change: the corpus plants no fake tokens |
| `CITATION.cff` | No change: it names neither Python nor any later flavour |
| `docs/prd-deterministic-standards-checker.md` | No change: not amended now (standard decision A2); Jon decides at sign-off on `markdown/docs/design/markdown-prd-amendment-draft.md` |
| `docs/decisions/001` to `008`, `docs/new-flavour-guide.md`, `docs/product-brief.md`, `docs/proposal.md` | No change: closed records and a dated design aid |
| The documents in `markdown/docs/` | Inside the folder; listed because they name Python |
| The GitHub rule "Release tags are fixed" | Manual, for Jon: add the pattern `markdown-v*`. Not needed unless the flavour is released |

## 5. Readings and open points for Jon

- **Design decisions 001 to 012** in `markdown/docs/decisions/`, each with a recommendation. 008 (carriage returns), 009 (reference link labels), 010 (no nesting limit), 011 (byte-exact samples) and 012 (own Python) are cases the precedents do not settle.
- **FILE-002 in a file that is not UTF-8.** C2 counts columns in code points of a decoded line, which such a file does not have. Recommended reading: count each byte as one column on that line. The clause author raises it for Jon before writing the sample.
- **DIALECT-005 and a delimiter row that CommonMark reads as something else,** such as `- \| -`, which starts a list item and so interrupts the paragraph. Recommended reading: the rule judges the lines as written, so a paragraph line followed by such a line fails. For the clause author to raise.
- **The runbook needs one step** (`.claude/skills/build-flavour/SKILL.md`, section 7 and phase K): `make py-bytes` after `clause_check` and before `make py-clauses`, and before `corpus_lint` (decision 011).
- **No release is planned.** The first release of a throwaway flavour is a separate request from Jon.

## 6. References

- Design: [markdown-checker-solution-design.md](markdown-checker-solution-design.md)
- Test strategy: [markdown-checker-test-strategy.md](markdown-checker-test-strategy.md)
- Corpus plan: [markdown-checker-corpus-plan.md](markdown-checker-corpus-plan.md)
- Standard: [markdown-standard.md](../markdown-standard.md) and [rules-approved.json](../rules-approved.json)
- Python delivery plan: `python/docs/design/python-checker-delivery-plan.md`
- Runbook: `.claude/skills/build-flavour/SKILL.md`

## Status

| ID | Done |
| --- | --- |
| T0-1 | 17 December 2026 |
| F-1 | 17 December 2026 |
| C-1 | 17 December 2026 |
| P-1 | 17 December 2026 |
| C-3 | 17 December 2026 |
| C-2 | 17 December 2026 |
| P-2 | 17 December 2026 |
| C-4 | 17 December 2026 |
| F-2 | 17 December 2026 |
| P-3 | 17 December 2026 |
| P-4 | 17 December 2026 |
| P-5 | 17 December 2026 |
| P-6 | 17 December 2026 |
| C-5 | 17 December 2026 |
| P-7 | 17 December 2026 |
| C-6 | 17 December 2026 |
| C-8 | 17 December 2026 |
| C-7 | 17 December 2026 |
| P-8 | 17 December 2026 |
| T0-2 | 17 December 2026 |
| R-1 | 17 December 2026 |
| R-2 | 18 December 2026 |
| R-3 | 17 December 2026 |
| R-4 | 17 December 2026 |
| A-3 | 18 December 2026 |
| A-4 | 18 December 2026 |
| A-5 | 18 December 2026 |
| K-1 | 18 December 2026 |
| K-2 | 18 December 2026 |
| A-1 | 18 December 2026 |
| A-2 | 18 December 2026 |
| B-1 | 18 December 2026 |
| V-2 | 18 December 2026 |
| B-2 | 18 December 2026 |
| B-3 | 18 December 2026 |
| B-5 | 18 December 2026 |
| B-4 | 18 December 2026 |
| V-1 | 18 December 2026 |
| B-6 | 18 December 2026 |
| V-3 | 18 December 2026 |
