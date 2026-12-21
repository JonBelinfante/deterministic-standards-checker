# Deterministic Standards Checker

<!-- toc -->

- [One standard, one answer, every time](#one-standard-one-answer-every-time)
- [What it does](#what-it-does)
- [Why it matters to you](#why-it-matters-to-you)
- [How we keep it honest](#how-we-keep-it-honest)
- [What it is not](#what-it-is-not)

<!-- tocstop -->

Status: Approved · 6 November 2026 · Jon Belinfante

## One standard, one answer, every time

Code now arrives from people and artificial intelligence (AI) agents, in volume. Reviewer opinion, a patchwork of linters or a language model still decides whether it is written to your standard. A language model may give a different answer on a second run.

The Deterministic Standards Checker is a single local program that answers one question: **is this code written to our house standard?** The answer is pass or fail, and it is the same on every machine, today and next year. It is one file with one checksum, and it needs only Python 3.9 or later on the machine: no packages, no network, no account.

## What it does

- Checks the *shape* of code: strict mode, quoting, banned constructs, naming, script structure. It does not run the code or judge whether it works.
- Gives every failure a rule identifier (ID), the principle behind it and a plain reason.
- Runs offline, in a pre-commit hook, in continuous integration (CI) or inside an agent's own loop.
- Emits one structured verdict format, so one pipeline step can drive every language.

Bash, Docker Compose and Dockerfile are released (version 1.1.0), and so is Python (version 1.0.0). Java follows as a separate binary.

## Why it matters to you

| Concern | What changes |
| --- | --- |
| **Review time** | Mechanical conformance is settled before a human looks. Reviewers spend time on design. |
| **AI-generated code** | Agents iterate to zero failures in their own loop. They don't declare their own work compliant. |
| **Model cost** | Style checks stop consuming frontier-model capacity. A small local model can write code, gated by the checker. |
| **Confidential code** | Nothing leaves the machine. No account, application programming interface (API), quota or uptime to depend on. |
| **Audit and drift** | A pinned, checksum-verified file gives the same verdict for the same version. A remote model can change without notice. |
| **Lock-in** | The checker doesn't depend on Claude or any vendor. A plugin is a thin wrapper. Swap the agent or model and the standard doesn't move. |

## How we keep it honest

- **Deterministic by design.** Same rules, configuration, files and version give byte-identical output. The checker reads no clock, locale, environment or network.
- **No waivers.** No "disable rule here" comments. Configuration tunes numeric thresholds only and can't switch a rule off.
- **Failures improve the standard.** A wrong rule is fixed in a new release, with a changelog of exactly which results changed and why.
- **Tested against a specification.** Every rule has passing and failing golden cases. A release that changes a result without a recorded reason is blocked.

## What it is not

It won't tell you whether code is correct, secure or fit for purpose. It checks only that code is written the way your standard says. It isn't right for teams who want per-project dialects or case-by-case exceptions.
