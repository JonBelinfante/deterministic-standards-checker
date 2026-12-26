# Java checker: delivery plan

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

Version 0.1, 22 December 2026. A proposal for Jon. Nothing here is approved, and no task has started. It follows the Python and Markdown delivery plans. The first release is 0.1.0 (Repository decision 010). Owner and approver: Jon Belinfante.

The standard is [java-standard.md](../java-standard.md) (version 1, 108 rules in 18 families) with its rows in [rules-approved.json](../rules-approved.json). The design is [java-checker-solution-design.md](java-checker-solution-design.md), the test strategy [java-checker-test-strategy.md](java-checker-test-strategy.md) and the corpus plan [java-checker-corpus-plan.md](java-checker-corpus-plan.md). The flavour decisions are in `java/docs/decisions/` (001 to 013).

The agent for each phase: phase 0 the scaffolder; phase 1 the parser builder; phase 2 the facts builder; phase 3 the rule implementer, checked by gates; phase K the corpus author; phase R the clause author, rule implementer and verifier for each family; phase A the hardener; phase B the release engineer; phase V the hardener (V-1) and the definition-of-done auditor (V-2). Every command in a row is run from the root of the repository unless it starts with `cd`.

There are 81 tasks: phase 0 has 6, phase 1 13, phase 2 10, phase 3 8, phase K 8, phase R 22, phase A 6, phase B 6 and phase V 2.

## 1. Rules for every task

- **A task ends with `python3 -B -m tools.agent_tools.gate java test` passing,** nothing skipped, and a report that lists the task ID and anything that differs from this plan.
- **Python 3.12.** The checker and its tests run on Python 3.12, 3.13 and 3.14: run them with `python3.12 -B -m ...` or `make` from `java/`. The repository tools in `tools/` stay on Python 3.9 and never import `javacheck`.
- **Only `java/` changes,** except the files outside it that the task's row names. Nothing under `bash/`, `docker-compose/`, `docker/`, `python/` or `markdown/` changes.
- **The standard is fixed.** `java/docs/java-standard.md` is not edited either. Positions and counts of findings follow its section "How findings are reported". A rule text that leaves a case open is written as a reading for Jon, with two readings and a recommendation, and is never settled silently.
- **Rule words come from the approved file.** Rows reach `java/javacheck/data/rules.json` only through `(cd java && python3.12 -B -m tools.import_family FAMILY)`, which copies the approved row unchanged, stage included, and `python3 -B -m tools.agent_tools.rules_lint java` must pass.
- **No Unicode data** (`java/docs/decisions/013-no-unicode-data-escapes-and-columns.md`). Nowhere in the package: `unicodedata`. In the modules that read a file's text (`java/javacheck/syntax/`, `sources.py`, `standard.py` and `rules/`): no `str.splitlines`, `casefold`, `lower`, `upper`, `isspace`, `isalpha`, `isalnum`, `isdigit`, `isdecimal`, `isnumeric`, `isidentifier`, `isprintable`, `title`, `swapcase` or `capitalize`, and no `split`, `strip`, `lstrip` or `rstrip` without an argument. Lines end at CR, LF and CR LF and are split by `java/javacheck/syntax/decode.py` alone; letter case is folded only with `java/javacheck/syntax/ascii.py`. `re` only inside `java/javacheck/syntax/`, always with `re.ASCII`. Numbers are whole numbers only: no `float`.
- **No compiler and no Java tool is ever run** (`java/docs/decisions/007-no-compiler-oracle.md`). Nothing in the package, the tests or the tools runs `javac`, `java` or any other program, and no test needs a Java installation.
- **The `.java` suffix.** Under `java/testdata/golden/` only `pass/*.java` and `fail/*.java` samples end in `.java`; under `java/testdata/comfort/` and `java/corpus/` only the comfort and corpus files do. Records and notes there are `.json` or `.txt`, never `.java` or `.md`. A sample is a whole file and starts with its `// java-kind:` line, except the STRUCT-003 failing samples and the byte samples that the rule names.
- **The only configuration is the three thresholds,** `max_file_lines`, `max_class_methods` and `max_class_fields` (`java/docs/decisions/010-the-three-thresholds.md`). No cross-file check and no network use. The checker uses the standard library only.
- **Every Python file meets the Python standard,** starts with its `# python-kind:` line, and has no function over a cyclomatic complexity of 8 (Repository decision 003; `make py-complexity`). A module over 500 lines is split by topic.
- **Interfaces before implementations.** A task that adds a base class or a fact adds its test in the same task as its first user.
- **Real files.** `.agent/real-files/` is git-ignored and not in a worktree. Only the tasks that name it (P-13, A-6 and V-1) read it, and the orchestrator runs `make py-real` in the main checkout. Nothing from a real file is copied into a test, a sample or a corpus file.
- **Held-back files are closed.** Nothing under `.agent/real-files/held-back/` is opened, except by task V-1.
- **British English** in documents and user-facing text.

## 2. The rule task template

Every task of phase R delivers these for the rules it names, through the clause author, the rule implementer and the verifier:

