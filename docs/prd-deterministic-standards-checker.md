# Product Requirements: Deterministic Standards Checker

<!-- toc -->

- [1. Purpose](#1-purpose)
- [2. Background and problem](#2-background-and-problem)
- [3. Beneficiaries](#3-beneficiaries)
- [4. Why this product](#4-why-this-product)
  - [4.1 Local control](#41-local-control)
  - [4.2 Reduced load on frontier models](#42-reduced-load-on-frontier-models)
  - [4.3 Plugin and portability](#43-plugin-and-portability)
  - [4.4 Why deterministic and not judgment-based](#44-why-deterministic-and-not-judgment-based)
- [5. Example use cases](#5-example-use-cases)
  - [UC1. Agent writes a bash script](#uc1-agent-writes-a-bash-script)
  - [UC2. Developer commits from a terminal](#uc2-developer-commits-from-a-terminal)
  - [UC3. Dockerfile with inline shell](#uc3-dockerfile-with-inline-shell)
  - [UC4. The standard evolves from a failure](#uc4-the-standard-evolves-from-a-failure)
  - [UC5. Restricted or offline environment](#uc5-restricted-or-offline-environment)
  - [UC6. Small local model with a deterministic gate](#uc6-small-local-model-with-a-deterministic-gate)
- [6. Goals and non-goals](#6-goals-and-non-goals)
  - [Goals](#goals)
  - [Non-goals](#non-goals)
- [7. Principles (the constitution)](#7-principles-the-constitution)
- [8. Product structure](#8-product-structure)
- [9. Functional requirements](#9-functional-requirements)
- [10. Determinism requirements](#10-determinism-requirements)
- [11. Verdict contract](#11-verdict-contract)
- [12. Standard, configuration, versioning and failure resolution](#12-standard-configuration-versioning-and-failure-resolution)
- [13. Bash checker (first release)](#13-bash-checker-first-release)
  - [Scope](#scope)
  - [Two profiles](#two-profiles)
  - [Whole-script structure (house structure)](#whole-script-structure-house-structure)
  - [Rule families (to be defined)](#rule-families-to-be-defined)
- [14. Dockerfile, Compose, Python, Markdown and Java checker specifics](#14-dockerfile-compose-python-markdown-and-java-checker-specifics)
  - [Dockerfile](#dockerfile)
  - [Compose](#compose)
  - [Python](#python)
  - [Markdown](#markdown)
  - [Java](#java)
- [15. Delivery](#15-delivery)
- [16. Acceptance criteria](#16-acceptance-criteria)
  - [Determinism](#determinism)
  - [Standard and rules](#standard-and-rules)
  - [Verdict](#verdict)
  - [Safety of the tool](#safety-of-the-tool)
  - [Comfort and quality](#comfort-and-quality)
  - [Delivery](#delivery)
  - [Release discipline](#release-discipline)
  - [Python and Java checkers (when built)](#python-and-java-checkers-when-built)
  - [Dockerfile checker (when built)](#dockerfile-checker-when-built)
- [17. Success measure](#17-success-measure)
  - [Product integrity checks](#product-integrity-checks)
- [18. Decisions taken](#18-decisions-taken)
- [19. Open questions](#19-open-questions)

<!-- tocstop -->

Version 1.9 · Approved by Jon Belinfante (v1.3, 2026-11-10; amendments v1.4 and v1.5 decided 2026-11-12, v1.6 decided 2026-11-21, v1.7 decided 2026-11-30, v1.8 decided 2026-12-18, v1.9 decided 2026-12-22) · Author: Jon Belinfante

Amended 2026-12-22 (v1.9): the Java checker. The Java flavour, already named in sections 1 and 8, is built. It judges `.java` files, needs Python 3.12 or later, judges Java 21 source without preview features, takes its kind from a `// java-kind:` comment on the first line (F7) and does not apply AC14. The number of binaries does not change. Changes: section 8 (runtime), section 14 (Java), section 16 (AC14, AC23 and AC24) and section 18 (one decision). See docs/decisions/010-java-flavour.md.

Amended 2026-12-18 (v1.8): the Markdown checker. A sixth flavour judges `.md` files, needs Python 3.12 or later, has one kind of file (so F7 does not apply) and does not apply AC14. Changes: section 1 (later flavours), sections 4.3, 8 and 11 (six binaries, runtime), section 14 (Markdown), section 16 (AC14) and section 18 (one decision). See docs/decisions/009-markdown-flavour.md.

Amended 2026-11-30 (v1.7): the Python checker. The Python flavour needs Python 3.12 or later, a file declares its profile, and acceptance criterion AC14 applies to it. Changes: section 8 (runtime), section 14 (Python), section 16 (AC14 amended, AC23 and AC24 new) and section 18 (two decisions). See docs/decisions/006-python-flavour.md.

Amended 2026-11-21 (v1.6): embedded shell in a Dockerfile `RUN` is judged by the Dockerfile standard's own simple-shell rules, not by a shared Bash rule library. Shell that is more than simple belongs in a script, which the Bash checker checks. Changes: section 7 (UC3), section 8 (shared library removed), section 10 (nested location unused), section 11 (header), section 13 (fragment profile unused), section 14 (Dockerfile), section 16 (AC19 amended, AC20 not applicable) and section 18 (three decisions). See docker/docs/decisions/002-embedded-shell-and-prd-amendment.md.

Amended 2026-11-06 (v1.1): fix advice added to F10, section 11, AC5 and AC9. See docs/decisions/003-strict-with-coaching.md.

Amended 2026-11-06 (v1.2): rule applicability added to section 11. See docs/decisions/002-rule-applicability.md.

Amended 2026-11-12 (v1.5): an optional trail of every rule execution, written to the one file the caller names. Changes: F11 (new), section 10, section 11, section 18 (verdict storage), AC3, and AC22 (new). See docs/decisions/017-optional-per-rule-trail.md.

Amended 2026-11-12 (v1.4): section 10 allows one clock reading, the per-file time limit of five seconds. A file over the limit ends the run with an internal error and no verdict, so no verdict can depend on the clock. See docs/decisions/015-time-limit-per-file.md.

Amended 2026-11-10 (v1.3): a supported interpreter on the target machine is accepted. The checker is therefore delivered as a single program that needs one, not as a compiled binary with no runtime. Changes: terms in section 8, sections 4.1, 4.3, 6, 10 and 15, AC1, AC15 and AC17, and sections 18 and 19. See docs/decisions/008-python-runtime-accepted.md.

## 1. Purpose

A local, deterministic checker that judges whether code is **written to a defined house standard**, grounded in stated principles. It does not run code and makes no claim about whether the code works or meets its intent. "Compliant" means "written the way the standard says".

First release: **Bash**. Later flavours: Dockerfile, Docker Compose, Python, Markdown, Java. For the Markdown flavour, "code" means the Markdown source of a document.

## 2. Background and problem

Code is now written by humans and by artificial intelligence (AI) agents, often in volume. Consistency of style and structure matters for readability and maintenance, but it is usually enforced in one of three weak ways:

- **Convention and review.** Standards live in documents and people's heads. Compliance depends on reviewers noticing, and the same code can be accepted by one reviewer and rejected by another.
- **Existing linters.** They check many mechanical things, but each has its own rule vocabulary and defaults, and none is organised around a stated set of principles. A failure says what the tool flagged, not why it matters to your standard. Linters also vary by language, so a team ends up with several unrelated rule sets.
- **Asking a language model to review.** A model can judge style, but the answer is not repeatable. It depends on a remote service, sends source code off the machine and spends model capacity on checks that are mechanical.

What is missing is a single authority for "is this written to our standard?" It gives the same answer every time, runs anywhere without a network and explains every failure by a principle. An agent can use it in its own loop as readily as a person can.

## 3. Beneficiaries

| Beneficiary | What they gain |
| --- | --- |
| Developers and engineering leaders | One house standard enforced consistently, with reasons they can teach and defend. Reviews spend time on design, not on style. |
| AI agents writing code | A fast, objective check in their own loop. They iterate to zero failures instead of guessing what a reviewer wants. |
| Reviewers | Mechanical conformance is already settled, so review attention goes to judgment. |
| New joiners and contractors | The standard is explicit, versioned and explained, so there is less tribal knowledge to absorb. |
| Teams in restricted environments | Works offline, with no code leaving the machine and no account required. |
| Owners of the standard | A clear route for changing it (fix code, adjust thin config, or release a new tool version), with a recorded history of why. |

## 4. Why this product

### 4.1 Local control

The checker is a resource you own and run, not a service you rent.

- **Source stays local.** Nothing is sent anywhere. That matters for confidential, client or regulated code.
- **No dependency on anyone's availability.** It runs offline, in a pre-commit hook, in continuous integration (CI), or inside an agent loop with no application programming interface (API), account, quota or uptime to depend on.
- **No drift under you.** A remote model can change behaviour without notice. A pinned, checksum-verified program cannot. The same version gives the same verdict next year as today.
- **Auditable.** The standard is the program, versioned, with golden tests as its specification. Anyone can reproduce a verdict.
- **Sovereignty as a principle of the standard itself:** acceptability is decided locally, by rules you can read and release yourself.

### 4.2 Reduced load on frontier models

Style and structure conformance is mechanical, so it should not consume model capacity.

- **Take the mechanical work away from the model.** A program checks quoting, strict mode, banned constructs and script structure at negligible marginal cost, instead of a large model reviewing them.
- **Cheaper loops.** An agent runs the checker locally and fixes failures itself, instead of asking a frontier model to critique its output and then re-reading the critique.
- **Frontier models keep the judgment work.** Design, naming quality, intent and tradeoffs stay with models and people, where they add value.
- **Enables smaller local models.** A small local model can write code, which the deterministic checker then gates. The checker, not the model, decides acceptability, so model size and provenance stop being a trust question.
- **Repeatable.** The same check never needs to be paid for twice, and never yields a different answer on a second run.

### 4.3 Plugin and portability

The substance is a standalone program (section 8, Terms). Integrations are thin wrappers around it.

- **Checker never depends on Claude.** It works from a terminal, a hook or CI with no agent involved.
- **The Claude plugin is delivery, not substance.** It runs the binary after relevant files are written or edited, feeds the verdict back, and carries no opinions of its own.
- **Any harness can do the same.** The only contract is "run a command, read a structured verdict". Any agent framework, editor, hook or CI system that can do that gets identical behaviour.
- **One verdict contract across flavours.** One plugin or pipeline step can drive all six checkers without knowing which is which.
- **No lock-in.** Swapping the agent, the model or the vendor changes nothing about what is acceptable.

### 4.4 Why deterministic and not judgment-based

Determinism makes the checker an authority rather than an opinion. Compliance is "reach zero failures", with nothing to negotiate. Things that genuinely need judgment are out of scope for the verdict, and are left to people and models.

## 5. Example use cases

### UC1. Agent writes a bash script
An agent is asked to produce an operations script. After writing the file, the plugin runs the Bash checker. The verdict lists three failures: missing strict mode, an unquoted variable, no single entry point. Each cites a rule identifier (ID), the principle it serves and a plain reason. The agent fixes them and re-runs until the verdict is clean. The agent never declares its own work compliant.
**Justification:** objective feedback in the agent's own loop, with no frontier-model review and no source leaving the machine.

### UC2. Developer commits from a terminal
A developer's pre-commit hook runs the checker on changed scripts. A failure blocks the commit with a readable reason. The same hook gives the same result on any colleague's machine.
**Justification:** consistent enforcement without reviewer variance.

### UC3. Dockerfile with inline shell
A Dockerfile contains a long chained `RUN`. The Dockerfile checker holds the embedded shell to the Dockerfile standard's simple-shell rules (a short chain, no branches or loops, no pipe into a shell), and the chain fails. The developer moves the logic into a standalone bash script, leaving a one-line `RUN`. The Bash checker holds the script to the full standard. A simple pinned install with cleanup passes with no fuss.
**Justification:** the rules make long inline shell expensive, so simplicity and readability follow without a separate "keep RUN thin" rule.

### UC4. The standard evolves from a failure
A rule keeps producing failures on a legitimate pattern. The team decides the rule is crude, not the code. The checker is upgraded, the changelog records which results changed and why, and repos move to the new version deliberately.
**Justification:** failure is a question to the whole system, and the standard improves from evidence.

### UC5. Restricted or offline environment
A team working on confidential code, or in a network-restricted environment, runs the checker with no network access. The binary is verified by checksum. The result is identical to one produced elsewhere.
**Justification:** local control, reproducibility, no data egress.

### UC6. Small local model with a deterministic gate
A small local model writes scripts. The checker gates acceptance. Model quality affects how many iterations are needed, not whether non-compliant code gets through.
**Justification:** frees the choice of model from the compliance question.

## 6. Goals and non-goals

### Goals
- One house standard per language ("federal law, not state law").
- Same inputs always produce the same result.
- Runs fully locally: no network, no account, no cloud model in the verdict path.
- Usable identically by agents and by humans who must comply.
- Every rule traceable to a principle, so every failure has a reasoned explanation.
- Portable: standalone program first, plugin as a thin wrapper.
- Simple outcome: every in-scope file gets a reproducible yes or no (section 17).

### Non-goals
- Judging correctness, behaviour, security outcomes or intent.
- Executing, sourcing or evaluating the scripts it checks.
- Per-project dialects or inline waivers.
- Any model-based or probabilistic decision inside the verdict.
- Cross-file or repo-level checks (out of scope for v1), including consistency between a Compose file and the Dockerfile its `build:` key points to.

## 7. Principles (the constitution)

The shared principles sit above all flavours. Each rule in each checker cites the principle it serves. Principles are about the artefact (how the code is written), not its runtime outcome. Candidate set, to be finalised:

- Fail predictably
- Explicit over implicit
- Readable by the next person
- Consistent across the codebase
- Simple over clever
- Local and self-contained (the tool itself, and the standard it promotes)

The constitution is a versioned document. Its version is a plain incrementing integer, independent of any binary's version. Each binary declares which constitution version it was built against and may lag the current one; the verdict shows the version declared.

## 8. Product structure

- **Terms.** In this document "binary" means the checker as delivered: one file with one checksum. For a compiled flavour it is an executable. For a Python flavour it is a single archive that runs on a supported Python interpreter installed on the target machine. The interpreter is the only thing the target needs.
- **Six independent binaries:** Bash, Dockerfile, Compose, Python, Markdown, Java. Each has its own version, hash, release cycle and golden tests.
- **Shared constitution:** a document, not shared runtime code.
- **No shared rule library:** each binary carries its own rules. Shell inside a Dockerfile `RUN` is judged by the Dockerfile standard's own simple-shell rules. Shell that is more than simple is a script held outside the Dockerfile and checked by the Bash checker as its own file (Dockerfile decision 002).
- **Shared verdict contract:** all binaries emit the same structure, so one plugin, CI job or agent loop can drive all six.
- **Dispatch:** the caller chooses the binary. The tool never guesses file type.
- **Language of implementation:** chosen per flavour. Each flavour states the runtime it needs on the target machine. The Bash checker is written in Python, using only the standard library, and needs a supported interpreter (Python 3.9 or later) installed on the target machine (decision 008). It has no other dependency: no third-party package, no network and no other runtime. The Python checker needs Python 3.12 or later and nothing else (decision 006). The Markdown checker needs Python 3.12 or later and nothing else (decision 009). The Java checker needs Python 3.12 or later and nothing else (decision 010).

## 9. Functional requirements

| ID | Requirement |
| --- | --- |
| F1 | Accept a declared set of input files and a configuration, and run the configured rules. |
| F2 | Parse input into a syntax tree; rules are pure functions over that tree, not regex over text. |
| F3 | Emit a structured verdict (section 11) and a human-readable rendering of the same findings. |
| F4 | Treat every concern as a failure. No warning tier. |
| F5 | Support no inline waivers or "disable rule here" comments. |
| F6 | Check both scopes: **construct-level** rules and **file-level** (whole-script structure) rules. |
| F7 | Require a file to declare its own kind (for example executable vs sourced library) rather than infer it. |
| F8 | Report the checker version and constitution version in every verdict. |
| F9 | Never execute, source or evaluate the input. The checker does not follow referenced files such as sourced scripts. How a `source` statement is written is shape, and may be checked by a rule. |
| F10 | Each rule carries its own ID, principle link, rationale and, where a fix applies, fix advice inside the binary, so the binary can describe itself. |
| F11 | On request, write a trail of every rule execution on every file (section 11) to the one file the caller names. Without the request, write nothing. |

## 10. Determinism requirements

Same rules, same configuration, same input files, same checker version: **identical output**.

- Closed set of inputs: rules, configuration, input files, checker version. Nothing else.
- No reading of environment variables, locale, hostname or network. No reading of the clock, except the per-file time limit of five seconds: a file that exceeds it ends the run with an internal error and gives no verdict, so the limit can never change a verdict (decision 015).
- Stable ordering of files and findings, independent of filesystem order.
- No parallelism whose result depends on timing.
- Explicit handling of line endings and file encodings.
- No floating-point scores in the verdict.
- Paths in output are relative to a declared root, never absolute.
- Parsers are part of the checker and pinned; one binary, one hash. A Python flavour uses the standard library only, and its output is identical on every supported interpreter version and unaffected by hash randomisation, locale or time zone.
- The optional trail (section 11) follows the same rules: it holds no time, host, user, environment value or absolute path, so the same inputs give the same trail byte for byte.
- No model or probabilistic component in the verdict path.

## 11. Verdict contract

The one thing that must stay stable across all six binaries. Each finding carries:

- Rule ID
- Principle served
- Location (file, line, column). A **nested** location stays available in the contract for any binary that judges code embedded in another format. No version 1 binary uses it.
- Plain-language reason
- How to fix, where a fix applies. Fixed text from the rule, built only from the rule and the finding's own details. It never changes the result.
- Result (pass/fail)

Result is always pass or fail. The verdict is strict: there is no leniency, and fix advice is coaching only. There is no "cannot determine" result: input the checker cannot parse is a failure with its own rule.

Every rule is checked on every file, and a failure in one rule never stops another from being checked. A file passes only if no rule has a violation. A rule applies only where the file has something for it to check. A rule with nothing to apply to is *not applicable*: it produces no finding and cannot fail the file. Not applicable is not a waiver (F5): nothing inside a script can switch a rule off. Rules that require an element to be present apply to every file of the kind they cover, so a missing element fails. For a file that cannot be parsed, the rules that need a syntax tree have nothing to apply to, and rules that work on raw text still run.

**Optional trail.** When the caller asks for it, the checker also writes a trail. The trail holds one record for every rule on every file, in a fixed order. Each record says whether the rule applied and was clean, applied and found faults (how many and where), or did not apply and why (outside the file's tier, the file does not parse, or nothing to check). It also records the lineage of the result: the Secure Hash Algorithm 256 (SHA-256) and size of each input file, a hash of the rule catalogue, the checker, standard, constitution and parser versions, the thresholds, and a hash of the verdict. The trail is a rendering of the same verdict, so it cannot disagree with it. The checker writes the trail only after a complete run: a run that ends in an internal error or a usage error writes none. It never changes the verdict or the exit code, except that a trail that cannot be written is a usage error. Without the request the checker writes nothing.

Header carries: checker name, checker version, constitution version, input list. Wording of overall result: "conforms to standard X, version Y", never "this script is good".

## 12. Standard, configuration, versioning and failure resolution

- **Rules live in the program.** Configuration is thin: it may tune numeric thresholds only, such as maximum line or function length. It can never enable or disable a rule, change structure or redefine what is acceptable. The exact list of tunable parameters is defined with the rules.
- **Tool version and standard version are one thing.** A verdict citing a version fully defines the law applied.
- **Upgrading is deliberate.** A repo pins a version and moves it on purpose. Old scripts stay valid against the version they were checked with until upgrade.
- **Releases are amendments.** Golden tests gate each release. A changelog lists exactly which results changed and why.
- **A failure is a question to the whole system.** It is resolved by one of:
  1. Fix the code.
  2. Adjust the thin configuration.
  3. Upgrade the tool (false positive, crude rule, missing distinction).
- Each resolution is recorded with a reason tied to the failure that prompted it.
- If the same rule keeps being configured around, that is evidence the rule is wrong.

## 13. Bash checker (first release)

### Scope
Shape of the code only: constructs used or banned, structure and layout, naming, quoting, error-handling patterns.

### Two profiles
- **File profile:** construct rules plus whole-script structure.
- **Fragment profile:** construct rules only, for shell embedded elsewhere. It stays defined in the rule catalogue; the Dockerfile checker does not use it (Dockerfile decision 002).

### Whole-script structure (house structure)
One canonical structure for executable scripts. Candidate elements, to be finalised: header, declared script kind, strict mode before any command, constants, functions, a single entry point that runs last, defined placement for traps and cleanup, usage block.

### Rule families (to be defined)
Strict mode, quoting, error handling, banned constructs (for example `eval`), naming, layout, structure.

## 14. Dockerfile, Compose, Python, Markdown and Java checker specifics

### Dockerfile

- Shell inside `RUN` is in scope. The Dockerfile standard's own **simple-shell rules** judge it: a short chain of commands, no branches, loops, here-documents, `eval`, `sudo` or `cd`, no pipe into a shell, and a pipe only under `pipefail`. Shell that is more than simple is a standalone script, checked by the Bash checker on its own.
- The Dockerfile standard is about pinned base images, ordered layers (dependencies before sources), a non-root user, exec-form commands and secrets kept out of the image.
- Each `RUN` starts a fresh shell. A strict-mode declaration per stage is not required; `pipefail` is required through a `SHELL` instruction only where a `RUN` has a pipe (RUN-009).
- The shell is judged only when it is `/bin/sh` or bash; a `SHELL` that names another shell is not judged. There is no separate Portable Operating System Interface (POSIX) rule set.
- Dockerfile-specific hazards: shell form vs exec form, custom `SHELL`, `&&` chains across continuations, heredocs, variable expansion at two layers.
- **Design intent:** the simple-shell rules deliberately make long inline shell expensive, pushing logic into standalone checked bash scripts. This is welcome as it improves readability and simplicity.
- **Comfort requirement:** simple, common `RUN` lines (for example a pinned install with cleanup) must pass without ceremony.

### Compose

- A Compose file is one document in YAML Ain't Markup Language (YAML), describing one project.
- **Banned:** anchors and aliases, merge keys, and multi-document files. Every service is read where it is spelled out, and the checker never resolves references. The cost is repetition, for example the same healthcheck or logging block written in each service.
- Order does not matter to Docker, so the house structure is a canonical layout imposed for consistency.
- Consistency with the Dockerfile that a `build:` key points to is out of scope for v1.

### Python

- **Baseline.** The checker runs on Python 3.12 or later and judges Python 3.12 source. Its output is identical on Python 3.12, 3.13 and 3.14. A file that uses syntax newer than 3.12 fails under its own rule on every interpreter, so a newer interpreter never gives a different verdict.
- **Parser.** The checker parses with the standard library only (`ast` and `tokenize`). It never imports, runs or evaluates the file. The one value it reads out of a file's text is a literal regular expression, which it compiles to judge its validity (the pattern is data, not code).
- **Profiles.** A file declares its own profile on its first line, or its second after a shebang: `# python-kind: script`, `library` or `test` (F7). The checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every profile are judged on it.
- **Suppression comments are banned.** A comment that silences another tool (`noqa`, `type: ignore`, `pragma: no cover`) fails under its own rule (F5).
- **The checker meets its own standard.** The checker is written in Python, so AC14 applies to it.
- **The standard is the Python standard** in `python/docs/python-standard.md`. It judges how the code is written, not whether it works, and it leaves layout to a formatter set to a line length of 79.

### Markdown

- **Files judged.** Every Markdown file with the suffix `.md`, including issue and pull-request templates and a `LICENSE.md`. Files of other types are not covered. The caller chooses the files, and the checker never reads a file's name to decide whether a rule applies.
- **Baseline.** The checker runs on Python 3.12 or later and judges CommonMark 0.31.2, narrowed to ATX headings, fences made with backticks, no raw HTML, no link reference definitions and no GFM tables. Each banned construct fails under its own rule.
- **Parser.** The checker has its own parser for CommonMark, using the standard library only, and never renders, runs or opens anything the file refers to. No rule depends on the interpreter's Unicode data, so the output is identical on every supported interpreter.
- **One kind of file.** A Markdown file declares no kind, and every rule runs on every file. F7 does not apply, because there is nothing to declare: Markdown's only comment syntax is HTML, which the dialect bans.
- **Suppression comments are banned.** HTML, comments included, fails under its own rule, which also bans an inline waiver written as a comment (F5).
- **The standard is the Markdown standard** in `markdown/docs/markdown-standard.md`. It judges how the file is written, not whether what it says is true.

### Java

- **Files judged.** Every Java source file with the suffix `.java` that the caller names, read as one ordinary compilation unit. A `module-info.java` file fails the parse rule and is out of scope. Two rules compare the file's name and folder with what the file declares (STRUCT-008 and STRUCT-009), and a `package-info.java` file is exempt from the two rules about its top-level type. Apart from these, the checker never reads a file's name to decide whether a rule applies.
- **Baseline.** The checker runs on Python 3.12 or later and judges Java 21 source without preview features. Source written for a later release is accepted where it uses no syntax newer than Java 21. A file that uses newer or preview syntax fails under its own rule on every interpreter, so no interpreter gives a different verdict. Judging the newer syntax would be a tool release.
- **Parser.** The checker has its own lexer and parser for Java, using the standard library only. It reads one file at a time and never compiles, runs, loads or evaluates it. It reads no class path, follows no import, opens no other file, and needs no Java installation. No rule depends on the interpreter's Unicode data, so the output is identical on every supported interpreter.
- **Kinds.** A file declares its own kind on its first line: `// java-kind: application`, `library` or `test` (F7). The checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every kind are judged on it.
- **Suppression is banned.** A comment that silences another tool (`NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `noinspection`, a formatter-off comment) fails under its own rule, and so does an annotation that silences the compiler or an analyser (`@SuppressWarnings`, `@SuppressFBWarnings`) (F5).
- **The checker is outside its own standard.** The checker is written in Python, so the Java standard does not apply to it (AC14).
- **The standard is the Java standard** in `java/docs/java-standard.md`. It judges how the code is written, not whether it compiles or works. It leaves indentation, blank lines, spacing and wrapping to a formatter (google-java-format, at its default column limit of 100).

## 15. Delivery

- A standalone local binary per flavour (section 8, Terms); works from terminal, hook or CI with no Claude involved.
- Optional **Claude plugin**: thin wrapper that runs the binary after relevant files are written or edited and feeds the verdict back to the agent. The plugin carries no opinions of its own.
- Checksum-pinned binaries so "same tool" is verifiable.

## 16. Acceptance criteria

The first release (Bash) is accepted when all of the following hold. Each criterion is testable.

### Determinism
- AC1. Running the same binary on the same input and configuration produces byte-identical output. The run is repeated on at least two operating systems, on every supported interpreter version and with files supplied in different orders.
- AC2. Output is unchanged when run under different locales, working directories (for the same declared root), environment variables, hostnames and times of day.
- AC3. The binary makes no network calls and opens no files outside its declared inputs. When the caller asks for a trail, the one file the caller names for it is the only file the binary ever writes. Verified by running it with network access blocked and with file access traced.
- AC4. The checker handles files with different line endings or encodings by a documented, tested rule, not by accident.

### Standard and rules
- AC5. Every rule has an ID, a principle link and a rationale compiled into the binary, together with fix advice where a fix applies. The binary can list them.
- AC6. Every rule has at least one passing and one failing golden case.
- AC7. Both construct-level and whole-script structure rules are enforced, and a script that omits a required structural element fails with the correct rule.
- AC8. There is no way to suppress a rule from inside a script, and configuration cannot disable a rule or lower its severity.

### Verdict
- AC9. Every finding contains rule ID, principle, location, reason, how to fix (where a fix applies) and result, in a documented machine-readable format and a human-readable rendering of the same findings.
- AC10. Every verdict states checker version and constitution version.
- AC11. Overall result wording says "conforms to standard X, version Y" and makes no claim about correctness.
- AC22. The optional trail has one record for every rule on every file, and it agrees with the verdict. It holds nothing that varies between machines or runs, and it never changes the verdict. Without the request the checker writes no file.

### Safety of the tool
- AC12. The checker never executes, sources or evaluates input. Verified with inputs that would have side effects if run.

### Comfort and quality
- AC13. A comfort corpus of everyday compliant scripts passes in full.
- AC14. The checker passes its own standard where the standard applies to its implementation language (dogfooding), or this is recorded as not applicable. It applies to the Python checker. It does not apply to the Markdown checker or the Java checker, which are written in Python, outside the Markdown and Java standards.

### Delivery
- AC15. The binary runs on a clean target machine that has only a supported interpreter installed (Python 3.9 or later for the Bash checker), with no package installation, network access or other runtime.
- AC16. The plugin runs the binary after a script is written or edited, returns the verdict to the agent, and adds no rules of its own. Replacing the plugin with a plain pre-commit hook yields identical verdicts.
- AC17. The distributed binary (section 8, Terms) carries a checksum that a user can verify.

### Release discipline
- AC18. A release that changes any golden result is blocked unless the changelog lists the change and the reason.

### Python and Java checkers (when built)
- AC23. A file declares its own profile (Python) or kind (Java), and the checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every profile or kind are judged on it.
- AC24. A file that uses syntax newer than the baseline fails under the same rule, with the same result, on every supported interpreter version.

### Dockerfile checker (when built)
- AC19. A `RUN` beyond the simple limits is reported by the Dockerfile standard's rules, and the fix says to move it to a script. The call to a script is judged (an absolute path, no `sh -c` wrapper); the contents of a script never are.
- AC20. Not applicable to the Dockerfile checker: version 1 judges no code embedded in another format, so it reports no nested location.
- AC21. A comfort corpus of everyday Dockerfiles passes, including a simple pinned install with cleanup.

## 17. Success measure

The outcome is simple: **every in-scope file receives a yes or no** against the house standard, and the same file, standard and checker version always give the same answer. Success is every file in scope conforming. A failure is resolved by fixing the code, adjusting thin configuration or upgrading the tool (section 12).

There is no baseline, trend tracking, target-setting or reporting. The benefits in section 4 (local control, reduced frontier-model load, portability) are the rationale for building the product, not measures it tracks.

### Product integrity checks

These show that the checker itself meets its requirements. Section 16 covers them through its acceptance criteria.

| Check | How verified | Required |
| --- | --- | --- |
| Determinism violations | Cross-machine, cross-run golden comparison in CI | Zero |
| Network or out-of-scope file access by the checker | Traced test runs | Zero |
| Unexplained findings (no rule ID, principle or reason) | Automated check on every release | Zero |
| Comfort corpus pass rate | Corpus run on every release | 100% |
| Releases that change a golden result without a changelog entry | Release gate | Zero |

## 18. Decisions taken

| Decision | Detail |
| --- | --- |
| Two verdict results only | Pass or fail. No "cannot determine". Unparseable input fails under its own rule. Nothing is executed, so nothing is unknowable. |
| Closed world for referenced files | Sourced or included files are not followed. The way a `source` statement is written can still be a rule. |
| Compose `build:` references | Out of scope for v1. Each checker sees only the files it is given. |
| Dockerfile verdict | Its own checker version only; there is no embedded rule library. |
| Configuration boundary | Numeric thresholds only. Never enables, disables or reshapes rules or structure. Parameter list defined with the rules. |
| Verdict storage | Not a product concern. Verdicts are plain files; the caller decides where they live and for how long. The optional trail (decision 017) is the one file the checker writes, and only the one the caller names. |
| Strict mode in Dockerfiles | `pipefail` is required, through a `SHELL` instruction, where a `RUN` has a pipe; no other strict-mode declaration is required. Replaces one `SHELL` with strict flags per build stage. |
| Shell in Dockerfiles | Simple shell only, judged by the Dockerfile standard; anything more is a script checked by the Bash checker. No shared library and no fragment profile. Replaces "Bash is required". |
| YAML hazards in Compose | Anchors and aliases, merge keys and multi-document files are all banned. Simple over clever; every service is read where it is spelled out. |
| Constitution versioning | The constitution has its own incrementing integer version, stamped in every verdict beside the binary version. Binaries may lag. |
| Success measure | A yes or no per file. No baseline, trend tracking, targets, report step or review cadence. |
| Python checker | Needs Python 3.12 or later and judges Python 3.12 source (decision 006). A file declares its own profile with `# python-kind:` (F7), and the checker never infers it. Replaces the caller naming a profile. |
| Python checker and its own standard | AC14 applies to the Python checker. The three older checkers stay on Python 3.9 and outside the Python standard. |
| Markdown checker | A sixth flavour, for `.md` files. It needs Python 3.12 or later, judges CommonMark 0.31.2 narrowed, has one kind of file (F7 does not apply) and does not apply AC14 (decision 009). |
| Java checker | A flavour for `.java` files, already named in the product structure. It needs Python 3.12 or later, judges Java 21 source without preview features, takes its kind from a `// java-kind:` comment on the first line (F7) and does not apply AC14 (decision 010). |
| Runtime on the target machine | A supported interpreter is accepted (decision 008, 2026-11-10). The Bash checker needs Python 3.9 or later and nothing else. Supersedes the earlier "no runtime on the target" position. |

## 19. Open questions

1. **Implementation language per flavour.** For the Bash checker, Python with the standard library only is accepted (decision 008). Other flavours are still open and each states its runtime.
2. **Shell reset per build stage.** Resolved on 29 November 2026 by a real build (Docker 29.9.2). A `SHELL` does not carry across a `FROM` of another image: a stage that starts from a fresh image runs its commands under `/bin/sh -c`, and its image config has no `Shell`. A stage built `FROM` an earlier stage inherits that stage's `SHELL`. This is what the Dockerfile checker models (`effective_shell`); the record is in `docker/docs/design/dockerfile-checker-docker-cross-check.md`.
