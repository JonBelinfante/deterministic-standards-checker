# Dockerfile decision 002. Embedded shell, and the PRD amendment it needs

<!-- toc -->

- [The conflict](#the-conflict)
- [Why](#why)
- [Decided with it](#decided-with-it)
- [Consequences if approved](#consequences-if-approved)

<!-- tocstop -->

Status: **agreed by Jon, 21 November 2026, and applied as the Product Requirements Document (PRD) v1.6** (the PRD changes are listed below).

## The conflict

Jon decided on 21 November 2026 (Dockerfile decision 001, item 1). A `RUN` may hold only simple shell, judged by Dockerfile-specific rules. Anything complex is a script held outside the Dockerfile, checked by the Bash checker, and the Dockerfile only runs it. The PRD says something different about the Dockerfile checker:

| PRD place | What it says now | What the decision needs |
| --- | --- | --- |
| Section 7, UC3 | "The Dockerfile checker holds the embedded shell to the full bash construct rules, and the chain fails." | "...holds the embedded shell to the Dockerfile standard's simple-shell rules, and the chain fails." The outcome is unchanged. Logic moves to a checked script, and a simple pinned install with cleanup passes. |
| Section 8, product structure | "Shared bash rule library: compiled into both the Bash and Dockerfile checkers (shell inside `RUN` is held to the full bash construct rules)." | Delete the item. The binaries stay independent; the Dockerfile checker has no Bash rules inside it. |
| Section 10, verdict | A nested location for embedded shell, "for example Dockerfile line plus position inside the `RUN`". | The nested location stays in the contract for any flavour that embeds code. The Dockerfile checker does not use it: it never judges the inside of a script, and a finding inside a `RUN` is located by the `RUN` line and column. |
| Section 11, header | "A Dockerfile verdict also carries the version of the bash rule library embedded in it." | Delete. There is no embedded library. |
| Section 13, fragment profile | "Fragment profile: construct rules only, for shell embedded elsewhere (Dockerfile `RUN`)." | No change to the Bash checker. The fragment profile stays defined and unused by Dockerfile version 1. |
| Section 14, Dockerfile | Shell in `RUN` is "held to the **full bash construct rules** (fragment profile)"; strict mode by "one `SHELL` instruction per build stage, carrying the shell and its strict flags"; "the shell must be bash". | Shell in `RUN` is judged by RUN-001 to RUN-008 (the simple-shell rules). No `SHELL` instruction is required. The shell is judged only when the effective shell is `/bin/sh` or bash; any other `SHELL` is not judged. |
| Section 16, AC19 | "Shell inside `RUN` produces the same findings as the same shell checked by the Bash checker under the fragment profile." | "A `RUN` beyond the simple limits is reported by the RUN rules, and the fix says to move it to a script. The call to a script is judged (an absolute path, no `sh -c` wrapper); the script's contents never are." |
| Section 16, AC20 | "Findings inside embedded shell report a nested location." | Not applicable to the Dockerfile checker (see section 10 above). |
| Section 16, AC21 | "A comfort corpus of everyday Dockerfiles passes, including a simple pinned install with cleanup." | Unchanged. |
| Section 18, decisions | "Dockerfile verdict cites two versions", "Strict mode in Dockerfiles" and "Shell in Dockerfiles: Bash is required." | Replace these three with the decisions above. |

## Why

- **Independence.** Compiling the Bash rules into a second binary makes the two release together and doubles what a Bash rule change must be tested against. Compose decision 001 already chose independence for the third flavour; the Dockerfile flavour is the same.
- **The intent of UC3 is kept.** Long inline shell is made expensive; logic moves into a standalone script that the Bash checker holds to the full standard; a simple install passes with no ceremony. Only the mechanism changes: a handful of Dockerfile rules instead of the whole Bash rule set run on a fragment.
- **A fragment profile on a `RUN` was never going to fit.** The Bash standard's rules are about whole scripts (header, strict mode, `main`, tiers); the construct rules on a one-line `RUN` would either flag everything or need a second rule set (the PRD itself refuses a Portable Operating System Interface (POSIX) subset for that reason).

## Decided with it

- **Pipes and failure (decided 21 November 2026: add the rule).** Without `pipefail`, a pipe hides a failure on its left side (`curl ... | tar -x` succeeds if `tar` does). RUN-004 allows a pipe into `sha256sum`, `gpg` or `tar`. The PRD's `SHELL`-per-stage strict-mode requirement would have covered this. Jon approved a rule that a `RUN` containing a pipe comes after a `SHELL` naming a shell with `-o pipefail` (corpus file `56-shell-pipefail` shows the form). It is RUN-009, with a failing file (`F-RUN-07`, a pipe with no `pipefail`).
- **The PRD became v1.6**, as for v1.4 and v1.5 (21 November 2026).

## Consequences if approved

- The Dockerfile verdict has no nested locations and no second version in its header.
- The Dockerfile checker never imports or runs `bashcheck`. The caller runs each checker on its own file.
- AC19 and AC20 are rewritten or marked not applicable in the Dockerfile test strategy.
