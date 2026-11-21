# Deterministic standards checker

A local checker that tells you whether code is **written to a house standard**. It answers pass or fail, names the rule behind every failure, and says how to fix it. It never runs the code and never judges whether the code works.

The same rules, settings, files and version always give byte-identical output, on any machine. There is no model in the verdict and no network. The only clock is a 5-second limit per file, which stops the run with an error and never changes a verdict. That makes it safe to use in a pre-commit hook, in CI, or inside an AI agent's own edit loop, where "is this compliant?" has to have one answer.

Two flavours are built, tested and released: **Bash** and **Docker Compose**. Each is independent of the other, with its own standard, rules, checker file, tests and release tags, and both share one constitution and one verdict format. Dockerfile, Python and Java are planned and have not been started.

## The flavours

| | Bash | Docker Compose |
|---|---|---|
| Judges | Bash scripts (`.sh`) | Compose files (`compose.yaml`, `docker-compose.yml`, overrides) |
| Folder | [bash/](bash/README.md) | [docker-compose/](docker-compose/README.md) |
| Standard | [Bash standard](bash/docs/bash-standard.md): 170 rules in 29 families | [Compose standard](docker-compose/docs/compose-standard.md): 43 rules in 9 families |
| Latest release | `v0.8.0` (Bash standard version 8) | `compose-v0.1.1` (Compose standard version 1) |
| Checker file | `bashcheck.pyz` | `composecheck.pyz` |
| Claude plugin | `bash-standard` | `compose-standard` |
| Tests | 1,441; 1,304 clauses, each with a passing and a failing sample | 418; 219 clauses, each with a passing and a failing sample; 100 per cent line and branch coverage |
| Settings | eleven numeric limits (line length and so on), nothing else | none |

## Try it

You need Python 3.9 or later and nothing else (the checkers use only the standard library).

**Bash**, from `bash/`:

```
python3 -m bashcheck check --root testdata/comfort testdata/comfort/hello.sh
```

```
bash-check 0.8.0 | Bash standard version 8 | constitution version 1 | rules checked 170 of 170

hello.sh conforms to the Bash standard, version 8.
```

**Docker Compose**, from `docker-compose/`:

```
python3 -m composecheck check --root testdata/comfort --env-file .env.example small.yaml
```

```
small.yaml: conforms to the Compose standard, version 1
composecheck 0.1.1; constitution 1; 43 of 43 rules checked
```

A file that does not conform gets one entry per finding, with the line and column, the rule, the principle, the reason and the fix. This is Bash; the Compose output has the same shape:

```
f.sh:3:6  BSH-QUO-001  (P2 Explicit over implicit)
  Found: this expansion is not in double quotes, so the shell splits it on spaces and expands patterns in it
  Why: Unquoted values are split on spaces and expanded as file patterns. A filename with a space becomes two arguments, and an empty value disappears. With untrusted input it is also an injection route.
  Fix: Wrap the expansion in double quotes: `"${name}"`.
```

Both checkers use the same exit codes: `0` every file conforms, `1` at least one does not, `2` usage or input error, `3` the checker did not run (an internal fault or the time limit; no verdict). `--format json` gives the same verdict in a machine-readable form, and `rules` and `explain RULE-ID` list and describe the rules.

## What it enforces

Every rule in both standards traces to one or more of eight principles in the [constitution](docs/deterministic-standards-constitution.md):

| | Principle |
|---|---|
| P1 | Fail predictably |
| P2 | Explicit over implicit |
| P3 | Readable by the next person |
| P4 | Consistent across the codebase |
| P5 | Simple over clever |
| P6 | Local and self-contained |
| P7 | Separate configuration from code |
| P8 | Observable: every run leaves a trail |

**Bash** (170 rules, 29 families). Safe, readable scripts: quoting, error handling, logging and a traceable run log, configuration kept out of code, security (no secret on a command line or in a log, no unsafe temporary file), banned constructs, control flow, functions and their names, layout and whitespace, portability to Bash 5.0, and the library imports of the standard's own runtime library. The [Bash standard](bash/docs/bash-standard.md) holds a complete reference script, the dictionary of rule families, and every rule with its reason and its fix.

**Docker Compose** (43 rules, 9 families). Predictable, secure Compose files: structure and a fixed key order (STRUCT, LAYOUT), services and their dependencies (SERVICE), networks, volumes, secrets and configs defined and named properly (NETWORK, VOLUME, SECRET, CONFIG), reverse-DNS labels and meaningful names (NAMING), and environment values as `${VAR}` references with ports checked against the env file (ENV). Secrets management is the priority: a sensitive variable points at a file under `/run/secrets/` that the service mounts, and no secret goes in a build argument, a command line or a label. The [Compose standard](docker-compose/docs/compose-standard.md) has a one-page "what every file must do", worked examples, and every rule with its reason and its fix.

## How it is built

Shared by both flavours:

