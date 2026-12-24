# Java build: remaining work

Recorded 24 December 2026, so the build can be resumed in a later session. The authority for decisions is `java-state.md`; this file is the plan for what is left. Cost figures are rough, from the agents' token use in the build so far: a family of about six rules costs roughly 0.7 to 1 million agent tokens (clause author to merge), plus about ten questions to Jon.

## Where it stands

About 73 of the 108 approved rules are merged on `build/java` (plan rows R-1 to R-16). In flight on 24 December: ERR (R-17), OPT (R-19) and API (R-20) implementers; IMM (R-18) samples being finished. Not started: DOC (R-21), CMT and CONC (R-22).

## Part 1: finish the 108 rules

| Step | Rules | What is left |
| --- | --- | --- |
| ERR, OPT, API | 18 | Implementer reports, verifier, merge |
| IMM | 6 | Samples for Q178, freeze, implement, verify, merge |
| DOC | 5 | Clause author, readings, freeze, implement, verify, merge |
| CMT and CONC | 6 | The same |

Each family follows the cycle in the `build-flavour` skill (section 7). Verifier rounds are the largest cost: where round one passes, add samples for the survivors and merge without a second round.

## Part 2: approved additions (about 25 to 35 rules, not yet drafted)

Each goes through the standard-drafter, Jon's sign-off on the wording, then the family cycle. The standard is amended in place (no release yet), so the rule count and family table change.

| Group | Rules | Notes |
| --- | --- | --- |
| Standard amendment (one batch) | none | Position rows: ERR-003, ERR-004 (once per definition), ERR-007, OPT-003 to 005, API-003 to 006, LAMBDA-002, CLS-006. Text: IMM-005 exempts `Map.ofEntries` (Q178). Jon sees the wording first |
| ANN | 4 | New family, ANN-001 to ANN-004 |
| Four extra rules | 4 | Empty statement; `switch` over an enum or string without `default`; modifier order (check overlap with LAY-011); assignment inside a condition |
| Six missing rules | 6 | Unused private member; empty block other than `catch`; `equals` without `hashCode`; `System.out` and `System.err` in library code; security basics; SQL built by concatenation |
| Boolean-method naming | 1 | `is`, `has`, `can` or `should` |
| DI-002 | 1 | No `...Impl` types in fields, parameters or returns (Q115) |
| The nine areas (Q116) | about 9 to 18 | Portability; deprecated boxing constructors; `==` between boxed types; tests; concurrency; strings; `serialVersionUID`; Javadoc; streams. The drafter proposes, Jon cuts the list before any clause work |
| Open question | 0 or 1 | Extend TYPE-001's list with `File*` streams, `ArrayDeque` and `PriorityQueue` (never answered) |

Option for Jon: release the 108-rule standard first and add Part 2 afterwards as a later version.

## Part 3: after all rules are merged

| Step | Content |
| --- | --- |
| Acceptance A-1 to A-6 | Hardener: determinism, safety, encoding and limit tests; 100 per cent line and branch coverage (pre-existing misses: `__main__.py`, `catalogue.py`, `cli.py`, `syntax/lex_numbers.py`, `syntax/parse.py`, `literals.py`); fix the parser's `_parenthesised` shadowing (`grammar_statements.py:152`), then drop the FLOW `_at()` workaround and add the unwrap loop to IDIOM-007; fix the `mutate` crash on TYPE-004; remove `newer.find_in_tokens`; Python-standard clean-up of the new Java tool files |
| Build and release preparation B-1 to B-6 | Single file, plugin, workflows. Jon adds `java-v*` to the GitHub rule "Release tags are fixed". Docs task updates the shared files that name the flavours |
| Validation V-1, V-2 | The 207 held-back files (`.agent/real-files/held-back/`), opened only after the checker is validated |
| Sign-off | dod-auditor, Jon's decisions, squash or not, release only if asked |
| Tidy | Re-save or retire the old freeze manifests; re-run the full branch gate on `main` after the last merge and read it from the file; retire the `judges_unparsed` shorthand; update the corpus-plan header |

## Edge cases not yet decided by Jon

IMP-004 block-comment blank line; NAME-011 anonymous classes; IMP-003 repeated `java.lang` and wildcard imports; the formatter flag name (Q136); the IDIOM-008, 009 and 010 narrower readings.

## Resuming

Read `CLAUDE.md`, `java-state.md` (last entries) and this file. The agent models in `.claude/agents/` say `opus` for the clause author, corpus author, researcher and dod-auditor; the Java build has overridden these with `sonnet` at each start.
