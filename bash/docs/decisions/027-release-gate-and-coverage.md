# Bash decision 027. The release gate matches Compose and Dockerfile; coverage is 100 per cent

Status: agreed by Jon, 25 November 2026 ("option 2" of the coverage choice).

## Decision

1. **One release gate.** `make py-release` runs the whole test pyramid in order: `py-test`, `py-branch` (one traced run that reports both line and branch coverage; `py-coverage` measures lines alone), `py-run`, `py-build`, `release-check` and `plugin-build`. `tools/release.py` runs `make py-release` and nothing less, as the Compose and Dockerfile release tools do (Compose decision 015, Dockerfile decision 007).
2. **Line and branch coverage of `bashcheck/` at 100 per cent**, measured by the standard library only, since 28 November 2026 by the shared `covtrace` (vendored in `vendor/python_code_coverage_check/`; Repository decision 004), which replaced `tools/coverage.py`, `tools/branch.py` and `tools/traced.py`. One run of the suite under a line trace gives lines and arcs.
3. **A test that fails under the trace is run again without it.** A trace slows the code, and two tests of the time and nesting limits (`tests/test_limits.py`) exceed their own limits under it. Such a test passes without the trace, so the coverage tools report it as a note. A test that also fails without the trace stops the gate. The pass or fail of the suite is still judged by `make py-test`, which runs without a trace.
4. **The release check** (`tools/release_check.py`, `make release-check`) builds the single file twice, requires the same bytes and checksum, and runs the first copy alone with `python3 -I` on the reference scripts.

5. **What the line measure counts.** A docstring, and the body of an abstract hook (a function whose body is only `raise NotImplementedError`), are not code, so they are not counted. Those lines run no code, and every subclass overrides the hook.
6. **Code shaped for the tracer.** CPython 3.9 gives no line event for a `continue`, `break` or `pass` that ends an `else` block or a loop body, so the tracer reports such a line as not run even when the code runs. Those statements were restructured so that each jump sits in an `if` body or after a flag, with the same behaviour. The restructured sites are in `bashcheck/commands.py`, `bashcheck/header.py`, `bashcheck/outline/` (`compound.py`, `lexer.py`, `nodes.py`, `redirects.py`, `statements.py`, `words.py`), `bashcheck/rules/arr.py` and `bashcheck/rules/wsp.py`, and `bashcheck/statements.py` (`next_statement`).
7. **Verdicts are unchanged.** The JSON verdict over every golden sample, the comfort scripts and the portability corpus is byte-identical to the verdict of the commit before the restructuring (checked on the worktree of `HEAD`).
8. **Guards that could not fail were removed.** Branch coverage showed conditions whose other side no input reaches, because the parser or the shell grammar rules it out (for example a redirection with no target, a case branch with no `)`, a function with an empty body). Each guard was removed with the verdicts unchanged over all 1,445 golden, comfort and portability files; the cases that can happen got tests (`tests/test_gaps_remaining.py`).
9. **CI does not run coverage; the release does** (Jon, 27 November 2026, which replaces the first form of this item). The traced run takes 12 to 20 minutes of CPU, and the suite is about twenty times heavier than the Compose or Dockerfile suites, so it stays out of CI, on pull requests and on main. `make release` runs the whole gate, `make py-release`, here. A release is rare, so this is the cheapest place for it. Compose and Dockerfile are unchanged: their gates take under two minutes and CI runs their coverage.

## Why

Compose and Dockerfile already gate on coverage and on a release check. Bash had neither, so a Bash release was checked less than the other two. The trace problem is real: a time limit measured by the clock cannot be measured under a tracer. Re-running the two tests without the trace keeps their pass or fail honest, and the coverage they contribute is still counted from the traced run.

## What it does not do

- It does not measure coverage of `tools/`, which Compose and Dockerfile also leave out.
- It does not replace the manual checks in `docs/releasing.md`: other platforms and Python versions.
