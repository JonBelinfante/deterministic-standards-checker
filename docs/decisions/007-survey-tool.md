# Repository decision 007. A report-only survey of repeated, unused and weak code

Status: **superseded on 21 December 2026.** Jon removed the `survey/` folder, which was the survey tool, and no rule was taken from its results. The text below is kept as the record. The plan was approved by Jon on 4 December 2026.

## Decision

1. **The survey measures and does not judge.** `survey/` reports numbers: repeated runs of statements (Don't Repeat Yourself, DRY), unused definitions and parameters, unreachable statements, the Python standard's own findings, and three candidate patterns. It has no pass or fail and no exit code for the code it reads. It is not a checker, not a flavour and not part of any release.
2. **It stays outside the Product Requirements Document (PRD).** Cross-file checks are a non-goal of the PRD (section 6). The survey looks across files only to gather evidence. A rule taken from its results would need Jon's approval, a new standard version and, for anything across files, a PRD version 2.
3. **It may import the checker packages.** It uses `pythoncheck` to count the standard's findings and reuses its helpers (`nodes.own_nodes`, the parser and the orchestrator). No checker imports the survey, so the flavours stay independent (Compose decision 001).
4. **It keeps the house rules that still apply.** It uses the standard library only and runs on Python 3.12, like `pythoncheck`. It never runs the code it reads. The same inputs give byte-identical output. Each module meets the Python standard, and the tests cover every line and branch.
5. **Python first.** Bash follows in the same report format when Jon asks. It needs more Bash scripts than the six reference scripts, and generating them needs his agreement.

## Why

Nobody knew how much agent-written code repeats itself, keeps code it does not need, or uses older or slower forms. A measurement on real code from this repository answers that before any rule is written, and shows which findings are fair before they could fail a file.
