# Deterministic standards checker

A local checker that tells you whether code is **written to a house standard**. It answers pass or fail, names the rule behind every failure, and says how to fix it. It never runs the code and never judges whether the code works.

The same rules, settings, files and version always give byte-identical output, on any machine. There is no model in the verdict and no network. The only clock is a 5-second limit per file, which stops the run with an error and never changes a verdict. That makes it safe to use in a pre-commit hook, in CI, or inside an AI agent's own edit loop, where "is this compliant?" has to have one answer.

The first flavour, for **Bash**, is built and tested. Dockerfile, Compose, Python and Java are planned and have not been started.

## Try it

You need Python 3.9 or later and nothing else (the checker uses only the standard library).

```
cd bash
python3 -m bashcheck check --root testdata/comfort testdata/comfort/hello.sh
```

```
bash-check 0.5.0 | Bash standard version 6 | constitution version 1 | rules checked 168 of 168

hello.sh conforms to the Bash standard, version 6.
```

A script that does not conform gets one entry per finding, with the line and column, the rule, the principle, the reason and the fix:

```
f.sh:3:6  BSH-QUO-001  (P2 Explicit over implicit)
  Found: this expansion is not in double quotes, so the shell splits it on spaces and expands patterns in it
  Why: Unquoted values are split on spaces and expanded as file patterns. A filename with a space becomes two arguments, and an empty value disappears. With untrusted input it is also an injection route.
  Fix: Wrap the expansion in double quotes: `"${name}"`.
```

Exit codes: `0` every file conforms, `1` at least one does not, `2` usage or input error, `3` internal error. `--format json` gives the same verdict in a machine-readable form. `python3 -m bashcheck rules` lists every rule and `explain RULE-ID` prints one.

## What it enforces

The Bash standard has 168 rules in 29 families. Every rule traces to one or more of eight principles in the [constitution](docs/deterministic-standards-constitution.md):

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

The [Bash standard](bash/docs/bash-standard.md) is the full definition: a complete reference script, the dictionary of rule families, and every rule with its reason and its fix.

## How it is built

- **Parse, don't grep.** A parser turns the script into a syntax tree, and each rule is a small class that reads the tree.
- **Rules live in the program.** Each rule's ID, principle, reason and fix are compiled in. A settings file can tune eleven numeric limits (line length, function length and so on) and nothing else. It can never switch a rule on or off, and a script cannot waive a rule.
- **Pass or fail only.** There is no warning level. A file that cannot be parsed fails under its own rule.
- **Never executes the input.** Sourced files are not followed. No process is started, no network is used, and only the named files are read. The only file it writes is the trail, and only if you name one (`--trail FILE`: a record of every rule execution, with the hash of each input, for audit).
- **Names that say something.** A function name is judged by fixed word lists, not by a language model: no `x1` or `do_it`, no vague word, and a name that starts with a read verb (`check_`, `get_`, `show_`) must not delete, stop a process or run code the checker cannot see.
- **Safe on hostile input.** A script nested more than 64 levels deep fails under its own rule, and a file that takes more than 5 seconds to check stops the run with an error and no verdict.
- **One file to ship.** `make py-build` produces `dist/bashcheck.pyz` and its SHA-256. The build is reproducible: the same source gives the same bytes on macOS and Linux.

## How well it is tested

- Every one of the 1,278 clauses in the 168 rule texts has a passing and a failing sample, with the exact line and column recorded.
- Five complete reference scripts (small, medium and large) conform to all 168 rules (four of them import the standard's own functions from the sixth file, `runtime.sh`, which is checked with them), and run correctly on macOS, Debian, Alpine and Bash 5.0.
- 1,361 automated tests cover determinism (repeat runs, file order, working directory, locale, hash seed), line endings and encodings, unparseable input, inputs that would do damage if run, the nesting and time limits, the trail, and the import structure.
- The current code passes the suite on macOS with Python 3.9 and 3.14, and CI runs it on Ubuntu and macOS with Python 3.9 and 3.13 on every push; `release.yml` rebuilds each release on a clean runner and compares the checksum. The 3.9 to 3.14 matrix with an identical verdict on 1,672 sample scripts was run on 12 November, before the parser split, the limits and the trail, and has not been repeated in full.
- Git Bash (Windows) is covered by reasoning, not execution.

## Where things are

| Where | What |
|---|---|
| [bash/](bash/README.md) | The Bash flavour: the checker, its tests, the standard, the design and the decisions |
| [docs/](docs/) | Shared by every flavour: the [requirements](docs/prd-deterministic-standards-checker.md) (PRD), the [constitution](docs/deterministic-standards-constitution.md), the [product brief](docs/product-brief.md) and the [proposal](docs/proposal.md) |
| [CLAUDE.md](CLAUDE.md) | Instructions and current state for Claude Code sessions on this repository |

## Where to read next

- **To use it:** [bash/README.md](bash/README.md).
- **To understand the rules:** the [Bash standard](bash/docs/bash-standard.md), then the [constitution](docs/deterministic-standards-constitution.md).
- **To change it:** the [solution design](bash/docs/design/bash-checker-solution-design.md), the [test strategy](bash/docs/design/bash-checker-test-strategy.md) and the checklist for adding a rule in [bash/README.md](bash/README.md).
- **To see why it exists and what it must do:** the [product brief](docs/product-brief.md) and the [requirements](docs/prd-deterministic-standards-checker.md).

## Status

| Flavour | State |
|---|---|
| Bash | Built. Version 0.5.0, standard version 6 (168 rules; the last release, 0.4.1, is standard version 5, and version 6 is to be released as 0.5.0) |
| Claude plugin | Built and installed (`bash/plugin/`, [decision 019](bash/docs/decisions/019-claude-plugin-built-not-committed.md)): two skills and an optional hook that run the checker and relay the verdict, with no rules of its own. Run live in Claude Code on 13 and 14 November 2026 (the skill loads, the installed checker conforms a reference script, the hook delivered findings to the model). Published as a tarball with each GitHub Release |
| Dockerfile, Compose, Python, Java | Not started. Each will get its own folder, reusing the verdict format |
