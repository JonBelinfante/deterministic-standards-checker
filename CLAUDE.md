# CLAUDE.md

> **Decision numbers are per flavour.** Repository-wide decisions are in `docs/decisions/` ("Repository decision N"). Each flavour keeps its own: "Bash decision N" in `bash/docs/decisions/`, "Compose decision N" in `docker-compose/docs/decisions/`, "Dockerfile decision N" in `docker/docs/decisions/`, "Python decision N" in `python/docs/decisions/`, and "Markdown decision N" in `markdown/docs/decisions/`.

> **Starting a session, or resuming after the conversation was compacted?** Read this file, then the state and journal of the build you are on (below). For a released flavour, read that flavour's `README.md`.

## What this is

A local, deterministic checker judges whether code is **written to a house standard**. It is grounded in the eight principles of the [constitution](docs/deterministic-standards-constitution.md). It never runs code and never judges whether code works. The requirements are in the [Product Requirements Document (PRD)](docs/prd-deterministic-standards-checker.md). The owner and approver is Jon Belinfante.

Flavours are independent of each other. Each has its own copy of anything it needs and never imports another flavour's checker. Work only on the flavour asked for.

The flavours are `bash/`, `docker-compose/`, `docker/`, `python/` and `markdown/` (in development, not released; see the Markdown build below). Each is released only when Jon asks, with its own tag prefix: `v`, `compose-v`, `dockerfile-v`, `python-v` and `markdown-v`.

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

- **Branch:** `build/markdown`, a local branch. Checkpoint commits only, never pushed. The flavour is `markdown/`, package `markdowncheck`, rule prefix `MKD-`, files `.md`, Python 3.12.
- **Runbook:** the `build-flavour` skill (`.claude/skills/build-flavour/SKILL.md`). Its design and plan are in `markdown/docs/design/`.
- **State and journal:** `docs/flavour-builds/markdown-state.md` (where the build is, Jon's readings, freeze hashes) and `docs/flavour-builds/markdown-journal.md` (append-only history). Read both before carrying on.
- **Stops for Jon:** rule texts, readings, freezes, the standard's version, the PRD, and sign-off. Ask one question at a time, with a recommendation.
- **Held-back real files** in `markdown/.agent/real-files/held-back/` are not opened or shown to any agent until the checker is validated on them (V-2).
- Fixes to tools, agents or the runbook are committed on their own.

## Open items

- **Markdown.** Decided on 18 and 19 December 2026: the amended standard is version 4 (tables are allowed, Markdown decision 013; the two table-of-contents markers are allowed, decision 014), and YAML front matter stays a fault. The PRD amendment is applied (PRD v1.8, Repository decision 009).
- **Coverage tool.** A Claude plugin that runs `covtrace`, built in its own repository.
- **Further flavours.** Java, only when Jon asks.
- **Releases** follow `docs/releasing.md` and are made only when Jon asks.