1. The clause list in `java/tools/clauses/`, one clause per separately checkable statement of the rule text.
2. A golden passing sample and a golden failing sample for every clause, in `java/testdata/golden/JAV-<ID>/pass/` and `fail/`, each with its `.expected` file; a `paths.json` in the rule's folder where the rule judges the path, and a `bytes.json` where a sample's bytes text cannot hold (`java/docs/decisions/011-byte-exact-samples-and-paths.md`).
3. The rows in `java/javacheck/data/rules.json`, imported with `java/tools/import_family.py`.
4. The rule classes in the family's module under `java/javacheck/rules/`, each on one base of `java/javacheck/rules/base.py`, one hook each, no override of `check`, each added to `java/javacheck/rules/registry.py`.
5. A test class for each rule in `java/tests/test_rules_<module>.py`: edge cases, thresholds at the limit and one beyond, look-alikes, and applicability (another kind, no kind, each of the four states of a file, nothing to check).
6. `test_registry`, `test_architecture` and `test_golden` green.
7. `python3 -B -m tools.agent_tools.gate java docs` passes: the standard's tables are unchanged.

## 3. Tasks

### Phase 0. Scaffold

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| T0-1 | Move the record from `java/docs/design/flavour-record.json` into `tools/agent_tools/flavours.json` under the key `java` (`new_flavour` reads only that file), then run `python3 -B -m tools.agent_tools.new_flavour java --apply`, which also writes `.github/workflows/java-test.yml` and `.github/workflows/java-release.yml`; add the flavour to `tools/t.py`, `tools/changelog_check.py`, `tools/test_changelog_check.py`, `tools/ship_release.py` and `tools/test_tools.py`, and `java/testdata/golden/**` to the paths of `.github/workflows/changelog-check.yml`. Design: `java/docs/design/java-checker-solution-design.md` | none | `python3 -B -m tools.agent_tools.gate java test architecture build` passes, and `python3 -B -m unittest tools.test_drift tools.agent_tools.tests.test_flavours tools.test_tools tools.test_changelog_check` passes. |
| T0-2 | The other shared files: `.gitignore` (`!java/plugin/bin/`, `java/logs/`), the paths of `.github/workflows/tools-test.yml` (`java/javacheck/**`, `java/tools/**`, `java/plugin/.claude-plugin/**`), the Java option in `.github/ISSUE_TEMPLATE/rule-concern.yml`, and `java/.gitattributes` marking `testdata/**` and `corpus/**` as `-text` | T0-1 | `git check-ignore java/logs/run.log` prints the path, `git check-attr text java/corpus/good/x.java` reports `unset`, and `python3 -B -m unittest tools.test_tools` passes. |
| T0-3 | Make the standard's tables render for Java: in `java/javacheck/catalogue.py` and its test, profile letters `A`, `L` and `T` in place of `S`, `L` and `T`; and `java/tools/standard_docs.py` for the six columns `\| ID \| Rule \| Why \| How to fix \| Principle \| Profiles \|`, which prints `all` for `A, L, T` as the standard does, with the target `make py-docs` | T0-1 | `java/tests/test_standard_docs.py` renders `java/docs/java-standard.md` with all 108 rows of `java/docs/rules-approved.json` loaded into a temporary copy of the catalogue and gets it unchanged, `java/tests/test_catalogue.py` refuses a profile letter `S` and accepts every row of the approved file, and `python3 -B -m tools.agent_tools.gate java docs test` passes. |
| T0-4 | Rewrite `java/tools/import_family.py`: copy the rows of a family or one rule from `java/docs/rules-approved.json` into `java/javacheck/data/rules.json` unchanged, stage and profiles included, in the order of the approved file; the Python flavour's family-wide stages are removed (`java/docs/design/java-checker-solution-design.md`, section 4.9). Run as `(cd java && python3.12 -B -m tools.import_family FAMILY)` | T0-3 | `java/tests/test_import_family.py` imports each of the 18 families into a temporary copy and every row equals its approved row, including the stages of STRUCT-009, LAY-003, LAY-004, NAME-009 and every CMT, TYPE, DOC and CLS rule; `python3 -B -m tools.agent_tools.rules_lint java` passes. |
| T0-5 | Change `tools/agent_tools/corpus_lint.py` and its test so that an intent entry with `"declares_kind": false` is exempt from the kind-line check and every other entry keeps it (`java/docs/design/java-checker-corpus-plan.md`, section 3) | T0-1 | `python3 -B -m unittest tools.agent_tools.tests.test_corpus_lint` passes with a case for the exempt entry and a case where a file without the field and without a kind line is still reported. |
| T0-6 | Test that `tools/agent_tools/golden_freeze.py` and `tools/agent_tools/clause_check.py` accept a rule folder that holds a `paths.json` beside `pass/` and `fail/`, with a test of each tool on such a folder, and change a tool only if it refuses (`java/docs/decisions/011-byte-exact-samples-and-paths.md`) | T0-1 | `python3 -B -m unittest discover -s tools/agent_tools/tests -t .` passes with a case for each of the two tools on a folder with a `paths.json`; if a tool was changed, its test of a folder without one still passes. |

### Phase 1. Parser (parallel with phases 2, 3 and K)

