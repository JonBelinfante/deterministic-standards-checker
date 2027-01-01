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
4. **`mutate` has no time limit per sample.** Three mutants of `errors.py` (lines 74 and 77, the file walk in `_own_below`) make the checker loop for ever, so a run on JAV-ERR-002 never ends and leaves orphan `javacheck check` processes (a 14-minute hang on 31 December 2026). Give each sample run a wall-clock limit, count a timeout as a caught mutant, kill the child process, and list the mutant that timed out.
5. **Long steps show no progress.** `dod_evidence`, `gate` (the branch gate above all) and `mutate` print one result at the end. Each should write one progress line per phase (rule, mutant number, elapsed time) to a file that the orchestrator and the agents may read. The hooks refuse an agent's read of a background task's output file, so the verifier lost the branch gate's result in round 4 and could not see a long `mutate` run.
6. **The verifier's procedure repeats work. Done on 1 January 2027 (`gate --tests-once`, `gate --since`; the verifier definition uses them).** The `test` gate and the branch gate run the same 3,900 tests, so every round pays for the suite twice or more. Take the pass or fail of the tests from the coverage run. Give the verifier a scoped mode (named rules, named gates, named mutants) so that a round after a small fix does not repeat everything: round 3 took 47 minutes and round 4 took 105.
7. **Run in several processes.** Time each step on a quiet machine first. Then run the mutants of one rule (each in its own copy of the sources), the independent gates and the test modules in parallel, with a fixed worker count and results sorted so that the report stays byte-identical. This applies to the build tooling only; the checker's own verdict stays single-process and deterministic.
8. **Samples one by one. Partly done on 1 January 2027: the rule implementer runs `mutate` once after its gate and lists the missing samples in `raised`, before the verifier's round.** Mutation testing found about 45 missing samples in four rounds, each needing a clause-author round, a freeze and a verifier round. Ask the clause author to run `tools.agent_tools.mutants` (the list of mutants, which runs nothing) against its own samples in memory before it hands over, so that most survivors are found in the first round.
9. **A frozen clause file is renamed for a false secret.** The Python checker reads a constant whose name contains `PRIVATE` as a secret (PYT-SEC-006), which cost a re-freeze on 31 December 2026. Either the clause-author brief says to avoid such names, or the Python rule is narrowed (a change to the Python standard, Jon's decision).
10. **Agents' hooks. Checked on 1 January 2027 by `test_role_hooks`: each required command of each role passes its own hook. The two authors with no shell (clause and corpus) are listed as known gaps, and the orchestrator runs their checks.** An agent's shell cannot run the checks it is asked to run (the clause author has no shell, and some hooks refuse `cd` or a redirect to the scratchpad), so the orchestrator ran them for it each time. Review which commands each agent may run, and let the verifier write its long output under `.agent/`.

11. **The checksum is built three times and compared once.** On 31 December 2026 the checksum was made on Jon's machine (`make release`), by the pull request CI (`java-test.yml` builds the file twice and checks the two against each other, then discards the number) and by the tag workflow (`java-release.yml`, which compares with the Release). The pull request CI build is of the same tree as the tag, so it should give the same bytes, but nothing compares it, and a mismatch is found only after the tag exists (a tag is never moved). Review: have `release.py` compare the checksum with that of the last green pull request build before it tags, or drop one of the builds. Applies to every flavour. A workflow change, Jon's decision.

12. **Is the macOS cell worth its cost?** `java-test.yml` runs the whole suite on Ubuntu (3.12 to 3.14) and on macOS (3.12). Jon believes, and has not yet checked, that the checker has no macOS-specific code, in which case the macOS cell adds little. Its cost is real: the runner queue timed out 15 minutes on 30 December and again on 31 December (PR 53), each time needing a rerun. Review: (a) search the code for platform-specific behaviour (paths, case-insensitive file systems, line endings, locale, `os.name` or `sys.platform` branches); (b) decide whether macOS can run only the determinism and comfort-file checks (the compare job already compares verdicts across cells), or run on release only, or be dropped. Applies to every flavour. A workflow change, Jon's decision.

13. **The build agents work, but they are slow, mostly one at a time, and a black box (Jon's review, 31 December 2026).** Three charges, each to be tested against the journals and timings before anything is changed. This item gathers items 4 to 8 and 10 under one review, and adds what they do not cover.
    - **Inefficient.** The same suite is paid for several times per round (item 6; rounds of 47 and 105 minutes). Samples are found missing one round at a time (item 8). A small fix repeats the whole verification. To add: count, for the Java build, the wall-clock time and the agent rounds each phase took, and how many rounds were only a repeat of a finished check. Without that count the cost is a belief.
    - **Not parallel enough.** Rule families run up to four at once (`00-orchestrator.md`), but merging is one at a time, and the parser builder and facts builder run one task at a time. Verification, mutation and the gates run in one process (item 7). An agent may not start a background command (`shared-rules.md`: every command in the foreground), so it cannot overlap its own long steps. To add: list which steps have no dependency on each other (for example the verifier of family A and the implementer of family B, or `mutate` on one rule per worker) and which are ordered only by habit.
    - **Not observable.** The orchestrator waits for an agent's final JSON report. An agent does keep a progress file (`progress init TASK ROLE`), but nothing shows it to Jon or to the orchestrator while the agent runs, and the hooks refuse an agent's read of a background task's output (item 5). To add: a single status view that the orchestrator can print at any time (each running agent, its role, its current step, elapsed time, last progress line, its worktree), long tools that write one progress line per phase to a file (item 5), and a stall rule (no progress line for N minutes raises it to the orchestrator). The checker's verdict stays deterministic: this concerns the build tooling only.
    - Decision for Jon after the count: which of the three is worth the change, and in what order. The agent definitions and the runbook are changed in their own commits (CLAUDE.md, working agreements).

## Tidy at the end

- Re-run the full branch gate (`make py-branch`) if any code changes after the evidence re-run.
- Delete the two worktrees left under `.claude/worktrees/` once Jon has looked at them: `agent-a29bfa61574726d2a` (the stopped first V-2 run, unmerged) and `agent-a3ef9a8f86dd5e4a7` (not an ancestor of `build/java`).
- Retire the old freeze manifests.
- A `package-info.java` and an annotation element with a `void` type parse where Java 21 would refuse them; nothing judges that (the checker never compiles).

## Resuming

Read `CLAUDE.md`, `java-state.md` (last entries) and this file. The agent models in `.claude/agents/` say `opus` for the clause author, corpus author, researcher and dod-auditor; the Java build has overridden these with `sonnet` at each start. Held-back real files are not shown to any agent again.
