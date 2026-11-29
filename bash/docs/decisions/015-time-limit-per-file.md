# 015: A time limit of five seconds for each file

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Why this keeps the verdict deterministic](#why-this-keeps-the-verdict-deterministic)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 12 November 2026. Decided by Jon Belinfante, who was shown that a real time limit conflicts with the Product Requirements Document (PRD). He chose the time limit over a work bound with a test. It amends PRD section 10 (v1.4).

## Context

A checker used in a commit hook or an agent loop must not hang. A hostile or very large file could keep it running for minutes. The first reaction was a time limit of five seconds for each script.

PRD section 10 says the checker reads no clock, so that the same input always gives the same output. A limit that depends on the clock could give a slow machine and a fast one different answers for the same file.

## Decision

- Checking one file may take at most **five seconds**. Each file gets its own five seconds.
- A file that takes longer ends the run with an **internal error**. The run then ends with exit 3, writes a message to standard error and gives **no verdict** (for example `bash-check: internal error: big.sh took longer than 5 seconds`).
- The limit is checked **between tokens** while parsing and **between rules**. A run can overrun by the length of one step.
- The clock is read in one module only, `bashcheck/deadline.py`. The architecture test lists that module as the single exception to the ban on `time`.

## Why this keeps the verdict deterministic

A timeout never produces a pass or a fail. It produces no verdict at all. So whenever a verdict *is* produced, it is the same as on any other machine, and it never depends on how fast the machine is. What can differ between machines is only *whether* a very large file finishes in time, and that is reported as an error, never as a result. Pass or fail only (PRD F4) is kept: exit 3 is a fault, in the same class as a rule that raises.

## Consequences

- PRD section 10: "No reading of clock" becomes "No reading of the clock, except the per-file time limit (decision 015)." The limit can end a run with an internal error, but it never changes a verdict. The PRD is now version 1.4.
- `CLAUDE.md` constraint 1 carries the same exception.
- Measured on a development machine: a typical script takes about 0.1 to 0.2 seconds including start-up. After WSP-007 and two other rules were made linear, the cost is about a third of a millisecond for each line: a file of 12,300 lines takes 4.0 seconds, and one of 18,300 lines is stopped at 5.2 seconds. Before that fix a file of 9,200 lines took 6.6 seconds, because WSP-007 grew with the square of the file. The standard already limits a script to 400 lines (`max_file_lines`), so a file near the limit is already a failure.
- Tests use a clock they control (`tests/test_limits.py`); none depends on real time except one that checks a 2,000-line file is inside the limit.
- A caller that sees exit 3 can split the file or raise the machine's speed. There is no setting for the limit, because configuration holds thresholds for rules and nothing else (PRD section 12).