Design section 4.10 and section 5 of `java/docs/design/java-checker-solution-design.md` and the parser tests of section 5 of `java/docs/design/java-checker-test-strategy.md` apply to every row. Every test snippet is written by the test author from the grammar; nothing is copied from the specification or a real file.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| P-1 | `java/javacheck/syntax/ascii.py`: the ASCII character sets and the fold of A to Z. `java/javacheck/syntax/decode.py`: bytes to text, flags for a byte order mark (removed) and for bytes that are not UTF-8, the table of lines ending at CR, LF and CR LF, the first CR, and a null or control character. `java/javacheck/syntax/errors.py`: the named states of failure, each with a kind and no value from the file (`java/docs/decisions/005-a-file-that-does-not-parse.md`, `java/docs/decisions/013-no-unicode-data-escapes-and-columns.md`) | T0-1 | `java/tests/test_syntax_ascii.py` and `java/tests/test_syntax_decode.py` cover each flag, character set and line end, columns in code points, and invalid UTF-8 never raises; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-2 | `java/javacheck/syntax/escapes.py`: the translation of `\uXXXX` of JLS 3.3 (any number of `u`, four hexadecimal digits, an odd run of backslashes, a malformed escape), each translated character keeping its raw offset | P-1 | `java/tests/test_syntax_escapes.py` covers each case and the raw offset of every translated character; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-3 | `java/javacheck/syntax/tokens.py` and `java/javacheck/syntax/lexer.py`: identifiers (`$`, `_`, ASCII letters, any code point from U+0080), keywords, every literal form (integers in four bases with underscores and `L`, decimal and hexadecimal floating point, characters, strings with `\s`, text blocks), operators and separators, a single `>` with a flag that the next character is adjacent, and every comment form kept in a side list; a lexical error is a state, never an exception; each token at its raw position | P-2 | `java/tests/test_syntax_lexer.py` has a case for every token class, every error, and a literal of 64 and 65 characters; `java/tests/test_syntax_lossless.py` rebuilds the original text byte for byte from tokens, comments and white space on every authored fixture; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-4 | `java/javacheck/syntax/tree.py`: frozen data classes for the compilation unit, declarations, statements, expressions, types, patterns, annotations and comments, each with its first and last token index; one chain node for each precedence level of binary operators, one node for an `if` and `else if` chain, and iterative member chains; no recursive equality or representation | P-1 | `java/tests/test_syntax_tree.py` builds every node kind, shows each is immutable, and compares two trees 10,000 levels deep without recursion; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-5 | `java/javacheck/syntax/cursor.py`: the token cursor, bounded speculation with a memo, the nesting counter (limit 64, `java/docs/decisions/008-nesting-limit.md`) and the deadline poll; and `java/javacheck/syntax/grammar_types.py`: types, type arguments and parameters, annotations, array types and names | P-3, P-4 | `java/tests/test_syntax_cursor.py` and `java/tests/test_syntax_grammar_types.py` cover accepted and refused cases of every type production, `>>` and `>>>` closing generics, and nesting at 64 and 65 levels; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-6 | `java/javacheck/syntax/grammar_expressions.py`: every expression of Java 21 except lambdas, method references, `switch` expressions and patterns: literals, names, creators, array and generic creators, calls, member and index access, casts, unary and binary and ternary and assignment operators, `instanceof`, parenthesised expressions, `this` and `super` forms | P-5 | `java/tests/test_syntax_grammar_expressions.py` covers accepted and refused cases of every production, a cast against a parenthesised expression, and a 10,000-term concatenation and a 10,000-call chain parsed with no recursion; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-7 | `java/javacheck/syntax/grammar_patterns.py`: lambdas (against parenthesised expressions), method references, `switch` expressions, type patterns, record patterns, guards with `when`, `null` and `default` labels | P-6 | `java/tests/test_syntax_grammar_patterns.py` covers accepted and refused cases of every production and each ambiguity listed in section 5 of `java/docs/design/java-checker-test-strategy.md`; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-8 | `java/javacheck/syntax/grammar_statements.py`: every statement and block, local declarations against expression statements (`a < b > c;`), `var`, `yield` and `record` as ordinary names, labelled statements, `try` with resources, `switch` statements, enhanced `for`, local classes, records, enums and interfaces | P-7 | `java/tests/test_syntax_grammar_statements.py` covers accepted and refused cases of every production and a 5,000-branch `else if` chain; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-9 | `java/javacheck/syntax/grammar_declarations.py`: the compilation unit, package and imports, classes, interfaces, enums, records, annotation types, `sealed`, `non-sealed` and `permits`, members, constructors and initialisers, explicit constructor calls, annotations and their elements | P-8 | `java/tests/test_syntax_grammar_declarations.py` covers accepted and refused cases of every production; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-10 | `java/javacheck/syntax/kind.py` (the exact declaration of `java/docs/decisions/002-the-java-kind-declaration.md`), `java/javacheck/syntax/newer.py` (the six forms of STRUCT-002 by name, `java/docs/decisions/005-a-file-that-does-not-parse.md`) and `java/javacheck/syntax/parse.py`: the one entry point, with the four states of a file, composed from the grammar mixins; it never raises for any bytes and replaces any placeholder the scaffold made | P-1 to P-9 | `java/tests/test_syntax_kind.py`, `java/tests/test_syntax_newer.py` and `java/tests/test_syntax_parse.py` pass on every state of a file and refuse `module-info.java` content by what it says; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-11 | `java/tests/test_syntax_ambiguities.py`, `java/tests/test_syntax_layout.py`, `java/tests/test_syntax_random.py`, `java/tests/test_syntax_digest.py` and `java/tests/data/jls-productions.txt` with its matrix test: the hard places of the grammar, layout invariance, seeded random bytes and mutated fixtures, a digest of tokens and tree for each authored fixture, and a check that every named production has an accepted and a refused case (`java/docs/design/java-checker-test-strategy.md`, section 5) | P-10 | All four tests and the matrix test pass with 10,000 random cases; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-12 | The development tool `java/tools/parse_files.py` and the target `make py-real`: parse every `.java` file under a folder and print the counts and each failure with its path and the kind of error; it never opens a file outside the folder it is given and never writes into it, and the mode that runs the rules is added at A-6 | P-10 | `java/tests/test_parse_files.py` passes on authored fixtures in a temporary folder; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| P-13 | The orchestrator runs `(cd java && make py-real)` on the 1,332 proxy files of `java/docs/design/real-files.json` in `.agent/real-files/proxy/java/`; each failure gets a JLS-derived test first and a fix after, in this task's own run | P-11, P-12 | `(cd java && make py-real)` reports 1,332 files parsed and 0 failures, and `python3 -B -m tools.agent_tools.gate java test` passes. |

