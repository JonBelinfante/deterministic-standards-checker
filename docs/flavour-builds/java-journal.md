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

## 21 December 2026 — standard drafted (java-draft)
The standard-drafter wrote `java-standard-rule-families.md` (393 lines), `java-standard-decisions.md` and `java-standard-candidates.json` (110 candidate rules in 18 families: STRUCT, LAY, NAME, IMP, TYPE, FUNC, NUM, FLOW, IDIOM, LAMBDA, CLS, ERR, IMM, OPT, API, CONC, DOC, CMT). `report_check standard-drafter` and `rules_lint java --draft --register` pass; only those three files changed. No firm addition was dropped. It deviated from the researcher on one reading: Enumeration is left off the legacy list, because Servlet, JNDI and ResourceBundle APIs return it. The report was taken from the agent's transcript, not retyped.

It raised: the progress tool is refused by the hook; no real file has a `// java-kind:` line, so the proxy tester must judge each file as library (or application if it has `main`) and not judge STRUCT-003; rules likely not testable on real code (IDIOM-005, 006, 007, STRUCT-002, 003, NAME-010 and every kind-T rule); thin sources for `Objects.requireNonNullElse`, try-with-resources, streams and the kind convention; the google-java-format licence is unread; OPT-002 and LAMBDA-003 are the likeliest to flag acceptable code.

Next: proxy-tester on 58 rules (seed 1, sample size 20).

## 21 December 2026 — proxy test done (java-proxy)
The proxy-tester ran detectors on 1,332 proxy files (seed 1, sample 20) in eight batches: 35 keep, 18 narrow, 4 drop (OPT-004, LAMBDA-003, LAMBDA-004, CLS-003) and 1 not tested (STRUCT-009, needs the file path, which `proxy_run` does not pass). Its first report had 14 rules untested, including every CLS rule (Jon's single-responsibility proxies); it was sent back to run them in small batches, then to fix `gates` and `recommendation`, and the final report passes `report_check`. Only `java/docs/design/` changed (the test document and `proxy/` detector scripts).

Findings for Jon: 81 per cent of files fail the 100-column line (LAY-005), 11 per cent the 500-line file, 53 per cent group imports with blank lines; DOC-001 fails about one file in five; many rules flag code that frameworks cannot avoid (reflection, threads, forced `Enumeration`/`StringBuffer`); CLS-001 to CLS-004 and LAMBDA-004 rest on two or three read hits each; TYPE-002 and LAMBDA-001 found nothing, so they test nothing. Tomcat is Java 17 in style, so Java 21 idioms were read against little code. Limit: `proxy_run` output over about 30 KB is unreadable to an agent, so runs go in batches.

Next: the drafter revises the candidates on this evidence. Rules that are Jon's firm additions are not dropped by the drafter; drops are listed as decisions for Jon.

## 21 December 2026 — draft revised on the proxy evidence (java-revise)
The drafter narrowed 17 rules and dropped none. The four drops the proxy test recommends (OPT-004, CLS-003, LAMBDA-003, LAMBDA-004) are Jon's inputs or firm additions, so each stays in `java-standard-candidates.json` marked PROPOSED FOR DROP (decisions D2 to D5). It declined two suggested narrowings: API-006 (the exemption would cover every `setAccessible` call and empty the rule) and CLS-004 (it would remove Manager, a word Jon named). `report_check standard-drafter` and `rules_lint --draft` pass; only the three drafter files changed. The narrowed rules were not re-run. Thin evidence or none: STRUCT-009, TYPE-002, LAMBDA-001, CLS-001 to CLS-004, LAMBDA-004, ERR-006, IDIOM-008, LAMBDA-002, IDIOM-003, API-002, IMP-002, IMM-005; not exercised at all: IDIOM-005 to 007, STRUCT-002, STRUCT-003, NAME-010 and every kind-T rule. `java-standard-initial-thoughts.md` is still out of date on the Java 21 proxy code.

Next: Jon decides the open items, one at a time.

## 2026-12-21 — decisions taken; sources filled; narrowed rules re-run
Jon took every open decision (A1 to D17, recorded in java-state.md). Research-3 and research-4 added 14 sources (55 in the register), pinned Checkstyle 14.5.0 and read the licences. Proxy-2 re-ran 23 rules on 1,332 files; reports pass report_check. Open for Jon from proxy-2: NUM-001 (still 1,374 hits in 209 files; 38 per cent of the 40 read acceptable), OPT-001 (@Override exemption), IMM-005 (copy name pattern), ERR-006 (widen).
Next: Jon decides those four, then the drafter writes the approved standard.

## 2026-12-22 — standard approved
Jon took every open decision (A1 to D17, E1 to E7, CLS-001, NAME-011 and its source), read java/docs/java-standard.md and approved it as standard version 1 (108 rules in 18 families); the first checker release is to be 0.1.0. rules-approved.json passes rules_lint. The register holds 54 sources.
Next: draft the PRD amendment (A1) for Jon's approval, then the architect.

## 2026-12-22 — PRD amendment v1.9 applied
Jon approved the amendment as drafted and widened AC23 and AC24 to the Java checker. Applied to the PRD (version 1.9) and recorded as Repository decision 010. Next: the architect.

## 2026-12-22 — design approved
Jon answered the architect's eleven readings (all as recommended) and approved the solution design, test strategy and delivery plan (81 tasks). Next: the corpus plan, as a separate stop.

## 2026-12-31 — Java 0.2.0 verified
Jon approved the twelve changes of the real-repository trial (30 December), six readings, the reasons, the freeze of the amended samples, and four rounds of extra samples for mutation survivors. Re-frozen four times with Jon's approval (0.2.0b to 0.2.0e, final SHA-256 158823295d4eff8705f5696daee396d5cc08d0a3a3a6e05c3d685589b7684b59). The verifier failed round 1 (frozen test_golden.py changed: one line, the file name passed to the parser), round 2 (two uncovered arcs; one dead branch removed, one tested), and passed round 6. The mutate tool loops on three ERR-002 mutants (errors.py lines 74 and 77): a tool defect, not a rule defect. On java_legendary_utilities: 11 findings, was 71, none new; all six module-info.java pass.
Next: full evidence run, then Jon decides the push, pull request, merge and release.
