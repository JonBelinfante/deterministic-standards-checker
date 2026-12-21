# Markdown checker: solution design

<!-- toc -->

- [1. Goal](#1-goal)
- [2. Decisions taken](#2-decisions-taken)
- [3. Scope (version 1)](#3-scope-version-1)
- [4. Modular design and interfaces](#4-modular-design-and-interfaces)
  - [4.1 Components and their single responsibility](#41-components-and-their-single-responsibility)
  - [4.2 The rule interface](#42-the-rule-interface)
  - [4.3 Class shape](#43-class-shape)
  - [4.4 SOLID, applied](#44-solid-applied)
  - [4.5 Shared facts, and the layering](#45-shared-facts-and-the-layering)
  - [4.6 Headings and the outline](#46-headings-and-the-outline)
  - [4.7 How the components interact for one run](#47-how-the-components-interact-for-one-run)
  - [4.8 Separation of concerns](#48-separation-of-concerns)
  - [4.9 Rule stages and report order](#49-rule-stages-and-report-order)
  - [4.10 The syntax module](#410-the-syntax-module)
  - [4.11 Workflow of a rule against the tree](#411-workflow-of-a-rule-against-the-tree)
- [5. Reading a file](#5-reading-a-file)
- [6. The verdict](#6-the-verdict)
- [7. Exit codes and failure modes](#7-exit-codes-and-failure-modes)
- [8. Determinism](#8-determinism)
- [8a. Hostile and large input](#8a-hostile-and-large-input)
- [9. Build and delivery](#9-build-and-delivery)
- [10. The checker and its own standard](#10-the-checker-and-its-own-standard)
- [11. Decisions that this design depends on](#11-decisions-that-this-design-depends-on)
- [12. Status](#12-status)
- [References](#references)

<!-- tocstop -->

Version 0.1, 17 December 2026. Written before any code, as a proposal; approved by Jon on 17 December 2026 and built. The facts below were brought up to date on 19 December 2026 (16 rules, standard version 6). Owner and approver: Jon Belinfante.

The rules are in [markdown-standard.md](../markdown-standard.md) (version 6, 16 rules in 4 families; version 1 with 17 rules was approved by Jon on 17 December 2026), and their words in [rules-approved.json](../rules-approved.json). The checker follows the Python checker's pattern and shares no code with any other flavour. It rests on the Product Requirements Document (PRD), `docs/prd-deterministic-standards-checker.md`, version 1.7, **which Jon has not amended for Markdown** (standard decision A2): the design is built on the draft amendment, [markdown-prd-amendment-draft.md](markdown-prd-amendment-draft.md), which he decides at sign-off. This flavour is a dry run of the agent-built method, scoped small and end to end.

## 1. Goal

A deterministic checker judges whether a Markdown file is written to the house standard: UTF-8 with clean line endings and white space, the narrowed CommonMark 0.31.2 dialect, one title and a sound outline, named code languages, `-` bullets, described images and linked URLs. It never renders the file, follows a link or opens an image. It never judges whether the document is right (PRD section 6).

## 2. Decisions taken

| Decision | Detail |
| --- | --- |
| The standard | 16 rules in 4 families, version 6 (version 1 had 17; DIALECT-005 was deleted in version 3). The choices behind them are A1 to A10, B1 to B13 and C1 to C15 in [markdown-standard-decisions.md](markdown-standard-decisions.md). |
| Python 3.12 or later | Standard decision A3, by Jon. Markdown decision 006. |
| Independent of the other flavours | Its own copy of every module. It never imports `bashcheck`, `composecheck`, `dockerfilecheck` or `pythoncheck`. |
| No configuration | No configuration file and no thresholds. A wrong rule is fixed by a new release (PRD section 12). |
| One file at a time | The caller names each file. Every `.md` file is in scope, templates and `LICENSE.md` included; other file types are not covered (A10, refused by Jon). The checker never reads a file's name to decide anything. |
| One kind of file | Nothing declares a kind; there are no profiles (A4, Markdown decision 002). |
| Its own parser | CommonMark 0.31.2 block structure and the inlines the rules need, standard library only, no Unicode data (Markdown decision 001). |
| Every rule runs on every file | The caller cannot select, skip or add rules. A rule with nothing to check is not applicable and cannot fail the file. |
| Pass or fail only | No warning tier. A file that is not UTF-8 fails FILE-001 (A7, Markdown decision 005). |
| Same exit codes | 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run. |
| AC14 | Not applicable: the checker is Python, outside the Markdown standard (section 10). |
| Names | Package `markdowncheck`, rule prefix `MKD-`, sample suffix `.md`, tag `markdown-vX.Y.Z`, plugin `markdown-standard` (Jon, 17 December 2026). |

## 3. Scope (version 1)

In scope: one Markdown file per judgement, and the 16 rules. Output as text and as JavaScript Object Notation (JSON). The commands are `check`, `rules`, `explain` and `version`.

Out of scope:

- Rendering the file, following a link, opening an image or any other file.
- GitHub Flavored Markdown (GFM) and every other extension, except as constructs the dialect bans.
- Front matter as metadata: it is read as CommonMark reads it (B4).
- Layout: blank lines, wrapping and line length (A9, B10).
- The optional trail (F11), as for Compose, Dockerfile and Python.

## 4. Modular design and interfaces

The module design is Python's. Each module has one job, and the layers form a one-way staircase that `tests/test_architecture.py` enforces.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
| --- | --- | --- | --- |
| Syntax | `syntax/` (`ascii`, `decode`, `tree`, `blocks`, `containers`, `inlines`, `parse`) | Turn bytes into text flags and a document tree, or into the `encoding` error | Know any rule; render anything; use Unicode data |
| Source | `sources.py` | Hold one file's path, bytes, text, lines and parse result. It reads the input files. | Judge anything |
| Shared facts | 4.5 | Answer one question each | Judge anything |
| Rule | `rules/files.py`, `rules/dialect.py`, `rules/headings.py`, `rules/body.py` | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Registry | `rules/registry.py` | List the rule classes | Hold rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, reason, fix, principles and stage, read from `data/rules.json` | Run anything |
| House lists | `standard.py` | Hold the lists that the rule texts quote | Judge anything |
| Deadline | `deadline.py` | The five-second limit per file. It is the only clock. | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue and order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Exit codes | `exits.py` | The four exit codes and the error that means "did not run" | Anything else |
| Command-line interface (CLI) | `cli.py`, `__main__.py` | Arguments, output and exit codes; the only composition root | Judge anything |
| Version | `version.py` | The checker's version | Anything else |

The skeleton is copied from the Python flavour by `new_flavour`. Five of its files assume profiles and change first (delivery plan, C-1): `catalogue.py`, `rules/base.py`, `sources.py`, `verdict.py` and the placeholder `syntax/parse.py`. Two of its tools assume the Python standard's six-column tables and family stages, and are rewritten (C-2, C-3): `tools/standard_docs.py` and `tools/import_family.py`.

### 4.2 The rule interface

Every rule is a class with a `rule_id` and one hook. The base owns `check`, which is final. `check` returns not applicable for a file that is not UTF-8, unless the rule sets `judges_unparsed` (FILE-001 and FILE-002 only); it then calls the hook (Markdown decision 003).

| Base | A rule writes | The base supplies | Rules |
| --- | --- | --- | --- |
| `Rule` | `check_source(source) -> Outcome` | The encoding guard | FILE-001, FILE-002, FILE-004 |
| `TreeRule` | `check_tree(document, source) -> Outcome` | The guard, and the document | FILE-003, HEAD-001 to HEAD-004 |
| `NodeRule` | `check_node(node, parents, source) -> Outcome` | The guard, and a walk without recursion over the nodes of the kinds in `node_types`, blocks and inlines, in document order | DIALECT-001 to DIALECT-005, BODY-001 to BODY-004 |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. There is no profile and no `applies_to`. `rules/base.py` also holds the helpers rules share: `at_node`, `report` and `combine`.

### 4.3 Class shape

```mermaid
classDiagram
    class Rule { +rule_id +judges_unparsed +check(source) Outcome +check_source(source) Outcome }
    class TreeRule { +check_tree(document, source) Outcome }
    class NodeRule { +node_types +check_node(node, parents, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Source { +path +data +parsed +text +lines }
    class Parsed { +decoded +document +error }
    class Decoded { +text +bom +not_utf8 +first_cr }
    class Orchestrator { +check(sources) FileResults +check_file(source) FileResult }
    class FileResult { +path +reports +applied +not_applicable }
    class Report { +rule +principles +line +column +detail +reason +fix }
    Rule <|-- TreeRule
    TreeRule <|-- NodeRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Rule ..> Source : reads
    Source o-- Parsed
    Parsed o-- Decoded
    Orchestrator o-- Rule : runs in ID order
    Orchestrator ..> FileResult : returns
    FileResult o-- Report
```

Of the 16 rules, 3 are `Rule`, 5 are `TreeRule` and 8 are `NodeRule`.

### 4.4 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A rule is one class.
- **Open and closed.** A new rule is a new class, a registry line and a row in `data/rules.json`.
- **Liskov substitution.** Every base keeps the `check` contract. The orchestrator refuses an answer that is not an `Outcome`, or that has findings and says not applicable.
- **Interface segregation.** A `NodeRule` gets one node, its parents and the source. The parser takes bytes and returns a result; it knows no rule.
- **Dependency inversion.** The orchestrator takes the catalogue, the rule list and a deadline factory as arguments. The CLI builds them; tests give their own.

### 4.5 Shared facts, and the layering

| Module | The question it answers |
| --- | --- |
| `standard` | Which lists do the rule texts quote: the URL schemes `http://` and `https://`, heading levels 1 to 6, the bullet marker `-`, the fence character, the cells of a delimiter row? |
| `outline` | What are the document's headings, in order, with level, heading text as written, position and parent heading (4.6)? |

No other question is asked by more than one rule, so the rest of the logic lives in each rule's module. A rule module never imports another rule module.

The layering, from the bottom up:

1. **Foundation:** `syntax/`, `standard`, `exits`, `version`. They import nothing of the checker outside their own package.
2. **Input:** `sources`, `catalogue`, `deadline`.
3. **Shared facts:** `outline`. It imports the foundation only.
4. **Rule base and rules:** `rules/base`, the four rule modules, `rules/registry`.
5. **Run:** `verdict`, `orchestrator`.
6. **Interface:** `cli`, `__main__`.

`tests/test_architecture.py` holds this as an explicit table of allowed checker and standard-library imports for every module, and fails on any other import and on any module not in the table. It also fails on:

- the calls `eval`, `exec`, `compile`, `__import__`, `float`, `globals`, `locals`, `vars`, `breakpoint` and `input`, and the attributes `system`, `popen`, `environ`, `getenv` and `gethostname`;
- an import of `subprocess`, `socket`, `importlib`, `runpy`, `urllib`, `http`, `html` or `unicodedata` anywhere in the package;
- `re` outside `syntax/`, and a `re.compile` there without `re.ASCII`;
- in the modules that read a file's text (`syntax/`, `sources`, `standard`, `outline`, `rules/`), the string methods that read Unicode data (Markdown decision 001): `splitlines`, `casefold`, `lower`, `upper`, `isspace`, `isalpha`, `isalnum`, `isdigit`, `isdecimal`, `isnumeric`, `isprintable`, `title`, `swapcase`, `capitalize`, and `split`, `strip`, `lstrip` or `rstrip` called with no argument. Letter case is folded only by `syntax/ascii.py` (A to Z), which BODY-004 ("in any letter case"), HTML tag names and reference labels share. The catalogue, verdict and CLI read only the checker's own data, and the copies of them that use these methods are left alone;
- a file read or write outside `sources` and `catalogue`, and a clock outside `deadline`.

```mermaid
flowchart BT
    subgraph foundation["Foundation"]
        syntax["syntax/"]
        standard
        exits
        version
    end
    subgraph input["Input"]
        sources
        catalogue
        deadline
    end
    facts["Shared facts: outline"]
    subgraph rules["Rule base and rules"]
        base["rules/base"]
        family["rule modules"]
        registry["rules/registry"]
    end
    subgraph run["Run"]
        orchestrator
        verdict
    end
    cli["cli, __main__"]
    input --> foundation
    facts --> foundation
    base --> input
    base --> foundation
    family --> base
    family --> facts
    family --> input
    family --> foundation
    registry --> family
    orchestrator --> base
    orchestrator --> input
    orchestrator --> verdict
    orchestrator --> foundation
    verdict --> catalogue
    verdict --> foundation
    cli --> orchestrator
    cli --> registry
    cli --> verdict
    cli --> input
    cli --> foundation
```

### 4.6 Headings and the outline

The standard's Definitions are the specification. A heading is ATX or setext, wherever it is, block quotes and list items included (B8). Its heading text is the characters as written, the ATX markers and the spaces around them removed, with nothing normalised (A5). Its parent is the nearest earlier heading of a lower level. `outline` is the one place that computes these, so HEAD-002, HEAD-003 and HEAD-004 cannot disagree.

### 4.7 How the components interact for one run

1. The CLI loads the catalogue and the registry, and checks that `--root` is a directory.
2. `sources.load` resolves each name inside the root, reads each file once, and parses it under a deadline. Files are sorted by path in byte order.
3. `syntax.parse` decodes the bytes, builds the blocks and then the inlines of each paragraph and heading (4.10).
4. For each file the orchestrator starts a new deadline and runs every rule in identifier order, each through `Rule.check`.
5. It joins each finding to the catalogue and sorts by stage, line, column, rule and detail.
6. The verdict is built and rendered.

```mermaid
sequenceDiagram
    participant CLI as cli
    participant Src as sources
    participant Syn as syntax.parse
    participant Orch as orchestrator
    participant Rule as rule (each, in ID order)
    participant Cat as catalogue
    participant Ver as verdict
    CLI->>Src: load(root, files, deadline_factory)
    Src->>Syn: parse(bytes)
    Syn-->>Src: Parsed
    Src-->>CLI: sorted Source list
    CLI->>Orch: check(sources)
    loop each file
        loop each rule
            Orch->>Rule: check(source)
            alt not UTF-8, or nothing to check
                Rule-->>Orch: Outcome(applicable=False)
            else
                Rule-->>Orch: Outcome(applicable, findings)
                Orch->>Cat: reason, fix, principles, stage
            end
        end
        Orch->>Orch: sort the findings
    end
    Orch-->>CLI: FileResult for each file
    CLI->>Ver: build and render text or JSON
```

### 4.8 Separation of concerns

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue.
- **Order versus judgement.** Rules run in identifier order and findings are sorted. No rule affects another, and no rule skips a construct because another rule bans it (C15).
- **Applicability is explicit.** Not applicable cannot fail a file and is listed under `rulesNotApplicable`.
- **Faults are loud.** A rule that raises is exit 3, never a pass (Markdown decision 004).
- **Input is in one place.** Only `sources.py` and `catalogue.py` read files.
- **The parser knows no rules.** It reports what a file says.

### 4.9 Rule stages and report order

Stages decide order only. The stage of each rule is in `docs/rules-approved.json` and is copied unchanged into `data/rules.json` by `tools/import_family.py`. Stages differ inside a family, so they are listed by rule:

| Stage | Rules |
| --- | --- |
| 1. Input | FILE-001, FILE-002, FILE-004 |
| 2. Format | FILE-003, DIALECT-001, DIALECT-002, DIALECT-004, DIALECT-005 |
| 3. Structure | HEAD-001, HEAD-002, HEAD-003, HEAD-004, BODY-001, BODY-002 |
| 4. Constructs | DIALECT-003, BODY-003, BODY-004 |

### 4.10 The syntax module

```mermaid
flowchart TD
    Bytes[bytes] --> Decode["decode: UTF-8, byte order mark, CR LF to LF, first CR"]
    Decode -- not UTF-8 --> Out[Parsed with error encoding]
    Decode --> Blocks["blocks and containers: CommonMark 0.31.2 block structure"]
    Blocks --> Inlines["inlines: escapes, code spans, autolinks, raw HTML, links and images"]
    Inlines --> Out2[Parsed with a document]
```

`parse.parse` is the only entry point. It never raises for any bytes.

| State of the file | Document | What is judged |
| --- | --- | --- |
| UTF-8, with or without a byte order mark | yes | Every rule. The byte order mark is removed and reported by FILE-001 only. |
| Not UTF-8 | no | FILE-001 and FILE-002 only (A7, Markdown decision 005) |

The tree is plain frozen data classes. Blocks: `Heading` (level, form ATX or setext, text), `ThematicBreak`, `CodeBlock` (form fenced or indented, fence character, info string, content lines with the column each starts at), `HtmlBlock`, `LinkDefinition`, `Paragraph` (its lines with their start columns), `BlockQuote`, `List` (bullet character or ordered), `ListItem`. Inlines: `Text`, `CodeSpan`, `Autolink`, `HtmlInline`, `Link` and `Image` (inline or reference; an image keeps its alternative text as written). Every node has the line and column of its first character, as C3 and C4 define it.

Line structure: a CR directly before an LF is removed; a lone CR stays an ordinary character (Markdown decision 008). Reference links are resolved with ASCII-only label folding (Markdown decision 009). Emphasis is not resolved (Markdown decision 001). Nothing recurses over the depth of the input (Markdown decision 010).

### 4.11 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as NodeRule
    participant Src as source
    participant Shared as shared fact
    Orch->>Rule: check(source)
    Rule->>Src: parse error, document
    alt not UTF-8
        Rule-->>Orch: Outcome(applicable=False)
    else
        loop each node of the listed kinds, in document order
            Rule->>Shared: question (for example "what is this heading's parent?")
            Shared-->>Rule: answer
        end
        Rule-->>Orch: the combined Outcome
    end
```

A `NodeRule` is applicable when one of its node outcomes is. A file with no image gives BODY-003 nothing to check.

## 5. Reading a file

- **Lines** are counted by LF only, from 1 (C1).
- **Columns** count the code points of the decoded line, from 1. A tab is one column. A byte order mark is not counted (C2). Inline positions map back through each line's recorded start column.
- **Tabs** are expanded only where CommonMark decides structure (tab stops of four), never in the text a rule reports on.
- **A file named twice** is read and judged once.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix. The text form:

```text
README.md:3:1  MKD-DIALECT-003  (P2, P5)
  Found: an HTML comment
  Why: HTML is a second language inside the file, ...
  Fix: Write it in Markdown: ...
README.md: does not conform to the Markdown standard, version 1
markdowncheck 0.1.0; constitution 1; 16 of 16 rules checked
```

**No value is ever printed back.** A finding names a construct, never the text of the file: "a bare URL", not the URL; "a repeated sibling heading", not its text. The same holds for standard error. `tests/test_no_secret_in_output.py` plants a marker and requires that it appears in no output.

The JSON form has a `header` (`checker`, `checkerVersion`, `constitutionVersion`, `standard`, `standardVersion`, `rulesInStandard`, `rulesChecked`, `inputs`), a `files` list and the overall `result`. Each file has `path`, `result`, `rulesApplied`, `rulesNotApplicable` and `findings`; it has no `profile` (Markdown decision 002). Each finding has `rule`, `principles`, `location` (`line`, `column`), `detail`, `reason`, `fix` and `result`. The wording is "conforms to the Markdown standard, version 1", never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
| --- | --- |
| The bytes are not UTF-8. | FILE-001 at 1:1, FILE-002 judged on the bytes, no other rule. Exit 1. |
| A byte order mark, or a CR. | FILE-001 or FILE-002, exit 1. Every other rule judges the file as if the mark were absent and each CR LF were LF. |
| An empty file, or one of blank lines only. | HEAD-001 fails at 1:1 (C11); FILE-004 passes an empty file. Exit 1. |
| An argument is wrong, `--root` is not a directory, a file is outside the root, missing, not a file or unreadable, or `explain` names no rule. | No verdict. Exit 2, with a message on standard error. |
| A rule raises or answers wrongly, the rule data is not valid, or the five-second limit is reached. | No verdict. Exit 3. |

## 8. Determinism

The same standard, input and checker version give byte-identical output on Python 3.12, 3.13 and 3.14, on Ubuntu and macOS.

1. **No Unicode data.** No rule and no part of the parser asks the interpreter for Unicode data (A5, Markdown decision 001). The banned string methods and imports are listed in 4.5 and enforced by the architecture test. Lines are split on `"\n"` only, never with `splitlines`, which also splits on form feeds and Unicode separators.
2. **ASCII-only patterns.** `re` is used only in `syntax/`, always with `re.ASCII`.
3. **No emphasis, ASCII label folding.** The two places where CommonMark needs Unicode data are left out or narrowed (Markdown decisions 001, 009).
4. **Fixed order.** Files by path in byte order, rules by identifier, findings by stage, line, column, rule and detail.
5. **No environment.** No environment variable, locale, time zone, hostname, current directory or network affects the output. The only clock is the five-second limit. Paths are relative to the root, with `/`.
6. **Proved in CI.** The `compare` job of `markdown-test.yml` requires the corpus verdict to be the same bytes in all six cells.

## 8a. Hostile and large input

| Threat | Defence | Proved by |
| --- | --- | --- |
| The file is rendered, run or evaluated. | Nothing is executed or rendered; the parser reads text. | `tests/test_architecture.py`, `tests/test_safety.py` |
| A link, image or include points elsewhere. | Only the named files are read; no link or image path is opened, no URL fetched. | `tests/test_safety.py` |
| A comment that switches a rule off, such as `<!-- markdownlint-disable -->`. | DIALECT-003 reports it; nothing honours it (F5). | `tests/test_safety.py` |
| Very deep nesting of block quotes, lists or brackets. | Explicit stacks, no recursion over depth (Markdown decision 010). | `tests/test_limits.py` |
| Many unclosed brackets or backticks (CommonMark's pathological cases). | The algorithms of the specification; the five-second limit gives exit 3. | `tests/test_limits.py`, with a clock the test controls |
| Bytes that are not text. | A byte order mark, a CR, a null byte and invalid UTF-8 are findings or plain characters, never crashes. | `tests/test_encoding.py` |
| A secret printed back. | A finding names things and never quotes the file. | `tests/test_no_secret_in_output.py` |
| A rule with a defect. | Exit 3, never a pass. | `tests/test_orchestrator.py` |
| Output that differs by machine. | Section 8. | `tests/test_determinism.py`, the CI `compare` job |

Not defended: a very large file that fits in the time limit but uses a lot of memory, as for every flavour.

## 9. Build and delivery

- **Single file.** `make py-build` (`tools/build_zipapp.py`) builds `dist/markdowncheck.pyz` and its SHA-256. The same source gives the same bytes. It needs Python 3.12 or later and nothing else (AC15, AC17).
- **Release tools.** `tools/bump_version.py`, `release.py`, `release_pack.py`, `release_check.py` and `release_text.py`, copied from Python by `new_flavour` and finished by the release engineer; `tools/test_drift.py` compares them with the Python copy by function names. `markdown-release.yml` rebuilds on a `markdown-v*.*.*` tag and compares the checksum. No release is planned: a release is a separate request from Jon.
- **CI.** `markdown-test.yml` runs the tests on Ubuntu and macOS with Python 3.12, 3.13 and 3.14, compares the six corpus verdicts, and runs the built file alone on a fresh runner.
- **Oracle.** `make py-reference` compares the parser with cmark 0.31.2 (Markdown decision 007). It runs by hand and in `make py-release`, not in CI.
- **Plugin.** `make plugin-build` builds `markdown-standard`: the skills `markdown-standard` and `markdown-check`, an optional hook switched on by `MARKDOWNCHECK_HOOK=1`, and a wrapper `bin/check.py` that verifies the checker against its checksum and passes its output on unchanged, finding `python3.12`, `python3.13` or `python3.14` as Python's wrapper does. The plugin adds no rules (AC16).
- **The `.md` suffix.** Samples, comfort files and corpus files end in `.md`, and so do documents. No `.md` file other than a sample may be placed under `testdata/golden/`, `testdata/comfort/` or `corpus/`; records there are `.json` (`corpus/intent.json`, `corpus/expected.json`, `bytes.json`). The plugin copies only `testdata/comfort/*.md` as its references.
- **Line endings in git.** `markdown/.gitattributes` marks `testdata/**` and `corpus/**` as `-text`, so git never changes a CR or trailing white space in a sample.

## 10. The checker and its own standard

AC14 is not applicable: the Markdown standard judges Markdown, and the checker is Python. The flavour's own documents (`README.md`, `CHANGELOG.md`, `docs/`) are not held to it in version 1; most would fail DIALECT-005, as the standard's decisions note. The checker's Python meets the Python standard by the repository's rule, checked once at acceptance and not by a test in the suite (Markdown decision 012).

## 11. Decisions that this design depends on

| Point | State | Where |
| --- | --- | --- |
| The rules, A1 to A10, B1 to B13, C1 to C15 | Approved by Jon, 17 December 2026 | `markdown-standard.md`, `markdown-standard-decisions.md` |
| The PRD | Not amended; the build rests on the draft | A2, `markdown-prd-amendment-draft.md` |
| Own parser, no Unicode data | Proposed | Markdown decision 001 |
| One kind, no `profile` in the verdict | Proposed (A4 by Jon) | Markdown decision 002 |
| Rule bases | Proposed | Markdown decision 003 |
| A rule that raises | Proposed | Markdown decision 004 |
| A file that is not UTF-8 | Proposed (A7 by Jon) | Markdown decision 005 |
| Python 3.12 | Proposed (A3 by Jon) | Markdown decision 006 |
| cmark oracle, by hand and in the release gate | Proposed (A8 by Jon) | Markdown decision 007 |
| CR and line structure | Proposed | Markdown decision 008 |
| Reference link labels | Proposed | Markdown decision 009 |
| No nesting limit | Proposed | Markdown decision 010 |
| Byte-exact samples | Proposed | Markdown decision 011 |
| Own Python and the Python standard | Proposed | Markdown decision 012 |

## 12. Status

Nothing is built. The skeleton has not been created. The delivery plan is [markdown-checker-delivery-plan.md](markdown-checker-delivery-plan.md).

## References

- Standard: [markdown-standard.md](../markdown-standard.md), [rules-approved.json](../rules-approved.json)
- Standard decisions: [markdown-standard-decisions.md](markdown-standard-decisions.md)
- Flavour decisions: `markdown/docs/decisions/`
- Test strategy: [markdown-checker-test-strategy.md](markdown-checker-test-strategy.md)
- Corpus plan: [markdown-checker-corpus-plan.md](markdown-checker-corpus-plan.md)
- Delivery plan: [markdown-checker-delivery-plan.md](markdown-checker-delivery-plan.md)
- Python design: `python/docs/design/python-checker-solution-design.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`; constitution: `docs/deterministic-standards-constitution.md`