### Phase 2. Shared facts

Section 4.5 of `java/docs/design/java-checker-solution-design.md` applies to every row. A fact judges nothing.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| F-1 | `java/javacheck/standard.py`: the numbers and pinned lists that the rule texts quote (the 43 `java.util.function` interfaces, the collection, legacy, date, optional and closeable lists, the immutable types of NAME-004, the verbs of NAME-011, the modifier order, the suppression markers, the internal packages, the thresholds), with `java/tests/test_standard.py` checking that each appears in its rule text in `java/docs/rules-approved.json` | T0-1 | The test fails when a list and its text disagree; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-2 | `java/javacheck/nodes.py`: the nodes below a node in document order and the parents of each, by an iterative walk with no recursion over depth | P-4 | `java/tests/test_nodes.py` covers every node kind and a tree 10,000 levels deep; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-3 | `java/javacheck/names.py`: the case style of a name (ASCII sets, no `re`), the first word of a method name, and whether a name is a single letter | P-1 | `java/tests/test_names.py`, a table of at least 40 names including names with `$`, digits and code points from U+0080, passes; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-4 | `java/javacheck/jdk.py`: whether a simple name is a JDK name by the standard's Definitions (an import by name, a qualified name, or `java.lang` not otherwise declared) | F-1, F-2 | `java/tests/test_jdk.py` covers each route, a same-file class with a JDK name, and a name that is shadowed; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-5 | `java/javacheck/publicity.py` (public API, design 4.6) and `java/javacheck/members.py` (methods by name, overload groups, fields, accessors, enum constants, record components) | F-2 | `java/tests/test_publicity.py` and `java/tests/test_members.py` cover nested types, interface and annotation members, records and enums; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-6 | `java/javacheck/complexity.py`: a method's complexity as FUNC-001 spells out (Checkstyle 14.5.0), its lines, nesting, returns and parameters | F-2 | `java/tests/test_complexity.py` has a case for every construct the FUNC-001 text names, at the limit and one beyond (8 and 9, 40 and 41 lines, 3 and 4 levels, 4 and 5 returns, 5 and 6 parameters); `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-7 | `java/javacheck/literals.py`: the whole-number value of a literal with no float, whether a string literal ends in `\n`, and whether a line is only a URL | P-3, F-2 | `java/tests/test_literals.py` covers every base, underscores, `L`, a text block and a literal of 64 characters; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-8 | `java/javacheck/javadoc.py`: what a Javadoc comment holds (its first sentence, tags and `{@link}` references), which declaration a doc comment belongs to, and that `///` is an ordinary comment | P-10, F-2 | `java/tests/test_javadoc.py` covers each tag, an inline tag, a comment before an annotation and a comment before nothing; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-9 | `java/javacheck/imports.py`: whether an import is used (including in Javadoc), redundant or out of order | F-4, F-8 | `java/tests/test_imports.py` covers static and wildcard forms, a name used only in Javadoc, and each order case of IMP-004; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| F-10 | `java/javacheck/shapes.py`: an `if` and `else if` chain, a `switch` whose arms are all returns or assignments, and a loop that only adds to a list | F-2 | `java/tests/test_shapes.py` covers each shape and a look-alike of each; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |

