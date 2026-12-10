# 028: A rule that fails inside the checker does not hide the other rules

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Why this is still pass or fail only](#why-this-is-still-pass-or-fail-only)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 9 December 2026. Exit code 3 confirmed by Jon Belinfante on 9 December 2026. The output form below (`incomplete` as a result that only an exit-3 run carries) was approved by Jon on 9 December 2026. It narrows decision 015 and the design note "faults are loud"; it amends no rule text.

## Context

Checking `mac_cleanup.sh` showed that BSH-ERR-004 raised an internal error. Before this decision one rule that raised stopped the run: no verdict, no findings from the other 169 rules, and a message on standard error. A defect in one rule hid roughly 990 correct findings, and a hook that shows the model only standard output gave it nothing to act on.

## Decision

- A rule that raises an error is **recorded as a rule failure** for that file (the rule, the error and the module and line where it was raised). The other rules still run, and their findings are kept.
- The run still **exits 3** and still gives **no verdict**. It is never read as a pass, and never as a fail.
- The output says so, in both forms:
  - Text: each file with a failure ends with `FILE: NO VERDICT. The checker failed inside N rule(s) and the list of findings may be incomplete (M findings made by the other rules).`, then one line for each failed rule. Standard error also names each failure (`bash-check: internal error: rule BSH-ERR-004 failed (AttributeError: ..., at err.py:241) on FILE`).
  - JSON: the overall `result` and the `summary` say `incomplete` and `No verdict`; a file with a failure has a `ruleFailures` list. A complete run has no such field, so its output is byte-identical to before.
- The failures are **kept apart from the findings**. They are a defect in the checker, not something the author of the script can fix, and a finding would tell the author to change the code.
- **No trail** is written for such a run (decision 017: only after a complete run).
- A file that takes longer than the time limit is unchanged (decision 015): the run stops with exit 3 and no output.
- The message is deterministic: the error kind, its message and `module.py:line` of the raising line. It holds no address, time or path outside the package.

## Why this is still pass or fail only

`incomplete` is not a judgement of the code, and there is no warning tier. It appears only together with exit 3, the code that already means "no verdict". The findings listed are real, but the absence of a finding is not evidence of conformity, and the output says so. A caller that treats exit 3 as "stop and report" behaves as before.

## Consequences

- `Verdict.result` can be `incomplete`; `FileVerdict.rule_failures` and `RuleFailure` are new. The trail facts of a file (digest, size, parsed) moved into `FileFacts` so the class stays inside the Python standard's attribute limit.
- The tests that expected no output on a rule error now expect the partial verdict (`test_orchestrator.py`, `test_cli.py`, `test_trail.py`).
- The plugin wrapper (`check.py`) passes standard output on for any exit code but 0, so a hook now shows the findings and the `NO VERDICT` line. The `bash-check` skill text for exit code 3 is updated with the documentation clean-up.
- Documents to bring up to date: the solution design (the "faults are loud" lines and the fault table), `README.md`, the skill text, and the definition of done.
