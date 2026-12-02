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
  - [4.7 How the components interact for one file](#47-how-the-components-interact-for-one-file)
  - [4.8 Separation of concerns](#48-separation-of-concerns)
  - [4.9 Rule stages and report order](#49-rule-stages-and-report-order)
  - [4.10 The syntax module's components](#410-the-syntax-modules-components)
  - [4.11 Workflow of a rule against the tree](#411-workflow-of-a-rule-against-the-tree)
- [5. The flow for one file](#5-the-flow-for-one-file)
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

Version 1.0, 30 November 2026, committed at Jon's request. This is the design stage: no checker code exists. The standard it rests on is version 1, approved on 30 November 2026. Owner and approver: Jon Belinfante.

The rules are in [python-standard.md](../python-standard.md) (version 1, 189 rules in 23 families). This document says how the checker will be built. It follows the pattern of the Bash, Compose and Dockerfile checkers, and it shares no code with them (as in Compose decision 001 and Dockerfile decision 003). It rests on the Product Requirements Document (PRD) in `docs/prd-deterministic-standards-checker.md`, version 1.7, and on the constitution in `docs/deterministic-standards-constitution.md`.

## 1. Goal

A deterministic checker judges whether a Python file is written to a house standard. The aim is code that is typed, documented, small in its parts, explicit about its names and imports, and safe in its calls. The checker never imports, runs or evaluates the file. It never judges whether the code works (PRD section 6).

## 2. Decisions taken

| Decision | Detail |
|---|---|
| The standard | 189 rules in 23 families. The design decisions behind them are in `python/docs/design/python-standard-decisions.md`. |
| Python 3.12 or later | The checker runs on Python 3.12 or later and judges Python 3.12. The other three checkers stay at 3.9. Python decision 001. |
| Independent of the other flavours | Its own copy of every module. It never imports `bashcheck`, `composecheck` or `dockerfilecheck`. Only the specification is shared. |
| No configuration | No `--config` and no thresholds. A rule that is wrong is fixed by a new release (PRD section 12). |
| One file at a time | The caller names each file. The checker never guesses the kind of file. It does not open imported modules, test fixtures or any other file (PRD section 6). |
| The file declares its profile | A first-line comment, `# python-kind: script`, `library` or `test`, states the profile (STRUCT-009, PRD requirement F7). Python decision 003. |
| Own wrapper around the standard library | The checker parses with the standard library modules `ast` and `tokenize`, and wraps them in its own modules. It uses no third-party package. |
| Every rule runs on every file | The caller cannot select, skip or add rules. A rule with nothing to check, or outside the file's profile, is not applicable and cannot fail the file. |
| Pass or fail only | No warning tier. A file that does not parse fails STRUCT-001. |
| Regular expression validity | RE-004 calls `re.compile` on a string literal. A pattern is data, not code. Python decision 002. |
| Same exit codes | 0 conforms. 1 does not conform. 2 is a usage or input error. 3 means the checker did not run, because of an internal error or the five-second limit. |
| Checker meets its own standard | Acceptance criterion AC14 applies to this flavour, because the checker is written in Python. See section 10. |
| Names | Package `pythoncheck`, rule prefix `PYT-`, release tag `python-vX.Y.Z`, Claude plugin `python-standard`. These follow the pattern of the other flavours. Agreed by Jon on 30 November 2026. |

## 3. Scope (version 1)

In scope: one Python file per judgement, and the 189 rules. Output comes as text and as JavaScript Object Notation (JSON). The commands are `check`, `rules`, `explain` and `version`, as in the other flavours.

Out of scope:
- Running, importing or building anything.
- Any other file, including imported modules, configuration files and test data.
- Notebooks, stub files (`.pyi`) and Python older than 3.12.
- Judging correctness, performance or security outcomes.
- The optional trail (requirement F11), which is later, as for Dockerfile.

## 4. Modular design and interfaces

The module design keeps that of the other checkers. It applies the SOLID principles: single responsibility, open and closed, Liskov substitution, interface segregation and dependency inversion. Each module has one job. The layers form a one-way staircase, which `tests/test_architecture.py` will enforce.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
|---|---|---|---|
| Syntax | `syntax/` (`decode`, `kind`, `newer`, `tokens`, `tree`, `errors`, `parse`) | Turn bytes into a profile, a token list and a syntax tree, or into one named error | Know the standard, or run, import or evaluate anything |
| Source | `sources.py` | Hold one file's bytes, text, lines, profile, tokens and tree. It is the only module that reads input files. | Judge anything |
| Shared facts | `names.py`, `imports.py`, `publicity.py`, `complexity.py`, `scopes.py`, `sensitive.py`, `literals.py`, `regex.py`, `standard.py` | Answer one question each (4.5) | Judge anything |
| Rule | `rules/<family>.py` | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Registry | `rules/registry.py` | List the rule classes | Hold any rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, reason, fix, principles, stage and profiles, read from `rules.json` | Run anything |
| Deadline | `deadline.py` | The per-file five-second limit. It is the only clock. | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue and order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Command-line interface (CLI) | `cli.py`, `__main__.py` | Arguments, output and exit codes. It is the composition root that builds the objects above. | Anything else |

`standard.py` holds the numbers and lists that the rule texts quote: the thresholds, the sensitive words, the banned modules and the shell-call names. A test fails if a list and its rule text disagree.

### 4.2 The rule interface

Every rule is a class with an `id`, a `profiles` attribute and one hook. The base class owns `check`, so a rule cannot override it.

| Base | A rule writes | The base supplies |
|---|---|---|
| `Rule` | `check_source(source) -> Outcome` | The profile guard. For the byte rules (LAY-001 to LAY-004). |
| `TokenRule` | `check_tokens(tokens, source) -> Outcome` | The profile guard and the parse guard. For layout and comment rules. |
| `TreeRule` | `check_tree(tree, source) -> Outcome` | The profile guard and the parse guard: not applicable when the file does not parse. For whole-file rules. |
| `NodeRule` | `check_node(node, parents, source) -> Outcome` | `TreeRule`'s guards and the walk over the nodes of the listed types. For most construct rules. |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. A rule never sees another rule, the catalogue, the clock or the environment. The profile guard turns a mismatch between the file's profile and the rule's `profiles` into `applicable=False`.

### 4.3 Class shape

```mermaid
classDiagram
    class Rule { +id +profiles +check_source(source) Outcome }
    class TokenRule { +check_tokens(tokens, source) Outcome }
    class TreeRule { +check_tree(tree, source) Outcome }
    class NodeRule { +node_types +check_node(node, parents, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Source { +path +bytes +text +profile +tokens +tree +error }
    class Orchestrator { +check(sources) Verdict }
    class Catalogue { +rule(id) RuleInfo +has(id) }
    class Verdict
    Rule <|-- TokenRule
    Rule <|-- TreeRule
    TreeRule <|-- NodeRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Rule ..> Source : reads
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator --> Verdict : builds
```

### 4.4 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A rule is one class.
- **Open and closed.** A new rule is a new class in its family module and one line in the registry. A new walk needs no change to the existing rules.
- **Liskov substitution.** Every base keeps the `check` contract (4.2), so the orchestrator treats all rules alike.
- **Interface segregation.** A `NodeRule` gets one node, its parents and the source, not the whole checker. The syntax module takes bytes and returns a result. It knows nothing of rules.
- **Dependency inversion.** The orchestrator takes the catalogue, the list of rules and a deadline factory as arguments. The CLI builds them.

### 4.5 Shared facts, and the layering

Several families ask the same question. Each answer is computed once, in one module, and judges nothing.

| Module | The question it answers | Used by |
|---|---|---|
| `names` | What are the pinned builtin names? Which case style is a name in? Is a name a dunder, private or mangled? | NAME, SCOPE-003 |
| `imports` | Which module is in the pinned standard-library list? Which group does an import belong to? | IMP, NAME-006 |
| `publicity` | Is a function, method or class public (4.6)? | TYPE, DOC |
| `complexity` | What are a function's cyclomatic complexity, line count, nesting depth, return count and parameter count? | FUNC |
| `scopes` | Which names does each scope bind, read and leave unused? The module walks the syntax tree itself and never uses `symtable` (see 8). | SCOPE |
| `sensitive` | Is a name sensitive, by whole `_`-separated parts? | SEC-006 |
| `literals` | Is a line a line that holds only a Uniform Resource Locator (URL)? Is a string a raw string? Which string literals repeat? | LAY-005, LAY-006, RE, NUM |
| `regex` | Does a literal pattern compile? Does it have a catastrophic shape? It is the only module that imports `re`. | RE |
| `standard` | The thresholds and the house lists quoted in rule texts. | all of the above |

The layering, from the bottom up:

1. **Foundation:** `syntax/` and `standard`. They import nothing else of the checker.
2. **Input:** `sources`, `catalogue` and `deadline`. They import the foundation.
3. **Shared facts:** the modules in the table above. They import the foundation and the tree.
4. **Rule base and rules:** `rules/base`, `rules/<family>` and `rules/registry`. A rule imports the base and the facts only, never another rule.
5. **Run:** `orchestrator` and `verdict`.
6. **Interface:** `cli` and `__main__`. This is the only composition root.

`tests/test_architecture.py` will hold this as an explicit table of allowed imports and fail on any other import. It will also fail if any module imports `os.system`, `subprocess`, `socket`, `importlib`, `runpy` or `exec`-style calls, and if any module other than `regex.py` imports `re` (rules read the tree, not the text, as requirement F2 says).

```mermaid
flowchart BT
    subgraph foundation["Foundation: imports nothing else of the checker"]
        syntax["syntax/"]
        standard
    end
    subgraph input["Input"]
        sources
        catalogue
        deadline
    end
    subgraph facts["Shared facts"]
        names
        imports
        publicity
        complexity
        scopes
        sensitive
        literals
    end
    subgraph rules["Rule base and rules"]
        base["rules/base"]
        family["rules/family"]
        registry["rules/registry"]
    end
    subgraph run["Run"]
        orchestrator
        verdict
    end
    subgraph iface["Interface"]
        cli["cli, __main__"]
    end
    input --> foundation
    facts --> foundation
    base --> facts
    base --> input
    family --> base
    family --> facts
    registry --> family
    orchestrator --> base
    orchestrator --> catalogue
    orchestrator --> deadline
    verdict --> orchestrator
    cli --> orchestrator
    cli --> registry
    cli --> input
```

### 4.6 Public names

A function, method or class is public when its name does not start with `_` and it is not nested in a function. A method is public when its class is public and its own name does not start with `_`, other than `__init__`. The `publicity` module is the single place that decides this, so TYPE and DOC cannot disagree.

### 4.7 How the components interact for one file

1. The CLI loads the named files through `sources`, which reads bytes only.
2. For each file, the orchestrator starts a deadline.
3. The byte rules run on the raw bytes.
4. `syntax.kind` reads the profile declaration from the first two lines. A missing or invalid declaration fails STRUCT-009, and only the rules for all profiles are judged.
5. `syntax.newer` scans the tokens for the three forms newer than 3.12. A file with one fails STRUCT-002, and the token rules and the tree rules are not applicable (see 8), because its tokens differ between interpreters.
6. `syntax.tree` parses the file. A failure fails STRUCT-001, and no other rule is judged on that file (the standard's text; Jon confirmed on 2 December 2026, replacing the earlier reading that let the token rules still run).
7. The token, tree and node rules run in identifier order.
8. The orchestrator joins each finding to the catalogue, sorts by stage, line, column and rule, and passes the result to the verdict.

```mermaid
sequenceDiagram
    participant CLI as cli
    participant Src as sources
    participant Orch as orchestrator
    participant Syn as syntax
    participant Rule as rule (each, in ID order)
    participant Cat as catalogue
    participant Ver as verdict
    CLI->>Src: load(root, files)
    Src-->>CLI: sorted Source list (bytes only)
    CLI->>Orch: check(sources)
    loop each file
        Orch->>Syn: profile, newer forms, tokens, tree
        Syn-->>Orch: profile or STRUCT-009, STRUCT-002 or STRUCT-001, tokens, tree
        loop each rule
            Orch->>Rule: check(source)
            alt not applicable (other profile, no tree, nothing to check)
                Rule-->>Orch: Outcome(applicable=False)
            else
                Rule-->>Orch: Outcome(applicable, findings)
                Orch->>Cat: reason, fix, principles
            end
        end
        Orch->>Orch: sort by stage, line, column, rule
    end
    Orch->>Ver: finalise header and findings
    Ver-->>CLI: render text or JSON
```

### 4.8 Separation of concerns

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue, joined by the orchestrator.
- **Order versus judgement.** Rules run in identifier order and findings are sorted. No rule affects another rule's result.
- **Applicability is explicit.** `Outcome(applicable=False)` means nothing to check, or another profile. It cannot fail a file.
- **Faults are loud.** An exception inside a rule becomes an internal error (exit 3), never a pass.
- **The orchestrator is small.** It holds no rule logic and does no input or output.
- **Input is in one place.** Only `sources.py` and `catalogue.py` open files, and only the files they are given.
- **The syntax module knows no rules.** It reports what a file says. What it should say is the rules' business.

### 4.9 Rule stages and report order

Findings are reported in four fixed stages, then by file and position, so the output order is always the same. The stages decide order only, never whether a rule runs.

| Stage | Families |
|---|---|
| 1. Input | LAY-001 to LAY-004, STRUCT-001, STRUCT-002, STRUCT-009 |
| 2. Format | LAY, HDR, CMT, NAME-009 |
| 3. Structure | STRUCT, IMP, NAME, TYPE, DOC, CLS, DATA |
| 4. Constructs | FUNC, FLOW, IDIOM, NUM, RE, ERR, LOG, DYN, IO, SEC, SCOPE, PERF, TEST |

### 4.10 The syntax module's components

```mermaid
flowchart TD
    Bytes[bytes] --> Parse[parse.py: the only entry point]
    Parse --> Decode[decode.py: UTF-8, byte-order mark, line endings, null bytes]
    Parse --> Kind[kind.py: the python-kind declaration]
    Parse --> Tokens[tokens.py: the token list, with character columns]
    Tokens --> Newer[newer.py: the three forms newer than 3.12]
    Parse --> Tree[tree.py: ast.parse with warnings discarded]
    Parse --> Errors[errors.py: one named error with line and column]
```

Each module has one construct. None of them runs, imports or evaluates anything.

### 4.11 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as NodeRule
    participant Src as source
    participant Shared as shared fact (publicity, complexity, scopes)
    Orch->>Rule: check(source)
    Rule->>Src: profile, tree (None if the file does not parse)
    alt profile not in the rule's profiles, or no tree
        Rule-->>Orch: Outcome(applicable=False)
    else
        loop each node of the listed types
            Rule->>Shared: question (for example "is this public?")
            Shared-->>Rule: answer, with positions
        end
        Rule-->>Orch: Outcome(applicable if any node was seen, findings)
    end
```

The guards live in the base classes, so a rule author cannot forget them. A `NodeRule` is applicable when the file has at least one node of its types in scope. A file with no `try` statement gives ERR-006 nothing to check.

## 5. The flow for one file

The steps in 4.7 are the flow. Three points need more detail.

- **Order of the guards.** The byte rules run first because a file that is not UTF-8 cannot be tokenised. A file with a byte-order mark or a carriage return fails LAY-001 or LAY-002. The checker then removes the byte-order mark or the carriage return and carries on, so one fault does not hide others. A file with invalid UTF-8 cannot be decoded, so only the byte rules judge it.
- **Warnings.** The standard library may emit a `SyntaxWarning` while it parses, for example for an invalid escape sequence. The checker captures every warning and discards it, so standard error is the same on every interpreter. RE-002 judges raw strings itself.
- **Columns.** The tree gives columns as byte offsets. The syntax module converts them to character columns once, so every finding carries a character column.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix from the catalogue:

```
src/app/util.py:12:5  PYT-DOC-001  (P3)
  Found: public function `parse` has no docstring
  Why: A public name is used by others, who need to know what it does without reading its body.
  Fix: Add a docstring.
```

**No value is ever printed back.** The verdict goes to terminals, continuous integration (CI) logs, the plugin hook and stored JSON. A string literal assigned to a sensitive name (SEC-006) must not come out in it. A finding names the variable and never the text of its value. A parse error quotes at most the offending token, never the line. The same holds for standard error and the exit 2 and 3 messages. This is a design requirement for every flavour, and the tests check it.

In JSON the same finding carries `rule`, `principles`, `location` (line and column), `detail`, `reason`, `fix` and `result`. Each file also carries its `profile`. The header records the checker name, checker version, standard version, constitution version, `rulesInStandard`, `rulesChecked` and the inputs. The overall wording is "conforms to the Python standard, version 1", and never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
|---|---|
| The file does not parse. | It fails STRUCT-001 at the error's line and column, with exit 1. No other rule is judged. |
| The file uses a form newer than 3.12. | It fails STRUCT-002 on every interpreter, with exit 1. Tree rules are not applicable. |
| The bytes are not Unicode Transformation Format 8-bit (UTF-8) text with line feed (LF) line endings and no byte-order mark. | It fails LAY-001 or LAY-002, with exit 1. |
| The first lines carry no valid `# python-kind:` declaration. | It fails STRUCT-009, with exit 1. Only the rules for all profiles are judged. |
| Nesting is deeper than the parser can read. | It fails STRUCT-001, with exit 1. The checker never prints a traceback. |
| A file is outside the root, unreadable or missing. | No report. Exit 2, and a message on standard error. |
| A rule raises, or the five-second limit is reached. | Exit 3, with the rule or file named. |

## 8. Determinism

Same standard, input and checker version give byte-identical output on Python 3.12, 3.13 and 3.14, on every supported operating system. This is the hardest requirement for a Python checker, because it parses with the interpreter that runs it. Six measures hold it.

1. **One list of newer forms.** Python 3.14 accepts three forms that 3.12 rejects: type-parameter defaults, template strings and `except A, B:` without parentheses. The third has the same syntax tree as the parenthesised form. So the `newer` module finds all three from the tokens, before and without the parser. A file with one fails STRUCT-002 on every interpreter, and it never reaches STRUCT-001 on 3.12 or a pass on 3.14. Each new Python release is checked for new grammar, and the list grows in a later checker release.
2. **No `symtable`.** In Python 3.14 an annotation has its own scope, so a forward reference is not an undefined name there and is one on 3.12. The `scopes` module walks the tree itself, with one rule for all interpreters.
3. **Pinned lists.** The standard-library module names, the builtin names and the confusable characters are fixed in the checker. They never come from the running interpreter.
4. **No unordered iteration.** Sets and dictionaries are sorted before they are walked, so hash randomisation cannot change the order of findings.
5. **No environment.** No environment variable, locale, time zone, hostname, current directory or network affects the output. The only clock is the five-second limit.
6. **Warnings and recursion.** Warnings are discarded (section 5). The recursion limit is set by the checker and not by the interpreter's default, which differs between versions.

Files are sorted by path in byte order. Paths in the output are relative to a declared root, with `/` separators.

## 8a. Hostile and large input

The checker reads files it did not write.

| Threat | Defence | Proved by |
|---|---|---|
| The file is imported, run or evaluated. | Nothing is executed. The checker uses `ast.parse` and `tokenize`, which read text. It never calls `compile` to a code object, `exec`, `eval` or `import`. | `tests/test_architecture.py`, `tests/test_safety.py` |
| The file contains a module-level statement with a side effect. | The statement is read as a tree and never run. | `tests/test_safety.py`, with a file whose statements would create a file or open a socket |
| A literal regular expression is hostile. | `re.compile` only compiles. It never matches. RE-006 reports the catastrophic shapes. | `tests/test_safety.py` |
| The file names a path, such as `open("/etc/passwd")`. | No path is opened. | `tests/test_safety.py` |
| Very deep nesting. | The parser raises a recursion or memory error, and the checker reports STRUCT-001. It never prints a traceback. | `tests/test_limits.py`, at and beyond the limit |
| A very large file, or a very large integer literal. | Each file may take five seconds, then exit 3. An integer literal over the interpreter's digit limit is a parse error, so it fails STRUCT-001. | `tests/test_limits.py`, with a clock the test controls |
| Bytes that are not text. | A byte-order mark, a carriage return, a null byte and invalid UTF-8 are reported by the byte rules. | `tests/test_encoding.py` |
| A comment that tries to switch a rule off. | HDR-005 reports it. It is never honoured. | `tests/test_safety.py` |
| A secret in a value printed back in a finding. | A finding names a value and never quotes it. A planted marker appears in no output. | `tests/test_no_secret_in_output.py` |
| Bidirectional-override or confusable characters. | LAY-007 and LAY-008 report them, and the checker prints the code point and never the character. | `tests/test_encoding.py` |
| A rule with a defect. | A rule that raises is exit 3, never a pass. | `tests/test_orchestrator.py` |
| Output that differs by machine. | Section 8. | `tests/test_determinism.py` |

The checker does not defend against two things. The first is a file that is valid but wrong for its application, which is outside scope. The second is a very large file that fits in the time limit but uses a lot of memory.

## 9. Build and delivery

The checker is one standard-library Python package, built into one checksum-verifiable `pythoncheck.pyz` file, as the other flavours are. Its only requirement on the target machine is Python 3.12 or later. A Claude plugin, `python-standard`, carries the file and verifies its checksum. The plugin adds no rules and gives the same verdict as a plain hook (AC16). The delivery plan will follow the pattern of the Compose and Dockerfile plans and is not part of this document.

## 10. The checker meets its own standard

Acceptance criterion AC14 says a checker passes its own standard where the standard applies to its implementation language. The Bash, Compose and Dockerfile checkers are written in Python, but their own flavours judge other languages, so AC14 was not applicable to them. It is applicable here.

- The package modules are libraries and carry `# python-kind: library`. The `__main__` module is a script. The tests are tests.
- A test runs the checker over its own source and fails on any finding.
- Where a rule makes the checker's own code awkward, the answer is a change to the rule, through Jon, and never a suppression (PRD requirement F5).
- The three older checkers are not held to the Python standard in version 1. They run on Python 3.9 and use syntax the standard bans. Jon agreed this on 30 November 2026.

## 11. Decisions that this design depends on

| Point | State | Where |
|---|---|---|
| The rules | Approved by Jon on 30 November 2026. | `python-standard.md`, Repository decision 006 |
| The 3.12 floor | Agreed by Jon on 29 November 2026. | Python decision 001 |
| `re.compile` on a literal | Agreed by Jon on 29 November 2026. | Python decision 002 |
| The file declares its profile | Agreed by Jon on 30 November 2026. | Python decision 003 |
| The three newer forms and the own scope walk | Agreed by Jon on 30 November 2026. | Standard decisions |
| Names of the package, prefix, tag and plugin | Agreed by Jon on 30 November 2026. | Repository decision 006 |
| The three older checkers are outside the Python standard | Agreed by Jon on 30 November 2026. | Repository decision 006 |

## 12. Status

Design stage. No code exists. The next steps are the clause lists for the golden tests, the delivery plan, and then the build in phases in the order of the other flavours: the syntax module, the source and catalogue, the rule bases, and the rule families.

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
