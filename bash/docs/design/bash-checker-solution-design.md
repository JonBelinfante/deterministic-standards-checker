# Bash checker: solution design

<!-- toc -->

- [1. The design in one page](#1-the-design-in-one-page)
- [2. From requirement to design](#2-from-requirement-to-design)
- [3. Design choices and decisions](#3-design-choices-and-decisions)
  - [3.1 Python, standard library only (decision 008)](#31-python-standard-library-only-decision-008)
  - [3.2 The checker's own parser](#32-the-checkers-own-parser)
  - [3.3 One class per rule](#33-one-class-per-rule)
  - [3.4 rules.json as the single source of rule words](#34-rulesjson-as-the-single-source-of-rule-words)
  - [3.5 Rule families and stages](#35-rule-families-and-stages)
  - [3.6 The orchestrator pattern](#36-the-orchestrator-pattern)
  - [3.7 Configuration holds numbers only](#37-configuration-holds-numbers-only)
  - [3.8 Tiers, so small scripts stay small](#38-tiers-so-small-scripts-stay-small)
  - [3.9 One reproducible file (decision 013)](#39-one-reproducible-file-decision-013)
  - [3.10 Other decisions](#310-other-decisions)
  - [3.11 Alternatives considered](#311-alternatives-considered)
  - [3.12 The runtime library (decision 023: built, standard version 6)](#312-the-runtime-library-decision-023-built-standard-version-6)
  - [3.13 The run log and signals (decision 024, standard version 7)](#313-the-run-log-and-signals-decision-024-standard-version-7)
- [4. How the standard's "what good looks like" is achieved](#4-how-the-standards-what-good-looks-like-is-achieved)
- [5. The flow through the code](#5-the-flow-through-the-code)
- [6. The rules engine](#6-the-rules-engine)
  - [6.1 Components and their single responsibility](#61-components-and-their-single-responsibility)
  - [6.2 Class shape](#62-class-shape)
  - [6.3 How the components interact for one file](#63-how-the-components-interact-for-one-file)
  - [6.4 Separation of concerns](#64-separation-of-concerns)
  - [6.5 The parser's components](#65-the-parsers-components)
  - [6.6 Workflow of a rule with the parser](#66-workflow-of-a-rule-with-the-parser)
  - [6.7 Workflow inside the parser](#67-workflow-inside-the-parser)
  - [6.8 What a rule reads: the source and the outline](#68-what-a-rule-reads-the-source-and-the-outline)
  - [6.9 Shared facts and the layering of modules](#69-shared-facts-and-the-layering-of-modules)
  - [6.10 Stages and tiers in one run](#610-stages-and-tiers-in-one-run)
  - [6.11 Rules that judge names and promises (decision 018)](#611-rules-that-judge-names-and-promises-decision-018)
- [7. When a rule is violated: explanation and fix](#7-when-a-rule-is-violated-explanation-and-fix)
  - [7.1 A complete verdict](#71-a-complete-verdict)
  - [7.2 Exit codes and failure modes](#72-exit-codes-and-failure-modes)
- [8. How logging works](#8-how-logging-works)
  - [8.1 In the scripts being checked](#81-in-the-scripts-being-checked)
  - [8.2 In the checker itself](#82-in-the-checker-itself)
  - [8.3 The optional trail of every rule execution](#83-the-optional-trail-of-every-rule-execution)
- [9. How the requirements are met](#9-how-the-requirements-are-met)
  - [9.1 Functional requirements](#91-functional-requirements)
  - [9.2 Acceptance criteria](#92-acceptance-criteria)
  - [9.3 Success measure](#93-success-measure)
- [10. Reuse by the other flavours](#10-reuse-by-the-other-flavours)
- [11. Known limits and open points](#11-known-limits-and-open-points)
- [12. Hostile and large input](#12-hostile-and-large-input)
  - [12.1 What could go wrong, and the defence](#121-what-could-go-wrong-and-the-defence)
  - [12.2 The two limits](#122-the-two-limits)
  - [12.3 The time limit, stated precisely](#123-the-time-limit-stated-precisely)
  - [12.4 Performance](#124-performance)
  - [12.5 What the checker does not defend against](#125-what-the-checker-does-not-defend-against)
- [13. Not yet designed](#13-not-yet-designed)

<!-- tocstop -->

Status: current for version 1.1.0 · checked against the code on 7 December 2026 · Owner: Jon Belinfante. Where the build differs from this design, the decisions in `bash/docs/decisions/` say so.

Read with: the [Product Requirements Document (PRD) v1.7](../../../docs/prd-deterministic-standards-checker.md), the [constitution](../../../docs/deterministic-standards-constitution.md), the [Bash standard](../bash-standard.md) and the [test strategy](bash-checker-test-strategy.md).

The PRD says **what** the checker must do and why. The standard says **what good looks like** for a Bash script. This document says **how** the checker is designed to deliver both, and why each choice was made.

**Where to find what**

| You want to know | Read |
| --- | --- |
| What the checker is, in one page | 1 |
| How a requirement maps to a design choice, and what was given up | 2 and 3 |
| Which other options were considered and why they lost | 3.11 |
| How a run flows from file to exit code | 5 |
| How the rules engine works: components, the rule interface, the data a rule reads, shared facts, stages and tiers | 6 |
| How the parser works | 6.5 and 6.7 |
| How function names and read-only promises are judged | 6.11 |
| What a verdict looks like, and what every exit code and failure means | 7 |
| How a run leaves a durable, per-rule record for lineage, proof and audit | 8.3 |
| What happens with hostile or huge input, and the limits | 12 |
| How each requirement is met | 9 |
| What is not decided, not built or not proved | 11 and 13 |

## 1. The design in one page

The checker reads Bash scripts and answers one question for each: *is this written the way the standard says?* The answer is pass or fail, it is the same every time, and every failure comes with a reason and a fix.

Five ideas carry the design.

1. **One rule is one small class.** Each of the 177 rules is a Python class that looks at one script and says where it breaks that rule. It decides nothing else.
2. **The words live in data.** Each rule's text, reason, fix and principles are in one file, `bashcheck/data/rules.json`. The standard document is generated from the same file, so the document and the checker cannot disagree.
3. **The script is parsed once.** A parser inside the checker turns the text into a tree (the *outline*). Rules read the tree and shared facts about it. They never run the script.
4. **An orchestrator joins the pieces.** It runs every rule on every file in a fixed order, attaches each rule's reason and fix to what the rule found, and orders the result.
5. **A file passes only if no rule objects.** Whole-script quality is the sum of the rule results. There is no separate overall judgement, so every verdict can be traced to rules.

Two limits protect the checker from hostile or huge input: the parser refuses more than 64 levels of nesting, and one file may take at most five seconds (section 12).

```mermaid
flowchart LR
    files[/"Script files<br/>named by the caller"/] --> sources["sources<br/>read bytes, sort, relative paths"]
    sources --> parser["parser (outline)<br/>text to tree"]
    parser --> facts["shared facts<br/>layout, tier, header, commands"]
    facts --> rules["177 rule classes<br/>where, and what is wrong"]
    json[("rules.json<br/>text, why, fix, principles")] --> catalogue["catalogue<br/>joins words to findings"]
    rules --> orch["orchestrator<br/>order, tiers, applicability"]
    catalogue --> orch
    orch --> verdict["verdict<br/>pass or fail per file"]
    verdict --> out["text or JSON"]
    out --> exit(["exit code"])
```

## 2. From requirement to design

| The PRD asks for | The design answers with |
| --- | --- |
| The same answer every time (section 10) | Standard library only. Nothing reads the environment, locale or network. The one clock is the time limit, and it never changes a verdict. Sorted files, sorted findings. |
| Judge the shape of code and never run it (F2, F9) | A parser, and rules that are pure functions of the tree. Nothing is executed, sourced or evaluated. |
| Every failure explained by a principle (F10, section 11) | A catalogue entry for every rule: principle, reason, fix. A rule with no entry stops the checker from starting. |
| Strict, with coaching (decision 003) | Fix text is fixed per rule and never changes the result. |
| No waivers and no switches (F5, section 12) | Rules live in the program. Configuration holds eleven numbers and nothing else. |
| One file, one checksum, a supported interpreter only (section 8) | A reproducible zip archive that runs with `python3`. |
| Later flavours can reuse the contract (section 8) | The verdict, catalogue and orchestrator know nothing about Bash. Only the rules and the parser do. |

## 3. Design choices and decisions

Each choice states its reason and what was given up.

### 3.1 Python, standard library only (decision 008)

*Choice.* The checker is written in Python 3.9 or later with no third-party package.

*Why.* The owner's first priority is that a person can read, change and trust the code. Python is the plainest option, and nothing outside the language needs pinning or auditing. The PRD accepts a supported interpreter on the target machine (v1.3, section 8).

*Cost.* The target machine needs Python. Start-up is slower than a compiled program, which is acceptable for a check run on a few files.

### 3.2 The checker's own parser

*Choice.* The checker parses Bash itself (`bashcheck/outline/`). It builds a tree of commands, compound commands and words, with each word split into quoted and unquoted parts, and line and column counted in bytes. The parser is a set of small modules with one job each (a cursor, a lexer, a word reader, a here-document reader, and one parser for each kind of command), joined by a thin composition root. Section 6.5 shows the parts and 6.7 the flow. It refuses more than 64 levels of nesting (section 12).

*Why.* PRD section 10 makes the parser part of the checker. A parser written for this job reports exactly what the rules need, such as where an `if` starts and ends, or which part of a word is quoted. It also leaves the checker with no outside dependency to drift.

*Cost.* The parser must be kept correct. The test suite runs it on hand-written awkward scripts, cross-checks it against `shfmt` and covers it line for line. PRS-001 fails anything it cannot read, and the checker never guesses at it.

### 3.3 One class per rule

*Choice.* Every rule is a class in a module of its family, `bashcheck/rules/<family>.py` or `<family>_<topic>.py`, with a `rule_id` and one method, `check(source, config)`. It returns an outcome: whether the rule applied, and a list of findings, each a line, a column and a detail.

*Why.* A person can open one class, read what one rule does, and test it alone. A rule cannot read files, the clock, the environment or another rule's result, and an architecture test enforces this. A defect in one rule cannot quietly change another.

Three small base classes remove the boilerplate. `Rule` covers any rule. `TreeRule` is not applicable when the file does not parse; write `check_tree`. `CommandRule` covers rules about particular commands; write `check_command`.

*Cost.* Similar code could be repeated between rules. The checker keeps facts that several rules need in a named shared module (layout, commands, tier, header) instead of copying them.

### 3.4 `rules.json` as the single source of rule words

*Choice.* Each rule has one entry holding its identifier (ID), family, stage, principles, text, reason (`why`), fix, profile and tier scope. Rule classes hold none of this.

*Why.* The words are the standard. Keeping them in data lets the document be generated from the same source (`make py-docs`). It lets `rules` and `explain` describe the checker from itself (F10, AC5), and a change of wording never touches logic.

*Cost.* A rule's behaviour and its text are in two places. Two controls keep them together: the clause tests (every part of every rule text has a passing and a failing sample) and the catalogue test (every class has an entry and every entry has a class).

### 3.5 Rule families and stages

*Choice.* The 177 rules fall into 30 families by subject, for example QUO quoting, ERR failure handling, OBS observability and LAY layout. Each rule serves one or more of the eight constitution principles. Each rule also has a **stage** from 1 to 4: input, format, structure, constructs.

*Why.* Families let a reader find a rule and let the standard be taught in sections. Stages fix the order of the report. Cheap-to-fix format problems come before deeper structure, so an agent or person can clear them in sequence. Stages decide order only, never whether a rule runs.

### 3.6 The orchestrator pattern

*Choice.* One orchestrator takes the list of rules, the catalogue and the thresholds, and runs every rule on every file. It is the only part that knows both what a rule found and why it matters. It does no input or output itself.

*Why.* It keeps three duties apart: the rules say where, the catalogue says why, and the orchestrator joins them and fixes the order. The command line and the verdict renderer can then change without touching a rule.

*Behaviour that follows the PRD.* Rules run in ID order. Findings sort by stage, line, column and rule. A rule that raises an error is an internal error (exit 3) and is never read as a pass. A rule with nothing to check is *not applicable*, so it cannot fail the file. The verdict states `rulesChecked` out of `rulesInStandard`.

### 3.7 Configuration holds numbers only

*Choice.* Eleven thresholds, such as maximum line length, function length and the two tier boundaries, can be set in a plain `name = integer` file. Nothing else can.

*Why.* PRD section 12 and AC8: a rule can never be switched off or reshaped from outside. If a rule is wrong, the fix is a new release with a changelog entry.

### 3.8 Tiers, so small scripts stay small

*Choice.* The checker works out whether an executable is small, medium or large from its content (TIR-001) and applies the template that tier needs. Thirteen rules are limited to the medium or large tier (eleven to medium, two to large). All others apply to every tier.

*Why.* Boilerplate should be in proportion to need. A twelve-line helper should not carry the failure-trace machinery of a hundred-line operations script.

### 3.9 One reproducible file (decision 013)

*Choice.* `make py-build` writes `dist/bashcheck.pyz` and its Secure Hash Algorithm 256 (SHA-256) checksum. Entries are sorted, dated 1 January 1980, uncompressed and free of caches, so every build gives the same bytes.

*Why.* PRD AC15 and AC17: one file, one checksum, and it runs on a clean machine that has only the interpreter.

### 3.10 Other decisions

Rule applicability (002), strict with coaching (003), the standard's baseline (004), the contract proof by clause (010), standard version 2 (011), the build and cross-platform proof (013), one folder per flavour (014), the time limit of five seconds (015), the nesting limit (016), the optional trail (017), function names (018), the Claude plugin (019), the Bash 5.0 baseline and millisecond log time (020), library imports (021), the version bump and release pack (022) the runtime library (023, section 3.12), the run log (024, section 3.13), secrets as files (025), release tools in Python (026) and the coverage and release gate (027) are recorded in `docs/decisions/`.

### 3.11 Alternatives considered

Each row says what was chosen, what else was on the table, and why it lost. "Recorded" means a decision note or the PRD holds the reasoning. "Reasoned here" means the option was weighed in building this design and the reason is stated in this document only.

| Choice | Chosen | Other options | Why they lost | Source |
| --- | --- | --- | --- | --- |
| Runtime | Python 3.9 or later, standard library only | A compiled program with no runtime on the target (the PRD's first position) | The owner's first priority is code a person can read, change and trust. Python is the plainest option, and nothing outside the language needs pinning or auditing. | Recorded: decision 008 |
| Parsing | The checker's own parser | Regular expressions over the text; an external parser such as `shfmt`; a parser library | Pattern matching on text cannot tell code from data (PRD F2). An external program or a library is a second thing to ship, pin and trust, against one self-contained file. `shfmt` is kept as an independent cross-check only. | Recorded: PRD F2, section 10; reasoned here for the tools |
| Rules | One small class per rule | One large function; a table of patterns | A class can be read, tested and reviewed alone, and an architecture test stops it reaching other rules. A table cannot express rules that need the tree. | Reasoned here |
| Rule words | In data (`rules.json`), joined by the orchestrator | In each rule's class; in the standard document parsed at run time | The words are the standard. Data lets the document be generated from the same source, and wording change never touches logic. | Reasoned here (section 3.4) |
| Parse failure | Every rule runs; the file fails under PRS-001 and tree rules are not applicable | A gate that stops the run at the first parse failure | A gate would leave later rules unevaluated and hide other faults. | Recorded: decision 002 |
| Verdict | Pass or fail, with coaching on how to fix | A warning tier; leniency; a score | One plain answer every time (PRD F4). Coaching is fixed text per rule and never changes the result. | Recorded: decisions 002 and 003 |
| Boilerplate size | Tier inferred from the script's own code | A tier the file declares; one template for every script | A fixed template makes a twelve-line helper carry the machinery of an operations script. A declared tier can disagree with the script. | Recorded: decision 004 (inference); reasoned here (against declaring) |
| Switches | Eleven numeric thresholds and nothing else | Inline waivers; per-project dialects; enabling and disabling rules | They make two checkers with the same name give different answers. A wrong rule is fixed by a release. | Recorded: PRD F5, section 12 |
| Delivery | One reproducible zip archive with a checksum | A package installed with a package manager; a source tree | One file, one checksum, nothing to resolve on a clean machine. | Recorded: PRD AC15, AC17; decision 013 |
| Layout of the repository | One folder per flavour | A shared tests and data root | A second flavour should not be confused by, or tied to, the first one's tests and data. | Recorded: decision 014 |
| Time limit | A cooperative limit of five seconds, ending in exit 3 with no verdict | Only bounding the work and testing the time; interrupting with a signal | A bound without a clock cannot promise a time. A signal alarm does not exist in Python on Windows, where Git Bash is a target, and it interrupts at an arbitrary point. | Recorded: decision 015 (the choice); reasoned here (the signal) |
| Recursion | A fixed nesting limit of 64, failing under PRS-001 | Python's own recursion limit; a parser with an explicit stack instead of calls | Python's limit differs by version and caller, so machines would disagree. An explicit stack is a larger rewrite for a problem a fixed limit already solves. | Recorded: decision 016; the explicit stack is reasoned here |
| Function names | Pinned word lists and a fixed grammar. Every word says something, and no word is vague. A read-verb name must not delete, stop a process or run unseen code. | Statistical language processing (a part-of-speech tagger or a model), a mandatory verb first for every function, leaving it to reviewers | Statistical tools are not byte-reproducible, need models and dependencies, and are ruled out by the PRD (no model in the verdict). A mandatory verb first wrongly flagged good noun-first names (`extension_of`, `sql_in_recovery`) in a prototype. Reviewers miss `x1`. | Recorded: decision 018 (the prototype figures) |
| Standard's own functions | One reserved library, `runtime.sh`, for medium and large scripts (decision 023, built) | Copies in every script (until now); namespaced runtime functions; a generator that stamps the blocks | A change to the canonical text rewrote every script. Namespaced calls change every call, and they are external commands under REQ-002. A generator keeps the duplication | Decision 023 |

### 3.12 The runtime library (decision 023: built, standard version 6)

*Status: built and tested on 14 November 2026 and released as 0.5.0. It answers step 2 of decision 021 and needed no change to the constitution or the PRD.*

**The aim.** A medium or large script does not carry `log`, `die`, `on_error`, `start_run_log`, `end_run_log`, `cleanup`, `require_commands` or `require_integer`. A reserved library, `runtime.sh`, holds them once, and a script imports it with one line. A small script keeps its own `log` and `die`, because the constitution (P8) gives the smallest scripts a one-file log and the larger ones a new file for each run.

**What does not change.** The verdict contract, the orchestrator, the parser, the configuration (numbers only), the single-file build and the determinism guarantees. The checker still reads only the files it is given. It does not follow a `source` or a soft link (PRD F9, AC12), and it makes no cross-file check (PRD section 6). It checks `runtime.sh` as a file of its own, and checks each script's import line as written. A passing script therefore means "the import is correct", not that the `log` function does what the standard describes. The standard says so in plain words. The project, not the checker, makes sure `runtime.sh` is in the repository and passed to the checker in the same run (decision 023).

**Why this satisfies P6.** P6 forbids unseen code and hidden dependence. Reviewers read `runtime.sh`, the same checker checks it, and the import line names it in one fixed form: `source "${SCRIPT_DIR}runtime.sh"`, relative to the script, first among the library imports. Nothing fetches or generates it. The other import forms of decision 021 are not allowed for it, because they can point outside the project.

| Part | What was built |
| --- | --- |
| `bashcheck/canonical.py` and `standard/bash/canonical/runtime.sh` | One more canonical text: the whole of `runtime.sh` (code lines only). The per-script blocks stay for small scripts and for scripts that carry their own. `cleanup` now removes with `rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"`, and `start_run_log` checks `date` and `mktemp` itself with a loop. |
| `bashcheck/libraries.py` | New shared facts: `RUNTIME_FILE`, `RUNTIME_IMPORT`, `RUNTIME_FUNCTIONS` and `RUNTIME_STATE`. Also `is_runtime_path`, `runtime_imports` and `imports_runtime`. For LIB-003, `is_library_tree`, `library_function_name` and `foreign_stem_calls`. |
| `bashcheck/blocks.py` | `numbered_code_lines`, so a difference in `runtime.sh` is reported at its line. |
| `bashcheck/rules/lib.py` and `lib_runtime.py` | LIB-003 (`# Depends:` is well formed, complete and used; an executable has none), LIB-004 (the file named `runtime.sh` is the standard's text word for word, and declares `script-kind: library`), LIB-005 (`runtime.sh` is imported only as `source "${SCRIPT_DIR}runtime.sh"`, once and first. A script that imports it does not define its functions or `RUN_LOG_DIR` and `INTEGER_PATTERN` again). 177 rules in all. |
| `bashcheck/header.py` | The `Depends` field, after `Requires` and before `Exit codes` (HDR-004). |
| Tiers (`bashcheck/tier.py`) | `SCRIPT_DIR` and the runtime import are template, not own code (a script's tier is the same with or without the import); importing `runtime.sh` makes a script at least medium (TIR-002); the functions it supplies count as defined (STX-004). |
| Rules that know the supplied names | Rules in `externals.py` (REQ-002 and REQ-003). The functions `log`, `die` and the rest are not external commands in a script that imports `runtime.sh`. In a library, any other library's `stem::function`, and `log`, `die` and the other runtime functions, are not external. OBS-002 and ERR-007 (a script that imports it must not declare or assign `RUN_LOG` or declare `CLEANUP_PATHS`). ARR-003 and UNU-001 (the state it declares is not reported). |
| Exceptions for the file named `runtime.sh` | STX-101 and STX-103 do not apply (LIB-004 pins its text). CFG-005 lets it read `SCRIPT_NAME`, which the importing script declares. FLO-006 treats `on_error` and `cleanup` as trap handlers, although the traps are in the script. |
| Order in `main` | OBS-001: `start_run_log` is the first statement. REQ-004 (large scripts): `require_commands` with the `# Requires:` list comes straight after the argument loop, its check of the positional arguments and `check_environment`. `--help` and a usage error work when a tool is missing. |
| Clean-up | ERR-004: nothing but the result of a `mktemp` (a file, or a directory from `mktemp -d`) is added to `CLEANUP_PATHS`. ERR-005 accepts `${list[@]:?message}`. |
| BAN-013 | `runs_command_string` reports `-c` only before the first word that is not a shell option; `-o`, `+o`, `-O`, `--rcfile` and `--init-file` take a value. |
| `tools/use_runtime.py` | The migration script (outside the checker): removes what is exactly the standard's text, adds `SCRIPT_DIR` and the import, prunes `# Requires:` and the `require_commands` list. It judges nothing. |
| Bootstrap | A missing `runtime.sh` stops at the import line with Bash's own message and status 1, before any log exists. It is a known gap, like the configuration file. |

**Alternatives considered.** Namespaced runtime functions (`runtime::log`) change every call and make libraries that call them external commands under REQ-002. A generator that stamps the blocks into new scripts removes typing errors but not the duplication. Leaving it as it is keeps scripts self-contained at the cost of duplication and the file-length limit. A new header kind (`script-kind: runtime`) was considered and rejected: the owner chose to keep two kinds and let only the file name carry the exceptions.

### 3.13 The run log and signals (decision 024, standard version 7)

*Status: built, tested and released in 0.7.0. It refines section 3.12 and needed no change to the constitution or the PRD.*

**The aim.** Every run of a medium or large script leaves one file that ends in `.log`, can be traced back to the execution that made it, and ends neatly however the script ends. The work is in the runtime library (`runtime.sh`), and in the same text for a script that carries its own blocks. Small scripts are not affected.

**What does not change.** The checker, the verdict contract, the determinism guarantees and the rule that the checker never runs or follows a script. The rules only check the text of the library and how a script calls it (PRD F9). Behaviour tests (test strategy 8.5) show what the log contains when a script runs. The checker does not.

**The functions.**

| Function | Job |
| --- | --- |
| `start_run_log "$@"` | Creates the file with `mktemp` as `SCRIPT-UTCSTAMP-PID.XXXXXX`. It renames the file to `SCRIPT-UTCSTAMP-PID.log` (macOS `mktemp` cannot put a suffix after the random part). It writes the trace lines: process, user and host, directory and script path, and the option names with a count of the other arguments (never their values). |
| `log LEVEL MESSAGE` | Unchanged. It is the one writer, and it appends a line with `>>`. WARN and ERROR also go to standard error. |
| `end_run_log STATUS` | Removes the temporary files of the run (a failure is a WARN, not a stop), then writes `finished with status N after S seconds`, then prints `log: PATH` on standard error. With no log started it only removes the temporary files. |
| `cleanup` | The EXIT trap: takes the status and calls `end_run_log`. |
| `on_error`, `die` | Unchanged. |
| `trap_signals` | Installs traps for INT, TERM and HUP that call `on_signal`. |
| `on_signal NAME` | Calls `die` with 128 plus the signal number and the message `interrupted by SIGNAME`, so the normal exit path ends the log with the true status. |

**How a run ends and what the log shows.**

| End | What runs | Last lines of the log |
| --- | --- | --- |
| Normal | EXIT trap, `cleanup`, `end_run_log` | `finished with status 0 after S seconds` |
| `die` | `die` logs ERROR and exits; the same | `ERROR message`, then `finished ...` |
| Failing command | ERR trap (`on_error`), then the EXIT path | `ERROR failed (status N) at line L ...`, then `finished ...` |
| SIGINT, SIGTERM, SIGHUP | the signal trap, `on_signal`, `die`, then the EXIT path | `ERROR interrupted by SIGTERM`, then `finished with status 143 ...` |
| SIGKILL, power loss | nothing can run | no `finished` line; that means exactly this |

**Rules (standard version 7).** The checker holds `runtime.sh` word for word (LIB-004), so the new text is data in `canonical.py`. OBS-001 requires the call `start_run_log "$@"`. OBS-005 and the per-script `cleanup` and `end_run_log` blocks are canonical. OBS-004 and SUB-004 change the traps to `ERR`, `EXIT` and the call `trap_signals`. A new rule, OBS-008, requires that call after the two traps and before `main` in a medium or large script. CLI-006 allows `>&2` inside `end_run_log` as well as `log`. STX-004 names the new functions per tier, for scripts that carry their own copies. The runtime's `# Requires:` gains `id` and `mv`.

**Limits stated in the standard.** (1) SIGKILL cannot be handled. (2) A trap waits for a foreground command. If only the script is sent SIGTERM while an external command such as `sleep 30` runs, Bash runs the trap when that command ends. Ctrl-C reaches both, so the trap runs promptly. (3) `$$` is the process of the main shell, also in a subshell. A process identifier (PID) reused within the same second would replace the file. (4) The log directory defaults to the temporary directory, which the system may clear. A project sets `RUN_LOG_DIR` to keep logs.

**Alternatives considered.** The `tee` command was not chosen: it needs a dependency and a subshell, and another process writes the file. A file descriptor opened once with `exec` was not chosen, because `exec` is banned (SUB-005). One folder per run holding `SCRIPT.log` was not chosen: it is heavier, and nothing else would use the folder. Showing every level on the terminal, or only when standard error is a terminal, was not chosen: the owner chose to keep WARN and ERROR, plus the path at the end. Capturing `"$@"` when the library loads, instead of passing it, was not chosen: it is implicit and against P2. Three `trap` lines in each script, instead of one call, was not chosen: they would add more lines to every script, and the owner chose the call.

### 3.14 A rule that fails does not hide the others (decision 028)

*Status: built. It changes no rule and no verdict that was reachable before.*

The orchestrator runs each rule inside one guard. A rule that raises is recorded as a `RuleFailure` (rule, file, error, where) on the `FileVerdict`, and the other rules still run. The result is then `incomplete`, not `fail`: the text has a "NO VERDICT" line, the JSON has `ruleFailures`, the exit code is 3, no trail is written and the sentences go to standard error. An internal error is never read as a pass or as a finding. The 5-second limit (decision 015) is separate and still gives exit 3 with no output.

### 3.15 Interactive scripts (decision 030, standard version 9)

*Status: built. Design note: [interactive-scripts.md](interactive-scripts.md).*

A script that waits for a person declares `# Interactive: yes` (second header line, HDR-004); the checker never guesses it. A second reserved library, `interactive.sh` (`require_terminal`, `ask`, `confirm`, `paint`, the constant `TERM`), is held word for word like `runtime.sh` (LIB-006, LIB-007; canonical text in `canonical.py`). Prompts read from and write to `/dev/tty`, so a pipe is never an answer, and with no terminal and no `--yes` the script stops with status 2. The family INT (`int_prompts.py`, `int_shared.py`) checks header and code in both directions (INT-001, INT-005), prompts (INT-002), `confirm` with `--yes` (INT-003) and colour only through `paint` (INT-004). An interactive script is at least medium (TIR-002; `tier.medium_triggers`). `runtime.sh` is unchanged.

### 3.16 The text report is grouped by principle (decision 031)

*Status: built.* `Verdict.render_text` groups the findings of each file by the first principle each names, P1 first, under a heading with a count (`_by_principle`, `_group_heading` in `verdict.py`). The order inside a group is the report order of section 6.10. The JSON form is unchanged and has no groups. There is no severity: a principle heading is not a grade.

## 4. How the standard's "what good looks like" is achieved

The standard opens with a reference script. It shows good in one place: a header, strict mode, a version guard, an environment block, constants, documented functions, two traps, and `main "$@"` last.

The design turns that picture into checks in four steps.

1. **Each visible feature becomes one or more rules.** The standard's table "Where each rule family shows up" maps family to place. The header lines are HDR and REQ, the traps are SUB and OBS, and the entry point is STX.
2. **Boilerplate must match the reference text.** The checker compares pieces such as `log`, `die`, `on_error` and the two `trap` lines with canonical text it holds (`canonical.py`, mirrored in `standard/bash/canonical/`). Comments are ignored. Every script then handles the same things in the same way.
3. **Prohibitions cover what the picture cannot show.** Banned constructs (BAN), unsafe patterns (SEC, PLT) and unquoted expansions (QUO) are absent from a good script, so each is a rule with its own golden cases.
4. **The reference script is itself a test.** Every release must pass it with no finding. If a layout rule disagrees with the reference, the rule is wrong and is changed; the script is not.

In this design, good means that **no rule objects**. Every rule cites one or more of the eight constitution principles, so a failure can be traced to a reason that a person can accept or challenge.

## 5. The flow through the code

What happens when a person or agent runs `python3 -m bashcheck check --root DIR FILE...`. The diagrams in sections 6.3 (the components), 6.6 (a rule and the parser) and 6.7 (inside the parser) show the same flow in detail; this section is the short version.

1. **Command line** (`cli.py`). Reads the arguments and the optional thresholds file. Anything wrong is a usage error (exit 2).
2. **Sources** (`sources.py`). Reads each named file once, as bytes. Paths become relative to `--root`, de-duplicated and sorted in byte order. It normalises line endings and a byte-order mark for parsing, and positions stay true to the original bytes.
3. **Parse** (`outline/`). Done once, the first time a rule asks for the tree. If it cannot be parsed, the file carries a parse error, and PRS-001 fails it.
4. **Orchestrate** (`orchestrator.py`). Works out the tier, runs every rule in ID order, joins each finding to its reason, fix and principles, and sorts by stage, line, column and rule ID. Each file has five seconds.
5. **Verdict and exit** (`verdict.py`, `cli.py`). One verdict object, stamped with the versions and the inputs, rendered as text or JSON. Exit 0 if every file conforms, 1 if any does not, 2 for a usage or input error, 3 for an internal error (section 7.2).

Nothing in this flow opens a file other than the named inputs and the packed rule data, starts a process, or uses the network.

## 6. The rules engine

The rules engine is not one component. It is five small ones, each with one job, and a rule never talks to another rule.

### 6.1 Components and their single responsibility

| Component | File | Its one job | It must not |
| --- | --- | --- | --- |
| Source | `sources.py` | Hold one file's bytes and give the text, lines, positions and (once) the parse | Judge anything |
| Rule | `rules/<family>.py`, `rules/<family>_<topic>.py` | Say where one script breaks one rule | Read files, see other rules, or know the reason or fix |
| Catalogue | `catalogue.py` | Hold each rule's text, reason, fix, principles, stage and tier scope, from `rules.json` | Run anything |
| Orchestrator | `orchestrator.py` | Run every rule on every file, join findings to the catalogue, order them | Do input or output |
| Verdict | `verdict.py` | Hold the result and render it as text or JSON | Know how a finding was found |

Two supporting groups sit beside them. Shared facts (`layout.py`, `tier.py`, `header.py`, `commands.py`, `blocks.py`) answer questions several rules need, so that no rule repeats them. The registry (`rules/registry.py`) lists the rule classes. `tests/test_architecture.py` enforces which module may import which.

### 6.2 Class shape

```mermaid
classDiagram
    class Rule {
        +rule_id
        +check(source, config) Outcome
    }
    class TreeRule {
        +check_tree(tree, source, config) Outcome
    }
    class CommandRule {
        +commands
        +external
        +check_command(node, name, args)
    }
    class Outcome {
        +applicable
        +findings
    }
    class Finding {
        +line
        +column
        +detail
    }
    class Orchestrator {
        +check(sources) Verdict
    }
    class Catalogue {
        +rule(id) RuleInfo
        +has(id)
    }
    class Verdict
    Rule <|-- TreeRule
    TreeRule <|-- CommandRule
    Rule ..> Outcome : returns
    Outcome o-- Finding
    Orchestrator o-- Rule : runs in ID order
    Orchestrator --> Catalogue : joins reason and fix
    Orchestrator --> Verdict : builds
```

A rule class (for example `Hdr001`) subclasses one of three bases (76 use `Rule`, 88 `TreeRule` and 6 `CommandRule`). `Rule` is any rule. `TreeRule` adds the guard that makes the rule not applicable when the file does not parse. `CommandRule` adds a walk over the commands a rule is about, looking through wrappers such as `sudo` and `env`.

**The interface every rule offers.** All 177 rules are used the same way, and the orchestrator calls nothing else.

| Part | Contract |
| --- | --- |
| `rule_id` | A class attribute, `BSH-<FAMILY>-<NNN>`. The catalogue entry with the same ID holds the words. |
| `check(source, config) -> Outcome` | The one public method. `source` is the `SourceFile` (text, lines, positions, and the parsed tree on request). `config` is the eleven thresholds. |
| `Outcome(applicable, findings)` | `applicable` is false when the file has nothing for the rule to check, and then `findings` is empty. |
| `Finding(line, column, detail)` | Where (1-based line, byte column) and what is wrong here. No reason, fix or principle. |

A rule author writes exactly one of three hooks, and never overrides `check` in the two derived bases:

| Base | A rule writes | The base supplies |
| --- | --- | --- |
| `Rule` | `check(source, config)` | Nothing. For input-level rules (bytes, layout) that need no tree. |
| `TreeRule` | `check_tree(tree, source, config)` | The parse guard: not applicable when the file does not parse. |
| `CommandRule` | `check_command(node, name, args)` | The walk over the commands the rule names, looking through `sudo` and `env`; applicable when one is used. |

`tests/test_registry.py::TheRuleInterfaceIsCommon` enforces this. Every rule has the same `check` signature, returns an `Outcome` and overrides one entry point, never two. A `TreeRule` never replaces `check`.

### 6.3 How the components interact for one file

```mermaid
sequenceDiagram
    participant CLI as cli
    participant Src as sources
    participant Orch as orchestrator
    participant Tier as tier
    participant Rule as rule (each, in ID order)
    participant Cat as catalogue
    participant Ver as verdict
    CLI->>Src: load(root, files)
    Src-->>CLI: sorted SourceFile list
    CLI->>Orch: check(sources)
    loop each file
        Orch->>Tier: tier_of(source)
        loop each rule
            Orch->>Cat: rule(id): stage, tier scope
            alt rule limited to a higher tier
                Orch->>Orch: record not applicable
            else
                Orch->>Rule: check(source, config)
                Rule-->>Orch: Outcome(applicable, findings)
                Orch->>Cat: why, fix, principles
                Orch->>Orch: build complete findings
            end
        end
        Orch->>Orch: sort by stage, line, column, rule
    end
    Orch->>Ver: finalise
    Ver-->>CLI: render text or JSON
```

### 6.4 Separation of concerns

- **Where versus why.** A rule reports a line, a column and a detail. The reason, fix and principles come only from the catalogue, joined by the orchestrator, so wording can change without touching logic.
- **Order versus judgement.** Rules run in ID order and the orchestrator sorts the findings. No rule can affect another's result or the order.
- **Applicability is explicit.** A rule returns `Outcome(applicable=False)` when there is nothing to check; the orchestrator also skips tier-limited rules. Neither can fail the file.
- **Faults are loud.** An exception inside a rule becomes `InternalError` (exit 3) and is never read as a pass.
- **The orchestrator is small.** It holds no rule logic and does no input or output.
- **Where the size is.** The engine is simple. The bulk is in the parser and in the 177 rule classes, which are kept apart one class each. The parser is split the same way (section 6.5).

### 6.5 The parser's components

The parser (`bashcheck/outline/`) follows the same rule: one job per module, and `parser.py` only joins them.

```mermaid
flowchart TD
    parser["parser.py<br/>composition root"] --> lexer
    parser --> grammar
    lexer["lexer<br/>tokens, comments, operators"] --> words["words<br/>quotes, expansions, arrays"]
    lexer --> heredocs["heredocs<br/>here-document bodies"]
    words --> dollar["dollar<br/>expansions that start with $"]
    words --> groups["groups<br/>arrays, globs, process substitutions"]
    words --> cursor["cursor<br/>text, position, line and column"]
    dollar --> cursor
    groups --> cursor
    heredocs --> cursor
    lexer --> cursor
    subgraph grammar["grammar"]
        stream["stream<br/>peek, next, keyword, errors"]
        statements["statements<br/>lists, and-or, pipelines"]
        commands["commands<br/>one command, by first token"]
        compound["compound<br/>if, while, for, case, group, subshell"]
        testexpr["testexpr<br/>[[ ]]"]
        simple["simple<br/>simple commands, functions"]
        redirects["redirects"]
        arithmetic["arithmetic<br/>(( ))"]
    end
    stream --> lexer
    statements --> commands
    commands --> compound
    commands --> testexpr
    commands --> simple
    simple --> redirects
    compound --> arithmetic
    compound --> statements
```

- **Single responsibility.** `cursor` knows positions and nothing about Bash. `words` reads words, with `dollar` and `groups` for what starts with `$` or a bracket. `lexer` cuts tokens. Each construct (`if`, `case`, `[[ ]]`, a simple command) is its own class.
- **Open for extension.** `commands.py` looks a command up by its first keyword in a table that each construct registers itself in. A new construct is a new class and one line in `parser.py`; `commands.py` does not change.
- **Reading the diagram.** The arrows inside `grammar` are the calls at run time. The modules do not all import each other: `parser.py` wires them together.
- **What is built.** `tokens` holds the token type and `scanning` the character scans shared by the readers. `pieces` holds words, parts, redirects and comments; `nodes` holds the nodes and branches; `document` holds the parsed file; `dumping` prints a tree. `kinds` names the strings used often, and `wordbase` holds what the word readers share.
- **Dependency inversion.** The word readers and `heredocs` need the statement grammar for the inside of `$(..)`, backticks and `$((..))`. They ask a small `Nesting` interface instead. The `Parser` class implements it, so they never import the grammar.
- **Interface segregation.** Each parser is given only what it uses: `FunctionParser` and `Statements` receive the one function `parse_command` rather than the whole command parser.
- **Wiring.** `Parser` is the only place where the parts are built and joined. Text inside text is read by a nested `Parser` over the same file, so lines and columns stay true to the file.
- **Proof.** The refactor changed no verdict: the 1,050 tests, the snapshots and the comparison with `shfmt` are unchanged.

### 6.6 Workflow of a rule with the parser

The file is parsed once, the first time any rule asks for the tree, and every later rule reuses it. A file that does not parse is not an exception: it is a recorded result.

```mermaid
sequenceDiagram
    participant Orch as orchestrator
    participant Rule as tree rule (any of 94)
    participant Src as SourceFile
    participant Psr as parser
    participant Prs as PRS-001
    Orch->>Rule: check(source, config)
    Rule->>Src: outline
    alt first use
        Src->>Psr: parse(text)
        alt well formed
            Psr-->>Src: Outline (kept for later rules)
        else not well formed
            Psr-->>Src: ParseError(line, column, message)
            Note over Src: kept as parse_error, outline is None
        end
    end
    alt tree available
        Src-->>Rule: Outline
        Rule->>Rule: check_tree(tree, source, config)
        Rule-->>Orch: Outcome(applicable, findings)
    else no tree
        Src-->>Rule: None
        Rule-->>Orch: Outcome(applicable=False)
    end
    Orch->>Prs: check(source, config)
    Prs->>Src: parse_error
    Prs-->>Orch: one finding at the error's line and column
```

Invalid Unicode Transformation Format 8-bit (UTF-8) text takes the same path: the file has no tree, PRS-001 reports where the bad byte is, and PRS-002 reports the encoding. A file that does not parse therefore fails under its own rule and is never "unknown" (PRD F4).

### 6.7 Workflow inside the parser

The lexer pulls tokens on demand, the grammar parsers ask for them, and anything nested is read by a parser of its own over the same file.

```mermaid
sequenceDiagram
    participant P as Parser
    participant St as Statements
    participant Cm as Commands
    participant Co as construct parser (if, case, simple ...)
    participant Lx as Lexer
    participant Wd as WordReader
    participant Hd as HeredocReader
    P->>St: parse_list()
    loop each statement
        St->>Cm: parse_command()
        Cm->>Lx: peek()
        Lx->>Wd: read_word(mode)
        alt the word holds $( ) or backticks
            Wd->>P: substitution(start) or backtick(text, base)
            P->>St: parse_list(stop at ")")
        end
        Wd-->>Lx: Word of parts
        Lx-->>Cm: token
        Cm->>Co: parse(keyword) chosen by the first token
        Co->>Lx: next() for each token it needs
        opt a newline is reached with a here-document waiting
            Lx->>Hd: read_bodies()
        end
        Co-->>Cm: Node
        Cm-->>St: Node (redirections added, end line set)
    end
    St-->>P: nodes
    P-->>P: link parents, sort comments, semicolons and tokens
```

The result is the `Outline`: the node tree, the comments, the `;` positions and the token list. Rules read these and nothing else. The parser can change without any rule changing, as long as the outline keeps its shape.

### 6.8 What a rule reads: the source and the outline

A rule is given a `SourceFile` and asks it for what it needs. It never opens a file.

```mermaid
classDiagram
    class SourceFile {
        +path
        +raw bytes
        +text
        +lines
        +outline
        +parse_error
        +position(offset)
    }
    class Outline {
        +script
        +comments
        +semicolons
        +tokens
        +walk()
        +parts()
        +in_data(offset)
    }
    class Node
    class Word
    class Part
    class Redirect
    class Comment
    SourceFile --> Outline : parsed once, on first use
    Outline o-- Node : script, the root
    Outline o-- Comment
    Node o-- Node : body, stages, items, branches
    Node o-- Word : words, assignments, patterns
    Node o-- Redirect
    Word o-- Part
    Part o-- Part : inside quotes and braces
    Part o-- Node : inside $( ), backticks, <( )
    Part o-- Word : array elements
```

| Thing | What it holds | Used by rules for |
| --- | --- | --- |
| `SourceFile` | The bytes, and the text the parser sees (no byte-order mark, line feed (LF) line endings, invalid bytes replaced). Lines, positions, the outline, and the parse error if there is one. | Rules that read bytes or lines (PRS, FMT, LAY); every tree rule through `outline`. |
| `Outline` | The root `script` node, every comment (with whether it stands alone), the position of every `;`, and the token list with file offsets. | Walking the tree; layout and spacing rules; telling code from data (`in_data`). |
| `Node` | One command or compound command: `kind`, `line`, `col`, `end_line`, `parent`, redirections, whether it runs in the background, and the fields for its kind. | Nearly every rule. |
| `Word` | A shell word as a list of `Part`s, its text, and whether it is plain. | Quoting, banned constructs, secrets, unsafe expansions. |
| `Part` | One piece of a word, with its kind and its position. | Quoted versus unquoted use of an expansion. |

Node kinds and what each carries:

| Kind | Fields |
| --- | --- |
| `script` | `body` |
| `simple` | `assigns`, `words_` (the first is the command word), `redirs` |
| `pipeline` | `stages`, `negated`, `op_pos` |
| `andor` | `items`, `ops`, `op_pos` |
| `if` | `branches` (`if` and `elif`, each with condition and body), `else_body`, `else_pos`, `close` |
| `while`, `until` | `cond`, `body`, `do_pos`, `close` |
| `for`, `select` | `var`, `items`, `arith` (the C-style form), `body`, `do_pos`, `close` |
| `case` | `subject`, `branches` (patterns, body, terminator), `close` |
| `group`, `subshell` | `body`, `close` |
| `function` | `name`, `keyword_style`, `body_node` |
| `time` | `body_node` |
| `arith`, `test` | `text` and `parts`; `items` and `close` |

Part kinds: `lit` (plain text), `sq`, `dq`, `ansic` (`$'..'`), `param` (`$x`, `${..}`), `cmdsub`, `backtick`, `procsub`, `arith`, `array`.

Three conventions apply everywhere. Lines and columns are **1-based**. Columns count **bytes**, so a multi-byte character moves the column by its length. A node that came from inside `$( )` or backticks reports its position in the whole file, not in the fragment.

### 6.9 Shared facts and the layering of modules

Several rules ask the same questions. What is the real command here? Which functions are the canonical ones? What is the script's tier? One named module computes each answer. A shared fact **judges nothing**. It reports what is there, and the rules judge.

| Module | The question it answers | Used by |
| --- | --- | --- |
| `layout` | Where should each line be indented, and where does each statement start? | FMT-001, 002, 004, 005 |
| `commands` | Which command does a simple command really run, looking through `sudo`, `env` and similar? | Most rule families, and `externals` and `calls` |
| `externals`, `tables` | Which commands are not part of Bash? Which names does the standard list but not spell out as rules? | BASE, LOC, PLT, STX, REQ (externals); CFG, FUN, OBS, SEC, VER, PLT (tables) |
| `statements` | Where does a statement sit, and what does a word assign or expand? | Most rule families |
| `writes` | Which variables does a statement set? | NAM, UNU, OBS |
| `header` | What kind of script is this, and what does its header declare? | HDR, REQ, CLI, ERR, FMT, WSP and others; `executable_tree` for every rule that needs a statement |
| `blocks`, `canonical` | Does this function or statement match the reference text? | Boilerplate rules (CFG, CLI, FLO, OBS, PLT, SUB, UNU, REQ, TIR, STX, OPT, LAY, VER) |
| `environment`, `options`, `calls`, `cstylefor`, `spacing` | The environment block, the options `main` accepts, the calls between functions, spacing in a C-style `for`, and which rule names a spacing difference | CFG and STX (environment), CLI (options), many families (calls), FMT and WSP (cstylefor, spacing) |
| `names` | Which words are short, vague or read verbs, and what are the words of a function name? | NAM-006, NAM-007, FUN-004 |
| `libraries` | Is this `runtime.sh`, how is it imported, and what does a library call? | LIB rules, `externals`, `tier` |
| `effects` | What does a function visibly do (delete, stop a process, run code it cannot see), directly and through the functions it calls? | FUN-004 |
| `tier` | Is the script small, medium or large? | The orchestrator, and CLI, STX and TIR |

The layering is a one-way staircase, and `tests/test_architecture.py` fails if a module imports something above it.

```mermaid
flowchart BT
    subgraph foundation["Foundation: imports nothing of the checker"]
        outline
        canonical
        tables
        spacing
        catalogue
        config
        verdict
        version
        names
        deadline
    end
    subgraph facts["Facts over the tree"]
        layout
        commands
        options
        statements
        writes
        calls
        externals
        effects
        libraries
    end
    subgraph source["Facts over the file"]
        sources
        header
        blocks
        environment
        cstylefor
        tier
    end
    subgraph rules["Rules"]
        base["rules.base"]
        families["29 rule families,<br/>one or more modules each"]
    end
    subgraph engine["Engine"]
        orchestrator
        trail
        describe
        cli
    end
    foundation --> facts
    facts --> source
    source --> rules
    rules --> engine
```

Two rules of the staircase matter. A **rule** may import only the base, the configuration and the shared facts, never another rule, the orchestrator, the catalogue or the command line. A family too long for one file of 500 lines is split into `<family>.py` and `<family>_<topic>.py`. What those modules share is in `<family>_shared.py`, which only that family may import. The **parser** (`outline`) imports nothing else of the checker. It can therefore change without any rule or fact changing, as long as the outline keeps its shape.

### 6.10 Stages and tiers in one run

Two settings decide what the report looks like. Neither changes whether a rule *can* find a fault.

- **Tier** decides which rules apply. The tier comes from the script's own code: the non-blank, non-comment lines that are not part of the standard's template. Up to 20 lines is small, up to 99 is medium, above that is large (`max_small_lines`, `max_medium_lines`). A script that runs `mktemp` or `trap`, or has an option that takes a value, is at least medium whatever its size. A library, or a file that does not parse, has no tier. Of the 177 rules, 157 apply to every tier, 11 to medium and large (OBS-001, 002, 004, 005 and 008, ERR-004 and 007, SUB-004, CLI-002 to 004), and 2 to large only (OBS-006, REQ-004).
- **Stage** decides the order of findings. Stage 1 is input (4 rules: the shebang, the `script-kind` line, parsing and encoding). Stage 2 is format (20). Stage 3 is structure (55). Stage 4 is constructs (91). A person or an agent clears them in that order. Bytes and parsing come first, then layout and structure, and finally the individual constructs.

A worked example, for the file `broken.sh` whose body is `if then`:

```mermaid
flowchart TD
    file["broken.sh<br/>shebang + 'if then'"] --> tier["tier_of: the file does not parse<br/>so tier = none"]
    tier --> all["157 rules for every tier: run<br/>13 tier-limited rules: not applicable"]
    all --> tree["tree rules get no tree<br/>not applicable"]
    all --> byte["byte and header rules run"]
    byte --> f1["HDR-002 (stage 1): no script-kind line<br/>and the other header rules"]
    tree --> f2["PRS-001 (stage 1): the file does not parse"]
    f1 --> sort["sort by stage, line, column, rule ID<br/>(HDR-002 is line 1, PRS-001 is line 2)"]
    f2 --> sort
    sort --> out["the verdict lists the findings in that order"]
```

The order of findings in the output follows the stage in `rules.json` for each rule, then line, column and rule ID. It never depends on the order in which rules ran.

### 6.11 Rules that judge names and promises (decision 018)

Three rules look at what a function is called. NAM-006 requires every word of a name to say something, NAM-007 bans vague words, and FUN-004 holds a name that promises only to *read* to that promise. They are ordinary rules, one class each, that read the tree. Two shared-fact modules keep their word lists and their idea of "what a function does", so that no rule holds a list of its own.

```mermaid
flowchart LR
    tree["outline<br/>function definitions<br/>and the commands in them"] --> names["names.py<br/>pinned word lists:<br/>short words, vague words, read verbs"]
    tree --> effects["effects.py<br/>what a function visibly does:<br/>delete, stop, run unseen code"]
    names --> nam6["NAM-006<br/>every word says something"]
    names --> nam7["NAM-007<br/>no vague word"]
    names --> fun4["FUN-004<br/>a read-verb name only reads"]
    effects --> fun4
    json[("rules.json<br/>the same words, printed in the rule text")] -. "a test: the lists must match" .- names
```

**Why not language processing.** A part-of-speech tagger or a language model is statistical: it needs model files and dependencies, and its answer can change between versions or machines. The PRD rules out a model in the verdict path, and the checker must give the same bytes everywhere. A snake-case name already splits cleanly at its underscores, so a lookup in a short, fixed list does what is needed. The verdict stays explainable: the finding names the word and the list it came from.

**What each rule does with the lists**

| Rule | Reads | Decides |
| --- | --- | --- |
| NAM-006 | `name_parts`, `name_words`, `SHORT_WORDS` | Each word has three or more letters or is a listed short word; no `x1` or all-digit word; no leading or trailing underscore. One finding for each function, at its definition. A single-letter name is left to NAM-004. |
| NAM-007 | `name_words`, `VAGUE_WORDS` | The name has no listed vague word. Only whole words match. |
| FUN-004 | `read_verb`, `direct_effects`, `local_calls`, `reached_effects` | See below. |

**How FUN-004 works**

1. `local_functions` lists the functions defined in the file.
2. For each function whose name starts with a read verb (`read_verb` looks at the first word of the last part of the name). `direct_effects` walks its commands, including those inside `$( )`. It records any command that deletes (`rm`, `find -delete`, `find -exec rm`, and the like). It records any command that stops a process (`kill`, `pkill`, `killall`, but not `kill -0` or `kill -l`). It records any command that runs code the checker cannot see (`eval`, `source`, `.`, or a command word that is not plain text). Each is reported at the command.
3. For each call to another function of the file, `reached_effects` follows the calls, at any depth. If the callee deletes, stops or runs unseen code, the call is reported at the call, naming the function and the effect. A callee that itself starts with a read verb is not followed: it is judged on its own, so one fault is reported once. Calls that go round in a circle are followed once.
4. The rule is applicable only when the file has a read-verb function. A file without one gives it nothing to look at.

**Where the limits are.** Only what the shell shows is judged. An external program is opaque: `docker rm`, or a `psql` command that inserts a row, is out of sight. FUN-004 does not report the `check_round_trip` function of the converted `verify.sh`, which inserts a row through `psql`. That is a stated gap (standard, section 6). Writing a file is not an effect yet, because it is ambiguous for a verb such as `scan` that writes its own temporary file. And the checker cannot tell whether a well-formed name is the *right* one.

**How it is tested.** The golden samples give every clause a passing and a failing case (23 clauses). `tests/test_names_and_effects.py` tests the two modules and holds the drift guard: the words in each list must be exactly the words printed in the rule's text in `rules.json`, so the standard and the checker cannot disagree. The reference corpus and the converted `pg-replication` scripts must still conform, which is how false positives are caught (test strategy, section 8.3).

## 7. When a rule is violated: explanation and fix

A rule class reports only **where** and **what is wrong here**. For example, `Hdr001` reports line 1, column 1: "the first line is not exactly `#!/usr/bin/env bash`".

The orchestrator then adds the fixed words from the catalogue:

```text
== bad.sh: P4 Consistent across the codebase (N findings) ==

bad.sh:1:1  BSH-HDR-001  (P4 Consistent across the codebase)
  Found: the first line is not exactly `#!/usr/bin/env bash`
  Why: `env bash` finds Bash wherever it is installed, instead of assuming `/bin/bash`. ...
  Fix: Make line 1 exactly `#!/usr/bin/env bash` for an executable, or remove the shebang from a library.
```

In JavaScript Object Notation (JSON) the same finding carries `rule`, `principle` (ID and name), `location` (line and column), `detail`, `reason`, `fix` and `result`. No flavour uses a nested location: the Dockerfile checker does not judge embedded shell through these rules (Dockerfile decision 002).

The design rules for this step are:

- **The reason is why the rule exists.** It is written once, in plain words, and does not depend on the finding.
- **The fix is coaching, not a patch.** It is the same text every time for a rule. It may name the finding's own details, such as a variable, but it never alters the verdict.
- **The fix must itself pass the standard.** This is checked when rule texts are reviewed.
- **Every finding is complete.** A test requires a rule ID, principle, position, detail, reason and fix on every finding from every failing sample, so no failure is unexplained.

### 7.1 A complete verdict

The same `Verdict` object renders as text or JSON. This is the checker's own output for a script whose first line is `#!/bin/sh` (the full run reports more findings; two are shown):

```text
bash-check 1.2.0 | Bash standard version 9 | constitution version 1 | rules checked 177 of 177

bad.sh:1:1  BSH-HDR-001  (P4 Consistent across the codebase)
  Found: the first line is not exactly `#!/usr/bin/env bash`
  Why: `env bash` finds Bash wherever it is installed, instead of assuming `/bin/bash`. ...
  Fix: Make line 1 exactly `#!/usr/bin/env bash` for an executable, or remove the shebang from a library.

bad.sh:1:1  BSH-HDR-002  (P2 Explicit over implicit)
  Found: the header does not declare `# script-kind:`
  ...

bad.sh does not conform to the Bash standard, version 9 (N findings).
```

The JSON form carries the same facts as fields (shortened here):

```json
{
  "checker": "bash-check",
  "checkerVersion": "1.2.0",
  "standard": { "name": "Bash standard", "version": 9 },
  "constitutionVersion": 1,
  "parser": { "name": "bashcheck.outline", "version": "1" },
  "config": { "max_line_length": 100, "...": "eleven thresholds" },
  "rulesInStandard": 177,
  "rulesChecked": 177,
  "inputs": ["bad.sh"],
  "result": "fail",
  "summary": "1 file does not conform to the Bash standard, version 9.",
  "files": [{
    "path": "bad.sh",
    "tier": "small",
    "result": "fail",
    "findings": [{
      "rule": "BSH-HDR-001",
      "principle": [{ "id": "P4", "name": "Consistent across the codebase" }],
      "location": { "line": 1, "column": 1 },
      "detail": "the first line is not exactly `#!/usr/bin/env bash`",
      "reason": "...",
      "fix": "...",
      "result": "fail"
    }],
    "rulesApplied": ["BSH-ARR-005", "..."],
    "rulesNotApplicable": ["BSH-ARR-001", "..."]
  }]
}
```

| Part | What it is for |
| --- | --- |
| Header: checker, checker version, standard version, constitution version, parser, thresholds, inputs | Reproduce the run. The same header and the same inputs give the same bytes (AC1, AC10). |
| `rulesChecked` of `rulesInStandard` | Shows that the checker ran every rule in the standard it names. |
| Per file: `tier`, `result`, `findings`, `rulesApplied`, `rulesNotApplicable` | The verdict. It also names the rules that had something to check. A rule that was not applicable could not fail the file. |
| Per finding: rule, principle(s), location, detail, reason, fix, result | A finding is complete or it does not exist (AC9). `location` is flat: no flavour nests it. |
| Wording | "conforms to the Bash standard, version 9". It never says a script is good or correct (AC11). |

### 7.2 Exit codes and failure modes

| Exit | Meaning | Raised by |
| --- | --- | --- |
| 0 | Every file conforms | `cli.py`, from the verdict |
| 1 | At least one file does not conform | `cli.py`, from the verdict |
| 2 | Usage or input error: no files, a file outside the root or unreadable, a bad or repeated setting name, an unknown option | `InputError`, `ConfigError`, argument parsing |
| 3 | Internal error: the checker itself failed, or a rule failed and the result is `incomplete` (decision 028) | `InternalError`, `SetupError`, `CatalogueError`, `RuleFailure` |

Each way the checker can go wrong has one defined outcome, and none of them is "pass":

| Situation | Outcome |
| --- | --- |
| The script has a syntax error | Fails under PRS-001 at the error's line and column; exit 1. The rules that need a tree are not applicable. |
| The file is not LF-terminated UTF-8 text (CRLF, byte-order mark, no final newline) | Fails under PRS-002; exit 1. Invalid UTF-8 also fails PRS-001. |
| A named file is outside `--root`, unreadable or missing | No verdict; exit 2 and a message on standard error. |
| A setting names an unknown or repeated threshold, or is not an integer | No verdict; exit 2. A setting can never name a rule. |
| A rule raises an exception | The other rules still run. Result `incomplete`, "NO VERDICT" in the text, `ruleFailures` in the JSON, exit 3, no trail, the rule and file named on standard error. It is never read as a pass (decision 028). |
| Checking one file takes longer than five seconds | No verdict; exit 3 and a message such as `big.sh took longer than 5 seconds` (section 12). |
| The script nests more than 64 levels deep | Fails under PRS-001 with `nested more than 64 levels deep`; exit 1. The checker never fails with a traceback. |
| A rule class has no catalogue entry, or two share an ID | The checker refuses to start; exit 3. |
| A rule has nothing to check | Recorded in `rulesNotApplicable`; it cannot fail the file. |

## 8. How logging works

Logging appears in two different places, and the design treats them differently.

### 8.1 In the scripts being checked

**Constitution P8, family OBS.** The standard requires scripts to leave a trail. The checker verifies that the *shape* of that trail is present. It does not run the script to see it.

| What a script must have | Rule | Applies to |
| --- | --- | --- |
| All messages through one `log LEVEL MESSAGE` function, one line each: UTC time, level, message | OBS-003 | all tiers |
| A new log file for each run, made by `start_run_log` and held in `RUN_LOG` | OBS-001, OBS-002 | medium and large |
| A failure trace. The `ERR` trap calls `on_error`, which logs the status, line, function and command | OBS-004 | medium and large |
| The final status, logged by `cleanup` on exit | OBS-005 | medium and large |
| A log line at the start of each work function | OBS-006 | large |
| No secret-like variable in a log message | OBS-007 | all tiers |

Small scripts append to one file. Larger scripts write one file per run. This follows the constitution.

### 8.2 In the checker itself

The constitution (P8, last paragraph) is explicit. The checker writes no run log of its own into the verdict, since a log carries times and determinism forbids anything time-dependent. Instead:

- **The verdict is the record.** Every finding names its rule, principle, exact location and reason. The header names the versions and the inputs. That is enough to reproduce the run.
- **The caller decides where verdicts are kept** (PRD section 18). They are plain output or files.
- **An optional trail** records every rule execution, for lineage, proof of behaviour and audit (section 8.3, decision 017). Built: `--trail FILE`.
- **Faults are loud.** A rule that raises an error stops the run with exit 3 and names the rule and the file, so a defect is never read as a pass.

### 8.3 The optional trail of every rule execution

*Status: built. Decision 017. Tests: `tests/test_trail.py` and `tests/test_trail_*.py`, specified in the test strategy, section 8.2.*

**Why.** The constitution's P8 is "every run leaves a trail". The verdict is the checker's record today, and it already lists which rules applied to a file. It does not say why a rule did not apply, and it does not tie the result to the exact bytes and rule text that produced it. Keeping the verdict is the caller's job. The trail closes those gaps for three uses:

| Use | The question it answers | What in the trail answers it |
| --- | --- | --- |
| **Lineage** | What produced this result? | It holds the checker, standard, constitution and parser versions, the thresholds, the hash of the rule catalogue, the SHA-256 and size of each input file, and the hash of the verdict. |
| **Proof of behaviour** | Did every rule actually run, and what did each one do? | One record for every rule on every file, in rule order. Each one says whether the rule was applied and clean, applied with findings (how many and where), or not applicable. If not applicable, it says why. |
| **Audit** | Can someone else check it later, without trusting me? | The trail is deterministic. Re-running the same file with the same checker must give the same trail, byte for byte, and the file hash shows which bytes were judged. |

**How the caller asks.** `python3 -m bashcheck check --root DIR --trail FILE FILE...`. Without `--trail` the checker does what it does today and writes nothing. The verdict on standard output and the exit code are the same with or without it.

**What it contains.** JSON Lines, one record per line, in a fixed order. It holds one `run` record. Then, for each file in the sorted order of the verdict, it holds one `file` record followed by one `rule` record for each rule in ID order. Last, it holds one `result` record.

```json
{"record":"run","checker":"bash-check","checkerVersion":"1.2.0","standardVersion":9,"constitutionVersion":1,"parser":{"name":"bashcheck.outline","version":"1"},"catalogueSha256":"…","config":{"max_line_length":100,"…":"…"},"rulesInStandard":170,"rulesChecked":170}
{"record":"file","path":"bad.sh","sha256":"…","bytes":28,"tier":"small","parsed":true}
{"record":"rule","path":"bad.sh","rule":"BSH-HDR-001","stage":1,"outcome":"findings","findings":1,"at":[[1,1]]}
{"record":"rule","path":"bad.sh","rule":"BSH-HDR-005","stage":1,"outcome":"clean","findings":0}
{"record":"rule","path":"bad.sh","rule":"BSH-OBS-004","stage":3,"outcome":"not-applicable","reason":"outside-tier"}
{"record":"result","result":"fail","files":1,"findings":6,"verdictSha256":"…"}
```

| Outcome | Meaning |
| --- | --- |
| `clean` | The rule applied (the file had something for it to check) and found nothing. |
| `findings` | The rule applied and found faults: how many, and the line and column of each. |
| `not-applicable` with `outside-tier` | The rule is limited to a higher tier than this file's. |
| `not-applicable` with `no-tree` | The file does not parse, so the rule had no tree to read. This is given for any rule that is not applicable on a file with no tree, whatever its class, because no rule class is changed to say more. |
| `not-applicable` with `nothing-to-check` | The file parses but has nothing the rule is about. |

`verdictSha256` is the SHA-256 of the verdict rendered as JSON, whichever form the caller printed. It ties the two artefacts together.

**What it must not contain.** No time or date, no host, user, environment value or absolute path, and no timing of any rule. Each of those would make two runs of the same input differ, which would defeat audit. It does not hold the text of the file or the reason and fix of a finding; the verdict and the catalogue hold those.

**How it is built, without a second source of truth.**

```mermaid
flowchart LR
    orch["orchestrator<br/>runs every rule"] --> verdict["Verdict<br/>now also holds, for each rule:<br/>outcome, reason, finding positions;<br/>for each file: hash and size"]
    verdict --> text["render text"]
    verdict --> json["render JSON"]
    verdict --> trail["render trail"]
    trail --> file[("the one file the caller named")]
```

The trail is a third rendering of the same `Verdict` object, so it cannot disagree with the verdict. The orchestrator adds one thing to what it records today: what each rule did and, if it did not apply, why. It works the reason out itself: `outside-tier` from the tier check, `no-tree` when the file has no tree, and `nothing-to-check` otherwise. No rule class changes. The renderer is `bashcheck/trail.py`. `sources.py` makes the file's hash, and `catalogue.py` makes the hash of the rule data. The architecture test lists those three as the only modules that may import `hashlib`, and lets `trail.py` import only `verdict`.

**When it is written, and when it is not.**

| Situation | Outcome |
| --- | --- |
| The run completes (exit 0 or 1) | The trail is written in full, then the run ends. |
| The run ends with exit 3 (an internal error or the time limit) | No trail. What a partial trail would hold depends on how fast the machine was, so it could not be compared. The message on standard error remains. |
| The run ends with exit 2 (usage or input error) | No trail. |
| The trail file is one of the inputs, or its folder does not exist | Exit 2, with a message, before any file is checked. |
| The trail file cannot be written | Exit 2, with a message, and **no verdict is printed**. This applies even when the verdict is a pass, because a caller who asked for an audit record must not believe they have one. If the write fails part-way the file is removed, so it is whole or absent. |
| A trail from an earlier run is already there | It is removed before the work starts, so a run that stops early leaves none rather than a stale one. |

**Size.** Measured on the 1,672 sample scripts: 274,210 lines and 43 MB. That is 170 rule records for each file, plus a few. The verdict printed with it is byte-identical to the verdict printed without it. That is why the trail is optional.

**What it does not do.** It is not a signature: a hash shows which bytes were judged, not who ran the checker. It is not a log of the checker's internals or of time. It does not replace the verdict, which is still the contract for people and agents.

**Effect on the safety guarantees.** The checker still reads only the named inputs and the packed rule data. The one new thing is that it writes the single file the caller named, and nothing else. PRD AC3 is worded for that (v1.5). The writing is in `sources.py` with the reading, and the command line only calls it.

## 9. How the requirements are met

### 9.1 Functional requirements

| ID | In plain terms | How the design meets it |
| --- | --- | --- |
| F1 | Take files and settings, and run the rules | `cli.py` and `sources.py` feed the orchestrator. |
| F2 | Rules read a tree, not text | The parser builds the tree and rules read it. Rule modules for layout, header comments, spacing and here-document ends also read raw lines, where the tree has no node. This is a known exception (section 11). |
| F3 | A machine form and a human form | One `Verdict` object renders as JSON or text. |
| F4 | Every concern is a failure, with no warnings | Pass or fail only. Unparseable input fails PRS-001. |
| F5 | No waivers | No comment is read as a switch. Configuration holds numbers only. |
| F6 | Construct rules and whole-script rules | Both are rules in the same set. Structure rules (STX, HDR, TIR) require elements to be present. |
| F7 | A file declares its own kind | HDR-002 requires `# script-kind:`. Libraries and executables get different rules. |
| F8 | Versions in every verdict | The header carries the checker, standard and constitution versions. |
| F9 | Never run or follow the input | No `eval`, `exec`, process or network. `source` is checked as written and never followed. |
| F10 | The checker describes its own rules | `rules` and `explain` read the catalogue. |

### 9.2 Acceptance criteria

| ID | In plain terms | How it is met |
| --- | --- | --- |
| AC1 | Identical output every time, on more than one system and interpreter | No source of variation. Sorted inputs and outputs. |
| AC2 | Locale, folder, environment and clock make no difference | The checker never reads the locale, folder or environment. The only clock is the five-second limit. It gives an error and no verdict, so it cannot change one (decision 015). Paths are relative to the root. |
| AC3 | No network, and no files outside the inputs (and, when a trail is asked for, the one named trail file) | Only the named files and the packed rule data are opened. Architecture tests ban network and process modules. The trail file is the only file ever written (section 8.3). |
| AC4 | Line endings and encodings are handled on purpose | CRLF and a missing final newline are reported by PRS-002; invalid UTF-8 by PRS-001 and PRS-002. |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `rules.json`, and the `rules` and `explain` commands. |
| AC6 | Every rule has a passing and a failing example | Golden samples for every clause of every rule text. |
| AC7 | Both kinds of rule are enforced, and a missing element fails | Structure rules apply to every file of the kind they cover. |
| AC8 | No way to suppress a rule | No comment switch. Configuration cannot name a rule. |
| AC9 | Every finding is complete, in two forms | One verdict object. Completeness is tested on every failing sample. |
| AC10 | Versions stated in every verdict | Stamped by the orchestrator. |
| AC11 | Wording is "conforms to standard X, version Y" | Fixed in the verdict renderer. It makes no claim about correctness. |
| AC12 | The checker never runs the input | Tested with scripts that would act if run. |
| AC13 | Everyday compliant scripts all pass | The comfort corpus, run in every test run. |
| AC14 | The checker meets its own standard where that applies | Not applicable: the Bash standard does not apply to Python. The Python checker has its own standard, and AC14 applies to it (Python decision 004). |
| AC15 | Runs on a clean machine with only Python | The single file uses the standard library only. |
| AC16 | A thin plugin that adds no rules | **Built and run live** (the skill loads, the installed wrapper conforms a reference script, and the hook delivered findings to the model in a nested `claude -p` run on 14 November) ([decision 019](../decisions/019-claude-plugin-built-not-committed.md)). The command line is the whole contract the plugin uses. `plugin/` holds two skills, an optional hook and a wrapper that checks the checker's digest; `tools/build_plugin.py` builds it with the checker inside. |
| AC17 | A checksum the user can verify | `dist/bashcheck.pyz.sha256`, from a reproducible build. |
| AC18 | A changed golden result needs a changelog entry | `CHANGELOG.md`, checked on every pull request by `tools/changelog_check.py` (`changelog-check.yml`). |
| AC22 | The optional trail is complete, true to the verdict, deterministic and harmless | `--trail FILE`, section 8.3. Tests: `tests/test_trail.py`, `tests/test_trail_*.py` (test strategy, section 8.2). |

AC19 to AC21 concern the Dockerfile checker and are outside this document.

### 9.3 Success measure

PRD section 17 asks for a yes or no for every file, the same every time. Its five integrity checks are met as follows.

| Check | Required | How |
| --- | --- | --- |
| Determinism violations | zero | Repeat-run, shuffled-order and changed-environment tests compare bytes. |
| Network or out-of-scope file access | zero | Safety tests and the architecture test. |
| Findings with no rule, principle or reason | zero | Completeness test on every failing sample. |
| Comfort corpus pass rate | 100% | Run in every test run. |
| Golden change without a changelog entry | zero | `changelog-check.yml` on every pull request. |

How each is proved is set out in the [test strategy](bash-checker-test-strategy.md).

## 10. Reuse by the other flavours

The other flavours (Docker Compose, Dockerfile and Python) reuse the pattern, not the code: each has its own copy of what it needs and never imports `bashcheck`. All share the constitution, the verdict contract and the exit codes.

```mermaid
flowchart TD
    shared["Shared: constitution, PRD, verdict contract, exit codes"]
    shared --> bash["bashcheck"]
    shared --> compose["composecheck"]
    shared --> docker["dockerfilecheck"]
    shared --> python["pythoncheck"]
    cov["vendor/: covtrace, a development tool"] -.-> bash
    cov -.-> compose
    cov -.-> docker
    cov -.-> python
```

111 of the 177 rules carry the fragment profile, reserved for shell embedded in another format. Nothing uses it: the Dockerfile checker judges simple shell in a `RUN` with its own rules and expects anything more to be a script that this checker judges as a file (Dockerfile decision 002).

## 11. Known limits and open points

- **Parse, do not grep (F2).** Some rule modules read lines of text where the tree has no node (layout, spacing, header comments and here-document ends). [code-quality-review.md](code-quality-review.md) lists them.
- **Empty executable.** A file declared an executable that has no statement is not applicable to any rule that needs one. One function, `executable_tree` in `header.py`, decides this for every rule.
- **Platforms.** The suite passed on Python 3.9 to 3.14 on macOS and Linux with an identical verdict on 1,672 sample scripts and an identical single-file build on 12 November ([decision 013](../decisions/013-single-file-build-and-cross-platform-proof.md)); continuous integration (CI) now runs it with Python 3.9 (Ubuntu on a branch; Ubuntu and macOS on `main` and on demand), and `release.yml` rebuilds each release on a clean runner and compares the checksum. The portability corpus (baseline Bash 5.0) passed on macOS, Bash 5.0.18, Debian 13 and Alpine 3.24 on 14 November with the runtime library. Windows with Git Bash has not been run; the owner accepted reasoning as cover for it.
- **Names and promises.** NAM-006, NAM-007 and FUN-004 judge pinned word lists and what the shell shows. They cannot tell whether a well-formed name is the right one, and an external program's effects are out of sight (section 6.11).
- **Time limit.** Five seconds is checked between tokens and between rules, so a run may overrun by the length of one step. On a development machine the limit falls at roughly 15,000 lines. There is no setting for it. Section 12.3 defines the limit precisely.
- **Plugin (AC16).** Built (decision 019) and run live in Claude Code on 13 and 14 November 2026. The plugin route and a plain command-line route were compared byte for byte on 29 November 2026 and were identical.
- **Whole-script evidence.** Five compliant scripts, and the `runtime.sh` library that four of them import, are the whole-file proof: one small, three medium (one of them the standard's reference script) and one large. See [bash-checker-test-strategy.md](bash-checker-test-strategy.md), section 9.

## 12. Hostile and large input

The checker reads files it did not write and cannot trust. A script may be an attack on the checker, or merely enormous or deeply nested. This section states what the checker defends against, how, and what it cannot defend.

### 12.1 What could go wrong, and the defence

| Threat | What it could do | Defence | Proved by |
| --- | --- | --- | --- |
| The script is run, sourced or evaluated | Run the author's code on the checker's machine | Nothing is executed. No process, `eval`, `exec` or network module may be imported; sourced files are not followed. | `test_architecture_determinism.py`; `NothingIsRun` in `test_safety.py` (scripts that would write a file or contact a host if run) |
| The script names a file outside the inputs | Read a secret or follow a path | Only the named files, inside `--root`, and the packed rule data are opened. | `test_safety.py`; `test_sources.py` |
| Deep nesting | Exhaust Python's stack and crash with a traceback | The parser refuses more than 64 levels and the file fails under PRS-001 (decision 016). | `tests/test_limits.py`, on eight constructs, at and beyond the limit |
| A very large or slow file | Hang a hook or an agent | Each file may take five seconds, then exit 3 with no verdict (decision 015). | `tests/test_limits.py`, with a clock the test controls |
| Bytes that are not text | Wrong positions or a crash in the decoder | CRLF, a byte-order mark and invalid UTF-8 are handled on purpose and reported by PRS-001 and PRS-002. | `LineEndingsAndEncodings` |
| A rule with a defect | Quietly pass a file | A rule that raises is an internal error, exit 3, and is never read as a pass. | `test_cli.py`, `test_orchestrator.py` |
| Output that differs by machine | Make a verdict irreproducible | No environment, locale, host or network; sorted files and findings; paths relative to the root. | `SameBytes` tests |

### 12.2 The two limits

| Limit | Value | Behaviour at the limit | Why that behaviour |
| --- | --- | --- | --- |
| Nesting | 64 levels of statement lists and word parts inside one another. Real scripts use fewer than 20. | A parse error, so PRS-001 fails the file at the line and column of the 65th level. | A file that deep is a file the parser cannot read, which is already what PRS-001 means. Python itself fails at about 150, so the margin is wide, and the number is fixed so every machine agrees. |
| Time | 5 seconds of checking for each file (section 12.3 says what is and is not counted). | Exit 3, a message on standard error and no verdict. | A timeout is a fault, not a result. Reading it as a pass or a fail would make the verdict depend on how fast the machine is. |

The time limit is the single place the checker reads a clock, in `bashcheck/deadline.py`, and the architecture test names that module as the one exception to the ban on `time`. The check is cooperative (section 12.3). The parser asks between tokens and the orchestrator between rules, so a run can overrun by the length of one step. A single step is never interrupted. The overrun is therefore as long as the slowest step on that file, which is under a tenth of a second at 6,000 lines. A rule that looped forever inside one step would not be stopped; no rule is known to.

### 12.3 The time limit, stated precisely

The five seconds is a **limit the checker enforces**, not a service-level promise that every file will be checked. Everything the design says about it is here; the other sections point to this one.

| Question | Answer |
| --- | --- |
| What is limited? | Checking one file: from the moment the orchestrator starts on that file (tier, parse, every rule) to the end of its last rule. |
| What is not counted? | Python start-up (about 0.1 seconds), reading the files, and building and printing the verdict. The total wall-clock time can therefore pass five seconds; a run stopped at the limit has been seen to end at 5.2 seconds. |
| Per file or per run? | Per file. Each file has its own five seconds. There is no limit on the total for a run of many files (section 12.5). |
| Which clock? | A monotonic clock, started when the file's check starts. It is read only in `bashcheck/deadline.py`. |
| When is it checked? | Between tokens while parsing, and before each rule. Never inside a rule, so a run overruns by at most the slowest single step: under a tenth of a second on a 6,000-line file. |
| At exactly five seconds? | Allowed. Only more than five seconds stops the run. |
| What happens over the limit? | An internal error: exit 3, a message on standard error that names the file and the limit (`big.sh took longer than 5 seconds`), nothing on standard output, and no verdict, not even for files checked earlier in the same run. It is not blamed on a rule. |
| What does it guarantee? | The checker stops within five seconds of checking, plus one step and the fixed overhead. A verdict, when there is one, is never changed by the clock or the speed of the machine. |
| What does it not guarantee? | That a given file finishes. On the development machine files up to about 15,000 lines do; on a slower machine fewer. The same file can get a verdict on one machine and exit 3 on another. Both are honest outcomes, because neither gives a wrong verdict. |
| Typical cost, for comparison | 0.1 to 0.2 seconds for a script that follows the standard. The limit is about twenty times that. |
| Who can change it? | No one at run time. There is no setting and no environment variable (PRD section 12). A different value is a tool release with a changed decision (015). |
| What should a caller do on exit 3? | Split the file, or run on a faster machine. Do not treat it as a pass or a fail. |
| How is it tested? | By a clock the test controls, so no test waits five real seconds. See the [test strategy](bash-checker-test-strategy.md), section 8.1. |

### 12.4 Performance

Measured on a development machine on 12 November 2026, from the command line, start-up included. The two large files are stress inputs kept out of the repository: one is the large reference script with 600 to 2,400 distinct functions added (each with strings and a test), the other is the reference script pasted into itself.

| Input | Lines | Time | Result |
| --- | --- | --- | --- |
| A small script | 81 | about 0.1 seconds | verdict |
| The large reference script | 298 | about 0.2 seconds | verdict |
| Reference script with 600 added functions | 6,300 | 2.0 seconds | verdict |
| Reference script with 1,200 added functions | 12,300 | 4.0 seconds | verdict |
| Reference script with 1,800 added functions | 18,300 | stopped at 5.2 seconds | exit 3 |
| Reference script pasted into itself 30 times | 9,200 | 3.5 seconds (6.6 before the fix below) | verdict |
| The standard's own limit for a script | 400 | | `max_file_lines` |

The cost is now close to linear: about a third of a millisecond for each line, so the limit falls at roughly 15,000 lines. These are measured figures, not promises; the promise is in section 12.3. A script that follows the standard is about twenty times inside the limit. `TheTimeTarget` in `tests/test_limits.py` checks that a 2,000-line file finishes with a verdict.

**What was slow.** Three rules grew with the square of the file. WSP-007 asked "is this offset inside a quoted string or a here-document?" by scanning every such span for every line. The checker now finds the answer by binary search over the merged spans, which also speeds the LAY and WSP rules that ask the same question. STX-001 walked the whole tree for each locale-pin statement and rescanned the import list for each `readonly` statement. CFG-006 walked its scope once for each environment value. Each now does that work once. The output of the checker was compared before and after on 1,672 sample scripts and is byte-identical. The pasted-into-itself file exaggerated STX-001 and CFG-006, because a real script has one locale pin and a handful of imports. WSP-007 was the real cost.

### 12.5 What the checker does not defend against

- A machine that is itself compromised. The checker is one checksum-verified file; the caller must verify the checksum.
- A very large number of files in one run. The limit is for each file, so a thousand files each under five seconds can take a long time. The caller chooses the files.
- Memory. The checker holds a file and its tree in memory. No limit on file size is set beyond the time limit.

## 13. Not yet designed

These are known to be needed or likely. None has a design, and none is to be started without the owner asking. What the current design fixes for each is stated, so that later work does not have to undo anything.

| Item | What exists | What is not decided | Constraint from the PRD and this design |
| --- | --- | --- | --- |
| **Git Bash on Windows** | `tests/portability/run-corpus.sh`, ready to run. | Whether the PLT rules behave as the standard says there. | Covered by reasoning, which the owner accepted, until a Windows machine is available. |
| **Fix wording check** | A review step when rule texts are written. | A machine check that each fix text itself passes the standard. | The fix must itself pass the standard (section 7). |

The Claude plugin (decision 019), the Compose, Dockerfile and Python checkers, the changelog check (AC18) and the release tools (decisions 022 and 026) are built. They are described in their own documents and in section 10. Java is built only when the owner asks.