### Phase 3. Core

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| C-1 | `java/javacheck/sources.py` connected to `syntax.parse` under the deadline: the path of a file is its `/` form relative to the declared root, from the resolved path, and a file outside the root, a link out of it and a missing file are errors (`java/docs/decisions/009-the-path-of-a-file.md`); a file named twice is judged once; `java/javacheck/deadline.py` kept | P-10 | `java/tests/test_sources.py` covers the path, sorting by path in byte order, a file named twice, and each input error; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| C-2 | `java/javacheck/config.py`: the three thresholds from the text of a file of `name = integer` lines; a rule identifier, another name, a repeated name, a malformed line and a value below 1 are refused (`java/docs/decisions/010-the-three-thresholds.md`) | T0-1 | `java/tests/test_config.py` covers each refusal and each default (500, 15 and 10); `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| C-3 | `java/javacheck/rules/base.py`: `Rule`, `TokenRule`, `TreeRule`, `NodeRule`, `TypeRule` and `MemberRule` with the state guard and the kind guard, a final `check`, an iterative walk, and `Outcome`, `Finding`, `at_node`, `at_token`, `report` and `combine` (`java/docs/decisions/003-rule-bases.md`) | C-1, F-2 | `java/tests/test_base.py` runs a fake rule of each base on every state of a file, on every kind and on no kind, and on a tree 10,000 levels deep; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| C-4 | `java/javacheck/verdict.py` with the wording "conforms to the Java standard, version 1", the thresholds in force in the header and no value printed back; `java/javacheck/orchestrator.py` with the sort by stage, line, column, rule and detail, and a raising rule as exit 3 with no report (`java/docs/decisions/004-a-rule-that-raises.md`, `java/docs/decisions/010-the-three-thresholds.md`) | C-3, C-2 | `java/tests/test_verdict.py` and `java/tests/test_orchestrator.py` pass, including a rule that raises, a rule that says it is not applicable and has findings, and the five-second limit with a clock the test controls; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| C-5 | `java/javacheck/rules/registry.py` that builds the rules with the thresholds, and `java/javacheck/cli.py` and `java/javacheck/__main__.py` with `check`, `rules`, `explain` and `version`, `--root`, `--format` and `--config FILE` | C-4 | `java/tests/test_registry.py` and `java/tests/test_cli.py` pass, including exit codes 0, 1, 2 and 3 and a configuration file that tries to switch a rule off; `python3 -B -m tools.agent_tools.gate java test architecture complexity` passes. |
| C-6 | `java/tests/test_architecture.py`: the full table of allowed imports and every ban of design 4.5 of `java/docs/design/java-checker-solution-design.md`, with the Unicode-data methods banned in the modules that read a file's text | C-5, F-1 to F-10 | A module or import outside the table, and each banned call, import and string method, fails the test; `python3 -B -m tools.agent_tools.gate java architecture test` passes. |
| C-7 | `java/tests/test_golden.py`, `java/tests/test_clauses.py` and `java/tools/make_clauses.py` for `.java` samples, judging a sample under the path of a `paths.json` where there is one and failing on any other `.java` file under `java/testdata/golden/`; `java/tests/test_no_secret_in_output.py` with its marker in an identifier, a string and a comment | C-5, C-8 | `python3 -B -m tools.agent_tools.gate java golden test` passes with no rule built, and a stray `.java` file in a golden folder fails `java/tests/test_golden.py`. |
| C-8 | `java/tools/write_bytes.py` and `make py-bytes` (`java/docs/decisions/011-byte-exact-samples-and-paths.md`): write each file named in a `bytes.json` under `java/testdata/golden/` or `java/corpus/` from its hexadecimal; `python3.12 -B -m tools.write_bytes --check` reports a file that differs | T0-1 | `java/tests/test_bytes.py` covers writing, `--check` and a malformed entry; `(cd java && make py-bytes)` exits 0. |

### Phase K. Corpus

The corpus author writes from `java/docs/java-standard.md` and `java/docs/design/java-checker-corpus-plan.md` only, and the files of that plan are added only after Jon agrees to it.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| K-1 | The 6 comfort files in `java/testdata/comfort/` (not listed in the intent file), and the 18 good files in `java/corpus/good/` with their entries in `java/corpus/intent.json` (`java/docs/design/java-checker-corpus-plan.md`, sections 2 to 5) | T0-2, T0-5, Jon | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-2 | The first 20 near-misses of the table in section 5 of `java/docs/design/java-checker-corpus-plan.md`, down to `numbers/BitAndHexLiterals`, in `java/corpus/near-miss/`, with their entries | K-1 | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-3 | The last 20 near-misses of that table, from `methods/ComplexityEight`, with their entries | K-1 | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-4 | The 26 failures of STRUCT and LAY (`STRUCT-001` to `STRUCT-011` and `LAY-001` to `LAY-011`, and the four second files for STRUCT-001, STRUCT-002, LAY-001 and LAY-007), their byte files in `java/corpus/bytes.json`, and their entries | K-1, C-8 | After `(cd java && make py-bytes)`, `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-5 | The 27 failures of NAME (11), IMP (5), TYPE (4), FUNC (6) and NUM (1), and their entries | K-1 | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-6 | The 31 failures of FLOW (7), IDIOM (10), LAMBDA (2), CLS (5) and ERR (7), and their entries | K-1 | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-7 | The 28 failures of IMM (6), OPT (5), API (6), CONC (2), DOC (5) and CMT (4), and their entries | K-1 | `python3 -B -m tools.agent_tools.corpus_lint java` reports no problem except rules with no failing file. |
| K-8 | The 6 poor and 6 legacy files, the last entries, and a complete `java/corpus/intent.json` and `java/corpus/bytes.json` | K-2 to K-7 | After `(cd java && make py-bytes)`, `python3 -B -m tools.agent_tools.corpus_lint java` passes with no exception: 182 files in five sets and a failing file for each of the 108 rules. |

### Phase R. Rules

