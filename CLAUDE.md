# CLAUDE.md

> **Decision numbers are per flavour.** Repository-wide decisions are in `docs/decisions/` ("Repository decision N"). Each flavour keeps its own: "Bash decision N" in `bash/docs/decisions/`, "Compose decision N" in `docker-compose/docs/decisions/`, "Dockerfile decision N" in `docker/docs/decisions/`, "Python decision N" in `python/docs/decisions/`, "Markdown decision N" in `markdown/docs/decisions/`, and "Java decision N" in `java/docs/decisions/`.

> **Starting a session, or resuming after the conversation was compacted?** Read this file, then the state and journal of the build you are on (below). For a released flavour, read that flavour's `README.md`.

## What this is

A local, deterministic checker judges whether code is **written to a house standard**. It is grounded in the eight principles of the [constitution](docs/deterministic-standards-constitution.md). It never runs code and never judges whether code works. The requirements are in the [Product Requirements Document (PRD)](docs/prd-deterministic-standards-checker.md). The owner and approver is Jon Belinfante.

Flavours are independent of each other. Each has its own copy of anything it needs and never imports another flavour's checker. Work only on the flavour asked for.

The flavours are `bash/`, `docker-compose/`, `docker/`, `python/`, `markdown/` (released as `markdown-v0.4.0`; see the Markdown build below) and `java/` (released as `java-v0.2.0`). Each is released only when Jon asks, with its own tag prefix: `v`, `compose-v`, `dockerfile-v`, `python-v`, `markdown-v` and `java-v`.

## Current state

All four checkers are released: Bash at **1.2.0** (10 December 2026), Docker Compose and Dockerfile at **1.1.0** (7 December 2026), Python at **1.1.0** (8 December 2026). They are independent of each other (Compose decision 001; each has its own copy of what it needs). Each is one standard-library Python package, one checksum-verifiable file and one Claude plugin. Coverage is 100 per cent of lines and branches in each, and the four share one coverage tool (Repository decision 004).

| | Bash | Docker Compose | Dockerfile | Python |
| --- | --- | --- | --- | --- |
| Folder, package | `bash/`, `bashcheck` | `docker-compose/`, `composecheck` | `docker/`, `dockerfilecheck` | `python/`, `pythoncheck` |
| Version, tag | 1.2.0, `v1.2.0` | 1.1.0, `compose-v1.1.0` | 1.1.0, `dockerfile-v1.1.0` | 1.1.0, `python-v1.1.0` |
| Standard | version 9, 177 rules in 30 families | version 1, 43 rules in 9 families | version 1, 52 rules in fifteen families | version 2, 189 Python rules in 23 rule families |
| Clauses, tests | 1,355 clauses, 1,625 tests | 219 clauses, 450 tests | 223 clauses, 482 tests | 2,242 Python clauses, 1,208 tests |
| Coverage | 3,083 arcs, 12,032 lines | 808 arcs, 3,320 lines | 618 arcs, 3,212 lines | 1,296 arcs, 6,587 lines |
| Single file, plugin | `bashcheck.pyz`, `bash-standard` | `composecheck.pyz`, `compose-standard` | `dockerfilecheck.pyz`, `dockerfile-standard` | `pythoncheck.pyz`, `python-standard` |
| Decisions | `bash/docs/decisions/` (001 to 031) | `docker-compose/docs/decisions/` (001 to 019) | `docker/docs/decisions/` (001 to 008) | `python/docs/decisions/` |
| Workflows | `ci.yml`, `release.yml` | `docker-compose-test.yml`, `docker-compose-release.yml` | `dockerfile-test.yml`, `dockerfile-release.yml` | `python-test.yml`, `python-release.yml` |

