# java: journal

Append-only. Each entry: what happened, the evidence, then what comes next.

## 21 December 2026 — Java build started on build/java
Jon asked for Java as the next flavour, chosen over Rust (Rust macros hide logic in token trees, which a checker that never expands input cannot see). He confirmed Java 21 as the baseline, the five inputs (A to E) and the additions recorded in java-state.md, and the names. He installed JDK 21 (java and javac 21.0.13.1); the checker does not depend on it.

Preconditions: the tree was clean, the agents and `new_flavour.py` are at HEAD, and `worktree.baseRef` is `head`. The setup check passed. The first agent's worktree started at f249620f and `/etc/hosts` was refused by `guard.py`. A second run in a live worktree could read the brief and was refused the main checkout's `CLAUDE.md`, `/etc/hosts` and a file in another worktree. An earlier second run was not counted, because its worktree had been cleaned up and it ran in the main checkout.

Agent model pins changed and pushed to `main` first (f249620f); no workflow runs, as no path filter matched.

`java/docs/design/flavour-record.json` written; `rules_lint` lists java.

Next: start the researcher. Nothing is waiting on Jon.
