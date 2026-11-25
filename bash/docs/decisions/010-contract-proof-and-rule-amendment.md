# 010. Rules are proved against their contract; whether a rule is right is a separate amendment

Status: accepted by Jon Belinfante, 11 November 2026. A process decision.

## Context

All 160 rules of the Bash standard have a Python class. A corpus of real scripts cannot be shown to cover every rule. It therefore cannot prove that a rule is implemented as its approved definition states. Whether a rule is a good rule is a different question from whether it is implemented as written.

## Decision

1. **Contract.** A rule's contract is its text in `bashcheck/data/rules.json` which since decision 011 states the approved definitions. The standard is the axiom.
2. **Proof of implementation.** Each rule's definition is split into numbered clauses. Each clause has a positive file and a negative file. For the positive file, the rule must report nothing. For the negative file, the rule must report the expected finding, and only because of that clause. A manifest maps clauses to files. A test fails when a clause lacks either file. It also fails when any file gives a result other than the recorded one. If every rule passes all its clause files, each rule is complete and correct as defined.
3. **Correctness of the rules themselves is a separate question.** Evidence from real scripts (a false alarm, a missed fault) is a proposal to amend the standard, not a defect in a class. The checker's behaviour is never changed because of it without approval.
4. **Amendment.** A rule may be modified, removed (unlikely) or added only by a new version of the standard, approved by Jon Belinfante, with a `CHANGELOG.md` entry (AC18). The rule's definition, clause list and clause files change in the same release. There are no waivers and no switches (see F5 and F10 in the Product Requirements Document (PRD)).

## Consequences

- Clause files and the manifest are written before any real-script run.
- Findings from real scripts are reported to Jon as proposed amendments, with the script and rule named.
- The coverage report (clauses with both files, by rule) becomes part of the replacement gate.