- **Java.** Checker 0.2.0, Java standard version 2, 135 rules in 21 families (version 2 amends 12 rule texts and adds none, Java decisions 020 to 025), package `javacheck` in `java/`, rule prefix `JAV-`, files `.java`, Python 3.12 or later, standard library only. Built, validated on the 207 held-back real files (by sampling, `java/docs/design/java-checker-validation.md`) and released as `java-v0.1.0` on 30 December 2026 and as `java-v0.2.0` on 31 December 2026. The Claude plugin `java-standard` is built (`java/plugin/`) and installed, and Jon signed the definition of done on 29 December 2026 (`java/docs/definition-of-done.md`). Tag `java-vX.Y.Z`, workflows `java-test.yml` and `java-release.yml`, decisions `java/docs/decisions/` (001 to 025), single file `javacheck.pyz`. It judges Java 21 source without preview features, never runs or compiles it (Java decision 007), and the file declares its own kind on its first line (`// java-kind:`). State: `docs/flavour-builds/java-state.md`.
- **Markdown.** Checker 0.4.0, Markdown standard version 9, 20 rules in 4 families, 1,508 tests, 100 per cent line and branch coverage. Built, signed off by Jon on 19 December 2026 and merged to `main` (pull request 38). Released as `markdown-v0.1.0` on 19 December 2026, as `markdown-v0.2.0` on 21 December 2026, which adds FILE-005 (no two blank lines in a row, Markdown decision 017), as `markdown-v0.3.0` on 21 December 2026, which bans a bare email address in BODY-004 and adds BODY-005 (a blank line around every table, Markdown decision 018), and as `markdown-v0.4.0` on 21 December 2026, which adds BODY-006 (one column style for every table) and BODY-007 (the cells of the header) (Markdown decision 019). The plugin `markdown-standard` has a fixer, `fix.py`, for the mechanical findings. State: `docs/flavour-builds/markdown-state.md`.
- **Bash.** **Version 1.2.0, Bash standard version 9** is the latest release, with 177 rules (interactive scripts and the second reserved library `interactive.sh`, decision 030; `CLEANUP_PATHS` rules, decision 029; a failed rule gives `incomplete` and exit 3, decision 028; the text report grouped by principle, decision 031). The baseline is Bash 5.0 (Bash decision 020) and the constitution is version 1. The standard's own functions live once, in the reserved library `runtime.sh`: medium and large scripts import it as `source "${SCRIPT_DIR}runtime.sh"`, small scripts keep their own copies, and libraries that call libraries say `# Depends:`. A medium or large script keeps a private run log (`start_run_log "$@"`, `end_run_log`, `trap_signals`; Bash decision 024). The parser refuses nesting beyond 64 levels (016) and a file that takes more than 5 seconds gets exit 3 and no verdict (015). `--trail FILE` writes an optional per-rule trail (017). Six reference scripts and the libraries `runtime.sh` and `interactive.sh` in `bash/testdata/comfort/` pass all 177 rules. `bash/tools/use_runtime.py` converts scripts to import `runtime.sh` (`--refresh` brings older blocks up to date). The plugin source is `bash/plugin/`, with the checker built in and pinned by digest.

## Source of truth

- The PRD is authoritative. If a design or implementation choice conflicts with it, stop and raise it. Do not quietly deviate.
- Cite PRD identifiers (F1–F11, AC1–AC22, section numbers) in design notes, commits and tests.
- Decisions the PRD already took (section 18) and decisions recorded in a flavour's decisions folder are closed. Do not re-litigate them.
- Do not expand scope. Non-goals (PRD section 6) stay out: no correctness judgments, no inline waivers, no per-project dialects, no model or probabilistic logic in the verdict, no cross-file checks.

## Non-negotiable constraints

These shape every design choice. Treat a violation as a defect.

1. **Deterministic.** Same rules, config, input files and checker version give byte-identical output. The output depends on no env vars, locale, hostname or network. Stable ordering of files and findings. No timing-dependent parallelism. No floats in the verdict. Paths relative to a declared root. Explicit line-ending and encoding handling (PRD section 10, AC1–AC4).
2. **Pass or fail only.** No warning tier, no "cannot determine". Unparseable input fails under its own rule (F4).
3. **Rules live in the binary.** Each rule has an ID, a principle link and a rationale compiled in. Config tunes numeric thresholds only and can never enable, disable or reshape rules (F10, AC5, AC8).
4. **Parse, don't grep.** Rules are pure functions over a syntax tree, not regex over text (F2). Layout rules, comments and byte-level input rules are the stated exceptions.
5. **Never execute, source or evaluate input.** Sourced files are not followed (F9, AC12).
6. **No inline waivers** or "disable rule" comments (F5).
7. **Single self-contained deliverable** per flavour: one checksum-verifiable file that needs only a supported interpreter (AC15, AC17).
8. **Shared verdict contract:** rule ID, principle, location, plain reason, pass/fail. Wording is "conforms to standard X, version Y", never "this file is good" (section 11, AC9–AC11).
9. **The caller chooses the binary.** The tool never guesses file type.

## Working agreements