Each task is one family or part of one: clause author, frozen samples, rule implementer, verifier (`.claude/skills/build-flavour/SKILL.md`). The import command is `(cd java && python3.12 -B -m tools.import_family FAMILY)`. Bases and modules are those of design 4.1 and 4.2 of `java/docs/design/java-checker-solution-design.md`. Every row depends on the scaffold and the standard's tables (T0-3, T0-4), the parser (P-11), every shared fact (F-1 to F-10) and the core (C-1 to C-8). The three that read a threshold take it from the registry (`java/docs/decisions/010-the-three-thresholds.md`).

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| R-1 | STRUCT-001 to STRUCT-003 in `java/javacheck/rules/structure.py` (bases `Rule` and `TreeRule`), with byte samples where a sample has none of the usual text (`java/docs/decisions/005-a-file-that-does-not-parse.md`) | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-2 | STRUCT-004 to STRUCT-007 and STRUCT-011 in `java/javacheck/rules/toplevel.py` (bases `TreeRule`, `TypeRule` and `MemberRule`) | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-3 | STRUCT-008 to STRUCT-010 in `java/javacheck/rules/filename.py`, with a `paths.json` for STRUCT-008 and STRUCT-009 and the 500-line limit of STRUCT-010 from the registry (`java/docs/decisions/009-the-path-of-a-file.md`) | T0-3, T0-4, T0-6, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-4 | LAY-001 to LAY-006 in `java/javacheck/rules/layout_bytes.py` and `java/javacheck/rules/layout_lines.py`, with byte samples through `bytes.json` for LAY-001 to LAY-004 | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-5 | LAY-007 to LAY-011 in `java/javacheck/rules/layout_style.py` (bases `TokenRule` and `NodeRule`), with escapes judged from the raw text of each token | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-6 | NAME-001 to NAME-006 in `java/javacheck/rules/naming.py` (bases `TypeRule`, `MemberRule` and `NodeRule`), using `java/javacheck/names.py` for the case styles | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-7 | NAME-007 to NAME-010 in `java/javacheck/rules/naming.py` and NAME-011 in `java/javacheck/rules/naming_members.py`, using `java/javacheck/members.py` | R-6 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-8 | IMP-001 to IMP-005 in `java/javacheck/rules/imports.py` (base `TreeRule`), using the fact `java/javacheck/imports.py` for used, redundant and out-of-order imports | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-9 | TYPE-001 to TYPE-004 in `java/javacheck/rules/typeuse.py` (base `NodeRule`), using `java/javacheck/jdk.py` to tell a JDK collection from a same-file class of the same name | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-10 | FUNC-001 to FUNC-003 in `java/javacheck/rules/methods.py` (base `MemberRule`), using `java/javacheck/complexity.py`, with the count of FUNC-001 as the standard spells it out | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-11 | FUNC-004 to FUNC-006 in `java/javacheck/rules/methods.py` and NUM-001 in `java/javacheck/rules/numbers.py`, using `java/javacheck/literals.py` | R-10 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-12 | FLOW-001 to FLOW-007 in `java/javacheck/rules/flow.py` (base `NodeRule`), using `java/javacheck/shapes.py` for chains of `if` and `else if` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-13 | IDIOM-001, IDIOM-002, IDIOM-003, IDIOM-006 and IDIOM-007 in `java/javacheck/rules/idioms_switch.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-14 | IDIOM-004, IDIOM-005, IDIOM-008, IDIOM-009 and IDIOM-010 in `java/javacheck/rules/idioms_forms.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-15 | LAMBDA-001 and LAMBDA-002 in `java/javacheck/rules/lambdas.py` (base `NodeRule`), each with a look-alike that uses `this` or an overloaded name | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-16 | CLS-001, CLS-002, CLS-004, CLS-005 and CLS-006 in `java/javacheck/rules/classes.py`, with the limits of CLS-001 and CLS-002 from the registry (the standard has no CLS-003) | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-17 | ERR-001 to ERR-007 in `java/javacheck/rules/errors.py` (bases `NodeRule` and `MemberRule`), using the pinned closeable list of `java/javacheck/standard.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-18 | IMM-001 to IMM-006 in `java/javacheck/rules/immutability.py` (bases `TypeRule` and `MemberRule`), using `java/javacheck/members.py` for the fields of a type | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-19 | OPT-001 to OPT-005 in `java/javacheck/rules/optional.py` (bases `NodeRule` and `MemberRule`), with the pinned optional list of `java/javacheck/standard.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-20 | API-001 to API-006 in `java/javacheck/rules/api.py` (base `NodeRule`), using `java/javacheck/jdk.py` and the pinned legacy and date lists of `java/javacheck/standard.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-21 | DOC-001 to DOC-005 in `java/javacheck/rules/documentation.py`, using `java/javacheck/javadoc.py` and `java/javacheck/publicity.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |
| R-22 | CMT-001 to CMT-004 in `java/javacheck/rules/comments.py` and CONC-001 to CONC-002 in `java/javacheck/rules/concurrency.py` | T0-3, T0-4, P-11, F-1 to F-10, C-1 to C-8 | The rule template; `python3 -B -m tools.agent_tools.gate java test architecture complexity docs golden` and `python3 -B -m tools.agent_tools.rules_lint java` pass; the verifier passes the family. |

### Phase A. Acceptance