- **Parse, don't grep.** A parser turns the input into a syntax tree, and each rule is a small class that reads the tree.
- **Rules live in the program.** Each rule's ID, principle, reason and fix are compiled in. Settings can never switch a rule on or off, and an input cannot waive a rule.
- **Pass or fail only.** There is no warning level. A file that cannot be parsed fails under its own rule.
- **Never executes the input.** Nothing is run, sourced, followed or fetched, no network is used, and only the named files are read.
- **Safe on hostile input.** Deep nesting (more than 64 levels) fails under its own rule, and a file that takes more than 5 seconds to check stops the run with an error and no verdict.
- **One file to ship.** `make py-build` produces the checker and its SHA-256. The build is reproducible: the same source gives the same bytes on macOS and Linux, and a clean CI runner rebuilds each release and compares the checksum.

Specific to each:

- **Bash.** A Bash parser. Settings tune eleven numeric limits only. A function name is judged by fixed word lists, not by a language model. `--trail FILE` writes a record of every rule execution, with the hash of each input, for audit.
- **Docker Compose.** Its own YAML parser. A Compose Specification schema is pinned by commit and checksum and built into the checker with its own validator (STRUCT-002), so Docker is not needed. Anchors, aliases and merge keys are reported, never resolved. Each file declares on line 1 whether it is a complete file or a component. Each file is judged on its own, using the `.env` beside it for the port rule.

## How well it is tested

Both flavours: every clause of every rule text has a passing and a failing sample; the reference files conform to every rule; determinism, line endings and encodings, unparseable input, inputs that would do damage if run, and the time and nesting limits are tested; CI runs on every change.

- **Bash.** 1,441 tests and 1,304 clauses. Five complete reference scripts (small, medium and large; four import the standard's `runtime.sh`) conform to all 170 rules and run correctly on macOS, Debian, Alpine and Bash 5.0. CI runs the suite on Ubuntu and macOS with Python 3.9 and 3.13. The Python 3.9 to 3.14 matrix with an identical verdict on 1,672 sample scripts was run on 12 November, before the parser split, the limits and the trail, and has not been repeated in full. Git Bash (Windows) is covered by reasoning, not execution.
- **Docker Compose.** 418 tests and 219 clauses, with 100 per cent line and branch coverage of the package. Reference Compose files (small, medium, large, and two components) conform to all 43 rules. The schema validator was compared with the official JSON Schema validator on 30 invalid files and gives the same failing paths. `make py-release` runs the whole test pyramid as the release gate. Other platforms and Python versions are not covered by CI.

## Releases and plugins

| Flavour | Latest release | Claude plugin |
|---|---|---|
| Bash | `v0.8.0` (20 November 2026), on GitHub with its checksum, plugin and release pack | `bash-standard` ([decision 019](bash/docs/decisions/019-claude-plugin-built-not-committed.md)): two skills and an optional hook that run the checker and relay the verdict, with no rules of its own. Run live in Claude Code on 13 and 14 November 2026 |
| Docker Compose | `compose-v0.1.1` (20 November 2026), on GitHub with its checksum, plugin and release pack | `compose-standard` ([decision 012](docker-compose/docs/decisions/012-compose-claude-plugin.md)): the same shape for Compose files. Installed in Claude Code on 20 November 2026 |
| Dockerfile, Python, Java | Not started. Each will get its own folder, reusing the verdict format | |

Both flavours release the same way (`make bump`, `make release`, `make plugin-install`; [Bash](bash/docs/releasing.md), [Compose](docker-compose/docs/releasing.md)). Tags differ so neither release workflow runs for the other: Bash `vX.Y.Z`, Compose `compose-vX.Y.Z`.

## Where things are

| Where | What |
|---|---|
| [bash/](bash/README.md) | The Bash flavour: the checker, its tests, the standard, the design and the decisions |
| [docker-compose/](docker-compose/README.md) | The Docker Compose flavour: the checker, its tests, the standard, the design and the decisions |
| [docs/](docs/) | Shared by every flavour: the [requirements](docs/prd-deterministic-standards-checker.md) (PRD), the [constitution](docs/deterministic-standards-constitution.md), the [product brief](docs/product-brief.md) and the [proposal](docs/proposal.md) |
| [CLAUDE.md](CLAUDE.md) | Instructions and current state for Claude Code sessions on this repository |

## Where to read next

| | Bash | Docker Compose |
|---|---|---|
| To use it | [bash/README.md](bash/README.md) | [docker-compose/README.md](docker-compose/README.md) |
| To understand the rules | [Bash standard](bash/docs/bash-standard.md) | [Compose standard](docker-compose/docs/compose-standard.md) |
| To change it | [solution design](bash/docs/design/bash-checker-solution-design.md), [test strategy](bash/docs/design/bash-checker-test-strategy.md), and the checklist for adding a rule in [bash/README.md](bash/README.md) | [solution design](docker-compose/docs/design/compose-checker-solution-design.md), [test strategy](docker-compose/docs/design/compose-checker-test-strategy.md), [delivery plan](docker-compose/docs/design/compose-checker-delivery-plan.md) |
| The decisions taken | [bash/docs/decisions/](bash/docs/decisions/) | [docker-compose/docs/decisions/](docker-compose/docs/decisions/) |

Both start from the [constitution](docs/deterministic-standards-constitution.md). To see why the project exists and what it must do, read the [product brief](docs/product-brief.md) and the [requirements](docs/prd-deterministic-standards-checker.md).
