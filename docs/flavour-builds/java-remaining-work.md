# Java build: remaining work

Rewritten 29 December 2026. The authority for decisions is `java-state.md`; this file is the list of what is left. Nothing has been pushed, tagged or released.

## Where it stands

All 135 rules in 21 families are implemented and merged on `build/java` (Part 1 and Part 2). Acceptance (A-1 to A-6), build and release preparation (B-1 to B-6) and validation on the held-back real files (V-1) are done. The Python standard clean-up of the checker's own Python is done (A-5; 0 findings over 260 files). The full gate and `make py-release` passed on this machine.

## Left to do

| Step | What is left | Who |
| --- | --- | --- |
| V-2 | The definition of done, `java/docs/definition-of-done.md`, in the Compose shape; then `dod_evidence java` agrees with it | dod-auditor, then the orchestrator |
| Sign-off | Jon decides each open item below, one at a time, and signs | Jon |
| Squash | Whether to squash the checkpoints on `build/java`, and whether anything leaves the branch | Jon |
| Release | Only when Jon asks. First add `java-v*` to the GitHub rule "Release tags are fixed" | Jon |

## Open items for Jon at sign-off

1. **V-1 review.** It was by sampling, and all 207 held-back files were judged as `library`, so the application and test rules were not exercised. A fuller review, or accept.
2. **FUNC-006 and LAY-007.** FUNC-006 flags `return value ? A : B;`. LAY-007 flags a Unicode escape in a Javadoc comment. Both follow their texts; each is a rule change only if wanted.
3. **DYN-003.** A few tests are cleared by form (`attrgetter`, `__setattr__`).
4. **The `mutate` tool.** It crashes on JAV-TYPE-004 and cannot run on STRUCT-007 and STRUCT-009. These are defects in the shared tool.
5. **Two readings not yet put to Jon.**
   - LAMBDA-005: where the finding sits for a bracketed receiver chain (at the first token, or at the `(`).
   - The package-annotation corner: `@A(x++)` counts as a change outside construction for IMM-001, and a creation there is judged by CONC-001 as outside a factory.
6. **`SECURITY.md`** names stale Bash and Python versions (not Java's).
7. **`.claude/agents/clause-author.md`** model: `opus` or `sonnet`. Optional; not changed.
8. **CI has never run on GitHub** (Ubuntu and macOS, Python 3.12 to 3.14). `make py-release` passed on this machine only.
9. **The 62 scripts under `java/docs/design/proxy/`** do not conform to the Python standard. They are outside the A-5 task.

## Retrospective changes to do (not for tonight)

1. **GitHub macOS runners.** On 29 December 2026 macOS jobs of `java-test.yml` waited the full 15 minutes for a runner and were failed with no steps run, in 4 of 8 attempts. Ubuntu jobs never waited. `ci.yml`, `markdown-test.yml` and `python-test.yml` also use macOS. Review the setup for every flavour as its own task. Options: make macOS non-blocking (Ubuntu decides pass or fail); use a fixed older macOS image; run macOS only at release; leave it and rerun by hand. Recommended: make macOS non-blocking, in every workflow.
2. **`compare` and `clean` in `java-test.yml`** need every test cell, so one macOS timeout skips them. Part of item 1.
3. **Cell count** is written in two lines of the definition of done and in the `compare` job (`-eq 4`). Change them together.

## Tidy at the end

- Re-run the full branch gate (`make py-branch`) if any code changes after V-2.
- Delete the two worktrees left under `.claude/worktrees/` once Jon has looked at them: `agent-a29bfa61574726d2a` (the stopped first V-2 run, unmerged) and `agent-a3ef9a8f86dd5e4a7` (not an ancestor of `build/java`).
- Retire the old freeze manifests, and the `judges_unparsed` shorthand.

## Resuming

Read `CLAUDE.md`, `java-state.md` (last entries) and this file. The agent models in `.claude/agents/` say `opus` for the clause author, corpus author, researcher and dod-auditor; the Java build has overridden these with `sonnet` at each start. Held-back real files are not shown to any agent again.