The test strategy is `java/docs/design/java-checker-test-strategy.md`.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| A-1 | `java/tests/test_comfort.py` and the target `make py-run` over `java/testdata/comfort/*.java` | R-1 to R-22, K-1 | `python3 -B -m tools.agent_tools.gate java run test` passes (AC13), all 108 rules are in `java/javacheck/data/rules.json`, and `(cd java && python3.12 -B -m javacheck rules)` lists 108. |
| A-2 | `java/tools/make_corpus.py` writing `java/corpus/expected.json`, the target `make py-corpus`, and `java/tests/test_corpus.py` against `java/corpus/intent.json` (section 3 of `java/docs/design/java-checker-corpus-plan.md`) | R-1 to R-22, K-8 | `java/tests/test_corpus.py` passes and `(cd java && python3.12 -B -m tools.make_corpus --check)` exits 0. |
| A-3 | `java/tests/test_determinism.py`, `java/tests/test_safety.py` and `java/tests/test_safety_waivers.py`, including a `JAVA_HOME` that does not exist, a `PATH` with no `java`, every suppression marker of the standard, and an import, a superclass and a path that are never opened (sections 3 and 4 of `java/docs/design/java-checker-test-strategy.md`) | R-1 to R-22 | All three pass (AC1 to AC3, AC8, AC12, F5, F9); `python3 -B -m tools.agent_tools.gate java test` passes. |
| A-4 | `java/tests/test_encoding.py` and `java/tests/test_limits.py` (sections 4 and 8 of `java/docs/design/java-checker-test-strategy.md`) | R-1 to R-22 | Both pass (AC4); `python3 -B -m tools.agent_tools.gate java test` passes. |
| A-5 | Coverage to 100 per cent with `java/tests/test_branches_*.py` where needed; `mutate` on all 108 rules, each survivor explained as a missing sample or a change nothing reports; the Python checker on the flavour's Python (`java/docs/decisions/012-own-python-code.md`) | A-1 to A-4 | `python3 -B -m tools.agent_tools.gate java branch complexity test` passes; `python3 -B -m tools.agent_tools.mutate java` on the 108 rule IDs has every survivor in the hardener's report; the Python checker, run from `python/` as `python3.12 -B -m pythoncheck check --root .. FILE...` with every `.py` file under `java/javacheck/`, `java/tools/` and `java/tests/` named, exits 0. |
| A-6 | Add to `java/tools/parse_files.py` a second mode that runs every rule on a copy of each file in a temporary folder with a kind line added (`application` if the text has `static void main(`, `test` if a folder of the path is named `test` or `tests`, otherwise `library`; the tool's choice, since the checker never guesses), with its test on fixtures; then the orchestrator runs it on the 1,332 proxy files in `.agent/real-files/proxy/java/` with `(cd java && make py-real)`, and each exit 3 or raising rule gets a test first and a fix after | A-5, P-13 | `(cd java && make py-real)` ends on every file in exit 0 or 1, never 3, and `python3 -B -m tools.agent_tools.gate java test branch` passes. |

### Phase B. Build, CI, release tooling and plugin

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| B-1 | `java/tools/build_zipapp.py`, `make py-build`, and `java/tests/test_build.py`: two builds give the same bytes, and the file runs from another folder with `python3.12 -I` and with no Java installation | A-5 | `python3 -B -m tools.agent_tools.gate java build test` passes (AC15, AC17). |
| B-2 | The full `.github/workflows/java-test.yml`: the matrix of Ubuntu and macOS on Python 3.12, 3.13 and 3.14, the `compare` job and the `clean` job (section 10 of `java/docs/design/java-checker-test-strategy.md`), actions pinned by SHA and a read-only token | B-1 | Each `run:` step of the workflow, run locally from the root of the repository on Python 3.12, exits 0. |
| B-3 | The release tools `java/tools/bump_version.py`, `java/tools/release.py`, `java/tools/release_pack.py`, `java/tools/release_check.py` and `java/tools/release_text.py` finished and tested against fakes; `tools/test_drift.py` extended to the Java copy; `.github/workflows/java-release.yml` completed; the target `make release-check` | B-1 | `python3 -B -m unittest tools.test_drift` passes and `(cd java && make release-check)` exits 0. |
| B-4 | The documents: `java/README.md`, `java/CHANGELOG.md`, `docs/releasing.md`, `README.md`, `CLAUDE.md`, `SECURITY.md` and `tools/README.md` | B-3 | `python3 -B -m tools.agent_tools.touchpoints --like python --new java` shows the flavour in each of these files, and `python3 -B -m tools.agent_tools.gate java test` passes. |
| B-5 | The Claude plugin in `java/plugin/`, after `python3 -B -m tools.agent_tools.new_flavour java --stage release --apply` (skills `java-standard` and `java-check`, the wrapper `bin/check.py`, the hook switched on by `JAVACHECK_HOOK=1`), `java/tools/build_plugin.py`, `java/tools/plugin_install.py`, `make plugin-build`, and `java/tests/test_plugin.py` and `java/tests/test_plugin_skills.py`, including the byte-for-byte comparison of the plugin route with a plain command line | B-1 | Both tests pass and `(cd java && make plugin-build)` exits 0 (AC16). |
| B-6 | The target `make py-release`: the whole pyramid in order (section 13 of `java/docs/design/java-checker-test-strategy.md`), with no oracle step | B-2 to B-5, A-6 | `(cd java && make py-release)` exits 0 on a clean tree. |

### Phase V. Validation and sign-off

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| V-1 | Validation on the 207 held-back real files of `java/docs/design/real-files.json`: copy each with a kind line added, run the built checker on each, review every finding for a false positive or a miss, and write `java/docs/design/java-checker-validation.md`; a parse failure gets a JLS-derived test first and a fix after, and a rule change is a reading for Jon | B-1, A-6, Jon | The built `java/dist/javacheck.pyz` exits 0 or 1, never 2 or 3, on every held-back file, no file fails to parse, and the report lists each finding reviewed. |
| V-2 | The definition of done, `java/docs/definition-of-done.md`, in the Compose shape (`docs/new-flavour-guide.md`, section C9), from the requirement mapping of `java/docs/design/java-checker-test-strategy.md` | B-6, V-1 | `python3 -B -m tools.agent_tools.dod_evidence java` runs every command it cites with exit 0 and finds no missing test file. |

## 4. Places outside the flavour's folder

From `touchpoints --like python` and `touchpoints --like dockerfile`, run on 22 December 2026. Each place they list is changed by a task, or needs no change for the reason given.

| Place | Task, or why no change |
| --- | --- |
| `tools/agent_tools/flavours.json` (not listed: the tools read the proposed record until then) | T0-1 |
| `tools/t.py`, `tools/changelog_check.py`, `tools/test_changelog_check.py`, `tools/ship_release.py`, `tools/test_tools.py` | T0-1, because `test_flavours` compares them with the record |
| `.github/workflows/changelog-check.yml` | T0-1 |
| `.github/workflows/java-test.yml`, `.github/workflows/java-release.yml` (new) | Written by `new_flavour` at T0-1; finished at B-2 and B-3 |
| `.gitignore`, `.github/workflows/tools-test.yml`, `.github/ISSUE_TEMPLATE/rule-concern.yml` | T0-2 |
| `tools/agent_tools/corpus_lint.py` and its test (not listed) | T0-5: an intent entry that declares no kind on purpose |
| `tools/agent_tools/golden_freeze.py`, `tools/agent_tools/clause_check.py` (not listed) | T0-6 tests that each accepts a `paths.json`, and changes it only if it does not |
| `tools/test_drift.py` | B-3 |
| `README.md`, `CLAUDE.md`, `SECURITY.md`, `docs/releasing.md`, `tools/README.md` | B-4 |
| `.github/workflows/python-test.yml`, `.github/workflows/python-release.yml` | No change: the Java workflows are their own files, made from templates |
| `.github/workflows/bash-tests.yml`, `ci.yml`, `release.yml`, `docker-compose-test.yml`, `docker-compose-release.yml`, `dockerfile-test.yml`, `dockerfile-release.yml`, `markdown-test.yml`, `markdown-release.yml` | No change: other flavours' workflows, which name Python only to install it |
| `tools/complexity.py`, `tools/test_complexity.py` | No change: the shared ratchet measures only the folders it lists, and the flavour has its own on 3.12 (`make py-complexity`) |
| `tools/refactor_check.py`, `tools/refactor_loop.py` | No change: Python is not listed in them either |
| `tools/vendor_covtrace.py`, `vendor/python_code_coverage_check/` | No change: the vendored coverage tool (Repository decision 004) |
| `.gitleaksignore` | No change: the corpus plants no fake tokens |
| `CITATION.cff` | No change: it names neither Python nor any later flavour |
| `docs/prd-deterministic-standards-checker.md` | No change: version 1.9 already has the Java part (Repository decision 010) |
| `docs/decisions/001` to `010`, `docs/new-flavour-guide.md`, `docs/product-brief.md`, `docs/proposal.md` | No change: closed records and a dated design aid |
| The documents in `java/docs/` | Inside the folder; listed because they name Python |
| The GitHub rule "Release tags are fixed" | Manual, for Jon: add the pattern `java-v*`. Not needed unless the flavour is released |

## 5. Readings and open points for Jon

- **Design decisions 001 to 013** in `java/docs/decisions/`, each with a recommendation. 001, 006 and 007 record what Jon has already taken; 003, 004, 005, 008, 009, 010, 011, 012 and 013 are cases the precedents do not settle.
- **A file that does not parse** is judged by STRUCT-001 alone, against PRD section 11 (decision 005). A file that is not UTF-8 is judged by LAY-001 and LAY-002 only, and a newer form by STRUCT-002 only.
- **The configuration form** (decision 010): `--config FILE` of `name = integer` lines, with the thresholds in force in the verdict header. This is the only configuration; the plan adds no other.
- **The comfort files** are authored, since the standard's section 1 has no examples (corpus plan, section 8).
- **The corpus plan** needs Jon's agreement before K-1.
- **`corpus_lint` and a golden sample's path** may each need a small change to a shared tool (T0-5 changes `corpus_lint`; T0-6 changes `golden_freeze` and `clause_check` only if they refuse a `paths.json`).
- **The kind that `make py-real` adds** to a copy of a real file is a development convenience of the tool and not a rule of the checker, which never guesses a kind (A-6).
- **No release is planned.** The first release, 0.1.0, is a separate request from Jon.

## 6. References

- Design: [java-checker-solution-design.md](java-checker-solution-design.md)
- Test strategy: [java-checker-test-strategy.md](java-checker-test-strategy.md)
- Corpus plan: [java-checker-corpus-plan.md](java-checker-corpus-plan.md)
- Standard: [java-standard.md](../java-standard.md) and [rules-approved.json](../rules-approved.json)
- Python delivery plan: `python/docs/design/python-checker-delivery-plan.md`; Markdown delivery plan: `markdown/docs/design/markdown-checker-delivery-plan.md`
- Runbook: `.claude/skills/build-flavour/SKILL.md`

## Status

| ID | Done |
| --- | --- |
| T0-1 | done |
| T0-2 | done |
| T0-5 | done |
| T0-6 | done |
| T0-3 | done |
| T0-4 | done |
| P-1 | done |
| P-2 | done |
| C-8 | done |
| C-2 | done |
| F-3 | done |
| F-1 | done |
| P-3 | done |
| P-4 | done |
| F-2 | done |
| F-4 | done |
| F-10 | done |
| F-5 | done |
| F-6 | done |
| P-5 | done |
| F-7 | done |
| K-1 | done |
| P-6 | done |
| K-2 | done |
| P-7 | done |
| K-3 | done |
| P-8 | done |
| P-9 | done |
| K-4 | done |
| K-5 | done |
| K-6 | done |
| K-7 | done |
| K-8 | done |
| P-10 | done |
| P-12 | done |
| P-13 | done |
| F-8 | done |
| F-9 | done |
| C-1 | done |
| C-3 | done |
| C-4 | done |
| C-5 | done |
| P-11 | done |
| C-7 | done |
| C-6 | done |
| R-1 | done |
| R-3 | done |
| R-6 | done |
| R-5 | done |
| R-4 | done |
| R-2 | done |
| R-10 | done |
| R-8 | done |
| R-9 | done |
| R-7 | done |
| R-12 | done |
| R-11 | done |
| R-13 | done |
| R-14 | done |
| R-16 | done |
| R-15 | done |
| R-17 | done |
| R-20 | done |
| R-18 | done |
| R-19 | done |
| R-21 | done |
| R-22 | done |
