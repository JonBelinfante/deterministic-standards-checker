# Proposal: A deterministic standard for the code you write and the code your agents write

<!-- toc -->

- [1. The problem](#1-the-problem)
- [2. The proposal](#2-the-proposal)
- [3. Deterministic by design](#3-deterministic-by-design)
  - [How it is built in, not bolted on](#how-it-is-built-in-not-bolted-on)
  - [What this gives you](#what-this-gives-you)
  - [How we test it](#how-we-test-it)
  - [What determinism does not mean](#what-determinism-does-not-mean)
- [4. Benefits](#4-benefits)
  - [Consistent decisions, with reasons](#consistent-decisions-with-reasons)
  - [A usable gate for AI agents](#a-usable-gate-for-ai-agents)
  - [Less spend on frontier models](#less-spend-on-frontier-models)
  - [Source stays on your machine](#source-stays-on-your-machine)
  - [No drift](#no-drift)
  - [No lock-in](#no-lock-in)
- [5. Features](#5-features)
  - [The checker](#the-checker)
  - [Safety](#safety)
  - [Delivery](#delivery)
- [6. Roadmap](#6-roadmap)
- [7. How we prove it works](#7-how-we-prove-it-works)
- [8. What happens when something goes wrong](#8-what-happens-when-something-goes-wrong)
- [9. Who this is for, and who it isn't](#9-who-this-is-for-and-who-it-isnt)
- [10. Terms and engagement](#10-terms-and-engagement)
- [11. Next step](#11-next-step)

<!-- tocstop -->

**Deterministic Standards Checker** · Draft · 6 November 2026 · Prepared by Jon Belinfante

> Status note: this is the proposal written before the build. The product is built: Bash, Docker Compose, Dockerfile and Python are released, and Bash, Compose and Dockerfile each have a [definition of done](../bash/docs/definition-of-done.md) that checks its requirements. The text below describes what the Bash release was specified to do and the tests that prove it. Items in [square brackets] are to be completed before this goes to a client.
>
> Update 12 November 2026: the Bash release is built, in Python (standard library only), and delivered as one checksum-verified file that needs a supported Python. Read "binary" below as that file (Product Requirements Document (PRD) v1.3, decision 008).

---

## 1. The problem

Consistency of style and structure matters for readability and maintenance. It is usually enforced in one of three weak ways.

- **Convention and review.** The standard lives in documents and people's heads. One reviewer accepts what another rejects.
- **Existing linters.** They check many mechanical things, but each has its own vocabulary and defaults. None is organised around your principles, so a failure says what was flagged, not why it matters. A team ends up with several unrelated rule sets.
- **Asking a language model to review.** The answer isn't repeatable. It depends on a remote service, source code leaves the machine, and model capacity is spent on checks that are mechanical.

Artificial intelligence (AI) agents now write code in volume, which makes all three worse.

## 2. The proposal

One local program that decides, for every in-scope file, whether it is written to your house standard. Yes or no. The same answer on any machine, for the same file, rule set and version.

It is a single file per language with one checksum, and a thin optional plugin for Claude. The Bash release needs Python 3.9 or later on the machine and nothing else: no packages, no network and no account.

## 3. Deterministic by design

Determinism is the property the rest of the product depends on. It is what turns the checker from an opinion into an authority: compliance means reaching zero failures, with nothing to negotiate.

**The guarantee:** the same rules, configuration, input files and checker version always produce byte-identical output.

### How it is built in, not bolted on

The verdict is a function of a closed set of four inputs: the rules, the configuration, the files and the checker version. Nothing else is allowed in.

| The checker never reads | So the verdict can't vary with |
| --- | --- |
| Clock | Time of day, date |
| Environment variables | Who ran it, or from which shell |
| Locale | Language or regional settings |
| Hostname | Which machine ran it |
| Network | Connectivity, a vendor's availability or a remote model update |
| Files outside its declared inputs | What else happens to be on disk |

The same discipline applies to how the answer is produced.

- **No model in the decision.** There is no language model and no probabilistic component anywhere in the verdict path.
- **Rules are pure functions over a syntax tree.** Given the same tree, a rule gives the same result. There is no text-pattern guesswork.
- **Stable ordering.** Files and findings are sorted independently of filesystem order.
- **No timing-dependent parallelism.** Results never depend on which thread finishes first.
- **No floating-point scores.** The result is pass or fail, never a number that could round differently.
- **Explicit input handling.** Line endings and encodings follow a documented rule rather than platform defaults.
- **Relative paths.** Output paths are relative to a declared root, so the working directory doesn't leak into the verdict.
- **Pinned parser, one hash.** The parser is part of the package and the file is checksum-verified, so "same version" means the same bytes.

### What this gives you

- **Reproducible verdicts.** Anyone can re-run a check and get the same answer, which gives you an audit trail you can defend.
- **No drift.** A hosted model can change behaviour without notice. A pinned binary can't. Last year's verdict still holds for the version that produced it.
- **Safe to automate.** An agent or pipeline can retry, cache or compare results without worrying about flaky outcomes.
- **Disputes end quickly.** If two people disagree about a result, they run it again.

### How we test it

Determinism is a tested property, not a claim. The Bash release is accepted only when output is byte-identical across at least two operating systems, with files supplied in different orders. Output must also be identical under different locales, working directories, environments, hostnames and times of day. Network-blocked and file-access-traced runs confirm nothing outside the declared inputs is touched. Any determinism violation is a release blocker.

### What determinism does not mean

Determinism means the answer is repeatable. It doesn't mean the answer is correct in every sense. The checker judges how code is written, not whether it works. Where a rule gives the wrong answer on legitimate code, the fix is a new tool release with a changelog entry, so the answer stays repeatable at every version.

## 4. Benefits

### Consistent decisions, with reasons
Every failure cites a rule identifier (ID), the principle it serves and a plain explanation. Reviewers stop arguing about style, and new joiners can learn why a rule exists instead of absorbing it by osmosis.

### A usable gate for AI agents
An agent runs the checker after writing a file, reads the structured verdict and fixes failures until it reaches zero. Compliance is a measurable state, not an agent's opinion of its own work.

### Less spend on frontier models
A program checks quoting, strict mode, banned constructs and script structure at negligible marginal cost. Frontier models keep the judgment work: design, naming quality and trade-offs. A small local model can write code that the checker gates, so model size stops being a trust question.

### Source stays on your machine
Nothing is sent anywhere. That matters for confidential, client and regulated code, and for network-restricted environments.

### No drift
A checksum-verified binary gives the same verdict next year as today. Upgrades are deliberate: you pin a version and move it on purpose.

### No lock-in
The contract is "run a command, read a structured verdict". Any editor, hook, continuous integration (CI) system or agent framework can do that. Changing agent, model or vendor changes nothing about what is acceptable.

## 5. Features

### The checker

| Feature | What it means in practice |
| --- | --- |
| Parses to a syntax tree | Rules examine structure, not text patterns, so they are harder to fool and produce fewer false positives than regex checks. |
| Construct and file-level rules | Checks individual constructs and whole-script structure: header, declared kind, strict mode first, constants, functions, single entry point that runs last. |
| Pass or fail only | No warning tier and no "cannot determine". Input it can't parse fails under its own rule. |
| Self-describing | Every rule carries its ID, principle and rationale inside the binary, and the binary can list them. |
| Structured verdict | Rule ID, principle, location, reason and result in a documented machine-readable format, plus a human-readable rendering of the same findings. |
| Nested locations | Findings in shell embedded in other files report both positions, such as a Dockerfile line and the position inside the `RUN`. |
| Version stamping | Every verdict states the checker version and the constitution version. Wording is "conforms to standard X, version Y", never "this script is good". |
| Declared script kind | A file states whether it is an executable or a sourced library. The checker doesn't guess. |
| Thin configuration | Numeric thresholds only, such as maximum line or function length. Configuration can't disable a rule or redefine what is acceptable. |

### Safety

- Never executes, sources or evaluates the input. Referenced files aren't followed.
- No inline waivers. Nothing in a script can switch a rule off.
- Determinism is covered in section 3.

### Delivery

- Standalone binary per language. Runs from a terminal, pre-commit hook or CI.
- Open source under the Apache License 2.0: the source, the binaries, the plugin and the documentation. Each release carries the licence (LICENSE) and the notice (NOTICE).
- Checksum published with each release, so "same tool" can be verified.
- Optional Claude plugin that runs the binary after a file is written or edited and returns the verdict. It carries no rules of its own, and replacing it with a plain pre-commit hook gives identical verdicts.

## 6. Roadmap

| Release | Scope |
| --- | --- |
| **1. Bash** | Construct rules and whole-script structure, shared verdict contract, plugin. |
| **2. Dockerfile** | Shell inside `RUN` held to the same bash rules, plus a stage-level `SHELL` strict-mode check. Simple pinned installs pass without ceremony. Long inline shell fails, pushing logic into checked scripts. |
| **3. Compose** | Bans anchors, aliases, merge keys and multi-document files, so every service is read where it is spelled out. |
| **4 and 5. Python, Java** | Same contract and principles. Implementation language per binary chosen to keep it self-contained. |

Dates: [to be agreed once the Bash design is signed off].

## 7. How we prove it works

These are the acceptance tests for the Bash release.

- Byte-identical output across at least two operating systems, with files in different orders, locales, working directories, environments, hostnames and times of day.
- Network blocked and file access traced: no calls and no reads outside the declared inputs.
- Every rule has at least one passing and one failing golden case.
- Inputs that would cause side effects if run are checked without any being triggered.
- A corpus of everyday compliant scripts passes in full.
- A release that changes any golden result is blocked unless the changelog says what changed and why.
- The file runs on a clean machine that has only Python 3.9 or later installed.

## 8. What happens when something goes wrong

A failure is a question to the whole system. There are three ways to resolve it, and each is recorded with the reason.

1. Fix the code.
2. Adjust the thin configuration.
3. Release a new version of the tool, when the rule was wrong, crude or missing a distinction.

If the same rule keeps being configured around, that is treated as evidence the rule is wrong. Old scripts stay valid against the version they were checked with until you choose to upgrade.

## 9. Who this is for, and who it isn't

**A good fit:** teams with a single house standard they want enforced consistently, teams using AI agents to write scripts, and teams working with confidential code or offline.

**Not a fit:** teams who want per-project dialects or inline exceptions, or who expect a tool to judge correctness, security outcomes or intent. The checker deliberately doesn't.

## 10. Terms and engagement

- **Pricing model:** Free. The checker is open source under the Apache License 2.0, so you may use, change and share it at no charge.
- **Licence:** Apache License 2.0. You may use, modify and redistribute the checker, including commercially, under the terms of the licence. Each release carries the licence and a notice. The project does not accept outside changes (see CONTRIBUTING.md); you may fork it.
- **Trial:** No pilot or agreement is needed. Try the checker on your own scripts, Dockerfiles and Compose files.
- **Your files:** You own the verdict files and your own configuration.

## 11. Next step

Read the rules, and try the checker on your own scripts, Dockerfiles and Compose files. If a rule does not apply to your organisation, tell us the concern and the case it does not fit. We will reply within one working day. [contact details to add]
