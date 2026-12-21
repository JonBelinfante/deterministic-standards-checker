# Python checker: solution design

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
  - [4.6 Public names](#46-public-names)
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
- [10. The checker meets its own standard](#10-the-checker-meets-its-own-standard)
- [11. Decisions that this design depends on](#11-decisions-that-this-design-depends-on)
- [12. Status](#12-status)
- [References](#references)

<!-- tocstop -->

Version 2.0, 5 December 2026. This describes the checker as built. It replaces version 1.0 of 30 November 2026, which was written before any code. The standard it rests on is version 2. Owner and approver: Jon Belinfante.

The rules are in [python-standard.md](../python-standard.md) (version 2, 189 rules in 23 families). The checker follows the pattern of the Bash, Compose and Dockerfile checkers, and it shares no code with them (Python decision 004). It rests on the Product Requirements Document (PRD) in `docs/prd-deterministic-standards-checker.md`, version 1.7, and on the constitution in `docs/deterministic-standards-constitution.md`.

## 1. Goal

A deterministic checker judges whether a Python file is written to a house standard. The aim is code that is typed, documented, small in its parts, explicit about its names and imports, and safe in its calls. The checker never imports, runs or evaluates the file. It never judges whether the code works (PRD section 6).

## 2. Decisions taken

| Decision | Detail |
| --- | --- |
| The standard | 189 rules in 23 families. The design decisions behind them are in `python/docs/design/python-standard-decisions.md`. |
| Python 3.12 or later | The checker runs on Python 3.12 or later and judges Python 3.12. The other three checkers stay at 3.9. Python decision 001. |
| Independent of the other flavours | Its own copy of every module. It never imports `bashcheck`, `composecheck` or `dockerfilecheck`. The coverage tool is the one shared tool, vendored in `vendor/` (Repository decision 004); it is not part of the checker. |
| No configuration | No configuration file and no thresholds. A rule that is wrong is fixed by a new release (PRD section 12). |
| One file at a time | The caller names each file. The checker never guesses the kind of file. It does not open imported modules, test fixtures or any other file (PRD section 6). |
| The file declares its profile | A comment on line 1, or line 2 after a shebang, `# python-kind: script`, `library` or `test`, states the profile (STRUCT-009, PRD requirement F7). Python decision 003. |
| Standard library only | The checker parses with `ast` and `tokenize`, wrapped in its own modules. It uses no third-party package. |
| Every rule runs on every file | The caller cannot select, skip or add rules. A rule with nothing to check, or outside the file's profile, is not applicable and cannot fail the file. |
| Pass or fail only | No warning tier. A file that does not parse fails STRUCT-001. |
| Regular expression validity | RE-004 calls `re.compile` on a string literal. A pattern is data, not code. Python decision 002. |
| Same exit codes | 0 conforms. 1 does not conform. 2 is a usage or input error. 3 means the checker did not run, so there is no verdict. |
| Checker meets its own standard | Acceptance criterion AC14 applies to this flavour (section 10). |
| Names | Package `pythoncheck`, rule prefix `PYT-`, release tag `python-vX.Y.Z`, Claude plugin `python-standard` (Repository decision 006). |

## 3. Scope (version 1)

In scope: one Python file per judgement, and the 189 rules. Output comes as text and as JavaScript Object Notation (JSON). The commands are `check`, `rules`, `explain` and `version`, as in the other flavours.

Out of scope:
- Running, importing or building anything.
- Any other file, including imported modules, configuration files and test data.
- Notebooks, stub files (`.pyi`) and Python older than 3.12.
- Judging correctness, performance or security outcomes.
- The optional trail (requirement F11), which is later, as for Dockerfile.

## 4. Modular design and interfaces

The module design keeps that of the other checkers. It applies the SOLID principles: single responsibility, open and closed, Liskov substitution, interface segregation and dependency inversion. Each module has one job. The layers form a one-way staircase, which `tests/test_architecture.py` enforces.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
| --- | --- | --- | --- |
| Syntax | `syntax/` (`decode`, `kind`, `tokens`, `newer`, `tree`, `errors`, `parse`) | Turn bytes into a profile, a token list and a syntax tree, or into one named error | Know any rule, or run, import or evaluate anything |
| Source | `sources.py` | Hold one file's path, bytes and parse result. It reads the input files. | Judge anything |
| Shared facts | 4.5 | Answer one question each | Judge anything |
| Rule | `rules/<family>.py`, or `rules/<family>_<topic>.py` where a family is split | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Registry | `rules/registry.py` | List the rule classes | Hold any rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, reason, fix, principles, stage and profiles, read from `data/rules.json` | Run anything |
| House lists | `standard.py` | Hold the numbers and lists that the rule texts quote | Judge anything |
| Deadline | `deadline.py` | The per-file five-second limit. It is the only clock. | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue and order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Exit codes | `exits.py` | The four exit codes and the error that means "did not run" | Anything else |
| Command-line interface (CLI) | `cli.py`, `__main__.py` | Arguments, output and exit codes. It is the composition root that builds the objects above. | Judge anything |
| Version | `version.py` | The version of the checker | Anything else |

The families that are split into more than one module:

| Family | Modules |
| --- | --- |
| STRUCT | `structure`, `toplevel` |
| LAY | `layout_bytes`, `layout_lines`, `layout_style` |
| NAME | `naming`, `naming_files`, `naming_members` |
| TYPE | `annotations`, `annotation_forms` |

A test compares the numbers and lists of `standard.py` with the standard, so the two cannot drift apart.

### 4.2 The rule interface

Every rule is a class with a `rule_id`, a `profiles` attribute and one hook. The base class owns `check`, which is final, so a rule cannot override it. `check` returns "not applicable" for a file of another profile, and for a file that does not parse unless the rule sets `judges_unparsed` (only STRUCT-001 does). It then calls `check_source`.

| Base | A rule writes | The base supplies |
| --- | --- | --- |
| `Rule` | `check_source(source) -> Outcome` | The two guards of `check`. For rules about the bytes, the text, the file name or the declaration. |
| `TokenRule` | `check_tokens(found, source) -> Outcome` | Not applicable when the file has no tokens: not valid UTF-8, or a newer form. For layout and comment rules. |
| `TreeRule` | `check_tree(tree, source) -> Outcome` | Not applicable when the file has no tree. For whole-file rules. |
| `NodeRule` | `check_node(node, parents, source) -> Outcome` | `TreeRule`'s guard and the walk over the nodes of the types in `node_types`. |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. A rule never sees another rule, the catalogue, the clock or the environment. A file with no valid declaration is judged only by the rules for all profiles. `rules/base.py` also gives the helpers that rules share: `at_node`, `at_token`, `find`, `report`, `combine` and `walk`.

### 4.3 Class shape

```mermaid
classDiagram
    class Rule { +rule_id +profiles +judges_unparsed +check(source) Outcome +check_source(source) Outcome }
    class TokenRule { +check_tokens(found, source) Outcome }
    class TreeRule { +check_tree(tree, source) Outcome }
    class NodeRule { +node_types +check_node(node, parents, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Source { +path +data +parsed +text +lines +profile }
    class Parsed { +decoded +profile +tokens +newer +tree +error +module }
    class Orchestrator { +check(sources) FileResults +check_file(source) FileResult }
    class FileResult { +path +profile +reports +applied +not_applicable }
    class Report { +rule +principles +line +column +detail +reason +fix }
    class Catalogue { +rule(id) RuleInfo +has(id) }
    Rule <|-- TokenRule
    Rule <|-- TreeRule
    TreeRule <|-- NodeRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Rule ..> Source : reads
    Source o-- Parsed
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator ..> FileResult : returns
    FileResult o-- Report
```

Of the 189 rules, 157 are `TreeRule`, 16 are `Rule`, 9 are `TokenRule` and 7 are `NodeRule`. `FileResult` and `Report` are in `verdict.py`.

### 4.4 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A rule is one class.
- **Open and closed.** A new rule is a new class in its family module, a line in the registry and an entry in `data/rules.json`. Existing rules do not change.
- **Liskov substitution.** Every base keeps the `check` contract (4.2), so the orchestrator treats all rules alike. It refuses an answer that is not an `Outcome`, or one with findings that says it is not applicable.
- **Interface segregation.** A `NodeRule` gets one node, its parents and the source, not the whole checker. The syntax module takes bytes and returns a result. It knows nothing of rules.
- **Dependency inversion.** The orchestrator takes the catalogue, the list of rules and a deadline factory as arguments. The CLI builds them, and the tests give their own.

### 4.5 Shared facts, and the layering

Several families ask the same question. Each answer is computed in one module that judges nothing.

| Module | The question it answers |
| --- | --- |
| `names` | Which case style is a name in? Is it a builtin, a dunder, private or mangled? |
| `nodes` | What do the syntax nodes say, for example the name of a call? |
| `imports` | Which group does an import belong to, and how does it sort? |
| `publicity` | Is a function, method or class public (4.6)? |
| `complexity` | What are a function's complexity, length, nesting, returns and parameters? |
| `scopes`, with `scope_model`, `scope_builder`, `scope_resolve` | Which names does each scope bind, read and leave unused? The checker walks the tree itself and never uses `symtable` (section 8). |
| `entrypoint` | What is the entry point of the file: `main()`, the guard and the exits? |
| `sensitive` | Is a name sensitive, by whole `_`-separated parts? |
| `literals` | What do the literals of a file hold, for example a line that is only a Uniform Resource Locator (URL)? |
| `regex` | Does a literal pattern compile? Does it have a catastrophic shape? It is the only module that imports `re`. |

The layering, from the bottom up:

1. **Foundation:** `syntax/`, `standard`, `exits` and `version`. They import nothing of the checker outside their own package.
2. **Input:** `sources`, `catalogue` and `deadline`.
3. **Shared facts:** the modules in the table above. They import `standard` and each other only.
4. **Rule base and rules:** `rules/base`, the rule modules and `rules/registry`. A rule module imports `rules/base`, `sources`, `standard`, the syntax errors and the facts, never another rule module.
5. **Run:** `verdict` and `orchestrator`.
6. **Interface:** `cli` and `__main__`. This is the only composition root.

`tests/test_architecture.py` holds this as an explicit table of allowed checker imports and allowed standard-library imports, and fails on any other import and on any module that is not in the table. It also fails on the calls `eval`, `exec`, `compile`, `__import__`, `float`, `globals`, `locals`, `vars`, `breakpoint` and `input`, on the attributes `system`, `popen`, `environ`, `getenv`, `literal_eval` and `gethostname`, and on a file read or write outside `sources` and `catalogue`.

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
    facts["Shared facts"]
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
    registry --> family
    orchestrator --> base
    orchestrator --> input
    orchestrator --> verdict
    orchestrator --> foundation
    verdict --> catalogue
    verdict --> foundation
    family --> input
    family --> foundation
    cli --> orchestrator
    cli --> registry
    cli --> verdict
    cli --> input
    cli --> foundation
```

### 4.6 Public names

A function, method or class is public when its name does not start with `_` and it is not nested in a function. A method is public when its class is public and its own name does not start with `_`, other than `__init__`. The `publicity` module is the one place that decides this, so TYPE and DOC cannot disagree.

### 4.7 How the components interact for one run

1. The CLI loads the catalogue and the registry, and checks that `--root` is a directory.
2. `sources.load` resolves each name inside the root, reads each file once and parses it, each under a deadline, and sorts the files by path in byte order.
3. `syntax.parse` decodes the bytes, reads the profile declaration, splits the tokens, looks for the three forms newer than 3.12, applies the checker's limits and builds the tree (4.10).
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
            alt another profile, does not parse, or nothing to check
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

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue, joined by the orchestrator.
- **Order versus judgement.** Rules run in identifier order and findings are sorted. No rule affects another rule's result.
- **Applicability is explicit.** `Outcome(applicable=False)` means nothing to check, or another profile. It cannot fail a file, and the verdict lists it under `rulesNotApplicable`.
- **Faults are loud.** An exception inside a rule becomes exit 3, never a pass.
- **The orchestrator is small.** It holds no rule logic and does no input or output.
- **Input is in one place.** Only `sources.py` and `catalogue.py` read files.
- **The syntax module knows no rules.** It reports what a file says. What it should say is the rules' business.

### 4.9 Rule stages and report order

Findings are reported in four fixed stages, then by line, column and rule. The stage of each rule is held in `data/rules.json`. Stages decide order only, never whether a rule runs.

| Stage | Rules | Families |
| --- | --- | --- |
| 1. Input | 7 | STRUCT-001, STRUCT-002, STRUCT-009, LAY-001 to LAY-004 |
| 2. Format | 19 | HDR, the rest of LAY, CMT, NAME-009 |
| 3. Structure | 56 | the rest of STRUCT and NAME, IMP, TYPE, DOC, CLS, DATA |
| 4. Constructs | 107 | FUNC, FLOW, IDIOM, NUM, RE, ERR, LOG, DYN, IO, SEC, SCOPE, PERF, TEST |

### 4.10 The syntax module

```mermaid
flowchart TD
    Bytes[bytes] --> Decode[decode: UTF-8, byte-order mark, carriage returns, null bytes]
    Decode -- not UTF-8 --> Out[Parsed]
    Decode --> Kind[kind: the python-kind declaration]
    Kind -- null byte --> Out
    Kind --> Tokens[tokens: the token list, with character columns]
    Tokens --> Newer[newer: the three forms newer than 3.12]
    Newer -- a newer form --> Out
    Newer --> Limits[tree: the limits of the checker]
    Limits -- over a limit --> Out
    Limits --> Tree[tree: ast.parse with warnings discarded]
    Tree --> Out
```

`parse.parse` is the only entry point. It raises for no input.

| State of the file | Tokens | Tree | What is judged |
| --- | --- | --- | --- |
| Parses | yes | yes | Every rule of the profile |
| Not valid UTF-8 | no | no | The rules that need neither: the encoding, line-ending and file-name rules, and STRUCT-009. The declaration is not read, so STRUCT-009 reports it as absent. |
| A form newer than 3.12 | no | no | STRUCT-002 and the other rules that need neither tokens nor tree |
| Does not parse (syntax, a null byte or a limit) | not used | no | STRUCT-001 only |

A byte-order mark and carriage returns are reported (LAY-001, LAY-002) and removed from the text, so one fault does not hide others.

### 4.11 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as NodeRule
    participant Src as source
    participant Shared as shared fact
    Orch->>Rule: check(source)
    Rule->>Src: profile, parse error, tree
    alt another profile, a parse error or no tree
        Rule-->>Orch: Outcome(applicable=False)
    else
        loop each node of the listed types
            Rule->>Shared: question (for example "is this public?")
            Shared-->>Rule: answer
        end
        Rule-->>Orch: the combined Outcome
    end
```

The guards live in the base classes, so a rule author cannot forget them. A `NodeRule` is applicable when one of its node outcomes is. A file with no `try` statement gives ERR-006 nothing to check.

## 5. Reading a file

- **Columns.** The tree gives columns as byte offsets. `base.at_node` turns them into character columns, and `syntax.tokens` gives character columns, so every finding carries a character column, counted from 1.
- **Warnings.** The standard library may warn while it parses, for example about an invalid escape sequence. The checker discards every warning, so standard error is the same on every interpreter. RE-002 judges raw strings itself.
- **Limits.** The checker applies its own limits to the tokens before it parses: 100 brackets deep, 50 indents deep, 5,000 tokens in a logical line, 1,000 `elif` clauses and 4,000 digits in an integer (Python decision 005).
- **A file named twice** is read and judged once.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix from the catalogue. The text form:

```text
util.py:7:1  PYT-DOC-001  (P3)
  Found: a public name with no docstring
  Why: A public name is used by others, who need to know what it does without reading its body.
  Fix: Add a docstring.
util.py: does not conform to the Python standard, version 2
pythoncheck 1.0.0; constitution 1; 189 of 189 rules checked
```

**No value is ever printed back.** The verdict goes to terminals, continuous integration (CI) logs, the plugin hook and stored JSON. A finding names things and never quotes the text of a value. The same holds for standard error and the exit 2 and 3 messages. `tests/test_no_secret_in_output.py` plants a marker and requires that it appears in no output.

The JSON form has a `header` (`checker`, `checkerVersion`, `constitutionVersion`, `standard`, `standardVersion`, `rulesInStandard`, `rulesChecked`, `inputs`), a `files` list and the overall `result`. Each file has `path`, `profile`, `result`, `rulesApplied`, `rulesNotApplicable` and `findings`. Each finding has `rule`, `principles`, `location` (`line`, `column`), `detail`, `reason`, `fix` and `result`. The overall wording is "conforms to the Python standard, version 2", and never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
| --- | --- |
| The file is not valid Python 3.12 syntax. | It fails STRUCT-001 at line 1, column 1, with exit 1, because the position of a syntax error differs between Python versions (Python decision 005). No other rule is judged. |
| The file holds a null byte or passes a limit of the checker. | It fails STRUCT-001 at that place, with exit 1. No other rule is judged. |
| The file uses a form newer than 3.12. | It fails STRUCT-002 on every interpreter, with exit 1. The token and tree rules are not applicable. |
| The bytes are not UTF-8, or have a byte-order mark or carriage returns. | It fails LAY-001 or LAY-002, with exit 1. |
| There is no valid `# python-kind:` declaration. | It fails STRUCT-009, with exit 1. Only the rules for all profiles are judged. |
| An argument is wrong, `--root` is not a directory, a file is outside the root, missing, not a file or unreadable (including a name the system refuses), or `explain` names no rule. | No verdict. Exit 2, with a message on standard error. |
| A rule raises or answers wrongly, the rule data is not valid, or the five-second limit is reached. | No verdict. Exit 3, with the reason on standard error. |

## 8. Determinism

The same standard, input and checker version give byte-identical output on Python 3.12, 3.13 and 3.14, on Ubuntu and macOS. This is the hardest requirement for a Python checker, because it parses with the interpreter that runs it. These measures hold it.

1. **One list of newer forms.** Python 3.14 accepts three forms that 3.12 rejects: type-parameter defaults, template strings and `except A, B:` without parentheses. `syntax.newer` finds all three from the tokens, before the parser runs. Such a file fails STRUCT-002 on every interpreter, and no rule reads its tokens, which differ between versions. Each new Python release is checked for new grammar, and the list grows in a later checker release.
2. **Own limits and fixed positions.** The checker's limits lie below those of every supported interpreter, and a syntax error is reported at line 1, column 1 (section 5, section 7).
3. **No `symtable`.** In Python 3.14 an annotation has its own scope, so the scope facts walk the tree themselves, with one rule for all interpreters.
4. **Pinned lists.** The standard-library module names, the builtin names and the confusable characters are fixed in `standard.py` (Python decision 006).
5. **Regular expressions.** `regex.compiles` treats `\z` as not compiling, and refuses a pattern that nests parentheses more than 100 deep, because versions differ on both.
6. **Fixed order.** Files are sorted by path in byte order, rules by identifier and findings by stage, line, column, rule and detail.
7. **No environment.** No environment variable, locale, time zone, hostname, current directory or network affects the output. The only clock is the five-second limit. Paths in the output are relative to the declared root, with `/` separators.

## 8a. Hostile and large input

The checker reads files it did not write.

| Threat | Defence | Proved by |
| --- | --- | --- |
| The file is imported, run or evaluated. | Nothing is executed. The checker uses `ast.parse` and `tokenize`, which read text. | `tests/test_architecture.py`, `tests/test_safety.py` |
| The file contains a statement with a side effect. | The statement is read as a tree and never run. No file is created, changed or deleted, and there is no network use. | `tests/test_safety.py` |
| A literal regular expression is hostile. | `re.compile` only compiles. It never matches. RE-006 reports the catastrophic shapes. | `tests/test_safety.py` |
| The file names a path or imports a module. | Only the named files are read. An import is not followed. | `tests/test_safety.py` |
| Very deep nesting or a very large integer. | The checker's limits give STRUCT-001. A recursion or memory error of the parser gives STRUCT-001 too. | `tests/test_limits.py` |
| A very large file. | Each file may take five seconds, then exit 3. | `tests/test_limits.py`, with a clock the test controls; `tests/test_deadline.py` |
| Bytes that are not text. | A byte-order mark, a carriage return, a null byte and invalid UTF-8 are findings, not crashes. | `tests/test_encoding.py` |
| A comment that tries to switch a rule off. | HDR-005 reports it. It is never honoured. | `tests/test_safety.py` |
| A secret printed back. | A finding names things and never quotes a value. | `tests/test_no_secret_in_output.py` |
| Bidirectional-override or confusable characters. | LAY-007 and LAY-008 report them, and the finding does not print the character. | `tests/test_rules_layout_lines.py` |
| A rule with a defect. | A rule that raises is exit 3, never a pass. | `tests/test_orchestrator.py` |
| Output that differs by machine. | Section 8. | `tests/test_determinism.py`, and the `compare` job of `python-test.yml` |

The checker does not defend against two things. The first is a file that is valid but wrong for its application, which is outside scope. The second is a very large file that fits in the time limit but uses a lot of memory.

## 9. Build and delivery

- **Single file.** `make py-build` (`tools/build_zipapp.py`) builds `dist/pythoncheck.pyz` and its checksum. The same source gives the same bytes. Its only requirement on the target machine is Python 3.12 or later (AC15).
- **Release.** `tools/bump_version.py`, `release.py`, `release_pack.py` and `release_check.py` are the Python copy of the release tools. `python-release.yml` rebuilds on a `python-v*.*.*` tag and compares the checksum. See [releasing.md](../releasing.md).
- **CI.** `python-test.yml` runs the tests on Ubuntu and macOS with Python 3.12, 3.13 and 3.14, compares the six verdicts on the corpus, and runs the built file alone on a fresh runner.
- **Plugin.** `make plugin-build` builds the Claude plugin `python-standard`: two skills, an optional hook (`PYTHONCHECK_HOOK=1`) and a wrapper, `bin/check.py`, that verifies the checker against its checksum and a digest written at build time and passes its output on unchanged. The wrapper gives up after 120 seconds and exits 3. It starts on Python 3.9 or later; where that is older than 3.12 it runs the checker with `python3.12`, `python3.13` or `python3.14` from PATH, and with none it exits 3. The plugin adds no rules (AC16).

## 10. The checker meets its own standard

Acceptance criterion AC14 says a checker passes its own standard where the standard applies to its implementation language. It applies here.

- The package modules are libraries, the tools are scripts or libraries, and the tests are tests, each declared in its header.
- `tests/test_own_standard.py` runs every rule on the package, the tools and the tests and compares the findings with `testdata/own_standard_baseline.json`, which is empty.
- Where a rule makes the checker's own code awkward, the answer is a change to the rule, through Jon, and never a suppression (PRD requirement F5). RE-001, RE-003, SEC-011 and DOC-001 were amended this way (standard version 2).

## 11. Decisions that this design depends on

| Point | State | Where |
| --- | --- | --- |
| The rules | Version 1 approved by Jon on 30 November 2026, version 2 on 7 December 2026 (the standard's version history). | `python-standard.md`, Repository decision 006 |
| The 3.12 floor | Agreed by Jon on 29 November 2026. | Python decision 001 |
| `re.compile` on a literal | Agreed by Jon on 29 November 2026. | Python decision 002 |
| The file declares its profile | Agreed by Jon on 29 November 2026, amended on 30 November 2026. | Python decision 003 |
| Independent, no configuration, standard library only | Agreed by Jon on 30 November 2026. | Python decision 004 |
| Newer forms, the own scope walk, limits and error positions | Agreed by Jon on 30 November 2026. | Python decision 005 |
| The pinned lists | Agreed by Jon on 30 November 2026. | Python decision 006 |
| No run-log rule for scripts in version 1 | Agreed by Jon on 30 November 2026. | Python decision 007 |

## 12. Status

Built and released as 1.0.0 (`python-v1.0.0`, 7 December 2026): every module above and all 189 rules, the single file, the release tools, the workflows and the plugin. Still to do, in [the delivery plan](python-checker-delivery-plan.md): validation on real public files (D-2).

## References

- Standard: [python-standard.md](../python-standard.md)
- Decisions: `python/docs/decisions/` and [python-standard-decisions.md](python-standard-decisions.md)
- Proxy rule test: [python-standard-proxy-test.md](python-standard-proxy-test.md)
- Test strategy: [python-checker-test-strategy.md](python-checker-test-strategy.md)
- Bash design: `bash/docs/design/bash-checker-solution-design.md`
- Compose design: `docker-compose/docs/design/compose-checker-solution-design.md`
- Dockerfile design: `docker/docs/design/dockerfile-checker-solution-design.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
- Constitution: `docs/deterministic-standards-constitution.md`
