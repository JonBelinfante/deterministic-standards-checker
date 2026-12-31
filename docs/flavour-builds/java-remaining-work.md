# Java build: remaining work

Rewritten 30 December 2026. The authority for decisions is `java-state.md`; this file is the list of what is left. Nothing is tagged or released. `build/java` was pushed once, at `f5275e24` (draft pull request 48); the commits made since are not pushed.

## Where it stands

All 135 rules in 21 families are implemented and merged on `build/java`. Acceptance, build and release preparation, validation on the held-back real files (V-1, by sampling) and the definition of done (V-2) are done, and Jon signed the definition of done on 29 December 2026. Jon decided to keep the checkpoint commits for now (no squash).

On 30 December 2026 the checker was audited against the design and the constitution, and the findings were put to Jon one at a time. Findings 1 to 11 are decided and applied: a parser fault and a link loop give exit 3 and exit 2; the verdict names the kind of each file; the optional trail (`--trail FILE`, Java decision 016); the syntax-error location kept as an exception (017); the reasons of 22 rules and three fix texts rewritten; seven principle links corrected; P7 and P8 recorded as thin (018); the import order recorded as different from google-java-format (019); three small guards. Finding 12 is the stale documents, updated on the same day.

## Left to do

| Step | What is left | Who |
| --- | --- | --- |
| Evidence | Re-run `dod_evidence java` (about 13 minutes) so the definition of done matches the changed code, then write its counts | orchestrator |
| Push | Whether to push `build/java`. That updates draft pull request 48 and starts `java-test.yml`. Not done until Jon asks | Jon |
| Release | Only when Jon asks. `java-v*` is already in the GitHub rule "Release tags are fixed" | Jon |

## Open and accepted (not for now)

1. **The plugin** has not been run live in Claude Code. AC16 can be shown only after a release, and `java-release.yml` has never run.
2. **Untested claim.** That the built file runs on a runner with no Java is the design of the `clean` job. It was not shown on a machine without Java. The word "proved" is not used for it.
3. **Mutation.** Seven mutants survive (six in TYPE-004, one in STRUCT-007). They were judged equivalent by reading, not proven.
4. **Fix examples.** Of 159 pieces of code in backticks in the fix texts, 100 were checked by the checker. 55 bare words or fragments were not tested, and 4 are "not this" examples.
5. **Open from the reasons proposal** (`java/docs/design/java-why-rewrite.md`): text or fix changes for NAME-011, SEC-002, SEC-003 and DOC-007; build notes in API-001, API-002, STRUCT-007, ANN-001 and FUNC-001; reasons for CLS-007, ANN-003 and ANN-004; gaps in the harm stated by SEC-001, SEC-002 and SEC-003. Each needs Jon's approval.
6. **Principle links.** SEC-002 and ten weak links (LAY-002, STRUCT-008, IMM-001, SEC-001, SEC-004, CLS-005, API-002, IDIOM-009, OPT-004, API-005) stand as judgement calls.
7. **The 62 scripts under `java/docs/design/proxy/`** do not conform to the Python standard. They are outside scope.
8. **`tools/test_tools.py`** has a Python-standard finding (more than 500 lines) that predates the Java build.
9. **`SECURITY.md`** names stale Bash and Python versions (not Java's).

## Retrospective changes to do (not for now)

1. **GitHub macOS runners.** On 29 December 2026 macOS jobs of `java-test.yml` waited the full 15 minutes for a runner and were failed with no steps run, in 4 of 8 attempts. Ubuntu jobs never waited. `ci.yml`, `markdown-test.yml` and `python-test.yml` also use macOS. Review the setup for every flavour as its own task. Options: make macOS non-blocking (Ubuntu decides pass or fail); use a fixed older macOS image; run macOS only at release; leave it and rerun by hand. Recommended: make macOS non-blocking, in every workflow.
2. **`compare` and `clean` in `java-test.yml`** need every test cell, so one macOS timeout skips them. Part of item 1.
3. **Cell count** (four) is written in the definition of done, the solution design, Java decision 006 and the `compare` job (`-eq 4`). Change them together.

## Tidy at the end

- Re-run the full branch gate (`make py-branch`) if any code changes after the evidence re-run.
- Delete the two worktrees left under `.claude/worktrees/` once Jon has looked at them: `agent-a29bfa61574726d2a` (the stopped first V-2 run, unmerged) and `agent-a3ef9a8f86dd5e4a7` (not an ancestor of `build/java`).
- Retire the old freeze manifests.
- Tooling: `mutate` has no time limit per sample and hangs on three ERR-002 mutants (`errors.py` lines 74 and 77). Add a limit, and consider running mutants, gates and tests in several processes (results sorted so the report stays byte-identical). Time each step first. Jon asked for a design on 31 December 2026, after the 0.2.0 release.
- A `package-info.java` and an annotation element with a `void` type parse where Java 21 would refuse them; nothing judges that (the checker never compiles).

## Resuming

Read `CLAUDE.md`, `java-state.md` (last entries) and this file. The agent models in `.claude/agents/` say `opus` for the clause author, corpus author, researcher and dod-auditor; the Java build has overridden these with `sonnet` at each start. Held-back real files are not shown to any agent again.
