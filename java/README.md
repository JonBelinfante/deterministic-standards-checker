# Java checker

<!-- toc -->

- [Use](#use)
- [Develop](#develop)
- [Where things are](#where-things-are)

<!-- tocstop -->

Checks a Java file against the Java standard (`docs/java-standard.md`): version 2, 135 rules in 21 families. It judges Java 21
source without preview features. It never runs the file, never compiles it, never loads it and never judges whether it works.
Pass or fail only: there is no warning tier. No compiler and no Java tool is run, by the checker or by its tests, and the
checker has its own lexer and parser (Java decisions 001 and 007).

This flavour is released as `java-v0.2.0` (31 December 2026; the first release was `java-v0.1.0` on 30 December 2026). The release has the checker, its checksum, the Claude plugin
archive and the release pack. The Claude plugin (`java-standard`) is built from `java/plugin/` and installed with
`python3.12 -B -m tools.plugin_install`, run in `java/`.

## Use

Python 3.12 or later. No other tool is needed at run time, and the checker uses the standard library only.

**Where the file is.** Built from a clone of this repository, `make py-build`, run in `java/`, writes `java/dist/javacheck.pyz`. The
`dist/` folder is not in git, so a fresh clone does not have it until you build. Release downloads (tags `java-vX.Y.Z`) come
with a `.sha256` file.

**Run it** from `java/`, from the package or from the built file:

```bash
python3.12 -B -m javacheck check --root DIR FILE...
python3.12 -B -m javacheck check --root DIR --format json FILE...
python3.12 -B -m javacheck check --root DIR --config FILE FILE...
python3.12 -B -m javacheck check --root DIR --trail FILE FILE...
python3.12 -B -m javacheck rules
python3.12 -B -m javacheck explain JAV-STRUCT-001
python3.12 -B -m javacheck version
```

- `--root` is the directory that the file names are relative to. Each file is judged on its own; a file outside the root is an
  error. The caller names the files: the checker never searches a folder and never guesses which files are Java.
- A file declares its kind on its first line, `// java-kind: application`, `library` or `test`. The checker never infers it.
  A file without a valid declaration fails under its own rule (JAV-STRUCT-003), and only the rules for every kind are judged on it.
- The only configuration is the three thresholds, `max_file_lines`, `max_class_methods` and `max_class_fields`, in a file of
  `name = integer` lines given with `--config` (Java decision 010). No option names a rule, and none switches one off.
- `--trail FILE` also writes a record of every rule execution to the one file you name (Java decision 016): the
  SHA-256 of each input, the hash of the rule catalogue, the versions and thresholds, and a record for each of the 135 rules
  on each file (clean, findings with their places, or not applicable with the reason `outside-tier`, `no-tree` or
  `nothing-to-check`). It holds no time, host, user, environment value or absolute path, so the same inputs give the same
  trail byte for byte. It is written only after a complete run, so exit 3 leaves none, and a trail that cannot be written is
  exit 2. The file may not be one of the inputs and its folder must exist. Without the option the checker writes nothing.
- The exit code is 0 when every file conforms, 1 when a file does not, 2 for an input error and 3 when the run did not
  finish (for example a file that takes more than 5 seconds).
- The output depends only on the rules, the thresholds, the files and the checker version. It does not depend on the locale,
  the clock, the environment or the network.

A file that conforms:

```text
com/example/comfort/Currency.java (library): conforms to the Java standard, version 1
javacheck 0.2.0; constitution 1; 135 of 135 rules checked
thresholds: max_class_fields 10, max_class_methods 15, max_file_lines 500
```

A file that does not conform gets one entry per finding, with the line and column, the rule, the principles, the reason and the
fix:

```text
failures/com/example/lay/Lay004TrailingSpace.java:23:1  JAV-LAY-004  (P3, P4)
  Found: the file ends with more than one newline
  Why: Trailing white space is invisible noise in a diff, and a missing final newline breaks some tools.
  Fix: Remove the white space and end the file with one newline.
failures/com/example/lay/Lay004TrailingSpace.java (library): does not conform to the Java standard, version 1
javacheck 0.2.0; constitution 1; 135 of 135 rules checked
thresholds: max_class_fields 10, max_class_methods 15, max_file_lines 500
```

## Develop

Run these from `java/`. The checker and its tests need Python 3.12 or later and no Java installation.

```bash
make py-test        # every test
make py-run         # the comfort files, which must all conform
make py-corpus      # run the checker on the corpus and record what each file gives
make py-clauses     # regenerate the clause manifests from tools/clauses/
make py-complexity  # list any function over a cyclomatic complexity of 8 (none is allowed)
make py-docs        # rewrite the rule tables of the standard from the rule data (it must not change)
make py-build       # dist/javacheck.pyz and its checksum
```

The repository tools check the same work from the root: `python3 -B -m tools.agent_tools.gate java test`.

A rule changes only with Jon's approval and a changelog entry. The rule's text, why and fix live in `docs/rules-approved.json`
and reach `javacheck/data/rules.json` only through `python3.12 -B -m tools.import_family`.

## Where things are

- `docs/java-standard.md`: the standard, for people who write Java
- `docs/rules-approved.json`: the approved rows of the standard
- `docs/design/`: solution design, test strategy, corpus plan, delivery plan
- `docs/decisions/`: one short note per decision
- `javacheck/`: the checker, with its own lexer and parser in `javacheck/syntax/`
- `corpus/`: 215 files (good, near-miss, failing for every rule, poor and legacy-style) with recorded verdicts
- `testdata/golden/`: a passing and a failing sample for every clause of every rule
- `testdata/comfort/`: the reference files that conform to all 135 rules
- `tools/`: the release tools, the importer and the build scripts
- `CHANGELOG.md`: what changed in each version
