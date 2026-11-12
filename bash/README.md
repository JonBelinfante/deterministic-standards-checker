# Bash checker

The Bash flavour of the [deterministic standards checker](../README.md). It judges whether a Bash script is written to the [Bash standard](docs/bash-standard.md): 163 rules in 28 families, each tied to a principle in the [constitution](../docs/deterministic-standards-constitution.md). It never runs the script and never judges whether it works.

Version 0.2.0 · Bash standard version 3 · constitution version 1 · Python 3.9 or later, standard library only.

## Use

Run from this folder (`bash/`), with the source tree or with the single file.

```
python3 -m bashcheck check --root DIR [--config FILE] [--format text|json] [--trail FILE] FILE...
python3 -m bashcheck rules [--format text|json]
python3 -m bashcheck explain [--format text|json] RULE-ID
python3 -m bashcheck version
```

- `check` reads the named files, which must be inside `--root`, and prints one verdict. Paths in the output are relative to the root.
- `--trail FILE` also writes a record of every rule execution on every file, for lineage, proof of behaviour and audit (see **The trail** below). It is off by default.
- `rules` lists every rule, and `explain` prints one rule with its principle, reason and fix.
- Exit codes: `0` every file conforms, `1` at least one does not, `2` usage or input error, `3` internal error (including a file that takes longer than 5 seconds to check, which gets no verdict).
- You choose which files to check. The checker does not guess file types or search for files.

**The verdict.** Each finding has the file, line and column, the rule ID, the principle, what was found, why it matters and how to fix it. The header names the checker, its version, the standard version, the constitution version and the input list. A passing file reads "conforms to the Bash standard, version 3". The JSON form carries the same fields.

**The trail.** `--trail FILE` writes JSON Lines, one record per line: a `run` record (versions, thresholds, a hash of the rule data), then for each file a `file` record (its SHA-256 and size, its tier, whether it parsed) and one `rule` record for each of the 163 rules in ID order, then a `result` record that includes a hash of the verdict. A rule is `clean`, `findings` (with the line and column of each) or `not-applicable` with a reason: `outside-tier`, `no-tree` (the file does not parse) or `nothing-to-check`. The trail has no time, host, user or absolute path, so the same inputs give the same trail byte for byte. It is written only after a complete run: a run that stops (exit 2 or 3) leaves no trail, and an old one is removed first. A trail that cannot be written is exit 2 and prints no verdict. It never changes the verdict or the exit code. About 160 lines for each file checked.

**Settings.** `--config FILE` takes one `name = integer` per line, with `#` comments. The eleven names are the limits in section 4 of the [standard](docs/bash-standard.md) (`max_line_length`, `max_function_lines`, `max_nesting_depth`, `max_list_chain`, `max_pipeline_stages`, `max_file_lines`, `max_elif_branches`, `max_heredoc_lines`, `max_function_params`, `max_small_lines`, `max_medium_lines`). An unknown or repeated name is an error. Settings cannot enable, disable or change a rule.

**The single file.**

```
make py-build           # writes dist/bashcheck.pyz and dist/bashcheck.pyz.sha256
python3 dist/bashcheck.pyz check --root DIR FILE...
```

The build is reproducible, so the same source gives the same bytes on macOS and Linux. Check a download with the checksum file: `sha256sum -c bashcheck.pyz.sha256` (on macOS, `shasum -a 256 -c`).

## Guarantees and limits

- Same rules, settings, files and version give byte-identical output: no environment, locale, hostname or network, and a stable order of files and findings. The only clock is the 5-second limit per file, which ends the run with exit 3 and no verdict and never changes a verdict.
- A file nested more than 64 levels deep fails under PRS-001 (decision 016). The checker never fails with a traceback on hostile input.
- Pass or fail only. A file that cannot be parsed fails under PRS-001; bytes that are not LF-terminated UTF-8 text fail under PRS-002.
- The input is never executed, sourced or evaluated. Nothing but the named files and the rule data is opened, and the only file ever written is the trail, when you name one.
- No inline waivers. A comment cannot disable a rule.
- One file at a time: no check looks across files. The content of a configuration file that a script reads is not checked.
- Interactive scripts (prompts, colour output) are outside the standard. See [Known gaps](docs/bash-standard.md) for the full list.

## Develop

```
make py-test      # every Python test (about 30 seconds)
make py-test-log  # the same, with each test named; the output is also kept in logs/py-test-<UTC time>.log (not in git)
make py-run       # check the reference scripts: must report no findings
make py-docs      # rewrite the rule tables of docs/bash-standard.md from rules.json
make py-build     # dist/bashcheck.pyz and its checksum
```

Run modules as `python3 -B -m ...` so no `__pycache__` is written into the repository.

