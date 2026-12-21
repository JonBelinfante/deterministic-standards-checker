# java: journal

Append-only. Each entry: what happened, the evidence, then what comes next.

## 21 December 2026 — Java build started on build/java
Jon asked for Java as the next flavour, chosen over Rust (Rust macros hide logic in token trees, which a checker that never expands input cannot see). He confirmed Java 21 as the baseline, the five inputs (A to E) and the additions recorded in java-state.md, and the names. He installed JDK 21 (java and javac 21.0.13.1); the checker does not depend on it.

Preconditions: the tree was clean, the agents and `new_flavour.py` are at HEAD, and `worktree.baseRef` is `head`. The setup check passed. The first agent's worktree started at f249620f and `/etc/hosts` was refused by `guard.py`. A second run in a live worktree could read the brief and was refused the main checkout's `CLAUDE.md`, `/etc/hosts` and a file in another worktree. An earlier second run was not counted, because its worktree had been cleaned up and it ran in the main checkout.

Agent model pins changed and pushed to `main` first (f249620f); no workflow runs, as no path filter matched.

`java/docs/design/flavour-record.json` written; `rules_lint` lists java.

Next: start the researcher. Nothing is waiting on Jon.

## 21 December 2026 — researcher finished (java-research)
The researcher stopped at its 80-turn limit with the sources saved but no report, so it was resumed to write `java/docs/design/java-standard-initial-thoughts.md` and report. Its first report failed `report_check` (`gates` held a string); the same agent corrected it. The saved report, `.agent/reports/java-research.json`, passes `report_check researcher`, and `source_register check` passes on 40 sources. The only changes outside `java/docs/design/` were none; the agent worked in the main checkout, not a worktree (its fence allows only `java/docs/design/`).

It raised: the hook refused `progress init`, so no progress file exists; licences to judge (PMD, google-java-format, Oracle terms; SonarJava's rules were not used); some fetched answers were completed from the fetch tool's knowledge and are marked "not on the page"; the proposed proxy set has no Java 21 code (petclinic and langchain4j are Java 17, jsoup Java 8; Helidon 4.x, the only Java 21 repository, is held back).

Proposed real files: spring-petclinic, jsoup and langchain4j-core (proxy); Helidon webserver and gson (held back).

Next: Jon approves the real files. Nothing is downloaded yet.

## 21 December 2026 — a Java 21 proxy repository proposed (java-research-2)
Jon asked for one Java 21 repository for the proxy set, keeping Helidon held back, and chose a single Java 21 baseline (no Java 17 standard version). The researcher recommended apache/tomcat at b8eff30a, path `java/org/apache/coyote/**` (93 files, Apache-2.0, build sets release 21). Rejected: ta4j (release 25), Jlama (`--enable-preview`); second candidate storm-framework (mixed Kotlin, generated code). Caveats it raised: 93 files is low; only one file was checked and it has `instanceof` patterns but no records or switch expressions. `report_check` and `source_register check` pass (41 sources); only files in `java/docs/design/` changed. `java-standard-initial-thoughts.md` still says the proxy set has no Java 21 code and needs updating.

Next: Jon decides whether Tomcat coyote is the Java 21 proxy repository, or whether to widen it or look again.

## 21 December 2026 — real files approved and downloaded
Jon approved Tomcat (`coyote` and `catalina`) as the Java 21 proxy repository and, with it, the proposed set. The files were downloaded per the runbook, filtered by the manifest's `paths` (petclinic 30, jsoup 102, langchain4j 498, Tomcat 702 as proxy; Helidon 120 and gson 87 held back; 1,539 in `real-files.json`). A regex count (not a parse) of the proxy files found records in 23 Tomcat files, switch arrow labels in 32, switch expressions in 17, `instanceof` patterns in 93, type patterns in `case` in 3, one text block and no `var`; langchain4j has `var` and text blocks; jsoup and petclinic have none of the modern syntax. Pattern `switch`, text blocks and `var` are thin in the proxy set.

Next: standard-drafter, stage draft.
