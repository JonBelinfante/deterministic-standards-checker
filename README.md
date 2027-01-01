# Deterministic standards checker

<!-- toc -->

- [Why it exists](#why-it-exists)
- [Where the idea came from](#where-the-idea-came-from)
- [What it is](#what-it-is)
- [What problems it solves](#what-problems-it-solves)
- [The foundation: the constitution](#the-foundation-the-constitution)
- [What it must do: the requirements](#what-it-must-do-the-requirements)
- [The flavours](#the-flavours)
- [Try it](#try-it)
- [What it enforces](#what-it-enforces)
- [How it is built](#how-it-is-built)
- [Is it safe to run?](#is-it-safe-to-run)
- [How well it is tested](#how-well-it-is-tested)
- [Releases and plugins](#releases-and-plugins)
- [Questions, feedback and contributions](#questions-feedback-and-contributions)
- [Authorship and citation](#authorship-and-citation)
- [Licence](#licence)
- [Where things are](#where-things-are)
- [Where to read next](#where-to-read-next)

<!-- tocstop -->

A local checker that tells you whether code is **written to a house standard**. It answers pass or fail. It names the rule behind every failure and says how to fix it. It never runs the code, and it never judges whether the code works.

## Why it exists

Code now arrives from people and from Artificial Intelligence (AI) agents, in volume. Three weak methods still decide whether it meets your standard.

- **Convention and review.** The standard lives in a document and in people's heads. One reviewer accepts the code and another rejects it. Reviewers spend their attention on style instead of design.
- **Linters.** Each linter has its own vocabulary and defaults. None is organised around principles you chose. A failure says what was flagged, not why it matters to you, so a team ends up with several unrelated rule sets.
- **Asking a language model.** The answer changes on a second run. It depends on a remote service and sends your source off the machine. It also spends expensive model capacity on checks that are mechanical.

What is missing is one authority for the question "is this written to our standard?". That authority must give the **same answer every time**. It must run anywhere without a network, and it must explain every failure by a principle. An agent must be able to use it in its own edit loop, as readily as a person can. This project is that authority.

## Where the idea came from

The project began when Jon Belinfante reviewed shell scripts and Docker Compose files that an AI agent had written. They worked, but he was not satisfied with how they were put together. The structure, the layout and the habits all fell short.

On reflection, the fault was not only the agent's. Nobody had ever defined what **good** looks like for an automatically written shell script or Dockerfile. If the definition is not written down, nobody can expect an agent or a junior engineer to know it.

A second frustration followed. Reaching "good" by asking the model again and again burned tokens. The result was also not repeatable, because the same request gave a different answer, and a different idea of good, on the next run.

The tool therefore has two jobs, and both use the same rules.

- **A guide to writing.** The standard, with the reason behind every rule and the way to comply, is a skill. An agent or a person reads it before writing.
- **A deterministic check.** A program runs the same rules and gives the same pass or fail every time. "Good" stops being an opinion, and it stops costing tokens to find.

The last realisation was that this is a pattern, not a one-off. Writing a script, a Compose file or a Dockerfile to a standard follows a family of rules. Each rule is kept with an explanation of **why it is there** and **how to comply**. The result can then be reused, with the same constitution, the same verdict format and the same shape of checker for each new language. That is why there are six flavours today (Bash, Docker Compose, Dockerfile, Python, Markdown and Java). Five are released and Java is built and awaiting release.

## What it is

Each language gets one local program, called a "flavour". A flavour is one file with one checksum. It needs only Python 3.9 or later (3.12 or later for the Python, Markdown and Java flavours), with no packages, no network and no account.

The same rules, files and version give byte-identical output on any machine, today and next year. The verdict contains no model. The only clock is a limit of 5 seconds per file. That limit stops the run with an error and never changes a verdict.

The checker is safe to use in a pre-commit hook, in continuous integration (CI), or inside an agent's own loop. In each place, "is this compliant?" has one answer.

Six flavours are built, tested and released: **Bash** at version 1.2.0, **Docker Compose** and **Dockerfile** at version 1.1.0, **Python** at version 1.1.0, **Markdown** at version 0.4.0 and **Java** at version 0.2.0. Each flavour is independent. It has its own standard, rules, checker file, tests and release tags. All six share one constitution and one verdict format. **Java** (checker 0.2.0, Java standard version 2, 135 rules in 21 families) was released on 31 December 2026 as `java-v0.2.0` (first released on 30 December 2026 as `java-v0.1.0`), with its Claude plugin.

**What it is not.** It will not tell you whether code is correct, secure or fit for purpose. It checks only that code is written the way your standard says. It has no inline waivers and no per-project dialects. It is not for teams who want case-by-case exceptions.

## What problems it solves

| Concern | What changes |
| --- | --- |
| **Review time** | Mechanical conformance is settled before a human looks. Reviewers spend their time on design. |
| **AI-generated code** | An agent runs the checker in its own loop and iterates to zero failures. It never declares its own work compliant. |
| **Model cost** | Style checks stop consuming frontier-model capacity. A small local model can write code, gated by the checker. The model's size and origin then stop being a question of trust. |
| **Confidential code** | Nothing leaves the machine. There is no account, interface, quota or uptime to depend on. |
| **Audit and drift** | A pinned, checksum-verified file gives the same verdict for the same version. A remote model can change without notice. |
| **Onboarding** | The standard is explicit, versioned and explained. Every rule has a reason and a fix, so there is less tribal knowledge to absorb. |
| **Lock-in** | The checker does not depend on Claude or on any vendor. A plugin is a thin wrapper, so changing the agent or the model does not move the standard. |

The Product Requirements Document (PRD) has the full use cases in [section 5](docs/prd-deterministic-standards-checker.md). Four examples follow.

- An agent writes a script and the plugin runs the checker. Three failures come back, each with a rule, a principle and a reason. The agent fixes them and runs the check again until the verdict is clean.
- A pre-commit hook blocks a commit and gives a readable reason. It gives the same result on every colleague's machine.
- A Dockerfile has a long chained `RUN` instruction, and the checker fails it. The developer moves the logic into a script. The Bash checker holds that script to the full standard, and the Dockerfile keeps a one-line `RUN`.
- A rule keeps failing a legitimate pattern. The team fixes the rule, not the code. The changelog of the new release records which results changed and why.

## The foundation: the constitution

The [constitution](docs/deterministic-standards-constitution.md) is a short document of eight principles. Every rule in every standard traces to one or more of them. It applies to every language, and it describes **how code is written**, not what the code does when run. Jon Belinfante approved version 1 on 6 November 2026. The version is a plain integer, and any change to a principle makes version 2. Every verdict names the constitution version it was judged against.

**Why it is there.**

- **A rule needs a reason beyond taste.** Without a shared foundation, each rule is one person's preference, and a standard grows by argument. With it, a rule must name the principle it serves and say why, in plain words, so a failure explains itself and a rule that cannot justify itself is not admitted.
- **The flavours stay consistent.** Bash, Compose, Dockerfile, Python, Markdown and Java files are different things. The same eight principles sit under all six, so a new flavour inherits the foundation and does not start again. A finding in one flavour reads like a finding in another.
- **It limits what a standard can ask.** Each principle is about how code is written, so the checker can decide it from the syntax tree, without running anything or guessing at intent. This keeps the rules few, explainable and the same on every run.
- **It makes a change visible.** The principles are the part that rarely moves. A rule that proves wrong is fixed in a new release of its flavour. A principle changes only as a new version of the constitution.

| | Principle | In short |
| --- | --- | --- |
| P1 | Fail predictably | Stop loudly and early. Never carry on in an unknown state. |
| P2 | Explicit over implicit | Declare kinds, scope, quoting and intent. Do not lean on defaults. |
| P3 | Readable by the next person | A stranger can follow the code without the author. |
| P4 | Consistent across the codebase | There is one way to write each thing, so a deviation is visible. |
| P5 | Simple over clever | Use the plain construct that a newcomer recognises. |
| P6 | Local and self-contained | Do not fetch and run unseen code, and keep no hidden dependencies. |
| P7 | Separate configuration from code | Environment detail and secrets live outside the code. The code imports them at one declared point. |
| P8 | Observable: every run leaves a trail | Someone who was not there can tell what happened, where and why. |

A rule enters the standard only when it meets five tests. It cites its principle. It states **why** in plain words, and it says **how to fix** the failure in a form that itself complies. It can be decided from the syntax tree, with no execution and no guessing at intent. An everyday script can meet it without contortion. A rule that cannot justify itself is not admitted.

## What it must do: the requirements

The [requirements](docs/prd-deterministic-standards-checker.md) (PRD, version 1.9) and the [product brief](docs/product-brief.md) fix what every flavour guarantees. These are constraints, not aims. Automated tests back most of them. A few are kept by discipline, such as the changelog entry for every changed golden result.

- **Deterministic.** The same rules, files and version give byte-identical output. The verdict reads no environment, locale, hostname, network or clock. Ordering is stable, and paths are relative to a declared root.
- **Pass or fail only.** There is no warning tier and no "cannot determine". A file that cannot be parsed fails under its own rule.
- **Rules live in the program.** Each rule's identifier (ID), principle, reason and fix are compiled in. Settings can never switch a rule on or off. Nothing inside a file can waive a rule.
- **Parse, do not search for text patterns.** A parser builds a syntax tree, and each rule reads the tree.
- **Never executes the input.** The checker runs, sources, follows and fetches nothing. It reads only the named files.
- **One verdict contract across flavours.** The verdict gives the rule ID, the principle, the location, a plain reason and pass or fail. A header names the checker and its version, the constitution version and the input list. The wording is "conforms to standard X, version Y", never "this code is good". One pipeline step or plugin can therefore drive every flavour.
- **One file to ship.** The checker is one file with a verifiable checksum. It needs only a supported interpreter.
- **The standard improves from failure.** A wrong rule is fixed in a new tool release, never by a setting. Every changed golden result needs a changelog entry that says why.

Some things are out of scope by design. The checker does not judge correctness, behaviour or intent. It uses no model-based or probabilistic decision. It makes no cross-file checks.

## The flavours

| | Bash | Docker Compose | Dockerfile | Python | Markdown | Java |
| --- | --- | --- | --- | --- | --- | --- |
| Judges | Bash scripts (`.sh`). | Compose files (`compose.yaml`, `docker-compose.yml` and overrides). | Dockerfiles for Linux images. | Python files (`.py`) written for Python 3.12. | Markdown files (`.md`). | Java 21 files (`.java`), without preview features. |
| Folder | [bash/](bash/README.md) | [docker-compose/](docker-compose/README.md) | [docker/](docker/README.md) | [python/](python/README.md) | [markdown/](markdown/README.md) | [java/](java/README.md) |
| Standard | [Bash standard](bash/docs/bash-standard.md): 177 rules in 30 families | [Compose standard](docker-compose/docs/compose-standard.md): 43 rules in 9 families | [Dockerfile standard](docker/docs/dockerfile-standard.md): 52 rules in fifteen families | [Python standard](python/docs/python-standard.md): 189 Python rules in 23 rule families | [Markdown standard](markdown/docs/markdown-standard.md): 20 rules in 4 families | [Java standard](java/docs/java-standard.md): 135 rules in 21 families |
| Latest release | `v1.2.0` (Bash standard version 9) | `compose-v1.1.0` (Compose standard version 1) | `dockerfile-v1.1.0` (Dockerfile standard version 1) | `python-v1.1.0` (Python standard version 2) | `markdown-v0.4.0` (Markdown standard version 9) | `java-v0.2.0` (Java standard version 2) |
| Checker file | `bashcheck.pyz` | `composecheck.pyz` | `dockerfilecheck.pyz` | `pythoncheck.pyz` | `markdowncheck.pyz` | `javacheck.pyz` |
| Claude plugin | `bash-standard` | `compose-standard` | `dockerfile-standard` | `python-standard` | `markdown-standard` | `java-standard` |
| Tests | 1,625; 1,355 clauses, each with a passing and a failing sample; 100 per cent line and branch coverage | 450; 219 clauses, each with a passing and a failing sample; 100 per cent line and branch coverage | 482; 223 clauses, each with a passing and a failing sample; 100 per cent line and branch coverage | 1,208; 2,242 Python clauses, each with a passing and a failing sample; 100 per cent line and branch coverage | 1,508; 309 clauses, each with a passing and a failing sample; 100 per cent line and branch coverage; compared with the cmark reference parser on 1,087 examples | 3,938; every clause of 135 rules with a passing and a failing sample; 100 per cent line and branch coverage |
| Settings | Eleven numeric limits, such as line length, and nothing else. | None. | None. | None. | None. | Three numeric limits: file lines, class methods and class fields. |

## Try it

You need Python 3.9 or later (3.12 or later for the Python, Markdown and Java checkers) and nothing else. The checkers use only the standard library.

**Bash**, from `bash/`:

```bash
python3 -m bashcheck check --root testdata/comfort testdata/comfort/hello.sh
```

```text
bash-check 1.2.0 | Bash standard version 9 | constitution version 1 | rules checked 177 of 177

hello.sh conforms to the Bash standard, version 9.
```

**Docker Compose**, from `docker-compose/`:

```bash
python3 -m composecheck check --root testdata/comfort --env-file .env.example small.yaml
```

```text
small.yaml: conforms to the Compose standard, version 1
composecheck 1.1.0; constitution 1; 43 of 43 rules checked
```

**Dockerfile**, from `docker/`:

```bash
python3 -m dockerfilecheck check --root testdata/comfort small.Dockerfile
```

```text
small.Dockerfile: conforms to the Dockerfile standard, version 1
dockerfilecheck 1.1.0; constitution 1; 52 of 52 rules checked
```

**Markdown**, from `markdown/`, with Python 3.12 or later:

```bash
python3.12 -m markdowncheck check --root testdata/comfort count-lines.md
```

```text
count-lines.md: conforms to the Markdown standard, version 9
markdowncheck 0.4.0; constitution 1; 20 of 20 rules checked
```

**Java**, from `java/`, with Python 3.12 or later:

```bash
python3.12 -m javacheck check --root testdata/comfort com/example/comfort/Currency.java
```

```text
com/example/comfort/Currency.java (library): conforms to the Java standard, version 1
javacheck 0.2.0; constitution 1; 135 of 135 rules checked
thresholds: max_class_fields 10, max_class_methods 15, max_file_lines 500
```

**Python**, from `python/`, with Python 3.12 or later:

```bash
python3 -m pythoncheck check --root testdata/comfort inventory.py
```

```text
inventory.py: conforms to the Python standard, version 2
```

A file that does not conform gets one entry per finding. Each entry has the line and column, the rule, the principle, the reason and the fix. The example below is from Bash. The Compose, Dockerfile, Python, Markdown and Java output have the same shape.

```text
f.sh:3:6  BSH-QUO-001  (P2 Explicit over implicit)
  Found: this expansion is not in double quotes, so the shell splits it on spaces and expands patterns in it
  Why: Unquoted values are split on spaces and expanded as file patterns. A filename with a space becomes two arguments, and an empty value disappears. With untrusted input it is also an injection route.
  Fix: Wrap the expansion in double quotes: `"${name}"`.
```

All the checkers use the same exit codes.

- `0`: every file conforms.
- `1`: at least one file does not conform.
- `2`: a usage or input error.
- `3`: the checker did not run, because of an internal fault or the time limit. There is no verdict.

The option `--format json` gives the same verdict in a machine-readable form (JavaScript Object Notation, JSON). The commands `rules` and `explain RULE-ID` list and describe the rules.

## Fixing Python findings

The checker only judges. For Python, the repository also holds tools that make the mechanical fixes, such as adding the profile line, making imports absolute, renaming one-letter names, moving static methods and laying out docstrings. [python/tools/fixer/README.md](python/tools/fixer/README.md) is the reference for which tool to run for which finding, in what order, and what each one refuses to change. They are used from a clone of this repository. They are not part of the checker file or the plugin. The Markdown plugin has its own fixer, `fix.py`, which makes the mechanical Markdown fixes (line endings, trailing white space, bullets, unnamed fences, bare URLs and one-line setext headings) and lists the rest. Bash, Compose and Dockerfile have no such tools.

## What it enforces

Every rule in the standards cites its principle (P1 to P8, above). Each flavour covers the following.

**Bash** (177 rules, 30 families). The rules cover safe, readable scripts. They address quoting, error handling, logging and a traceable run log. They also address configuration kept out of code, security, banned constructs, control flow, functions and their names, layout and whitespace, and portability to Bash 5.0. The standard's own runtime library has rules for its imports. The [Bash standard](bash/docs/bash-standard.md) holds a complete reference script, the dictionary of rule families, and every rule with its reason and its fix.

**Docker Compose** (43 rules, 9 families). The rules cover predictable, secure Compose files. They address structure and a fixed key order (STRUCT, LAYOUT), services and their dependencies (SERVICE), and networks, volumes, secrets and configs (NETWORK, VOLUME, SECRET, CONFIG). They also address reverse-DNS labels and meaningful names (NAMING), and environment values written as `${VAR}` references with ports checked against the env file (ENV). Secrets management is the priority. A sensitive variable points at a file under `/run/secrets/` that the service mounts. No secret goes in a build argument, a command line or a label. The [Compose standard](docker-compose/docs/compose-standard.md) has a one-page "what every file must do", worked examples, and every rule with its reason and its fix.

**Dockerfile** (52 rules, fifteen families). The rules cover reproducible, small, non-root images that carry no secret. They address structure and a readable file (STRUCT), pinned base images (BASE), stages (STAGE), a non-root user (USER) and exec-form commands (CMD). They also address package installs (PKG), `COPY` over `ADD` (COPY), layer order for the build cache (LAYER), simple shell in `RUN` (RUN) and secrets (SEC). The remaining families cover health checks, labels, environment, file modes, working directory and ports. Secrets management is the priority here too, and a finding never prints a value back. A `RUN` instruction holds only simple shell, with at most five commands and no branches or loops. Anything more is a script outside the Dockerfile, and the Bash checker checks it. Version 1 judges Linux images. The [Dockerfile standard](docker/docs/dockerfile-standard.md) has a one-page "what every Dockerfile must do", worked examples, and every rule with its reason and its fix.

**Python** (189 Python rules, 23 rule families). The rules cover plain, safe, readable Python 3.12. They address parsing and a fixed file structure with a declared profile of script, library or test (STRUCT, HDR), layout and comments (LAY, CMT), names and imports (NAME, IMP), annotations and docstrings (TYPE, DOC), and short, simple functions and small classes (FUNC, CLS, DATA). They also address plain control flow and idioms (FLOW, IDIOM, NUM, PERF), precise exceptions and logging (ERR, LOG), no code or names built at run time (DYN, SCOPE), regular expressions that compile (RE), files and processes opened safely (IO), and the known hazardous calls and secrets in source (SEC). A test file has its own rule (TEST). The [Python standard](python/docs/python-standard.md) has a one-page "what every Python file must do", worked examples, and every rule with its reason and its fix.

**Markdown** (20 rules, 4 families). The rules cover plain, portable Markdown files. They address headings (HEAD), body text (BODY), the file as a whole (FILE) and constructs that different Markdown dialects read differently (DIALECT).

**Java** (135 rules, 21 families). The rules cover plain, safe, readable Java 21 without preview features. A file declares its kind, application, library or test, on its first line. They address structure, layout, naming, imports, types, methods, control flow, modern idioms, lambdas, classes, exceptions, immutability, null and `Optional`, legacy and risky APIs, concurrency, documentation, comments, annotations, security and tests. The standard is [java/docs/java-standard.md](java/docs/java-standard.md), and three numbers can be tuned: `max_file_lines`, `max_class_methods` and `max_class_fields`.

## How it is built

All flavours share the following design.

- **Parse, do not search for text patterns.** A parser turns the input into a syntax tree. Each rule is a small class that reads the tree.
- **Rules live in the program.** Each rule's ID, principle, reason and fix are compiled in. Settings can never switch a rule on or off, and an input cannot waive a rule.
- **Pass or fail only.** There is no warning level. A file that cannot be parsed fails under its own rule.
- **Never executes the input.** The checker runs, sources, follows and fetches nothing. It uses no network and reads only the named files.
- **Safe on hostile input.** A file past a stated limit, such as Bash nesting deeper than 64 levels, fails under its own rule. A file that takes more than 5 seconds to check stops the run with an error and no verdict.
- **One file to ship.** The command `make py-build` produces the checker and its checksum, using the Secure Hash Algorithm 256-bit (SHA-256). The build is reproducible, so the same source gives the same bytes on macOS and Linux. A clean CI runner rebuilds each release and compares the checksum.

Each flavour adds its own parts.

- **Bash.** It has a Bash parser. Settings tune eleven numeric limits only. Fixed word lists judge a function name, not a language model. The option `--trail FILE` writes a record of every rule execution, with the hash of each input, for audit.
- **Dockerfile.** It has its own instruction parser. The parser reads continuations, parser directives, here-documents, and exec and shell form. A small tokeniser handles the shell in `RUN`. It splits and recognises words but never expands or runs them. The file itself shows the target, Linux or Windows. A Windows file is reported as unsupported, not as wrong. No setting exists at all.
- **Docker Compose.** It has its own parser for the YAML data format (YAML Ain't Markup Language). A Compose Specification schema is pinned by commit and checksum. It is built into the checker with its own validator (STRUCT-002), so Docker is not needed. Anchors, aliases and merge keys are reported, never resolved. Each file declares on line 1 whether it is a complete file or a component. Each file is judged on its own, and the `.env` file beside it supplies the port rule.
- **Python.** It reads a file with the standard library's own parser and tokeniser (`ast` and `tokenize`), and never imports or runs it. A file declares its profile on its first lines (`# python-kind: script`, `library` or `test`), and the profile decides which rules apply. A file that does not parse, or that uses syntax newer than Python 3.12, fails STRUCT-001. No setting exists at all. The checker needs Python 3.12 or later, and its own code, tools and tests meet its standard.
- **Markdown.** It has its own parser for CommonMark 0.31.2 ([decision 001](markdown/docs/decisions/001-own-commonmark-parser.md)). It never renders or runs the file, and it has no Unicode data.
- **Java.** It has its own lexer and parser for Java 21 ([decision 001](java/docs/decisions/001-own-java-lexer-and-parser.md)). It never runs, compiles or loads the file, and no compiler or Java tool is ever run ([decision 007](java/docs/decisions/007-no-compiler-oracle.md)). It has no Unicode data ([decision 013](java/docs/decisions/013-no-unicode-data-escapes-and-columns.md)). The option `--trail FILE` writes a record of every rule execution for audit, as in Bash ([decision 016](java/docs/decisions/016-optional-per-rule-trail.md)).

## Is it safe to run?

The checkers are designed and tested so that running one on a file is safe, but nobody should take that on trust. What they do, and what they do not do:

- **They never run what they check.** A file is read as text and turned into a tree. Nothing is executed, sourced, built or fetched. Tests feed each checker files that would write files or open connections if they were run, and nothing happens.
- **They make no network call and start no process.** Architecture tests ban the modules that could.
- **They touch only the files you name.** The one file a checker writes is the trail file, and only if you ask for it with `--trail`.
- **They use the Python standard library only**, so there are no third-party packages to be compromised.
- **They are bounded against hostile input.** A file that takes more than 5 seconds stops the run with an error and no verdict, and a file past a stated limit, such as Bash nesting deeper than 64 levels, fails under its own rule.
- **They never print a secret back.** A planted value appears in no output.

To check a download, compare it with the `.sha256` file beside it. The builds are reproducible, so you can also rebuild from the tag and get the same bytes.

What is not claimed: there has been no independent security audit, memory use on a very large file is not tested, and the checksum is published in the same place as the file. To report a problem, see [SECURITY.md](SECURITY.md).

## How well it is tested

Every flavour has the following tests.

- Every clause of every rule text has a passing and a failing sample.
- The reference files conform to every rule.
- Tests cover determinism, line endings and encodings, and unparseable input.
- Tests cover inputs that would do damage if run, and the time and nesting limits.
- CI runs on every change.

The results for each flavour follow.

- **Bash.** There are 1,625 tests and 1,355 clauses, with 100 per cent line and branch coverage of the package. Six complete reference scripts conform to all 177 rules. They come in small, medium and large sizes, and five import the standard's `runtime.sh`. They run correctly on macOS, Debian, Alpine and Bash 5.0. CI runs the suite on Ubuntu and macOS with Python 3.9. Other Python versions and Git Bash on Windows are covered by reasoning, not by regular runs.
- **Dockerfile.** There are 482 tests and 223 clauses, with 100 per cent line and branch coverage of the package. Four reference Dockerfiles, which are the standard's examples, conform to all 52 rules. A set of 132 sample Dockerfiles behaves as recorded. The set holds good files, poor files, single-defect failures, near-misses and legacy-style files. A planted secret appears in no output. It is cross-checked with `docker buildx build --check`. Validation on real public Dockerfiles is still to do.
- **Docker Compose.** There are 450 tests and 219 clauses, with 100 per cent line and branch coverage of the package. Reference Compose files conform to all 43 rules. They are small, medium and large files, and two components. The schema validator gives the same failing paths as the official JSON Schema validator on 30 invalid files. The command `make py-release` runs the whole test pyramid as the release gate. CI does not cover other platforms and Python versions.
- **Python.** There are 1,208 tests and 2,242 Python clauses, with 100 per cent line and branch coverage of the package. Four reference files conform to all 189 Python rules. A corpus of 269 files behaves as recorded, and the checker's own code, tools and tests conform to its standard. A planted secret appears in no output. Validation on real public files is still to do.
- **Markdown.** There are 1,508 tests and 309 clauses, with 100 per cent line and branch coverage of the package (2,608 lines and 464 branches). Two reference files conform to all 20 rules, and a corpus of 58 files behaves as recorded. The checker's own parser agrees with the cmark reference parser on 1,084 of the 1,087 CommonMark examples and files compared, and the other 3 are recorded differences. It ran on 134 real public files, held back until then: it gave a verdict on every one, and no finding was a false positive on review. Every tracked Markdown file of this repository outside the test data conforms to the standard. CI runs on Ubuntu and macOS with Python 3.12, 3.13 and 3.14. A Definition of Done checks each requirement against its evidence ([Markdown](markdown/docs/definition-of-done.md)).

- **Java.** There are 3,938 tests, with 100 per cent line and branch coverage of the package. Every clause of the 135 rules has a passing and a failing sample, and six reference files conform to every rule. The checker was run on 207 real public files, held back until then, and the review of the findings was by sampling. CI runs on Ubuntu with Python 3.12, 3.13 and 3.14 and on macOS with 3.12, and compares the verdicts of every cell. The checker's own code meets the Python standard. The release workflow ran on the tags `java-v0.1.0` and `java-v0.2.0`, and each time rebuilt the checker on a clean runner with the same checksum. The plugin was installed on 31 December 2026 (version 0.2.0) and the installer's check on a reference file passed; it has not yet been used on a real editing session.

Bash, Compose, Dockerfile, Markdown and Java each have a Definition of Done ([Bash](bash/docs/definition-of-done.md), [Compose](docker-compose/docs/definition-of-done.md), [Dockerfile](docker/docs/definition-of-done.md), [Markdown](markdown/docs/definition-of-done.md), [Java](java/docs/definition-of-done.md)) that checks every requirement against its evidence. What is not tested yet, and why, is listed there and in [Repository decision 005](docs/decisions/005-version-1-0-0.md). Python has no Definition of Done yet; its [delivery plan](python/docs/design/python-checker-delivery-plan.md) records what is built and what is still to do.

## Releases and plugins

| Flavour | Latest release | Claude plugin |
| --- | --- | --- |
| Bash | `v1.2.0` (10 December 2026), on GitHub with its checksum, plugin and release pack | `bash-standard` ([decision 019](bash/docs/decisions/019-claude-plugin-built-not-committed.md)). It has two skills and an optional hook that run the checker and relay the verdict, with no rules of its own. |
| Docker Compose | `compose-v1.1.0` (7 December 2026), on GitHub with its checksum, plugin and release pack | `compose-standard` ([decision 012](docker-compose/docs/decisions/012-compose-claude-plugin.md)). It has the same shape for Compose files. |
| Dockerfile | `dockerfile-v1.1.0` (7 December 2026), on GitHub with its checksum, plugin and release pack | `dockerfile-standard` ([decision 008](docker/docs/decisions/008-claude-plugin.md)). It has the same shape for Dockerfiles. |
| Python | `python-v1.1.0` (8 December 2026), on GitHub with its checksum, plugin and release pack | `python-standard`. It has the same shape for Python files. |
| Markdown | `markdown-v0.4.0` (21 December 2026), on GitHub with its checksum, plugin and release pack | `markdown-standard`, built by `make plugin-build` in `markdown/` and installed and run live on 19 December 2026. It has the same shape for Markdown files, and a fixer for the mechanical findings. |
| Java | `java-v0.2.0` (31 December 2026), on GitHub with its checksum, plugin and release pack | `java-standard`, built by `make plugin-build` in `java/` and installed on 31 December 2026 (`python3.12 -B -m tools.plugin_install`, run in `java/`). It has the same shape for Java files, with the standard and its examples in the skill. |

The flavours release the same way, with `make bump`, `make release` and `make plugin-install`. The shared strategy is in [docs/releasing.md](docs/releasing.md). The commands are in the pages for [Bash](bash/docs/releasing.md), [Compose](docker-compose/docs/releasing.md), [Dockerfile](docker/docs/releasing.md), [Python](python/docs/releasing.md), [Markdown](markdown/docs/releasing.md) and [Java](java/docs/releasing.md). The tags differ, so no release workflow runs for another flavour's tag. Bash uses `vX.Y.Z`, Compose uses `compose-vX.Y.Z`, Dockerfile uses `dockerfile-vX.Y.Z`, Python uses `python-vX.Y.Z`, Markdown uses `markdown-vX.Y.Z`, and Java uses `java-vX.Y.Z`.

## Questions, feedback and contributions

Feedback and suggestions are welcome. For a concern about a rule, open an issue (there is a form for it) and say which rule, the case it does not fit and why. For questions, ideas and general feedback, start a [discussion](https://github.com/JonBelinfante/deterministic-standards-checker/discussions). The maintainer reads both, and a change to a rule is the maintainer's decision.

Changes are not accepted at this point. A pull request may be closed without comment. The project is under the Apache License 2.0, so anyone may clone it, fork it and change their copy. [CONTRIBUTING.md](CONTRIBUTING.md) says the same.

The history was scanned for secrets with gitleaks 8.30.1 on 29 November 2026 and no leaks were found. Four deliberately planted fake tokens in the Dockerfile sample corpus (`docker/corpus/`) are listed in [.gitleaksignore](.gitleaksignore): they are the samples that show the secret rules something to find.

## Authorship and citation

This project is designed and directed by Jon Belinfante. The idea, the principles, the requirements, the rules and every decision are his. The code is written by Claude (Anthropic) as a coding assistant, on purpose, working to that design and under his review. The git history is the record of who changed what and when, and each commit that Claude wrote carries a `Co-Authored-By` line.

To cite the project, use [CITATION.cff](CITATION.cff). GitHub shows it as "Cite this repository".

## Licence

The checkers are open source under the [Apache License 2.0](LICENSE). Anyone may use, modify and redistribute them, including commercially, under the terms of the licence. Each release carries the licence and the [NOTICE](NOTICE) file. The project does not accept outside changes; see [CONTRIBUTING.md](CONTRIBUTING.md).

Third-party material keeps its own licence. The Compose checker bundles the Compose Specification schema under the Apache License 2.0, and its notice sits beside it. [NOTICE](NOTICE) lists it.

## Where things are

| Where | What |
| --- | --- |
| [bash/](bash/README.md) | The Bash flavour: the checker, its tests, the standard, the design and the decisions. |
| [docker-compose/](docker-compose/README.md) | The Docker Compose flavour: the checker, its tests, the standard, the design and the decisions. |
| [docker/](docker/README.md) | The Dockerfile flavour: the checker, its tests, the standard, the sample corpus, the design and the decisions. |
| [python/](python/README.md) | The Python flavour: the checker, its tests, the standard, the sample corpus, the design, the delivery plan and the decisions. |
| [markdown/](markdown/README.md) | The Markdown flavour: the checker, its tests, the standard, the design, the delivery plan and the decisions. |
| [java/](java/README.md) | The Java flavour, released as `java-v0.2.0`: the checker, its tests, the standard, the sample corpus, the design, the delivery plan and the decisions. |
| [docs/](docs/) | The documents shared by every flavour: the [requirements](docs/prd-deterministic-standards-checker.md), the [constitution](docs/deterministic-standards-constitution.md), the [product brief](docs/product-brief.md) and the [proposal](docs/proposal.md). |
| [tools/](tools/README.md) and [vendor/](vendor/python_code_coverage_check/SOURCE) | The tools shared by every flavour (shipping, releasing, the complexity limit) and a pinned copy of `covtrace`, the coverage tool, which is kept in its own repository ([python_code_coverage_check](https://github.com/JonBelinfante/python_code_coverage_check)) and measures all six flavours ([Repository decision 004](docs/decisions/004-shared-coverage-tool.md)). |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Why outside changes are not accepted, and how to raise a concern about a rule. |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability privately, what counts as one, and how to verify a download. |
| [CITATION.cff](CITATION.cff) | How to cite the project. |
| [LICENSE](LICENSE) and [NOTICE](NOTICE) | The Apache License 2.0 for the checkers, and the notice of their authorship and third-party material. |
| [CLAUDE.md](CLAUDE.md) | Instructions and current state for Claude Code sessions on this repository. |

## Where to read next

| | Bash | Docker Compose | Dockerfile | Python | Markdown | Java |
| --- | --- | --- | --- | --- | --- | --- |
| To use it | [bash/README.md](bash/README.md) | [docker-compose/README.md](docker-compose/README.md) | [docker/README.md](docker/README.md) | [python/README.md](python/README.md) | [markdown/README.md](markdown/README.md) | [java/README.md](java/README.md) |
| To understand the rules | [Bash standard](bash/docs/bash-standard.md) | [Compose standard](docker-compose/docs/compose-standard.md) | [Dockerfile standard](docker/docs/dockerfile-standard.md) | [Python standard](python/docs/python-standard.md) | [Markdown standard](markdown/docs/markdown-standard.md) | [Java standard](java/docs/java-standard.md) |
| To change it | [Solution design](bash/docs/design/bash-checker-solution-design.md), [test strategy](bash/docs/design/bash-checker-test-strategy.md), and the checklist for adding a rule in [bash/README.md](bash/README.md). | [Solution design](docker-compose/docs/design/compose-checker-solution-design.md), [test strategy](docker-compose/docs/design/compose-checker-test-strategy.md) and [delivery plan](docker-compose/docs/design/compose-checker-delivery-plan.md). | [Solution design](docker/docs/design/dockerfile-checker-solution-design.md), [test strategy](docker/docs/design/dockerfile-checker-test-strategy.md) and [delivery plan](docker/docs/design/dockerfile-checker-delivery-plan.md). | [Solution design](python/docs/design/python-checker-solution-design.md), [test strategy](python/docs/design/python-checker-test-strategy.md) and the checklist for adding a rule in [python/README.md](python/README.md). | [Design and test strategy](markdown/docs/design/) | [Solution design](java/docs/design/java-checker-solution-design.md), [test strategy](java/docs/design/java-checker-test-strategy.md) and [delivery plan](java/docs/design/java-checker-delivery-plan.md) |
| To check it is done | [Definition of done](bash/docs/definition-of-done.md) | [Definition of done](docker-compose/docs/definition-of-done.md) | [Definition of done](docker/docs/definition-of-done.md) | [Delivery plan](python/docs/design/python-checker-delivery-plan.md) | [Definition of done](markdown/docs/definition-of-done.md) (signed off by Jon on 19 December 2026) | [Definition of done](java/docs/definition-of-done.md) (signed off by Jon on 29 December 2026) |
| The decisions taken | [bash/docs/decisions/](bash/docs/decisions/) | [docker-compose/docs/decisions/](docker-compose/docs/decisions/) | [docker/docs/decisions/](docker/docs/decisions/) | [python/docs/decisions/](python/docs/decisions/) | [markdown/docs/decisions/](markdown/docs/decisions/) | [java/docs/decisions/](java/docs/decisions/) |

All start from the [constitution](docs/deterministic-standards-constitution.md). To see why the project exists and what it must do, read the [product brief](docs/product-brief.md) and the [requirements](docs/prd-deterministic-standards-checker.md).
