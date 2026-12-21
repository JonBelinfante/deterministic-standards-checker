# Dockerfile checker

<!-- toc -->

- [Use](#use)
- [Develop](#develop)
- [Add a rule](#add-a-rule)
- [Tools each test needs](#tools-each-test-needs)
- [Where things are](#where-things-are)

<!-- tocstop -->

Checks a Dockerfile against the Dockerfile standard (`docs/dockerfile-standard.md`). It never builds an image, never runs
`docker` and never judges whether the application works. Pass or fail only: there is no warning tier.

## Use

Python 3.9 or later. No other tool is needed at run time.

**Download** the single file and its checksum. Set `v` to the version you want, from the
[Releases page](https://github.com/JonBelinfante/deterministic-standards-checker/releases) (tags `dockerfile-vX.Y.Z`):

```bash
v=X.Y.Z   # put the version here, for example 1.2.3
base=https://github.com/JonBelinfante/deterministic-standards-checker/releases/download/dockerfile-v$v
curl -fLO "$base/dockerfilecheck.pyz" -O "$base/dockerfilecheck.pyz.sha256"
shasum -a 256 -c dockerfilecheck.pyz.sha256
```

On Linux, `sha256sum -c` does the same as `shasum -a 256 -c`.

**Where the file is.** There are two ways to get it, and the commands below say `dockerfilecheck.pyz` for either:

- **Downloaded:** in the folder where you ran `curl`.
- **Built from a clone of this repository:** `make py-build`, run in `docker/`, writes `docker/dist/dockerfilecheck.pyz`. The
  `dist/` folder is not in git, so a fresh clone does not have it until you build.

From any other folder, give the full path, for example `python3 -I /path/to/deterministic-standards-checker/docker/dist/dockerfilecheck.pyz`.

**Run it:**

```bash
python3 -I dockerfilecheck.pyz check --root DIR FILE...
python3 -I dockerfilecheck.pyz check --root DIR --format json FILE...
python3 -I dockerfilecheck.pyz rules
python3 -I dockerfilecheck.pyz explain RUN-004
python3 -I dockerfilecheck.pyz version
```

- `--root` is the directory that the file names are relative to. Each file is judged on its own; a file outside the root is an error. The caller names the files: the checker never guesses which files are Dockerfiles.
- No option names a rule or a limit (decision 004). Nothing inside a file switches a rule off; `# check=skip=` is read and never honoured.
- Version 1 judges Linux images. A file with a Windows base image or a backtick `escape` directive fails STRUCT-007 as unsupported, and the Linux rules are reported as not applicable to it (decision 006).
- A `RUN` may hold only simple shell (the standard defines it). Anything more belongs in a script held outside the Dockerfile and checked by the Bash checker; this checker never runs the Bash checker (decision 002).

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run (an internal fault or the 5-second limit per file). Exit 3 gives no verdict.

A finding names the instruction, the variable, the flag or the fact, and never prints a value back: a secret in a Dockerfile does not reach a terminal, a continuous integration (CI) log or a model.

Build the Claude plugin `dockerfile-standard` (decision 008) with `make plugin-build` into `dist/plugin/`, and install it with `make plugin-install`. It has two skills: one for writing to the standard, and one for checking and fixing. The wrapper `bin/check.py` verifies `dockerfilecheck.pyz` against its checksum and a digest written at build time, and then runs the checker. If a run has not finished after 600 seconds, it gives no verdict and exits 3. It accepts `--plan`, `--hook` and `--verify SHA256`. An optional hook, switched on with `DOCKERFILECHECK_HOOK=1`, checks a written `Dockerfile`, `*.Dockerfile` or `Dockerfile.*`.

`make py-build` builds the single file `dist/dockerfilecheck.pyz`, with its checksum in `dist/dockerfilecheck.pyz.sha256`. The same source gives the same bytes.

## Develop

Run from this folder. Use Python 3.9, which CI also uses.

| Command | What it does |
| --- | --- |
| `make py-test` | every test |
| `make py-test-log` | every test, named, output kept in `logs/` (not in git) |
| `make py-coverage` | Line coverage of the package must be 100 per cent (stdlib only; the vendored `covtrace`). |
| `make py-branch` | Line and branch coverage of the package must both be 100 per cent, from one traced run (stdlib only; the vendored `covtrace`). `make py-coverage` reports lines only. |
| `make py-run` | The reference Dockerfiles (the standard's examples) must report no findings. |
| `make py-scripts` | The Bash scripts the corpus Dockerfiles copy in conform to the Bash standard. The command runs the Bash checker as a separate process and needs `../bash`. |
| `make py-docs` | regenerate the rule tables of the standard from `dockerfilecheck/data/rules.json` |
| `make py-clauses` | regenerate `testdata/golden/DKF-*/clauses.txt` from `tools/clauses/` |
| `make py-snapshot` | record the verdict on the reference Dockerfiles (read the diff before committing it) |
| `make py-build` | build `dist/dockerfilecheck.pyz` and its checksum |
| `make release-check` | The file is reproducible and runs alone with the interpreter on the reference Dockerfiles. |
| `make bump VERSION=X.Y.Z` | raise the version everywhere, roll the CHANGELOG, write `docs/releases/X.Y.Z.md` (decision 007) |
| `make versions` | say whether every place that states the version agrees |
| `make release TAG=dockerfile-vX.Y.Z [DRY=--dry-run]` | check, test, build, tag and publish a release |
| `make plugin-build` | build `dist/plugin/`, the Claude plugin with the checker built in |
| `make plugin-install` | install the plugin into Claude Code and verify it (needs `claude` on PATH) |
| `make ship-release VERSION=X.Y.Z` | the whole release in one command (`docs/releasing.md`) |
| `make py-release` | the whole test pyramid, in order, as the release gate (test strategy, section 13) |

The layout is in `docs/design/dockerfile-checker-solution-design.md` (section 4). The parser is `dockerfilecheck/parser/`. The facts that the
rules share are in `stages.py`, `images.py`, `shellfacts.py`, `sensitive.py`, `names.py` and `target.py`. The rules are one class each in
`dockerfilecheck/rules/`. The rule text, reason and fix live in `dockerfilecheck/data/rules.json`, not in the code.

## Add a rule

A rule is not done until all of these exist:

1. A class in the right module of `dockerfilecheck/rules/`, on the base that fits (`Rule`, `TreeRule`, `StageRule`, `InstructionRule` or `RunRule`), with one hook.
2. The rule's entry in `dockerfilecheck/data/rules.json` (text, why, fix, principles, stage, targets), then `make py-docs`.
3. A clause list in `tools/clauses/`, and the samples it names: `testdata/golden/DKF-<ID>/pass/<name>.Dockerfile` and `fail/<name>.Dockerfile`.
4. The class in `dockerfilecheck/rules/registry.py`, and its module in the architecture table (`tests/test_architecture.py`).
5. Its row in `corpus/expected.json` for every sample Dockerfile it should report, and a test class for positions and edge cases.
6. `make py-clauses`, then `make py-test` and `make py-branch` (lines and arcs from one run).

Any change to a golden result needs a `CHANGELOG.md` entry. A rule's text or behaviour changes only with Jon's approval.

## Tools each test needs

Python 3.9 or later, and nothing else. The tests use only the standard library. CI (`.github/workflows/dockerfile-test.yml`) runs `make py-test`,
`make py-branch` (line and branch coverage, 100 per cent each), `make py-run` and `make py-docs` (the file must not change). It also checks the build
for reproducibility and its checksum. Finally, it runs the built file on a fresh runner that has only the interpreter.

## Where things are

- `docs/dockerfile-standard.md`: the standard, for people who write Dockerfiles
- `docs/design/`: solution design, test strategy, delivery plan
- `docs/definition-of-done.md`: every requirement checked against its evidence, with the open items and the owner's sign-off
- `docs/decisions/`: one short note per decision
- `corpus/`: the 132 sample Dockerfiles (`SOURCES.md`, `NOTES.md`, `FAILURES.md`, `expected.json`)
- `testdata/golden/`: a passing and a failing sample for every clause
- `testdata/comfort/`: the reference Dockerfiles
- `CHANGELOG.md`: what changed in each version
