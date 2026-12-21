# Docker Compose checker

<!-- toc -->

- [Use](#use)
- [Claude plugin](#claude-plugin)
- [Develop](#develop)
- [Add a rule](#add-a-rule)
- [Tools each test needs](#tools-each-test-needs)
- [Where things are](#where-things-are)

<!-- tocstop -->

Checks a Docker Compose file against the Compose standard (`docs/compose-standard.md`). It never runs containers and
never judges whether the application works. Pass or fail only: there is no warning tier.

## Use

Python 3.9 or later. No other tool is needed at run time.

**Download** the single file and its checksum. Set `v` to the version you want, from the
[Releases page](https://github.com/JonBelinfante/deterministic-standards-checker/releases) (tags `compose-vX.Y.Z`):

```bash
v=X.Y.Z   # put the version here, for example 1.2.3
base=https://github.com/JonBelinfante/deterministic-standards-checker/releases/download/compose-v$v
curl -fLO "$base/composecheck.pyz" -O "$base/composecheck.pyz.sha256"
shasum -a 256 -c composecheck.pyz.sha256
```

On Linux, `sha256sum -c` does the same as `shasum -a 256 -c`.

**Where the file is.** There are two ways to get it, and the commands below say `composecheck.pyz` for either:

- **Downloaded:** in the folder where you ran `curl`.
- **Built from a clone of this repository:** `make py-build`, run in `docker-compose/`, writes `docker-compose/dist/composecheck.pyz`. The
  `dist/` folder is not in git, so a fresh clone does not have it until you build.

From any other folder, give the full path, for example `python3 -I /path/to/deterministic-standards-checker/docker-compose/dist/composecheck.pyz`.

**Run it:**

```bash
python3 -I composecheck.pyz check --root DIR FILE...
python3 -I composecheck.pyz check --root DIR --env-file SHARED.env --format json FILE...
python3 -I composecheck.pyz rules
python3 -I composecheck.pyz explain STRUCT-005
python3 -I composecheck.pyz version
```

- `--root` is the directory that the file names are relative to. The checker judges each file on its own; a file outside the root is an error.
- Each file uses the `.env` beside it, else `default.env` beside it, else no values (decision 013). `--env-file` overrides this for every file. Its path is relative to `--root` and must be inside the root. The checker uses the values only for the port rule (ENV-005).
- The first line of each file declares its kind: `# compose-kind: complete` (runs by itself) or `# compose-kind: component` (combined with other files). The checker never infers the kind.

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run (an internal fault or the 5-second limit per file). Exit 3 gives no verdict.

`make py-build` builds the single file into `dist/composecheck.pyz`, with its checksum in `dist/composecheck.pyz.sha256`. The same source gives the same bytes.

## Claude plugin

`make plugin-build` builds `dist/plugin/`, a marketplace holding the plugin `compose-standard` (decision 012). The marketplace holds the skills, the wrapper `bin/check.py`, the standard and the comfort examples. The wrapper verifies `composecheck.pyz` against its checksum and a digest written at build time before it runs the checker. The wrapper runs `--env-file FILE [--root DIR] [--plan] FILE...`, `--verify SHA256` and `--hook`. The hook is off unless `COMPOSECHECK_HOOK=1` is set. If a run has not finished after 600 seconds, the wrapper gives no verdict and exits 3. `make plugin-install` builds the marketplace under `~/.claude/local-marketplaces/composecheck`, installs the plugin into Claude Code and checks it works (decision 015).

## Develop

Run from this folder. Use Python 3.9, which continuous integration (CI) also uses.

| Command | What it does |
| --- | --- |
| `make py-test` | every test |
| `make py-test-log` | every test, named, output kept in `logs/` (not in git) |
| `make py-coverage` | line coverage of the package must be 100 per cent (stdlib only; the vendored `covtrace`) |
| `make py-branch` | line and branch coverage of the package must both be 100 per cent, from one traced run (stdlib only; the vendored `covtrace`); `make py-coverage` reports lines only |
| `make py-run` | the comfort corpus (the standard's examples) must report no findings |
| `make py-docs` | regenerate the rule tables of the standard from `composecheck/data/rules.json` |
| `make py-clauses` | regenerate `testdata/golden/CMP-*/clauses.txt` from `tools/clauses/` |
| `make py-snapshot` | record the verdict on the comfort corpus (read the diff before committing it) |
| `make py-build` | build `dist/composecheck.pyz` and its checksum |
| `make py-reference` | rerun the schema reference run (makes `docker-compose/.refvenv/`, git-ignored, with the pinned validator) |
| `make release-check` | the file is reproducible and runs alone with the interpreter on the corpus |
| `make bump VERSION=X.Y.Z` | raise the version everywhere, roll the CHANGELOG, write `docs/releases/X.Y.Z.md` (decision 015) |
| `make versions` | say whether every place that states the version agrees |
| `make release TAG=compose-vX.Y.Z [DRY=--dry-run]` | check, test, build, tag and publish a release |
| `make plugin-build` | build `dist/plugin/`, the Claude plugin with the checker built in |
| `make plugin-install` | install the plugin into Claude Code and verify it (needs `claude` on PATH) |
| `make ship-release VERSION=X.Y.Z` | the whole release in one command (`docs/releasing.md`) |
| `make py-release` | the whole test pyramid, in order, as the release gate (test strategy, section 13) |

The layout is in `docs/design/compose-checker-solution-design.md` (section 4). The rules are one class each in
`composecheck/rules/`. The rule text, reason and fix live in `composecheck/data/rules.json`, not in the code.

## Add a rule

A rule is not done until all of these exist.

1. A class in the right module of `composecheck/rules/`, with one hook (`check_source`, `check_tree` or `check_service`).
2. The rule's entry in `composecheck/data/rules.json` (text, why, fix, principles), then `make py-docs`.
3. A clause list in `tools/clauses/`, and the samples it names: `testdata/golden/CMP-<ID>/pass/<name>.yaml` and `fail/<name>.yaml`. A sample's env file, if it needs one, is `<name>.env` beside it.
4. The class in `composecheck/rules/registry.py`, and its module in the architecture table (`tests/test_architecture.py`).
5. `make py-clauses`, then `make py-test`.

Any change to a golden result needs a `CHANGELOG.md` entry.

The schema validator's reference results (`testdata/reference/`) were recorded by `tools/reference_run.py`, which needs jsonschema and PyYAML. Those are not used by the checker or the suite. Run it only when the schema changes. `python3 -B -m tools.reference_current` says, with the standard library alone, whether a rerun is needed.

## Tools each test needs

Python 3.9 or later, and nothing else. The tests use only the standard library. CI runs `make py-test` and `make py-branch` (line and branch coverage, 100 per cent each, from one run),
`make py-run`, `make py-docs` (the file must not change), and the build (reproducible, checksum checked), then runs the
built file on a fresh runner with only the interpreter.

## Where things are

- `docs/compose-standard.md`: the standard, for people who write Compose files
- `docs/design/`: solution design, test strategy, delivery plan
- `docs/definition-of-done.md`: every requirement checked against its evidence, with the open items and the owner's sign-off
- `docs/decisions/`: one short note per decision
- `CHANGELOG.md`: what changed in each version