| Where | What |
|---|---|
| `bashcheck/cli.py` | Arguments, output, exit codes. Nothing else. |
| `bashcheck/orchestrator.py` | Runs the rules over the files and orders the findings |
| `bashcheck/rules/` | One class per rule, one module per family; `registry.py` lists them |
| `bashcheck/outline/` | The parser: text in, block tree out. A set of small modules (cursor, lexer, words, here-documents, one parser for each kind of command) joined by `parser.py`; it refuses more than 64 levels of nesting |
| `bashcheck/deadline.py` | The time limit: five seconds for each file. The only place that reads a clock |
| `bashcheck/trail.py` | The optional trail (`--trail FILE`): a record of every rule execution, rendered from the verdict |
| `bashcheck/names.py`, `effects.py` | Shared facts for NAM-006, NAM-007 and FUN-004: the pinned word lists, and what a function visibly does (deletes, stops a process, runs unseen code) |
| `bashcheck/layout.py` | The shared "where should each line be" behind FMT-001, 002, 004 and 005 |
| `bashcheck/commands.py` | Which command a simple command really runs (looks through `sudo`, `env`, ...) |
| `bashcheck/blocks.py`, `header.py`, `tier.py` | Shared facts: canonical blocks, the header, the size tier of a script |
| `bashcheck/verdict.py`, `describe.py` | The verdict and what `rules`, `explain` and `version` print |
| `bashcheck/catalogue.py`, `config.py`, `sources.py` | The rule data, the thresholds, the files |
| `bashcheck/data/rules.json` | Every rule's text, reason, fix and principles. The tables in the standard are generated from it. |
| `tests/` | Mirrors the package. `test_architecture.py` enforces what may import what. |
| `testdata/` | Golden samples (`golden/BSH-<ID>/pass`, `fail`, with `clauses.txt`) and the reference scripts (`comfort/`) |
| `tools/` | The standard document generator, the clause tools, snapshots, comparison with shfmt, the single-file build, the test log (`make py-test-log`) |
| `docs/` | The standard, the [solution design](docs/design/bash-checker-solution-design.md), the [test strategy](docs/design/bash-checker-test-strategy.md), and the [decisions](docs/decisions/) (one short note per choice) |
| `CHANGELOG.md` | Every change to a golden result, with the reason |

### How it is tested

Each rule's text is split into clauses. Every clause has a passing and a failing sample under `testdata/golden/BSH-<ID>/`, with the expected `line:col` of each finding. Whole-file tests then check that the five reference scripts in `testdata/comfort/` pass every rule, that a full run agrees with each rule on its own, and that output is deterministic. See the [test strategy](docs/design/bash-checker-test-strategy.md) for the argument and for how each requirement (AC1 to AC22) is covered. Platforms and Python versions are recorded in [decision 013](docs/decisions/013-single-file-build-and-cross-platform-proof.md) and `tests/portability/`.

### Adding a rule

1. Read the rule in `bashcheck/data/rules.json` (text, why, fix, tier scope). If the text leaves a case open, write the definition with an example and ask the standard's owner. What "compliant" means is the owner's decision (decision 010).
2. Write the golden cases first, by hand: `testdata/golden/BSH-<FAMILY>-<NNN>/pass/*.sh` and `fail/*.sh`, each with a `.expected` file listing `line:col` of that rule's findings (empty for a pass). One pair per clause (`clauses.txt` is built by `tools/make_clauses.py` from the rows in `tools/clauses/`).
3. Write the class in `bashcheck/rules/<family>.py`, named `Family` plus the number (BSH-ERR-004 is `Err004`). Subclass `Rule`, `TreeRule` or `CommandRule`, set `id`, and return `Outcome(applicable, findings)`. Report where and what; the reason and fix come from the catalogue. Put shared facts in a named module, not inside a rule.
4. Add it to `bashcheck/rules/registry.py`. A new shared module must be added to the allowed imports in `tests/test_architecture.py`.
5. Add a test class in `tests/rules/test_<family>.py`: a passing case, failing cases, edge cases and applicability. Positions are 1-based lines and **byte** columns.
6. Run `make py-test`. The tests that count rules (`tests/test_registry.py`, `tests/test_cli.py`) need their numbers updated. The reference scripts (`make py-run`) must stay at zero findings.
7. Refresh the snapshots with `python3 -B -m tools.snapshot` and read the diff before keeping it. If a rule text changed, run `make py-docs`.
8. Add a `CHANGELOG.md` line for any change to a golden result.

## What is not done

- The Claude plugin is not built. The command line is the whole contract it will use.
- Git Bash (Windows) has not been run; it is covered by reasoning. `tests/portability/run-corpus.sh` is ready to run there.
- Release: the version is 0.2.0 and no release has been cut. The checksum must be recorded at each release.
- The Linux and other-Python runs of the suite (decision 013) were made on 12 November before the parser split, the nesting and time limits and the trail. The current code has passed on macOS with Python 3.9 and 3.14 only. Repeat the matrix, and compare the single-file checksum across systems, before the first release.
- The trail's release evidence pack (a trail of the comfort corpus kept with each release) and a CI upload of it are not set up.
