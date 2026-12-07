# Dockerfile checker: solution design

<!-- toc -->

- [1. Goal](#1-goal)
- [2. Decisions taken](#2-decisions-taken)
- [3. Scope (version 1)](#3-scope-version-1)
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
  - [4.10 Layering](#410-layering)
  - [4.11 Rule stages and report order](#411-rule-stages-and-report-order)
- [5. The flow for one file](#5-the-flow-for-one-file)
- [6. The verdict](#6-the-verdict)
- [7. Exit codes and failure modes](#7-exit-codes-and-failure-modes)
- [8. Determinism](#8-determinism)
- [8a. Hostile and large input](#8a-hostile-and-large-input)
- [9. Open points](#9-open-points)
- [10. Built, and where the build differs from this design](#10-built-and-where-the-build-differs-from-this-design)
- [References](#references)

<!-- tocstop -->

Version 1.0, 21 November 2026 (approved by Jon on 21 November 2026). Built and released as 1.0.0 (section 10 records where the build differs). Owner and approver: Jon Belinfante.

The rules are in [dockerfile-standard.md](../dockerfile-standard.md) (version 1, 52 rules, approved 21 November 2026) and live in `dockerfilecheck/data/rules.json`. This document says how the checker is built. It follows the pattern of the Bash and Compose checkers; it does not share code with them (decision 003). **It rests on the Product Requirements Document (PRD) amendment of decision 002, approved by Jon and applied as PRD v1.6 on 21 November 2026.**

## 1. Goal

A deterministic checker judges whether a Dockerfile is written to a house standard. The aim is that images are built from pinned bases, run as a stated non-root user, install and copy things carefully, keep secrets out, and keep shell in `RUN` simple enough to read. The checker never builds an image, never runs `docker` or any command in the file, and never judges whether the image works (PRD section 6).

## 2. Decisions taken

| Decision | Detail |
|---|---|
| The standard | The standard has 52 rules in 15 families. Jon approved them on 21 November 2026 (49, then RUN-009, SEC-005 and SEC-006 the same day). The decisions behind them are Dockerfile decision 001. |
| Embedded shell | A `RUN` is *simple* (at most five commands; no `if`, loop, `case`, function, here-document, `eval`, `sudo` or `cd`; no pipe into a shell) or it is a script held outside the Dockerfile and checked by the Bash checker. The Dockerfile checker never calls the Bash checker. This departed from PRD sections 7 (UC3), 8, 10, 11, 14 and 16 (AC19, AC20); PRD v1.6 (21 November 2026) records the change (decision 002). A pipe is allowed only under `pipefail` (RUN-009), which replaces the PRD's strict-mode `SHELL` requirement. |
| Independent of Bash and Compose | Its own copy of every module; no import of `bashcheck` or `composecheck`. Only the specification is shared. Decision 003. |
| No configuration | No `--config`, no thresholds. Decision 004. |
| One file at a time | The caller names each Dockerfile (never guessed: `Dockerfile`, `app.Dockerfile`, `Dockerfile.dev` are all accepted when named). No cross-file checks: the checker does not open `COPY` sources, a `.dockerignore`, a script or a base image (PRD section 6). |
| Own parser | It uses only the standard library (Bash decision 008). It has its own parser for the Dockerfile format, which keeps line and column and reads logical lines, directives, flags, exec and shell form and here-documents. A small shell tokeniser covers the one place where the standard looks inside shell. Decision 005. |
| Rules by target | Each rule declares `linux` or `any`. A Windows file (read from the base image and the `escape` directive) gets the generic rules and a single STRUCT-007 finding, and the Linux rules are not applicable. A Windows profile is planned. Decision 006. |
| Every rule runs on every file | As in Bash and Compose. The caller cannot select, skip or add rules. A rule with nothing to check, or outside the file's target, returns `applicable=False`. |
| Pass or fail only | No warning tier. Unparseable input fails under STRUCT-001. |
| Same exit codes | 0 conforms, 1 does not, 2 usage or input error, 3 the checker did not run (an internal error or the 5-second limit): one line on standard error, no report. |
| Docker's own checks | `docker buildx build --check` overlaps eight rules. It is not used or called (it needs Docker). After the build, it is run over the sample corpus as a cross-check. |
| Corpus-driven | The sample corpus (`docker/corpus/`, 132 Dockerfiles) is a test. Every good file and every near-miss passes. Every failing file fails with the rule the manifest names. Test strategy, section 6. |

## 3. Scope (version 1)

In: one Dockerfile per judgement, Linux images and the 52 rules. Output comes as text and as JavaScript Object Notation (JSON). The commands are `check`, `rules`, `explain` and `version`.

Out: building or running anything. Also out: a `.dockerignore` or any other file, shell scripts called from the Dockerfile (the Bash checker's job), Windows images (a later profile, decision 006) and Docker Compose files (the Compose checker). Also out: `# check=skip=` (read, never honoured) and the optional trail (later, as in Bash decision 017).

## 4. Modular design and interfaces

The module design keeps that of the Bash and Compose checkers (Bash design sections 6.1, 6.2 and 6.9; Compose design section 4) and applies the principles of single responsibility, open/closed, Liskov substitution, interface segregation and dependency inversion (SOLID) to it. Each module has one job. Modules depend on interfaces, not on each other's internals. The layers form a one-way staircase, which `tests/test_architecture.py` enforces.

### 4.1 Components and their single responsibility

| Component | Module | Its one job | It must not |
|---|---|---|---|
| Parser | `parser/` (`lines`, `directives`, `instructions`, `heredoc`, `jsonform`, `quoting`, `shellstate`, `shell`, `words`, `tree`, `errors`, `parser`) | Turn bytes into a tree of instructions with positions | Know the standard; resolve, expand or run anything |
| Source | `sources.py` | Hold one file's bytes, text, lines and (once) its tree; the only module that reads the input files | Judge anything |
| Shared facts | `stages.py`, `images.py`, `shellfacts.py`, `sensitive.py`, `target.py`, `names.py`, `standard.py` | Answer one question each (4.4) | Judge anything |
| Rule | `rules/<topic>.py`, one module for one or more families (`baseimage`, `copying`, `packages`, `run`, `secret`, `structure` and others) | Say where one file breaks one rule | Read files, see other rules, or know the reason or fix |
| Registry | `rules/registry.py` | List the rule classes | Hold any rule logic |
| Catalogue | `catalogue.py` | Hold each rule's text, why, fix, principles, stage and target from `rules.json` | Run anything |
| Deadline | `deadline.py` | The per-file 5-second limit; the only clock | Anything else |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue, order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |
| Command-line interface (CLI) | `cli.py`, `__main__.py`, `exits.py` | Arguments, output, exit codes (`exits.py` holds the four values); the composition root that builds the objects above | Anything else |

`standard.py` holds the lists the rule texts quote (sensitive words, location and checksum endings, secrets file names, administration ports, the tag pattern, the five-command limit, the shell keywords). A test fails if a list and its rule text disagree.

### 4.2 The rule interface

Every rule is a class with a `rule_id` and one hook. The base class owns `check`, so a rule cannot override it.

| Base | A rule writes | The base supplies |
|---|---|---|
| `Rule` | `check_source(source) -> Outcome` | The target guard. For the byte rules (STRUCT-002). |
| `TreeRule` | `check_tree(dockerfile, source) -> Outcome` | The parse guard (not applicable when the file does not parse) and the target guard. For whole-file rules (BASE, STAGE-002, STRUCT-003 to 007, LAYER). |
| `StageRule` | `check_stage(stage, dockerfile, source) -> Outcome` | `TreeRule`'s guards and the walk over stages; `final_only = True` restricts it to the final stage (USER, CMD, COPY-003). |
| `InstructionRule` | `check_instruction(instruction, stage, dockerfile, source) -> Outcome` | `TreeRule`'s guards and the walk over the instructions of one keyword or a tuple of keywords (`keyword = "RUN"`), described by a `Scope` (`keywords`, `include_preamble`, `final_only`). For the COPY, SEC, STRUCT, STAGE, CMD, MISC and verification rules. |
| `RunRule` | `check_run(instruction, stage, dockerfile, source) -> Outcome` | `TreeRule`'s guards and the walk over each `RUN`, judged only when its effective shell is `/bin/sh` or bash; it supplies the analysed shell (4.4). For PKG, RUN and SEC. |

`Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns. A rule's `check` never sees another rule, the catalogue, the clock or the environment. The `targets` attribute of a rule (`linux` or `any`) comes from the catalogue; the base turns a mismatch into `applicable=False`.

### 4.3 SOLID, applied

- **Single responsibility.** One module per concern (4.1). A parser file is one construct (`lines`, `heredoc`, `jsonform`); a rule is one class.
- **Open/closed.** A new rule is a new class in its family module and one line in the registry. A new instruction rule needs no change to the walk. The Windows profile adds a target value and rules, and edits no existing rule.
- **Liskov substitution.** Every base keeps the `check` contract (4.2), so the orchestrator treats all rules alike.
- **Interface segregation.** An `InstructionRule` gets one instruction, its stage and the file, not the source object. The parser is given bytes and returns a tree; it knows nothing of rules.
- **Dependency inversion.** The orchestrator takes the catalogue, the list of rules and a deadline factory as arguments. The CLI builds them (the composition root). Rules depend on the base and the shared facts, not on `sources.py` or `cli.py`.

### 4.4 Shared facts, and the layering

Several rule families ask the same question. Each answer is computed once, in one module, and judges nothing:

| Module | The question it answers | Used by |
|---|---|---|
| `stages` | What are the stages, their names, their base references, the final stage? Which `ARG`s are global and which a stage declares? Is a `WORKDIR` set at this point (or inherited from a named stage)? Which stage does `COPY --from` name? | STAGE, USER, CMD, COPY, ENV-002, MISC-002, BASE-004 |
| `images` | What are the registry, name, tag and digest of a reference, resolved with the `ARG` defaults? Is it pinned (major.minor, a date stamp or a digest)? | BASE-001 to BASE-004 |
| `shellfacts` | For a `RUN` (shell or exec form): how many commands? Which constructs does it contain? Which pipes does it have, and into what? Which words are `curl`, `wget`, `eval`, `sudo`, `cd`, `chmod`, `apt-get`, `apk`, `pip`, `npm`, `go`? Is the effective shell `/bin/sh` or bash? | RUN, PKG, MODE, SEC-002, SEC-004 |
| `sensitive` | Is a name sensitive (a whole `_` part is PASSWORD, KEY, ...)? Does it end in a location or checksum word? | SEC-001 |
| `target` | Is this file `linux` or `windows` (base image, `escape` directive)? | the target guard; STRUCT-007 |
| `standard` | The house lists quoted in rule texts | all of the above |

The layering, from the bottom up:

1. **Foundation:** `parser/`, `standard`. Import nothing of the checker (the parser imports `standard` for the instruction list only).
2. **Input:** `sources`, `catalogue`, `deadline`. Import the foundation.
3. **Shared facts:** `stages`, `images`, `shellfacts`, `sensitive`, `target`, `names`. Import the foundation and the tree.
4. **Rule base and rules:** `rules/base`, `rules/<topic>`, `rules/registry`. A rule imports the base and the facts, and never another rule. Two imports between rule modules are accepted, as shipped in 1.0.0: `rules/copying` takes `PIP_VALUE_OPTIONS` from `rules/packages`, and `rules/secret` takes `copy_sources` from `rules/copying`.
5. **Run:** `orchestrator`, `verdict`.
6. **Interface:** `cli`, `__main__`. The only composition root.

`tests/test_architecture.py` holds this as an explicit table of allowed imports (as in Bash and Compose) and fails on any other import.

### 4.5 Class shape

```mermaid
classDiagram
    class Rule { +rule_id +targets +check_source(source) Outcome }
    class TreeRule { +check_tree(dockerfile, source) Outcome }
    class StageRule { +final_only +check_stage(stage, dockerfile, source) Outcome }
    class InstructionRule { +keyword +include_preamble +final_only +check_instruction(instruction, stage, dockerfile, source) Outcome }
    class RunRule { +check_run(instruction, stage, dockerfile, source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    class Dockerfile { +directives +comments +preamble +stages +instructions }
    class Stage { +index +name +base +from_instruction +instructions +is_final }
    class Instruction { +keyword +flags +args +at +args_at +command +heredocs +onbuild }
    class Orchestrator { +check(sources) Verdict }
    class Catalogue { +rule(id) RuleInfo +has(id) }
    class Verdict
    Rule <|-- TreeRule
    TreeRule <|-- StageRule
    TreeRule <|-- InstructionRule
    TreeRule <|-- RunRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Dockerfile o-- Stage
    Stage o-- Instruction
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator --> Verdict : builds
```

### 4.6 How the components interact for one file

```mermaid
sequenceDiagram
    participant CLI as cli
    participant Src as sources
    participant Orch as orchestrator
    participant Rule as rule (each, in ID order)
    participant Cat as catalogue
    participant Ver as verdict
    CLI->>Src: load(root, files)
    Src-->>CLI: sorted SourceFile list (bytes, tree or parse error)
    CLI->>Orch: check(sources)
    loop each file
        loop each rule
            Orch->>Cat: rule(id): stage, targets
            Orch->>Rule: check(source) (hook chosen by base)
            alt not applicable (no tree, other target, nothing to check)
                Rule-->>Orch: Outcome(applicable=False)
                Orch->>Orch: record in rulesNotApplicable
            else
                Rule-->>Orch: Outcome(applicable, findings)
                Orch->>Cat: why, fix, principles
                Orch->>Orch: build complete findings
            end
        end
        Orch->>Orch: sort by stage, line, column, rule
    end
    Orch->>Ver: finalise header and findings
    Ver-->>CLI: render text or JSON
```

### 4.7 Separation of concerns

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue, joined by the orchestrator.
- **Order versus judgement.** Rules run in identifier (ID) order and findings are sorted by the orchestrator. No rule affects another rule's result.
- **Applicability is explicit.** `Outcome(applicable=False)` means nothing to check, or not this target. It cannot fail a file.
- **Faults are loud.** An exception inside a rule becomes an internal error (exit 3), never a pass.
- **The orchestrator is small.** It holds no rule logic and does no input or output.
- **Input is in one place.** Only `sources.py` and `catalogue.py` open files, and only the files they are given.
- **The parser knows no rules.** It reports what a file says; what it should say is the rules' business.

### 4.8 The parser's components

```mermaid
flowchart TD
    Bytes[bytes] --> Parser[parser.py: the only entry point]
    Parser --> Lines[lines.py: physical lines, continuations, comments, escape character]
    Parser --> Directives[directives.py: syntax, escape, check]
    Lines --> Instr[instructions.py: keyword, flags, arguments, ONBUILD]
    Instr --> Heredoc[heredoc.py: bodies of RUN, COPY, ADD]
    Instr --> Json[jsonform.py: exec form or shell form]
    Instr --> Shell[shell.py: commands, pipes, constructs of a shell-form RUN]
    Parser --> Errors[errors.py: ParseError with line and column]
    Parser --> Tree[tree.py: Dockerfile, Stage, Instruction, Heredoc, ShellCommand]
```

Each module has one construct. `shell.py` is a tokeniser, not an interpreter (decision 005). It splits commands and recognises the listed constructs. It never expands, evaluates or sources. The parser alone counts the nesting limit (64, for command substitution).

### 4.9 Workflow of a rule against the tree

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as InstructionRule
    participant Src as source
    participant Shared as shared fact (stages, shellfacts)
    Orch->>Rule: check(source)
    Rule->>Src: tree? (None if the file does not parse)
    alt no tree, or the file's target is not the rule's
        Rule-->>Orch: Outcome(applicable=False)
    else
        loop each stage (final only if final_only), each instruction of the keyword
            Rule->>Shared: question (e.g. "commands of this RUN")
            Shared-->>Rule: answer, with positions
        end
        Rule-->>Orch: Outcome(applicable if any instruction was seen, findings)
    end
```

The guards live in the base classes, so a rule author cannot forget them. An `InstructionRule` is applicable when the file has at least one instruction of its keyword in scope: a file with no `RUN` gives RUN-001 nothing to check.

### 4.10 Layering

```mermaid
flowchart BT
    subgraph foundation["Foundation: imports nothing of the checker"]
        parser[parser/]
        standard[standard]
    end
    subgraph input["Input"]
        sources[sources]
        catalogue[catalogue]
        deadline[deadline]
    end
    subgraph facts["Shared facts"]
        stages[stages]
        images[images]
        shellfacts[shellfacts]
        sensitive[sensitive]
        target[target]
    end
    subgraph rules["Rule base and rules"]
        base[rules/base]
        family[rules/family]
        registry[rules/registry]
    end
    subgraph run["Run"]
        orch[orchestrator]
        verdict[verdict]
    end
    subgraph iface["Interface"]
        cli[cli, __main__]
    end
    input --> foundation
    facts --> foundation
    base --> facts
    base --> input
    family --> base
    family --> facts
    registry --> family
    orch --> base
    orch --> catalogue
    orch --> deadline
    verdict --> orch
    cli --> orch
    cli --> registry
    cli --> input
```

A rule imports the base and the facts, never another rule, with the two exceptions of 4.4. `tests/test_architecture.py` holds the table of allowed imports and fails on any other.

### 4.11 Rule stages and report order

Findings are reported in four fixed stages, then by file and position, so the output order is always the same. The stages decide order only, never whether a rule runs (as in Bash).

| Stage | Families |
|---|---|
| 1. Input | STRUCT-001, STRUCT-002, STRUCT-003 |
| 2. Format | STRUCT-004, STRUCT-005, STRUCT-007, LABEL, ENV-001 |
| 3. Structure | STRUCT-006, BASE, STAGE, USER, CMD, COPY, LAYER, ENV-002, MISC |
| 4. Constructs | PKG, RUN, SEC, HLTH, MODE |

## 5. The flow for one file

1. `sources.load` reads the declared files (paths relative to the root, `/` separators, sorted by path in byte order, repeated paths read once). An unreadable file or a file outside the root is exit 2.
2. The orchestrator takes each file in turn, with its own time limit.
3. The byte rule runs on the raw bytes (STRUCT-002).
4. The parser builds the tree. If it fails, the file fails STRUCT-001 and every tree rule is not applicable.
5. The target is read from the tree. A Windows file gets the generic rules; the Linux rules are not applicable (decision 006).
6. The other rules run on the tree.
7. Findings are joined to the catalogue, ordered, and rendered.

## 6. The verdict

A rule reports where and what. The orchestrator adds the reason and the fix from the catalogue:

```
docker/bad.Dockerfile:1:6  DKF-BASE-001  (P1, P2)
  Found: the base image of stage 1 has no tag or digest
  Why: An untagged image means `latest`, which changes without notice.
  Fix: Add a version tag, for example `python:3.12.4-slim-bookworm`.
```

**No value is ever printed back.** The verdict goes to terminals, continuous integration (CI) logs, the plugin hook (and so to the model) and stored JSON, so a secret that sits in a Dockerfile must not come out in it. A finding names the instruction, the variable, the key or the flag, and never the text of its value. In particular, a sensitive `ENV` or `ARG` is reported by name. The checker never echoes the user and password of a URL (SEC-002); it reports only that the URL carries them. A parse error quotes at most the offending keyword, never the line. A `RUN` that breaks a limit is reported by position and the construct's name (`for`, `eval`, a pipe into a shell), never by its text. The same holds for the trail, standard error and the exit 2 and 3 messages. This is a design requirement for all three flavours, and the tests check it (test strategy, section 4).

In JSON the same finding carries `rule`, `principles`, `location` (line and column), `detail`, `reason`, `fix` and `result`. Each file also carries its `target`. The header records the checker name, checker version, standard version, constitution version, `rulesInStandard`, `rulesChecked` and the inputs. There is no nested location and no second version in the header (decision 002). The overall wording is "conforms to the Dockerfile standard, version 1", never "this file is good".

## 7. Exit codes and failure modes

| Situation | Outcome |
|---|---|
| The file does not parse (unknown instruction, broken continuation, a bad directive) | Fails STRUCT-001 at the error's line and column; exit 1. Tree rules are not applicable. |
| Bytes are not Unicode Transformation Format 8-bit (UTF-8) text with line feed (LF) line endings and no byte-order mark. | Fails STRUCT-002; exit 1. |
| A Windows base image or a backtick `escape` directive | Fails STRUCT-007 as unsupported by this version; the Linux rules are not applicable; exit 1. |
| A `RUN` beyond the simple limits | RUN-001 to RUN-008 report it; the fix says to move it to a script; exit 1. |
| A file is outside the root, unreadable or missing | No report; exit 2 and a message on standard error. |
| A rule raises, or the 5-second limit is reached | Exit 3, the rule or file named. |
| Command substitution nests more than the limit | Fails STRUCT-001; exit 1. |

## 8. Determinism

Same standard, input and checker version give byte-identical output. No environment, locale, hostname or network. The only clock is the per-file time limit. Files are sorted by path.

## 8a. Hostile and large input

The checker reads files it did not write.

| Threat | Defence | Proved by |
|---|---|---|
| The file is run, built or fetched | Nothing is executed. No process, `eval`, `exec` or network module may be imported. A `RUN`, an `ADD` of a Uniform Resource Locator (URL) and a `FROM` image are read as text, never used. | `tests/test_architecture.py`; `tests/test_safety.py` |
| The file names a path (`COPY`, `ADD`, a here-document target) | None is opened. | `tests/test_safety.py` |
| Deep nesting in `$(...)` | More than 64 levels fails STRUCT-001 | `tests/test_limits.py`, at and beyond the limit |
| A very large or slow file | Each file may take 5 seconds, then exit 3. | `tests/test_limits.py`, with a clock the test controls |
| Bytes that are not text | Byte-order mark, carriage return and line feed (CRLF) and invalid UTF-8 are reported by STRUCT-002. | `tests/test_encoding.py` |
| A rule with a defect | A rule that raises is exit 3, never a pass. | `tests/test_orchestrator.py` |
| A secret in a value printed back in a finding | A finding names, never quotes, a value (section 6); a planted marker must appear in no output. | `tests/test_no_secret_in_output.py` |
| A `# check=skip=` directive used as a waiver | Read and never honoured (F5) | `tests/test_safety.py` (`TheNoWaivers`) |
| A here-document or comment that looks like a command | The parser keeps `COPY` here-document bodies and comments as data. | `tests/test_parser.py`, the near-miss corpus |
| Output that differs by machine | No environment, locale, host or network; sorted files and findings; paths relative to the root | `tests/test_determinism.py` |

The checker does not defend against two things. The first is a Dockerfile that is valid but wrong for the application (outside scope, PRD section 6). The second is a very large file that fits in the time limit but uses a lot of memory.

## 9. Open points

| Point | State | Where |
|---|---|---|
| Embedded shell and the PRD amendment | Approved 21 November 2026; PRD v1.6 | Decision 002 |
| Pipes and `pipefail` (a pipe into `tar` hides a failure on its left) | Decided: RUN-009 added | Decision 002, standard |
| The rules | Approved 21 November 2026 | Dockerfile decision 001, the standard |
| Independence | Approved 21 November 2026 | Decision 003 |
| No configuration | Approved 21 November 2026 | Decision 004 |
| What the parser reads and only reports | Approved 21 November 2026 | Decision 005 |
| Targets and the Windows profile | Approved 21 November 2026 | Decision 006 |
| Name of the package and the tags | `dockerfilecheck`, `dockerfile-vX.Y.Z`, `DKF-` | Approved with decision 003 |
| Whether the shell tokeniser counts the commands inside `$(...)` | Yes, so nothing hides inside one (decision 005) | Approved with decision 005 |

## 10. Built, and where the build differs from this design

Phase 0 (tooling and the package skeleton) is built: `dockerfilecheck/version.py`, the Makefile, the clause tool, the shared coverage tool (vendored; Repository decision 004) and the architecture test. Phase 1 (the parser) is built: `parser/` as in 4.8, with `standard.py`; see the delivery plan, section 6, for the three small changes from this design. Phase 0b (the shared facts) is built: `standard.py`, `stages.py`, `images.py`, `shellfacts.py`, `sensitive.py`, `target.py`. Phase 2 (source, catalogue, rule base, deadline, verdict, orchestrator, command line) phase 3 (the STRUCT rules) and phase 4 (BASE, STAGE, USER, CMD) phase 5 (PKG, COPY, LAYER) phase 6 (RUN) and phase 7 (SEC, HLTH, LABEL, ENV, MODE, MISC) are built: all 52 rules; phases 8 (acceptance) and 9 (build, CI and release) are built too. Phase 10 is partly done. The Claude plugin (decision 008), the cross-check with `docker buildx build --check` and the Bash check of the corpus scripts (`make py-scripts`) are built. Validation on real public Dockerfiles is not done. The delivery plan, section 6, is the status.

## References

- Standard: [dockerfile-standard.md](../dockerfile-standard.md)
- Decisions: `docker/docs/decisions/`
- Test strategy: [dockerfile-checker-test-strategy.md](dockerfile-checker-test-strategy.md)
- Delivery plan: [dockerfile-checker-delivery-plan.md](dockerfile-checker-delivery-plan.md)
- Sample corpus: `docker/corpus/` (`SOURCES.md`, `NOTES.md`, `FAILURES.md`)
- Bash design: `bash/docs/design/bash-checker-solution-design.md`
- Compose design: `docker-compose/docs/design/compose-checker-solution-design.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
- Constitution: `docs/deterministic-standards-constitution.md`
