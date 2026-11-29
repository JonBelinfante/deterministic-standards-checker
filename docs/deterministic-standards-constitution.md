# Constitution

<!-- toc -->

- [P1. Fail predictably](#p1-fail-predictably)
- [P2. Explicit over implicit](#p2-explicit-over-implicit)
- [P3. Readable by the next person](#p3-readable-by-the-next-person)
- [P4. Consistent across the codebase](#p4-consistent-across-the-codebase)
- [P5. Simple over clever](#p5-simple-over-clever)
- [P6. Local and self-contained](#p6-local-and-self-contained)
- [P7. Separate configuration from code](#p7-separate-configuration-from-code)
- [P8. Observable: every run leaves a trail](#p8-observable-every-run-leaves-a-trail)
- [Rule of thumb for adding a rule](#rule-of-thumb-for-adding-a-rule)

<!-- tocstop -->

**Version 1.** Approved by Jon Belinfante, 6 November 2026. The version is a plain integer (section 7 of the Product Requirements Document (PRD)). Any change to a principle makes version 2.

These principles apply to every language flavour. Each rule in each checker cites the principle (or principles) it serves. They are about **how code is written**, not what it does when run.

## P1. Fail predictably

Code should stop loudly and early when something goes wrong, and never carry on in an unknown state. A reader should be able to tell from the text how it fails.

## P2. Explicit over implicit

Say what you mean. Declare kinds, scope, quoting and intent rather than relying on defaults, inference or the reader's memory of language quirks.

## P3. Readable by the next person

Code is read far more often than it is written. Structure, naming, layout and comments exist so a stranger can follow it without the author.

## P4. Consistent across the codebase

There is one way to write each thing. Two scripts that do the same job should look the same. Consistency makes deviation visible.

## P5. Simple over clever

Prefer the plain construct a newcomer recognises. Cleverness, indirection and dense one-liners cost more to read than they save to write. Where a rule makes complexity expensive, that is intended.

## P6. Local and self-contained

Code should not reach beyond itself to do its work: no fetching and executing unseen code, no hidden dependence on other files. What it needs from outside is declared in one place (P7), and nothing is followed or run without being named there. The same applies to the checker itself.

## P7. Separate configuration from code

Anything that differs between environments, and anything secret, lives outside the code and is imported at one declared point. The code says what it needs. The environment supplies the values.

This serves three ends:

- **Separation of concerns.** Logic stays the same from machine to machine. Deployment detail changes without editing the code.
- **Security.** Secrets and environment-specific addresses don't sit in source, in version control or in copies of the script.
- **Readability.** The list of inputs a script depends on is in one place, near the top, instead of scattered through the logic.

## P8. Observable: every run leaves a trail

When something fails, someone who wasn't there must be able to tell what happened, where, and why. Code records each run, and its failures point to their own location.

This serves four ends:

- **Tracing.** A failure reports where it happened (file, line, function), which command failed and with what status, not just that something went wrong.
- **A record of every run.** Every run is written to a log file, including runs that succeeded, so there is an audit trail. The smallest scripts append to one file; larger scripts write a new file for each run, so runs can be told apart and compared.
- **No re-running to diagnose.** The cause is in the log. Nobody has to reproduce the failure to see it.
- **Safe handover.** The next person, or an agent, can pick up a failed run from the trail alone.

Logs never record secrets (P7). The log is how the script reports on itself. It doesn't replace a clear message to the person running it.

For the checker itself, observability means every finding names its rule, principle, exact location and reason. The checker writes no run log of its own into the verdict, because determinism forbids anything time-dependent there. The caller decides where verdicts are kept (PRD section 18). When the caller asks, the checker also writes a trail of every rule execution to one named file. The trail records which rules ran on which file and what each found or why it did not apply. It also records the hashes that tie the result to the exact input and rules. The trail holds no times, so it is the same on every run and can be compared and audited (PRD section 11, decision 017).

## Rule of thumb for adding a rule

A rule belongs in the standard only if all five hold:

1. It cites the principle it serves.
2. It states **why** in plain words: what goes wrong without it, or what it protects. A rule that can't justify itself isn't admitted, because a standard is only just if its rules explain themselves. The checker shows this reason to the user in every failure.
3. Where a fix exists, it says **how to fix**, in a concrete form that itself complies with the standard. The standard is strict, never lenient, but it coaches.
4. It can be decided from the syntax tree, with no execution and no guessing at intent.
5. A legitimate, everyday script can comply without contortion.
