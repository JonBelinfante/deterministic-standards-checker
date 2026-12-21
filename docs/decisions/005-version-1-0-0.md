# Repository decision 005. Version 1.0.0: what it is, and what it leaves for later

<!-- toc -->

- [Decision](#decision)
- [Deferred or accepted for 1.0.0](#deferred-or-accepted-for-100)
- [Closed on the way to 1.0.0](#closed-on-the-way-to-100)
- [Why](#why)

<!-- tocstop -->

Status: **agreed by Jon, 29 November 2026** ("keep as is", "leave it as assessed", "Windows is out of scope", "approve the Compose line", "the clause lists are approved").

## Decision

1. **Version 1.0.0 is the first stable release of all three checkers,** released together on 28 November 2026: Bash `v1.0.0` (standard version 8, 170 rules), Docker Compose `compose-v1.0.0` (standard version 1, 43 rules) and Dockerfile `dockerfile-v1.0.0` (standard version 1, 52 rules). The version marks the state of the work and not a change of any rule. Each flavour's Definition of Done (`docs/definition-of-done.md` in its folder) verifies its requirements and has Jon's sign-off block.
2. **The release tags sit on the last commit of 29 November 2026.** They were moved there, so the tag, `main` and the documents agree. The released checker files were rebuilt from that commit and are byte-identical to the published ones, and the three release workflows passed on the moved tags. A repository rule now stops release tags (`v*`, `compose-v*`, `dockerfile-v*`) being updated or deleted, so a published release stays fixed. A new tag can still be created.
3. **The repository is public under the Apache License 2.0.** It was published as a fresh repository, because GitHub keeps every pull request as a hidden ref that a force-push cannot rewrite, and the old history carried a personal email address. The history was rewritten to the GitHub noreply address with the content unchanged (the trees of `main` and of every tag were identical), the old repository was deleted, and the 18 Releases were re-created with their files. The scan (gitleaks 8.30.1) found no leaks; four deliberately planted fake tokens in the Dockerfile corpus are listed in `.gitleaksignore`.
4. **Feedback is welcome and changes are not accepted.** Issues (with a form for a concern about a rule) and Discussions are open. Pull requests are closed without being merged (`CONTRIBUTING.md`), and anyone may clone and fork. `main` is protected against force pushes and deletion.
5. **Authorship.** The project is designed and directed by Jon Belinfante and implemented with Claude as a coding assistant, on purpose. `NOTICE`, the README and `CITATION.cff` say so. The source files carry no per-file header: the git history, with its `Co-Authored-By` lines, is the record. `CITATION.cff` carries no version, because the repository holds three checkers with their own versions.
6. **Security.** `SECURITY.md` and the README section "Is it safe to run?" state what the checkers do and do not do. There has been no independent security audit. Private vulnerability reporting is not switched on.

## Deferred or accepted for 1.0.0

Each is recorded in the Definition of Done of its flavour. None changes what 1.0.0 claims.

| Item | Decision |
| --- | --- |
| Validation on real public Dockerfiles (Dockerfile) | Deferred. The 132-file corpus is authored, so it carries its authors' biases. |
| Runs on macOS, Python 3.13 and the Python 3.9 to 3.14 matrix | Deferred. CI runs Ubuntu (Python 3.9), and Ubuntu and macOS (3.9 and 3.13) for Bash. |
| Windows, including Git Bash and a Windows Dockerfile profile | Out of scope. No Windows work is planned. |
| A Bash file-size growth test, and more whole compliant scripts | Deferred. |
| A machine check of the fix wording | Assessed and not built: most snippets need a hand-written context. The worked examples the skills teach are tested to conform. |
| Mutation checks | Not planned. |
| Branch coverage counts arcs, not the parts of a boolean expression | Accepted as a known limit. |
| The Compose plugin archive of 1.0.0 carries the earlier "not yet approved" line | Accepted. The next release carries the approved text. |
| RUN-009 does not count a pipe written inside a quoted string | Accepted as a limit of the rule. |

## Closed on the way to 1.0.0

The requirements AC1 to AC22 are met or not applicable in each flavour. In particular: the plugin of each flavour gives the same output as a plain command (compared byte for byte on 2,248 samples); the changelog rule for golden changes is checked in CI (`changelog-check.yml`); the Compose parser is fed random input (`test_parser_fuzz.py`); the Compose standard and the Dockerfile clause lists are approved; `SHELL` is not inherited across a `FROM` of another image but is by a stage built from a stage, tested with a real Docker build (PRD section 19, question 2).

## Why

A first release should say plainly what it covers. The deferred items are real work, but none of them changes a verdict or a requirement, and each is written down with what would close it, so a later release can take them up in the order Jon chooses.
