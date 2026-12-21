# Docker Compose checker: solution design

<!-- toc -->

- [1. Goal](#1-goal)
- [2. Decisions taken](#2-decisions-taken)
- [3. Scope (phase 1)](#3-scope-phase-1)
- [4. Modular design and interfaces](#4-modular-design-and-interfaces)
  - [4.1 Components and their single responsibility](#41-components-and-their-single-responsibility)
  - [4.2 The rule interface](#42-the-rule-interface)
  - [4.3 SOLID, applied](#43-solid-applied)
  - [4.4 Shared facts, and the layering](#44-shared-facts-and-the-layering)
  - [4.5 Class shape](#45-class-shape)
  - [4.6 How the components interact for one file](#46-how-the-components-interact-for-one-file)
  - [4.7 Separation of concerns](#47-separation-of-concerns)
  - [4.8 The parser's components](#48-the-parsers-components)
  - [4.9 Workflow of a rule against the tree](#49-workflow-of-a-rule-against-the-tree)
  - [4.10 Shared facts and the layering](#410-shared-facts-and-the-layering)
  - [4.11 Class shape of the schema validator](#411-class-shape-of-the-schema-validator)
- [5. The flow for one file](#5-the-flow-for-one-file)
- [6. The verdict](#6-the-verdict)
- [7. Exit codes and failure modes](#7-exit-codes-and-failure-modes)
- [8. Determinism](#8-determinism)
- [8a. Hostile and large input](#8a-hostile-and-large-input)
- [9. Open points](#9-open-points)
- [10. Built, and where the build differs from this design](#10-built-and-where-the-build-differs-from-this-design)

<!-- tocstop -->

Version 1.0, released as 1.0.0 and now 1.1.0 (implemented; the design of sections 4 to 8a is built as written, with the changes listed in section 10). Owner and approver: Jon Belinfante.

The rules are in [compose-standard.md](../compose-standard.md) and `composecheck/data/rules.json`. This document says how the checker is built. It follows the pattern of the Bash checker; it does not share code with it (decision 001).

## 1. Goal

A deterministic checker judges whether a Docker Compose file is written to a house standard. Its purpose is to make Compose files consistent, readable and predictable when they are first written. It never runs containers. It never judges whether the application works; section 6 of the Product Requirements (PRD) puts that out of scope.

## 2. Decisions taken

| Decision | Detail |
| --- | --- |
| Independent of Bash | It has its own copy of every module and imports nothing from `bashcheck`. The Bash code does not change. Only the specification is shared: constitution, PRD, verdict contract, exit codes and the shape of `rules.json`. Decision 001. |
| Schema built in | STRUCT-002 validates every file against a pinned copy of the Compose Specification schema, with the checker's own validator. Docker is not used. The PRD is unchanged. Decision 002. |
| One schema version | The checker pins one schema version. The header names its commit and SHA-256. Updating the schema is a checker release. Decision 003. |
| One file at a time | No cross-file checks (PRD section 6). The checker never combines files. |
| Complete files and components | A file declares `# compose-kind: complete` or `# compose-kind: component` on its first line (STRUCT-005). Rules that need the whole project apply to complete files only. The checker never infers the kind (F7). |
| Every rule runs on every file | As in Bash. The caller cannot select, skip or add rules. A rule with nothing to check returns `applicable=False` (no finding, listed under `rulesNotApplicable`). |
| No configuration | No `--config`, no thresholds. The rule takes the parsed file and nothing else. Decision 004. |
| Own YAML parser | Standard library only (Bash decision 008, the accepted interpreter). It is a separate module with no knowledge of Compose, so it can be reused. It keeps line, column and comments. It reads block and flow mappings and sequences, plain and quoted scalars, `\|` and `>` blocks and comments. It recognises anchors, aliases, merge keys and extra documents only to report them under STRUCT-007. It never resolves or expands them (PRD section 14). It fails under STRUCT-001 on anything else. It has a nesting limit of 64 (decision 009) and the per-file time limit. |
| Schema checked on the checker's own tree | The validator reads the same tree as every other rule, so every finding has a line and column. It applies to complete files and components. The validator accepts a bare `${VAR}` wherever the schema expects a number, integer or boolean. |
| Same exit codes as Bash | 0 conforms, 1 does not, 2 usage or input error, 3 the checker did not run. |
| Checker did not run | An internal error or the 5-second limit: one plain line on standard error giving the reason, exit 3, no report, no claim about the file. Never pass, fail or "cannot determine". |
| Shared helpers | Where rules share a definition, it lives once in a helper module, `names.py` (`dns_label_problem`, `NameRule`), for the Domain Name System (DNS) name rules. |
| Names | A name must be a DNS label name under Request for Comments (RFC) 1123, section 2.1, and RFC 1035, section 2.3.1. Lowercase is a house rule. |
| Rule tests | Decision 005 gives each judgement a mechanical test. |
| PRD section 14 | STRUCT-007 bans anchors, aliases, merge keys and extra documents; LAYOUT-001 and LAYOUT-002 impose the canonical order. 43 rules in 9 families. Decision 008. |

## 3. Scope (phase 1)

In: one Compose file per judgement, complete or component. Also in: the rules of the standard, text and JavaScript Object Notation (JSON) output, and the `check`, `rules`, `explain` and `version` commands.

Out: combining files, `extends` and `include` handling, checking that a combination is valid, deployment, image-specific rules (phase 2), the optional trail (later, as in Bash decision 017).

## 4. Modular design and interfaces

The Compose checker keeps the module design of the Bash checker (`bash/docs/design/bash-checker-solution-design.md`, sections 6.1, 6.2 and 6.9). It applies the Single responsibility, Open/closed, Liskov substitution, Interface segregation and Dependency inversion principles (SOLID) to that design. Each module has one job. Modules depend on interfaces, not on each other's internals. The layers form a one-way staircase, which `tests/test_architecture.py` enforces.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
| --- | --- | --- | --- |
| Parser | `yaml/` (`cursor`, `scalars`, `block`, `flow`, `marks`, `errors`, `parser`, `tree`) | Turn bytes into a tree with positions; report anchors, aliases, merge keys and extra documents as marks | Know about Compose; resolve or expand a reference |
| Source | `sources.py` | Hold one file's bytes, text, lines, kind, (once) its tree and the values of its env file; the only module that reads the input files (and the catalogue's data) | Judge anything |
| Env file | `values.py` | Read the `NAME=value` lines of an env file as data. `sources` finds the file: `.env`, then `default.env`, beside each checked file, or the file given with `--env-file` (decision 013). | Open files, or read `env_file:` contents |
| Schema | `schema/` | Check a tree against the pinned schema and report each failure with the tree node it is at | Know any rule; read the network |
| Shared facts | `interpolation.py`, `definitions.py`, `services.py`, `sensitive.py`, `variables.py`, `names.py`, `standard.py` | Answer one question each (see 4.4) | Judge anything |
| Rule | `rules/<family>.py`, some families grouped or split by topic (`declared`, `environment`, `names`, `ports`, `resources`, `secret`) | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Schema pin | `schema/pin.py` | Load the pinned schema and check its checksum and keywords | Judge a file |
| Exit codes | `exits.py` | The four exit codes and the error that means "did not run" | Anything else |
| Registry | `rules/registry.py` | List the rule classes | Hold any rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, why, fix, principles and stage from `rules.json` | Run anything |
| Deadline | `deadline.py` | The per-file 5-second limit; the only clock (decision 015 of Bash, as here) | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue, order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Command line interface (CLI) | `cli.py`, `__main__.py` | Arguments, output, exit codes; the composition root that builds the objects above | Anything else |

`standard.py` holds the lists the rule texts quote (reserved prefix, sensitive words, user-name words, placeholder words, the layout orders, the port range). A test fails if a list and its rule text disagree.

### 4.2 The rule interface

Every rule is a class with a `rule_id` and one of three hooks. The base class owns `check`, so a rule cannot override it.

| Base | A rule writes | The base supplies |
| --- | --- | --- |
| `Rule` | `check_source(source) -> Outcome` | Nothing. For byte and text rules (STRUCT-004, STRUCT-005). |
| `TreeRule` | `check_tree(tree, source) -> Outcome` | The parse guard (not applicable when the file does not parse) and the scope guard (`complete_only`: not applicable to a component). |
| `ServiceRule` | `check_service(name, service, source) -> Outcome` | `TreeRule`'s guards, and the walk over `services:`; applicable when at least one service exists. |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. A rule's `check` never sees another rule, the catalogue, the clock or the environment.

### 4.3 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A parser file is one construct (`block`, `flow`, `scalars`); a schema keyword is one class.
- **Open/closed.** A new rule is a new class in its family module and one line in the registry. A new schema keyword is one `Keyword` subclass in `schema/keywords/` and one entry in the keyword registry; the validator is not edited.
- **Liskov substitution.** Every rule base keeps the `check` contract (4.2), so the orchestrator treats all rules alike. Every `Keyword` returns the same `Problem` list for any instance.
- **Interface segregation.** A `ServiceRule` gets one service, not the whole tree. The validator takes a read-only tree and the schema, not the source object. Each `SourceFile` carries the values of its env file, and only the rules that judge ports and secrets read them.
- **Dependency inversion.** The orchestrator takes the catalogue, the list of rules and a deadline factory as arguments. The CLI builds them (the composition root). Rules depend on the `Rule` base and the shared facts, not on `sources.py` or `cli.py`.

### 4.4 Shared facts, and the layering

Several rule families ask the same question. The checker computes each answer once, in one module that judges nothing:

| Module | The question it answers | Used by |
| --- | --- | --- |
| `interpolation` | What does `${NAME:op word}` say? Is it bare, does it have a default, is it required? | ENV-001, ENV-005, SECRET-006, schema (bare references) |
| `sensitive` | Is a name sensitive (a whole `_`, `.` or `-` part is PASSWORD, KEY, ...)? Does it name a location (ends FILE, PATH, DIR)? Which `/run/secrets/` paths does a service mount? What are the words of a command? | SECRET-005, SECRET-007, SECRET-008 |
| `variables` | The variables of a service's `environment:`, in mapping or list form | ENV-002, ENV-004, ENV-005, SECRET-005, SECRET-006, SECRET-008 |
| `definitions` | Which networks, volumes, secrets and configs are defined or external at the top level, and which does each service refer to? | NETWORK-001, VOLUME-001, SECRET-001, CONFIG-001 |
| `services` | The services in the file, their `depends_on`, `healthcheck`, `container_name` and `deploy.replicas` | SERVICE-001 to 006, LAYOUT-002 |
| `names` | Is this a DNS label name, and why not? | SERVICE-002, NETWORK-002, VOLUME-002, SECRET-002, CONFIG-002 |
| `values` | What value does the env file give a variable? | ENV-005 |
| `standard` | The house lists quoted in rule texts | NAMING, SECRET, LAYOUT, ENV-005 |

Two modules in `rules/` are helpers, not rules, because they build findings: `rules/opaque` (an alias or merge key in a section a rule reads is reported, not passed; decision 014) and `rules/undefined` (the names that services use and no section defines; NETWORK-001, VOLUME-001, SECRET-001, CONFIG-001).

The layering, from the bottom up:

1. **Foundation:** `yaml/`, `names`, `interpolation`, `standard`, `exits`. Import nothing of the checker.
2. **Input:** `sources`, `values`, `catalogue`, `deadline`, `schema`. Import the foundation.
3. **Shared facts:** `definitions`, `services`, `sensitive`, `variables`. Import the foundation and each other.
4. **Rule base and rules:** `rules/base`, the helpers `rules/opaque` and `rules/undefined`, the rule modules, `rules/registry`. A rule module imports the base, the helpers and the facts only, never another rule module.
5. **Run:** `orchestrator`, `verdict`.
6. **Interface:** `cli`, `__main__`. The only composition root.

`tests/test_architecture.py` holds this as an explicit table of allowed imports (as in Bash) and fails on any other import.

### 4.5 Class shape

```mermaid
classDiagram
    class Rule { +rule_id +check(source) Outcome +check_source(source) Outcome }
    class TreeRule { +complete_only +check_tree(tree, source) Outcome }
    class ServiceRule { +check_service(name, service, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Orchestrator { +check(sources) FileResults }
    class FileResult { +path +kind +applied +not_applicable +reports }
    class Report { +rule +stage +principles +line +column +detail +reason +fix }
    class Catalogue { +rule(id) RuleInfo +has(id) }
    class Verdict { +header +files +conforms }
    Rule <|-- TreeRule
    TreeRule <|-- ServiceRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator ..> FileResult : returns
    FileResult o-- Report
    Verdict o-- FileResult
```

The command line builds the `Verdict` from the orchestrator's results (`verdict.build`); the orchestrator does not know the verdict.

### 4.6 How the components interact for one file

```mermaid
sequenceDiagram
    participant CLI as cli
    participant Src as sources
    participant Val as values
    participant Orch as orchestrator
    participant Rule as rule (each, in ID order)
    participant Cat as catalogue
    participant Ver as verdict
    CLI->>Src: load(root, files)
    Src->>Src: read each file once and parse it
    Src-->>CLI: SourceFile list, sorted by path
    CLI->>Src: environment_for(root, path, env_file), once per folder
    Src->>Val: parse(env file bytes)
    Src-->>CLI: env file path and values
    CLI->>Orch: check(sources, each with its env values)
    loop each file
        loop each rule
            Orch->>Rule: check(source), between two deadline checks
            alt not applicable
                Rule-->>Orch: Outcome(applicable=False)
                Orch->>Orch: record in not_applicable
            else applicable
                Rule-->>Orch: Outcome(True, findings)
                Orch->>Cat: rule(id): stage, why, fix, principles
                Orch->>Orch: build a Report for each finding
            end
        end
        Orch->>Orch: sort by stage, line, column, rule
    end
    Orch-->>CLI: FileResult list
    CLI->>Ver: build(catalogue, results, header values)
    CLI->>Ver: render_text or render_json
    Ver-->>CLI: the output, and the exit code from conforms
```

### 4.7 Separation of concerns

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue, joined by the orchestrator, so wording can change without touching logic.
- **Order versus judgement.** Rules run in rule identifier (ID) order, and the orchestrator sorts findings. No rule affects another rule's result.
- **Applicability is explicit.** `Outcome(applicable=False)` means nothing to check. It cannot fail a file.
- **Faults are loud.** An exception inside a rule becomes an internal error (exit 3), never a pass.
- **The orchestrator is small.** It holds no rule logic and does no input or output.
- **Input is in one place.** Only `sources.py` and `catalogue.py` open files, and only the files they are given. `values.py` reads bytes that `sources.py` gives it.

### 4.8 The parser's components

```mermaid
flowchart TD
    Bytes["bytes"] --> Parser["parser.py: the only entry point"]
    Parser --> Block["block.py: block mappings, sequences, block scalars"]
    Parser --> Cursor["cursor.py: position, nesting limit, marks list"]
    Parser --> Errors["errors.py: ParseError"]
    Parser --> Marks["marks.py: anchors, aliases, merge keys, extra documents"]
    Parser --> Tree["tree.py: Mapping, Sequence, Scalar, Alias"]
    Block --> Cursor
    Block --> Flow["flow.py: braces and brackets"]
    Block --> Scalars["scalars.py: plain and quoted scalars"]
    Block --> Tree
    Flow --> Cursor
    Flow --> Scalars
    Flow --> Tree
    Scalars --> Cursor
    Cursor --> Errors
    Cursor --> Marks
```

The arrows are the imports. Each module has one construct. `marks.py` only records; it never resolves. The nesting limit (64) is counted in one place, `cursor.py`.

### 4.9 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as TreeRule or ServiceRule
    participant Src as source
    participant Shared as shared fact (e.g. services, definitions)
    Orch->>Rule: check(source)
    Rule->>Src: tree? (None if the file does not parse)
    alt no tree
        Rule-->>Orch: Outcome(applicable=False)
    else complete_only and component
        Rule-->>Orch: Outcome(applicable=False)
    else
        Rule->>Shared: question (e.g. "defined networks")
        Shared-->>Rule: answer, with positions
        Rule-->>Orch: Outcome(True, findings)
    end
```

The guard lives in the base class (`TreeRule`, `ServiceRule`), so a rule author cannot forget it.

### 4.10 Shared facts and the layering

```mermaid
flowchart BT
    subgraph foundation["Foundation: imports nothing outside itself"]
        yaml["yaml/"]
        names["names"]
        interp["interpolation"]
        standard["standard"]
        exits["exits"]
    end
    subgraph input["Input"]
        sources["sources"]
        values["values"]
        catalogue["catalogue"]
        deadline["deadline"]
        schema["schema/"]
    end
    subgraph facts["Shared facts"]
        services["services"]
        definitions["definitions"]
        sensitive["sensitive"]
        variables["variables"]
    end
    subgraph rules["Rule base and rules"]
        base["rules/base"]
        helpers["rules/opaque, rules/undefined"]
        family["rules/(family)"]
        registry["rules/registry"]
    end
    subgraph run["Run"]
        orch["orchestrator"]
        verdict["verdict"]
    end
    subgraph iface["Interface"]
        cli["cli, __main__"]
    end
    input --> foundation
    facts --> foundation
    base --> services
    base --> sources
    helpers --> base
    helpers --> definitions
    family --> base
    family --> helpers
    family --> facts
    family --> foundation
    family --> schema
    family --> sources
    registry --> family
    orch --> base
    orch --> catalogue
    orch --> deadline
    orch --> sources
    verdict --> orch
    verdict --> catalogue
    cli --> orch
    cli --> verdict
    cli --> registry
    cli --> input
```

Only `rules/structure` uses `schema/` (STRUCT-002). A rule module imports the base, the helpers in `rules/` (4.4) and the facts, never another rule module. `tests/test_architecture.py` fails on any other import.

### 4.11 Class shape of the schema validator

```mermaid
classDiagram
    class Keyword { <<abstract>> +name +check(node, schema, path, ctx) Problems }
    class KeywordRegistry { +register(keyword) +get(name) Keyword +names() }
    class Validator { +validate(node, schema, path) Problems +is_valid(node, schema) +resolve(reference) +evaluated(node, schema) }
    class Problem { +path +message +line +column }
    Keyword <|-- ScalarKeywords : type, enum, pattern, minimum, maximum
    Keyword <|-- ObjectKeywords : properties, patternProperties, additionalProperties, required, unevaluatedProperties
    Keyword <|-- ArrayKeywords : items, uniqueItems
    Keyword <|-- CombinatorKeywords : allOf, anyOf, oneOf
    Keyword <|-- RefKeyword : ref
    KeywordRegistry o-- Keyword
    Validator o-- KeywordRegistry : dispatches
    Validator ..> Problem : returns
```

There are 16 keyword classes; the four groups above are the modules of `schema/keywords/` that hold several. Annotations (`$schema`, `title`, `description` and the like) are read and ignored. Only local `#/` references are followed.

## 5. The flow for one file

1. `sources.load` reads the declared files (paths relative to the root, `/` separators, sorted by path in byte order, repeated paths read once) and parses each. The command line then asks `sources.environment_for` for each file's env file: `.env`, then `default.env`, in the file's own folder, or the file given with `--env-file`, which applies to every file (decision 013). With no env file the file is checked with no values. An unreadable file, a file outside the root, or a missing `--env-file` file is exit 2.
2. The orchestrator takes each file in turn, with its own time limit, and runs every rule in ID order.
3. Byte-level rules read the raw bytes (STRUCT-004, STRUCT-005).
4. A file that did not parse fails STRUCT-001, and every tree rule is not applicable.
5. The schema validator checks the tree (STRUCT-002), for a complete file or a component.
6. The other rules read the tree and the declared kind. ENV-005 reads the file's env values.
7. The orchestrator joins findings to the catalogue and orders them. The verdict renders them.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix from the catalogue:

```text
bad.yaml:6:17  CMP-SECRET-005  (P1, P2, P7)
  Found: `PASSWORD` must be a path under /run/secrets/, not a literal, a reference or no value
  Why: A secret in a compose file is in version control; a secret in `.env` or the host environment is inherited by every process and shown by `docker inspect`. A file under `/run/secrets/` is mounted read-only into that container only.
  Fix: Define a top-level `secrets:` entry with `file:`, list it under the service's `secrets:`, and point the `_FILE` variable at `/run/secrets/NAME`.
```

In JSON the same finding carries `rule`, `principles`, `location` (line and column), `detail`, `reason`, `fix` and `result`. The header records the checker, standard and constitution versions, the schema pin (`schemaCommit`, `schemaSha256`), `rulesInStandard`, `rulesChecked`, the inputs and the env files used (`envFiles`). Every finding from every failing sample must have all these fields (test strategy, section 1).

The overall wording is "conforms to the Compose standard, version 1", never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
| --- | --- |
| The file does not parse. | Fails STRUCT-001 at the error's line and column; exit 1. Tree rules are not applicable. |
| Bytes are not line feed (LF) terminated 8-bit Unicode Transformation Format (UTF-8) without a byte-order mark. | Fails STRUCT-004; exit 1. |
| No kind declaration | Fails STRUCT-005; exit 1. |
| A file does not conform to the schema. | Fails STRUCT-002 at the offending key or value; exit 1. |
| A file uses `include:` or `extends:`. | Fails STRUCT-006; the checker follows neither; exit 1. |
| A file is outside the root, unreadable or missing, or the file named by `--env-file` is missing. | No report; exit 2 and a message on standard error. |
| A rule raises, or the 5-second limit is reached. | Exit 3, the rule or file named. |
| The file nests more than the limit. | Fails STRUCT-001; exit 1. |

## 8. Determinism

Same standard, inputs (files and env files) and checker version give byte-identical output. No environment, locale, hostname or network. The only clock is the per-file time limit. Files are sorted by path.

## 8a. Hostile and large input

The checker reads files it did not write.

| Threat | Defence | Proved by |
| --- | --- | --- |
| The file is run, sourced or evaluated. | The checker executes nothing. No process, `eval`, `exec` or network module may be imported. The checker reads interpolation but never expands it. | `tests/test_architecture.py`; `tests/test_safety.py` |
| The file names a path outside the inputs (`include:`, `extends:`, `env_file:`). | The checker reads none of them. `include:` and `extends:` fail STRUCT-006. | `tests/test_safety.py` |
| Deep nesting | More than 64 levels fails STRUCT-001 (decision 009) | `tests/test_limits.py`, at and beyond the limit |
| A very large or slow file | Each file may take 5 seconds, then exit 3 (decision 015 of Bash, as here). | `tests/test_limits.py`, with a clock the test controls |
| Bytes that are not text | Byte-order mark, carriage return and line feed (CRLF) and invalid UTF-8 are reported by STRUCT-004. | `tests/test_encoding.py` |
| A rule with a defect | A rule that raises gives exit 3, never a pass. | `tests/test_orchestrator.py` |
| Output that differs by machine | No environment, locale, host or network; sorted files and findings; paths relative to the root | `tests/test_determinism.py` |
| Anchors and aliases that multiply a file's size | The checker does not resolve them (STRUCT-007 fails them), so no expansion can happen. | `tests/test_limits.py` |

The checker does not defend against two things. A file can be valid but wrong for the application (outside scope, PRD section 6). A very large file can fit in the time limit yet use a lot of memory.

## 9. Open points

| Point | Resolution | Where |
| --- | --- | --- |
| Docker dependency and PRD amendment | Dropped. The schema is built in; the PRD is unchanged. Agreed. | Decision 002 |
| Compose version policy | Replaced by one pinned schema version. Agreed. | Decision 003 |
| Configuration | None. Agreed. | Decision 004 |
| Rules that cannot be judged | Mechanical tests. Agreed. | Decision 005 |
| Rules Docker also enforces | No longer applies. | Decision 006 |
| Files read by the checker | `include:` and `extends:` forbidden and not followed; `env_file:` never read; the env file is the one extra input, found beside each file or named by `--env-file`. | Decisions 007 and 013 |
| The YAML subset | No anchors, aliases, merge keys or extra documents (PRD section 14); banned by STRUCT-007, never resolved. Agreed. | Decision 008 |
| Canonical layout (PRD section 14) | LAYOUT-001 (top-level order) and LAYOUT-002 (service key order). Agreed. | Decision 008 |

No point is open. Decisions 007 (amended by 010 and 013: the env file is found beside each file, and `--env-file` overrides it) and 009 are agreed. Under decision 009, acceptance criteria (AC) AC9 and AC12 apply, and the nesting limit is 64.

## 10. Built, and where the build differs from this design

Built: every module of section 4.1, the parser (4.8), the rule interface (4.2), the schema validator (4.11), the layering (4.4, enforced by `tests/test_architecture.py`), the verdict (6), the exit codes (7) and the hostile-input defences (8a). All 43 rules are in the registry, with golden samples for every clause. Secrets management (decision 014) adds `sensitive`, `variables`, the helper `rules/opaque` (an alias or merge key in a section a rule reads is reported, not passed) and the rules SECRET-007 and SECRET-008 (`rules/secret`).

Differences from the design text, each recorded where it was decided:

| Design says | Built | Why and where |
| --- | --- | --- |
| `schema.py` (section 10, step 2) | a package, `schema/`, one class per keyword (4.11) | section 4.11 specifies one class per keyword, in the `schema/keywords/` package. |
| `Source` holds the tree once the parser is built | `sources.load` parses each file: `tree`, `parse_error`, `marks`, and the env values (`env`). | phase 1 and phase 3 plan (P2-1, P3-6) |
| the env file is a path relative to the current directory | a path relative to `--root`, inside it | decision 010 |
| `ServiceRule` built with the services fact (F-5, F-7) | built in phase 4, with `services.py` | delivery plan F-5, F-7 |
| env-file values read by `values.py` (F-4) | built in phase 8; each `SourceFile` carries the values | delivery plan F-4 |
| scalar typing of the schema (not stated) | YAML 1.2 core typing; a bare `${NAME}` accepted where a string, number, integer or boolean is expected | decision 011 (agreed 16 November 2026) |
| the time limit checked per file | checked before and after each rule, not inside one rule | delivery plan P2-7 |

Not built: nothing in the design. Coverage: line coverage 100 per cent (`make py-coverage`) and branch coverage 100 per cent on the if, for and while arcs (`make py-branch`). The test strategy, section 4, records the reference results for the schema validator.