- **Commits.** Do not commit until Jon asks, with one exception: when building a flavour with the agents in `docs/agents/`, the orchestrating session may make checkpoint commits on the local branch `build/<flavour>`. Never push, never commit to `main`, never tag or release. Squash only when Jon says so (Jon, 16 December 2026).
- **Commit trailer.** End commit messages with the `Co-Authored-By` line the session gives you.
- **Rule changes.** A change to a rule's text or behaviour needs Jon's approval and a changelog entry. Tests-only additions that match the text do not need approval.
- **Prefer simple over clever.** Choose the option that is easiest to read and to reproduce.
- **Ask only for choices that are Jon's:** what "compliant" means (a rule text or its behaviour), the principle set, scope. Give a recommendation with a short reason, not an option survey.
- **Do not add configuration knobs, rule switches or escape hatches.** If a rule is wrong, the fix is a tool release (PRD section 12), not a setting.
- **Pin every dependency.** The checkers use the Python standard library only at runtime.
- **Use `tools/` first** for repeated work. `tools/edit_text.py` does exact text replacement and refuses when the match is ambiguous. `tools/t.py` runs tests and shows failures only. `tools/README.md` is the index.
- **British English** in docs and user-facing text, matching the PRD.
- **Keep the repository on a local disk.** In a cloud-synced folder the suite ran about ten times slower, and a stale sync once broke it.
- **Run modules as `python3 -B -m ...`.**

## Python code (the house standard)

- Every Python function is at most complexity 8 (Repository decision 003). `python3 tools/complexity.py` lists any over the limit.
- Tracked Python outside `vendor/`, `testdata/` and `corpus/` meets the Python checker. Run it on a file you changed:
  `root=$PWD; (cd python && python3.12 -B -m pythoncheck check --root "$root" "$root"/path.py)`.
- To fix Python-standard findings, read [python/tools/fixer/README.md](python/tools/fixer/README.md) first. It says which fixer to run for which finding.
- `vendor/` is a pinned copy of covtrace (Repository decision 004). Change it in its own repository, then run `tools/vendor_covtrace.py`.

## Testing standards

- **Golden tests are the specification.** Every rule has a passing and a failing sample for each clause of its text (AC6). A change to any golden result needs a changelog entry (AC18).
- **Freezes and samples are not edited to get past a failure.** Never edit a golden sample, an approved rule text or a freeze manifest to get past a failure. A re-freeze needs Jon's explicit approval.
- Keep tests for determinism (repeat runs, shuffled file order, different cwd, locale and environment), line endings and encodings, unparseable input, inputs that would have side effects if run (AC12), and no network or out-of-scope file access (AC3).
- Run the full suite before calling any step done. Report failures with their output. Do not claim success on partial results.
- A test either runs or is deleted. None may skip itself because of the product's state.
- Coverage is 100 per cent of lines and branches before a flavour is called complete.

## Markdown build (current work)

- **Branch:** `build/markdown`, pushed to `origin/build/markdown` only when Jon asks (PR 38). Never commit to `main`. The flavour is `markdown/`, package `markdowncheck`, rule prefix `MKD-`, files `.md`, Python 3.12.
- **Runbook:** the `build-flavour` skill (`.claude/skills/build-flavour/SKILL.md`). Its design and plan are in `markdown/docs/design/`.
- **State and journal:** `docs/flavour-builds/markdown-state.md` (where the build is, Jon's readings, freeze hashes) and `docs/flavour-builds/markdown-journal.md` (append-only history). Read both before carrying on.
- **Stops for Jon:** rule texts, readings, freezes, the standard's version, the PRD, and sign-off. Ask one question at a time, with a recommendation.
- **Held-back real files** in `markdown/.agent/real-files/held-back/` are not opened or shown to any agent until the checker is validated on them (V-2).
- Fixes to tools, agents or the runbook are committed on their own.

## Open items

- **No guard against new findings.** Only `python/` has a test that fails on a new Python-standard finding (`python/tests/test_own_standard.py`). Nothing stops one in the other folders.
- **Python validation.** Validation on real public files (D-2) waits for Jon.
- **Markdown.** Decided on 18 and 19 December 2026: the standard is version 9 (BODY-006 and BODY-007, a column style and the cells of every table, decision 019; BODY-005 and email addresses in BODY-004, decision 018; FILE-005 in version 7, decision 017; both on 21 December 2026); version 6 was the amended standard (tables are allowed, Markdown decision 013; the table-of-contents markers, decision 014; YAML front matter, decision 015; the markers of a generated rules table, decision 016). The PRD amendment is applied (PRD v1.8, Repository decision 009).
- **Coverage tool.** A Claude plugin that runs `covtrace`, built in its own repository.
- **Java.** Released as `java-v0.1.0` on 30 December 2026 (pull request 48) and as `java-v0.2.0` on 31 December 2026 (pull requests 52 and 53, the checkpoint commits kept; the tag workflow gave the same checksum, 1d9843ca...). Still to do: the open items in `docs/flavour-builds/java-remaining-work.md`, among them the plugin on a real editing session, the retrospective items that remain (`docs/flavour-builds/java-remaining-work.md`; the `plugin-install` and `ship-release` targets were added to `java/Makefile` on 1 January 2027). A later release is made only when Jon asks.
- **Further flavours.** Only when Jon asks.
- **Releases** follow `docs/releasing.md` and are made only when Jon asks.
