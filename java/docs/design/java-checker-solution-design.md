# Java checker: solution design

<!-- toc -->

- [1. Goal](#1-goal)
- [2. Decisions taken](#2-decisions-taken)
- [3. Scope (version 0.1.0)](#3-scope-version-010)
- [4. Modular design and interfaces](#4-modular-design-and-interfaces)
  - [4.1 Components and their single responsibility](#41-components-and-their-single-responsibility)
  - [4.2 The rule interface](#42-the-rule-interface)
  - [4.3 Class shape](#43-class-shape)
  - [4.4 SOLID, applied](#44-solid-applied)
  - [4.5 Shared facts, and the layering](#45-shared-facts-and-the-layering)
  - [4.6 Public API and the member model](#46-public-api-and-the-member-model)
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

Version 0.1, 22 December 2026. Written before any code, as a proposal for Jon. Nothing here is approved. Owner and approver: Jon Belinfante.

The rules are in [java-standard.md](../java-standard.md) (version 1, 135 rules in 21 families: the 108 rules in 18 families of 22 December 2026, and Part 2 of 28 December 2026, which adds 27 rules, the families ANN, SEC and TEST, and 62 amended texts), and their words in [rules-approved.json](../rules-approved.json). The checker follows the Python checker's pattern and the Markdown checker's own-parser pattern, and shares no code with any flavour. It rests on the Product Requirements Document (PRD) `docs/prd-deterministic-standards-checker.md`, version 1.9, which has the Java part of section 14, and on Repository decision 010. The first release is planned as 0.1.0.

## 1. Goal

A deterministic checker judges whether a Java file is written to the house standard: a declared kind, one type per file in the right folder, plain layout of bytes and lines, one naming style, explicit imports, small methods and classes, the Java 21 idioms, precise exceptions, immutable state, no needless null, and documented public API. It never compiles, runs, loads or evaluates the file, and never judges whether the code works (PRD section 6).

## 2. Decisions taken

| Decision | Detail |
| --- | --- |
| The standard | 135 rules in 21 families, version 1: 108 rules in 18 families approved by Jon on 22 December 2026, and 27 new rules and 62 amended texts (Part 2) approved on 28 December 2026. The choices behind it are A1 to E7 in [java-standard-decisions.md](java-standard-decisions.md). |
| Names | Package `javacheck`, rule prefix `JAV-`, suffix `.java`, tag `java-vX.Y.Z`, plugin `java-standard`, kind comment `// java-kind:`, interpreter `python3.12`. First release 0.1.0 (Repository decision 010). |
| Python 3.12 or later | Java decision 006. Output identical on 3.12, 3.13 and 3.14. |
| Independent of the other flavours | Its own copy of every module. It never imports another flavour's package. |
| Its own lexer and parser | Java 21 without preview features, as one compilation unit. Standard library only. Java decision 001. |
| No oracle | No compiler or other Java tool is run, even in development (standard decision A7). Java decision 007. |
| Kinds | `// java-kind: application`, `library` or `test` on line 1 (F7). Java decision 002. |
| Configuration | Three numbers only: `max_file_lines`, `max_class_methods`, `max_class_fields`. Java decision 010. |
| One file at a time | The caller names each file. Nothing else is opened, no class path is read and no import is followed. |
| Every rule runs on every file | The caller cannot select, skip or add rules. A rule with nothing to check, or outside the file's kind, is not applicable and cannot fail the file. |
| Pass or fail only | No warning tier. A file that does not parse fails STRUCT-001 and is judged by no other rule (Java decision 005). |
| A rule that raises | Exit 3 and no report (Java decision 004). |
| Same exit codes | 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run. |
| AC14 | Not applicable: the checker is Python. Its Python still meets the Python standard (Java decision 012). |
| Optional trail (F11) | `check --trail FILE` writes one record for every rule on every file, only after a complete run (Java decision 016). Without it the checker opens nothing for writing. |

## 3. Scope (version 0.1.0)

In scope: one `.java` file per judgement, as one ordinary compilation unit, and the 135 rules. Output as text and as JavaScript Object Notation (JSON). The commands are `check`, `rules`, `explain` and `version`. `package-info.java` is judged (exempt from STRUCT-007 and STRUCT-008 only).

Out of scope:

- Compiling, running, loading or resolving anything; any class path; any other file, including the files a file imports.
- Syntax newer than Java 21, and preview syntax (they fail STRUCT-002), and `module-info.java` (it fails STRUCT-001).
- Judging correctness, performance or the build.
- Indentation, spacing and wrapping, which belong to google-java-format. The one exception is the order and the blank lines of imports (IMP-004), which the standard judges itself and which differs from google-java-format: all other imports come first and the static imports after them, where the formatter puts the static imports first, so a file the formatter has laid out can fail IMP-004 (Java decision 019).

## 4. Modular design and interfaces

The module design is Python's. Each module has one job, and the modules form a one-way staircase that `tests/test_architecture.py` enforces.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
| --- | --- | --- | --- |
| Syntax | `syntax/` (4.10) | Turn bytes into a kind, a token list with comments, and a tree, or into one named state of failure | Know any rule; run, load or resolve anything; read Unicode data |
| Source | `sources.py` | Hold one file's path, bytes and parse result. Read the input files and the configuration file, and write, check and remove the trail file | Judge anything |
| Configuration | `config.py` | Read the three thresholds from the text of a `name = integer` file | Anything else |
| Shared facts | 4.5 | Answer one question each | Judge anything |
| Rule | `rules/<family>.py`, or `rules/<family>_<topic>.py` where a family is long | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Registry | `rules/registry.py` | List the rule classes, and build them with the thresholds | Hold rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, reason, fix, principles, stage and profiles, from `data/rules.json` | Run anything |
| House lists | `standard.py` | Hold the numbers and pinned lists that the rule texts quote | Judge anything |
| Deadline | `deadline.py` | The per-file five-second limit. It is the only clock | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue and order them | Do input or output |
| Trail | `trail.py` | Render the optional per-rule trail as JSON Lines (Java decision 016) | Open a file, or know how a finding was found |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Exit codes | `exits.py` | The four exit codes and the error that means "did not run" | Anything else |
| Command-line interface (CLI) | `cli.py`, `__main__.py` | Arguments, output and exit codes; the composition root | Judge anything |
| Version | `version.py` | The version of the checker | Anything else |

The skeleton is copied from the Python flavour by `new_flavour`. The files that assume the Python standard change first (delivery plan, phase 0 and phase 3): the catalogue's kind letters (`A`, `L`, `T` and not `S`, `L`, `T`), `tools/import_family.py` (stages come from the approved file, because they differ inside STRUCT and LAY), `tools/standard_docs.py`, `sources.py`, `verdict.py`, the rule bases and `syntax/`.

The rule modules, a proposal for the rule tasks to settle:

| Family | Modules | Base |
| --- | --- | --- |
| STRUCT | `structure` (001 to 003), `toplevel` (004 to 007, 011), `filename` (008, 009, 010) | `Rule`, `TreeRule`, `MemberRule` |
| LAY | `layout_bytes` (001 to 004), `layout_lines` (005, 006), `layout_style` (007 to 011) | `Rule`, `TokenRule`, `NodeRule` |
| NAME | `naming`, `naming_members` (011) | `TypeRule`, `MemberRule`, `NodeRule` |
| IMP, TYPE, LAMBDA | one module each (the 108-rule standard) | `TreeRule`, `NodeRule`, `TypeRule` |
| FLOW, API, CONC | `flow`, `api`, `concurrency` (the 108-rule standard) | `NodeRule` |
| Part 2, new rules | `flow_extra` (FLOW-008 to 011), `classes_extra` (CLS-007, 008), `api_output` (API-007, 008), `api_text` (API-009 to 011), `idioms_strings` (IDIOM-011), `lambdas_streams` (LAMBDA-005), `annotations` (ANN-001 to 004), `security` (SEC-001 to 004), `testfiles` (TEST-001, 002); CONC-003, 004 extend `concurrency` and DOC-006, 007 extend `documentation` | `TreeRule`, `NodeRule`, `TypeRule`, `MemberRule` |
| FUNC, NUM | `methods`, `magic_numbers` | `MemberRule`, `NodeRule` |
| IDIOM | `idioms_switch` (001 to 003, 006, 007), `idioms_forms` (004, 005, 008 to 010) | `NodeRule`, `TypeRule` |
| CLS, IMM | `classes`, `immutability` | `TypeRule`, `MemberRule` |
| ERR, OPT | `errors`, `optional` | `NodeRule`, `MemberRule` |
| DOC, CMT | `documentation`, `comments` | `TreeRule`, `TokenRule` |

### 4.2 The rule interface

Every rule is a class with a `rule_id`, a `profiles` attribute and one hook, on one of six bases (Java decision 003). The base owns `check`, which is final, and holds the guards: the **state guard** (the four states of a file, section 4.10) and the **kind guard** (a rule is not applicable to a kind outside its profiles, and a file with no kind is judged only by the rules for all three).

| Base | A rule writes | The base supplies |
| --- | --- | --- |
| `Rule` | `check_source(source)` | The guards. For the bytes, the text, the lines and the path |
| `TokenRule` | `check_tokens(found, source)` | The guards, the tokens and the comments |
| `TreeRule` | `check_tree(unit, source)` | The guards and the compilation unit |
| `NodeRule` | `check_node(node, parents, source)` | The guards and an iterative walk over the nodes of the types in `node_types` |
| `TypeRule` | `check_type(declaration, enclosing, source)` | The guards and a walk over every type declaration |
| `MemberRule` | `check_member(member, enclosing, source)` | The guards and a walk over every method, constructor and initialiser |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. A rule never sees another rule, the catalogue, the clock or the environment. `rules/base.py` also gives the helpers that rules share: `at_node`, `at_token`, `report` and `combine`. The three rules that read a threshold get it from the registry when they are built (Java decision 010).

### 4.3 Class shape

```mermaid
classDiagram
    class Rule { +rule_id +profiles +judges +check(source) Outcome +check_source(source) Outcome }
    class TokenRule { +check_tokens(found, source) Outcome }
    class TreeRule { +check_tree(unit, source) Outcome }
    class NodeRule { +node_types +check_node(node, parents, source) Outcome }
    class TypeRule { +check_type(declaration, enclosing, source) Outcome }
    class MemberRule { +check_member(member, enclosing, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Source { +path +data +parsed +text +lines +kind }
    class Parsed { +state +decoded +kind +tokens +comments +unit +error }
    class Orchestrator { +check(sources) FileResults +check_file(source) FileResult }
    class FileResult { +path +kind +reports +applied +not_applicable }
    class Report { +rule +principles +line +column +detail +reason +fix }
    class Catalogue { +rule(id) RuleInfo +has(id) }
    Rule <|-- TokenRule
    Rule <|-- TreeRule
    TreeRule <|-- NodeRule
    TreeRule <|-- TypeRule
    TreeRule <|-- MemberRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Rule ..> Source : reads
    Source o-- Parsed
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator ..> FileResult : returns
    FileResult o-- Report
```

### 4.4 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A rule is one class.
- **Open and closed.** A new rule is a new class in its family module, a line in the registry and an entry in `data/rules.json`. Existing rules do not change.
- **Liskov substitution.** Every base keeps the `check` contract. The orchestrator refuses an answer that is not an `Outcome`, or one with findings that says it is not applicable.
- **Interface segregation.** A `NodeRule` gets one node, its parents and the source, not the whole checker. The syntax module takes bytes and returns a result; it knows no rule.
- **Dependency inversion.** The orchestrator takes the catalogue, the rule list and a deadline factory as arguments. The CLI builds them, and the tests give their own.

### 4.5 Shared facts, and the layering

Several families ask the same question. Each answer is computed in one module that judges nothing, with a table-driven test.

| Module | The question it answers |
| --- | --- |
| `nodes` | What are the nodes below this one, in document order, and who are its parents? An iterative walk with no recursion over depth |
| `names` | Which case style is a name in (ASCII sets, no `re`)? What is the first word of a method name? Is a name a single letter? |
| `jdk` | Is this simple name a JDK name, by the Definitions (an import by name, a qualified name, or `java.lang` not otherwise declared)? |
| `publicity` | Is a type, method, constructor or field public API (4.6)? |
| `members` | What does a type hold: methods by name, overload groups, fields, accessors, enum constants, record components? |
| `complexity` | What are a method's complexity (the Checkstyle 14.5.0 count of FUNC-001), lines, nesting, returns and parameters? |
| `literals` | What does a literal hold: its whole-number value (no floats), whether a string ends in `\n`, whether a line is only a URL? |
| `imports` | Is an import used (including in Javadoc), redundant or out of order? |
| `javadoc` | What does a Javadoc comment hold: its first sentence, tags and `{@link}` references? Which declaration does a doc comment belong to? |
| `shapes` | Is this an `if` / `else if` chain, a `switch` whose arms are all returns or assignments, a loop that only adds to a list? |
| `switch_labels` (Part 2) | Which constants of a same-file enum, or which strings, do the labels of a `switch` name, and do they name all of them? Shared by IDIOM-006 and FLOW-009 |
| `declared_types` (Part 2) | Does every declaration of this simple name in the file have this type? Shared by FLOW-011, API-010 and IDIOM-011 |
| `built_text` (Part 2) | Is this expression a `+` concatenation, or a `String.format` or `formatted` call, with an operand that is neither a string literal nor a constant? Shared by API-011 and SEC-004 |

`standard.py` holds the numbers and pinned lists that the rule texts quote: the 43 `java.util.function` interfaces, the collection, legacy, date, optional and closeable lists, the immutable types of NAME-004, the verbs of NAME-011, the modifier order, the suppression markers, the internal packages and the thresholds. A test compares each list with its rule text in `rules-approved.json`, so the two cannot drift apart.

The layering, from the bottom up:

1. **Foundation:** `syntax/`, `standard`, `exits`, `version`. They import nothing of the checker outside their own package.
2. **Input:** `sources`, `catalogue`, `deadline`, `config`. Only `sources` and `catalogue` open files.
3. **Shared facts:** the modules in the table above. They import the foundation and each other only.
4. **Rule base and rules:** `rules/base`, the rule modules and `rules/registry`. A rule module imports `rules/base`, `sources`, `standard`, `syntax` and the facts, never another rule module.
5. **Run:** `verdict` and `orchestrator`.
6. **Interface:** `cli` and `__main__`. This is the only composition root.

`tests/test_architecture.py` holds this as an explicit table of allowed checker imports and allowed standard-library imports for every module, and fails on any other import and on any module not in the table. It also fails on:

- the calls `eval`, `exec`, `compile`, `__import__`, `float`, `globals`, `locals`, `vars`, `breakpoint` and `input`, and the attributes `system`, `popen`, `environ`, `getenv`, `gethostname` and `setrecursionlimit`;
- an import of `subprocess`, `socket`, `importlib`, `runpy`, `urllib`, `http`, `ast`, `tokenize`, `symtable`, `unicodedata` and `locale` anywhere in the package;
- `re` outside `syntax/`, and a `re.compile` there without `re.ASCII`;
- in the modules that read a file's text, the string methods that read Unicode data (Java decision 013);
- a file read or write outside `sources` and `catalogue` (the trail is written by `sources`, and `trail` opens nothing), and a clock outside `deadline`.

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
        config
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
    base --> facts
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

### 4.6 Public API and the member model

The standard's Definitions are the specification. A type, method, constructor or field is public API when it is `public` or `protected` and every type around it is `public` or `protected`; a member of an interface or annotation type is public without the modifier. `publicity` is the one place that decides this, so DOC and IMM cannot disagree. CONC-002 reads the modifiers of the method itself and does not use it. `members` is the one place that decides what a type holds, for STRUCT-011, CLS, IMM, IDIOM-008 and NAME-011.

### 4.7 How the components interact for one run

1. The CLI loads the catalogue and the configuration, builds the rules with the thresholds, and checks that `--root` is a directory.
2. `sources.load` resolves each name inside the root (Java decision 009), reads each file once, and parses it under a deadline. Files are sorted by path in byte order.
3. `syntax.parse` decodes the bytes, reads the kind, translates Unicode escapes, lexes, and parses, or returns one named state of failure (4.10).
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
            alt another kind, a state it does not judge, or nothing to check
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
- **Applicability is explicit.** `Outcome(applicable=False)` cannot fail a file, and the verdict lists it under `rulesNotApplicable`.
- **Faults are loud.** An exception inside a rule or the parser is exit 3, never a pass.
- **Input is in one place.** Only `sources.py` and `catalogue.py` read files.
- **The syntax module knows no rules.** It reports what a file says; what it should say is the rules' business.
- **The path is data.** A rule that reads the path (STRUCT-008, STRUCT-009) reads `source.path` and nothing on the disk (Java decision 009).

### 4.9 Rule stages and report order

Findings are reported in four fixed stages, then by line, column and rule. The stage of each rule is in `docs/rules-approved.json` and is copied unchanged into `data/rules.json` by `tools/import_family.py`. Stages decide order only, never whether a rule runs. They differ inside STRUCT and LAY, so Python's family-wide stages cannot be reused.

| Stage | Rules |
| --- | --- |
| 1. Input (4) | STRUCT-001, STRUCT-002, LAY-001, LAY-002 |
| 2. Format (9) | LAY-003 to LAY-011 |
| 3. Structure (25) | STRUCT-003 to STRUCT-011, NAME-001 to NAME-011, IMP-001 to IMP-005 |
| 4. Constructs (97) | TYPE, FUNC, NUM, FLOW, IDIOM, LAMBDA, CLS, ERR, IMM, OPT, API, CONC, DOC, CMT, ANN, SEC and TEST (70 rules of the first standard and the 27 of Part 2, all of stage 4) |

### 4.10 The syntax module

Modules, each one job, none importing a rule or the rest of the checker:

| Module | Its job |
| --- | --- |
| `ascii` | The ASCII character sets, and the fold of A to Z |
| `decode` | Bytes to text: UTF-8, the byte order mark, the line table (CR, LF and CR LF), the first CR, a null or control character |
| `kind` | The `// java-kind:` declaration (Java decision 002) |
| `escapes` | The translation of `\uXXXX` (JLS 3.3), each character keeping its raw offset |
| `tokens`, `lexer` | Tokens and comments: identifiers, keywords, the literals (integer, floating point, character, string, text block), operators and separators. `>` is emitted singly with a flag that the next character is adjacent, so generics and shifts are told apart by the parser. Comments are kept, never dropped |
| `tree` | Plain frozen data classes: compilation unit, declarations, statements, expressions, types, patterns, annotations, comments |
| `errors` | The named states of failure, each with a kind and no value from the file |
| `cursor` | The token cursor, bounded speculation with a memo (so a hostile file cannot make it exponential), the nesting counter and the deadline poll |
| `grammar_types`, `grammar_expressions`, `grammar_patterns`, `grammar_statements`, `grammar_declarations` | The grammar, as mixin classes that import only `cursor` and `tree` and call each other through `self`, composed in `parse`. A module over 500 lines is split by topic |
| `newer` | The six forms of STRUCT-002, recognised by name (Java decision 005) |
| `parse` | The one entry point. It never raises for any bytes |

```mermaid
flowchart TD
    Bytes[bytes] --> Decode[decode: UTF-8, byte order mark, line table]
    Decode -- not UTF-8 --> Out[Parsed: not UTF-8]
    Decode --> Kind[kind: the declaration on line 1]
    Kind --> Esc[escapes: translate backslash-u with raw offsets]
    Esc --> Lex[lexer: tokens and comments]
    Lex -- lexical error --> Out2[Parsed: not parsed]
    Lex --> Grammar[grammar: one compilation unit]
    Grammar -- error or limit --> Out2
    Grammar -- one of the six forms --> Out3[Parsed: newer form]
    Grammar --> Out4[Parsed: unit, tokens, comments]
```

| State of the file | Tokens | Tree | What is judged |
| --- | --- | --- | --- |
| Parsed | yes | yes | Every rule of the kind |
| Not UTF-8 | no | no | LAY-001 and LAY-002, on the bytes |
| Newer form | no | no | STRUCT-002 only |
| Not parsed (a lexical error, a syntax error, a limit, a `module` declaration) | not used | no | STRUCT-001 only, at line 1, column 1 |

The state of the file and the rules that judge each state are Java decision 005, which records a tension with PRD section 11. The hard places of the grammar are listed in the test strategy and each has its own case: a cast against a parenthesised expression, a lambda against a parenthesised expression, a local declaration against an expression statement (`a < b > c;`), the contextual keywords as ordinary names, `non-sealed`, array and generic creators, `>>` closing two generic lists, `this` and `super` forms, labelled statements and `case` labels with patterns, guards, `null` and `default`.

### 4.11 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as MemberRule
    participant Src as source
    participant Shared as shared fact
    Orch->>Rule: check(source)
    Rule->>Src: state, kind, unit
    alt another kind, not parsed, or no tree
        Rule-->>Orch: Outcome(applicable=False)
    else
        loop each method, constructor and initialiser
            Rule->>Shared: question (for example "what is its complexity?")
            Shared-->>Rule: answer
        end
        Rule-->>Orch: the combined Outcome
    end
```

A walking rule is applicable when one of its units is. A file with no method gives FUNC-001 nothing to check.

## 5. Reading a file

- **Lines** end at each CR, LF or CR LF, as in the JLS (standard decision C8). A final line end does not start a line, so `x` followed by LF is one line and the empty file has none.
- **Columns** count the code points of the raw line, from 1; a tab is one code point and a byte order mark is not counted. A position is read from a token's raw offset, so a Unicode escape before a token does not move it.
- **Findings** are at the positions of the standard's "How findings are reported": the name token of a declaration, the first token of a statement or expression, with the table of exceptions. Once per fault unless the standard says otherwise.
- **Comments** are in the token stream's side list. `/** ... */` is Javadoc; `///` is an ordinary comment (standard decision B7).
- **Numbers** are read with whole numbers only. A literal longer than 64 characters is a limit.
- **Limits.** The checker's own: 64 levels of nesting (Java decision 008), a literal of 64 characters, and 5 seconds a file. A file past a structural limit fails STRUCT-001 at line 1, column 1.
- **A file named twice** is read and judged once.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix from the catalogue. The text form:

```text
com/example/Order.java:12:5  JAV-DOC-001  (P3)
  Found: a public method with no Javadoc comment
  Why: The public API is what other people read first, and Javadoc is where tools and editors show it.
  Fix: Add a `/** ... */` comment with a one-sentence summary before the declaration.
com/example/Order.java (library): does not conform to the Java standard, version 1
javacheck 0.1.0; constitution 1; 135 of 135 rules checked
```

**No value is ever printed back.** A finding names a construct, never the text of the file: "a public method", not its name; "a method of 12 parameters" gives the number, never a name or a literal. The same holds for standard error and the exit 2 and 3 messages. `tests/test_no_secret_in_output.py` plants a marker and requires that it appears in no output.

The JSON form has a `header` (`checker`, `checkerVersion`, `constitutionVersion`, `standard`, `standardVersion`, `rulesInStandard`, `rulesChecked`, `inputs`, and `thresholds`, the three values in force, Java decision 010), a `files` list and the overall `result`. Each file has `path`, `kind` (or `null`), `result`, `rulesApplied`, `rulesNotApplicable` and `findings`. Each finding has `rule`, `principles`, `location` (`line`, `column`), `detail`, `reason`, `fix` and `result`. The wording is "conforms to the Java standard, version 1", never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
| --- | --- |
| The bytes are not UTF-8. | LAY-001 and LAY-002 are judged on the bytes, and no other rule. Exit 1. |
| The file does not parse, reaches a limit, or is a `module-info.java`. | STRUCT-001 at line 1, column 1, and no other rule. Exit 1. |
| The file uses one of the six forms newer than Java 21. | STRUCT-002 and no other rule. Exit 1. |
| A byte order mark, a CR or a tab. | LAY-001, LAY-002 or LAY-003, exit 1. Every other rule judges the file as if the byte order mark were absent. |
| There is no valid `// java-kind:` declaration. | STRUCT-003, exit 1. Only the rules for every kind are judged. |
| An argument is wrong, `--root` is not a directory, a file is outside the root, missing, not a file or unreadable, the configuration is not valid, or `explain` names no rule. | No verdict. Exit 2, with a message on standard error. |
| A rule or the parser raises or answers wrongly, the rule data is not valid, or the five-second limit is reached. | No verdict. Exit 3, with the reason on standard error. |

## 8. Determinism

The same standard, input, configuration and checker version give byte-identical output on Python 3.12, 3.13 and 3.14, on Ubuntu and macOS. These measures hold it.

1. **No Unicode data.** No rule and no part of the parser asks the interpreter what a character is (Java decision 013). The banned methods and imports are enforced by the architecture test. Lines are split on CR, LF and CR LF by the checker, never with `splitlines`.
2. **No interpreter parser.** The checker does not use `ast` or `tokenize`, so no grammar, error position or limit of a Python version reaches the verdict.
3. **Its own limits and fixed positions.** The nesting limit is the checker's own (Java decision 008). A file that does not parse is reported at line 1, column 1.
4. **Pinned lists.** The JDK names, verbs, immutable types and the other lists are fixed per version in `standard.py`. No list comes from the interpreter or a Java installation.
5. **ASCII-only patterns.** `re` is used only in `syntax/`, always with `re.ASCII`.
6. **Fixed order.** Files by path in byte order, rules by identifier, findings by stage, line, column, rule and detail.
7. **No environment.** No environment variable, locale, time zone, hostname, current directory, `JAVA_HOME` or network affects the output. The only clock is the five-second limit. Paths in the output are relative to the root, with `/` separators. A path read by STRUCT-008 or STRUCT-009 is the same path (Java decision 009).
8. **Proved in CI.** The `compare` job requires the corpus verdict to be the same bytes in all four cells.

## 8a. Hostile and large input

| Threat | Defence | Proved by |
| --- | --- | --- |
| The file is compiled, run, loaded or evaluated. | Nothing is. The parser reads text, and no module that can run code or load a class is imported. | `test_architecture`, `test_safety` |
| A file imports, extends or names a class defined elsewhere, or names a path. | Only the named files are read. No import is followed and no class path is read. | `test_safety` |
| A comment or annotation that switches a rule off. | CMT-003 and CMT-004 report it; nothing honours it (F5). | `test_safety`, `test_safety_waivers` |
| Very deep nesting. | The checker's own limit gives STRUCT-001. | `test_limits` |
| A hostile file that makes the parser backtrack without end. | Speculation is bounded and memoised, and the deadline is polled by the cursor. | `test_limits` |
| A very long chain or concatenation. | Loops and flat chain nodes: no depth. | `test_limits` |
| A very large file, or one that takes long. | Each file may take five seconds, then exit 3. | `test_limits`, with a clock the test controls; `test_deadline` |
| Bytes that are not text, a byte order mark, CR, a null byte, a control or bidirectional character. | Findings or named states, never crashes. | `test_encoding` |
| A secret printed back. | A finding names things and never quotes a value. | `test_no_secret_in_output` |
| A rule with a defect. | Exit 3, never a pass. | `test_orchestrator` |
| Output that differs by machine, interpreter or Java installation. | Section 8. | `test_determinism`, the `compare` job |

The checker does not defend against a file that is valid and wrong for its application, nor against a very large file that fits in the time limit but uses much memory.

## 9. Build and delivery

- **Single file.** `make py-build` (`tools/build_zipapp.py`) builds `dist/javacheck.pyz` and its Secure Hash Algorithm 256 (SHA-256). The same source gives the same bytes. It needs Python 3.12 or later and nothing else, and no Java (AC15, AC17).
- **Release tools.** `tools/bump_version.py`, `release.py`, `release_pack.py`, `release_check.py` and `release_text.py`, copied from Python by `new_flavour` and finished by the release engineer; `tools/test_drift.py` compares them with the Markdown copy by function names. `java-release.yml` rebuilds on a `java-v*.*.*` tag and compares the checksum. A release is a separate request from Jon.
- **CI.** `java-test.yml` runs the tests on Ubuntu with Python 3.12, 3.13 and 3.14 and on macOS with 3.12, compares the four corpus verdicts (Ubuntu with Python 3.12, 3.13 and 3.14, and macOS with 3.12 only), and runs the built file alone, with only the interpreter, on a fresh runner. No Java is installed on any runner; that the built file works on a machine with no Java was not shown on one.
- **Plugin.** `make plugin-build` builds `java-standard`: the skills `java-standard` and `java-check`, an optional hook switched on by `JAVACHECK_HOOK=1`, and a wrapper `bin/check.py` that verifies the checker against its checksum and passes its output on unchanged, finding `python3.12`, `python3.13` or `python3.14` as Python's wrapper does. The plugin adds no rules (AC16).
- **The `.java` suffix.** Samples, comfort files and corpus files end in `.java`. No `.java` file other than a sample is placed under `testdata/golden/`, `testdata/comfort/` or `corpus/`. Records there are `.json` or `.txt` (Java decision 011).
- **Line endings in git.** `java/.gitattributes` marks `testdata/**` and `corpus/**` as `-text`.
- **Real files.** `tools/parse_files.py` (`make py-real`) parses a folder of real files and reports each failure by kind of error. It is a development tool, not part of the checker and not a test, because the real files are in `.agent/real-files/` and git ignores them.

## 10. The checker and its own standard

AC14 is not applicable: the Java standard judges Java, and the checker is Python. The flavour's Python meets the Python standard by the repository's rule, checked at acceptance and in `make py-release` (Java decision 012). The flavour's own documents are not held to any standard in version 0.1.0.

## 11. Decisions that this design depends on

| Point | State | Where |
| --- | --- | --- |
| The rules | Approved by Jon, 22 December 2026 | `java-standard.md`, Repository decision 010 |
| The PRD | Amended to version 1.9 | Repository decision 010 |
| Own lexer and parser | Taken (Jon); details approved with the design | Java decision 001 |
| The kind declaration | Taken (Jon); the exact form approved with the design | Java decision 002 |
| Rule bases | Approved with the design | Java decision 003 |
| A rule that raises | Approved with the design | Java decision 004 |
| A file that does not parse | Decided by Jon; a recorded tension with PRD section 11 | Java decision 005 |
| Python 3.12 floor | Taken (Jon); the matrix approved with the design, then four cells (30 December 2026) | Java decision 006 |
| No compiler oracle | Taken (Jon); the replacement approved with the design | Java decision 007 |
| The nesting limit | Decided by Jon | Java decision 008 |
| The path of a file | Approved with the design | Java decision 009 |
| The three thresholds | Taken (Jon); the file form approved with the design | Java decision 010 |
| Byte-exact samples and sample paths | Approved with the design | Java decision 011 |
| Own Python | Approved with the design | Java decision 012 |
| No Unicode data, escapes, columns | Taken in part (Jon); the rest approved with the design | Java decision 013 |

## 12. Status

Built, signed off by Jon on 29 December 2026 and not released. The state of the build is in `docs/flavour-builds/java-state.md`, the audit changes of 30 December 2026 are in `java/CHANGELOG.md`, and the delivery plan is [java-checker-delivery-plan.md](java-checker-delivery-plan.md).

## References

- Standard: [java-standard.md](../java-standard.md), [rules-approved.json](../rules-approved.json)
- Standard decisions: [java-standard-decisions.md](java-standard-decisions.md)
- Flavour decisions: `java/docs/decisions/`
- Test strategy: [java-checker-test-strategy.md](java-checker-test-strategy.md)
- Corpus plan: [java-checker-corpus-plan.md](java-checker-corpus-plan.md)
- Delivery plan: [java-checker-delivery-plan.md](java-checker-delivery-plan.md)
- Python design: `python/docs/design/python-checker-solution-design.md`; Markdown design: `markdown/docs/design/markdown-checker-solution-design.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`; constitution: `docs/deterministic-standards-constitution.md`
