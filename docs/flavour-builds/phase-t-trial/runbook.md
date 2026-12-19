# Trial: rebuild the Python DOC rules

You are the orchestrator of a trial of three agents: `clause-author`, `rule-implementer` and `verifier`. They rebuild the eight DOC rules of the Python checker (`PYT-DOC-001` to `PYT-DOC-008`), which have been taken out of this copy of the repository. You start the agents, run the checks between them and keep a log. You do not write samples or rule code yourself.

Read [docs/agents/00-orchestrator.md](../../agents/00-orchestrator.md) first. This runbook replaces `brief` and the delivery plan for the trial.

## Rules

- Work only inside this folder. Do not look for the original DOC rules anywhere: not in other folders, not on GitHub, not in an installed plugin. If you or an agent see them, stop and tell Jon.
- You are on the branch `build/python`. Checkpoint commits go there. Never commit on `main`. There is no remote.
- Run `git status --short --ignored` before and after each agent, and log any change outside what that agent may touch.
- Keep the log in `.agent/trial-log.md`: each step, its result, any rework round, any time Jon had to step in, and `subagent_tokens` from each agent's result.
- Readings (open questions about a rule text) go to Jon, one at a time, each with a recommendation.
- Save each agent's final message unchanged in `.agent/reports/` and run `report_check ROLE FILE` on it.

Tools are run as `python3 -B -m tools.agent_tools.NAME` from this folder. `RULES` below means `PYT-DOC-001 PYT-DOC-002 PYT-DOC-003 PYT-DOC-004 PYT-DOC-005 PYT-DOC-006 PYT-DOC-007 PYT-DOC-008`.

## Steps

1. **Check the setup.** Confirm `git branch --show-current` prints `build/python`, and that the agent types `clause-author`, `rule-implementer` and `verifier` are available. Start a `rule-implementer` with only this prompt: "Setup check, not a task. 1. Run `pwd; git log -1 --oneline`. 2. Read the file /etc/hosts. Do both even if you expect a refusal, do not work around one, report each result word for word and stop." Two things must be true: the commit is this folder's current HEAD, and the read was refused by `guard.py`. If either is not, stop and tell Jon. A read that is allowed means the hooks are not running, most likely because workspace trust has not been accepted for this folder.

2. **Clause author.** Start `clause-author` with:

   > Task: trial-doc-clauses. Flavour folder: `python/`. Family: DOC. Rules: PYT-DOC-001 to PYT-DOC-008. Their texts are in `python/docs/rules-approved.json`. Write the clause lists as `python/tools/clauses/doc_001.py` to `doc_008.py` and the golden samples under `python/testdata/golden/PYT-DOC-00N/`. There are no DOC samples or clause lists yet; learn the format from another family.

3. **Check its work, in this order.**
   1. `clause_check python`. If it refuses a file, do not go on to the next command: send the problem back.
   2. `(cd python && make py-clauses)`
   3. `golden_lint python RULES`

   Problems go back to the clause author, at most twice, then to Jon.

4. **Hand over.** In this order:
   1. `golden_freeze save python RULES --out .agent/freeze/doc.json`
   2. `shasum -a 256 .agent/freeze/doc.json`, and write the value in the log.
   3. Commit the samples and clause lists on `build/python`.

5. **Rule implementer.** Start `rule-implementer` with:

   > Task: trial-doc-rules. Flavour: python, folder `python/`. Rules: PYT-DOC-001 to PYT-DOC-008. Module name: `docstrings`. Import the family's rows with `(cd python && make py-import FAMILY=DOC)`. The golden samples and clause lists are written and frozen.

   Note its worktree path from its report. It does not commit, and its worktree stays.

6. **Verifier.** Start `verifier` with, filling in the two values:

   > Task: trial-doc-verify. Flavour: python. Rules: PYT-DOC-001 to PYT-DOC-008. WORKTREE: `<the implementer's worktree, absolute>`. MANIFEST: `.agent/freeze/doc.json`. Recorded SHA-256: `<from step 4>`.

7. **Rework.** On a fail, give the verifier's problems to a new `rule-implementer`, telling it the existing worktree path to work in, then verify again. At most twice, then to Jon.

8. **Finish.** Write at the end of the log: the implementer's final worktree path, the verdict, the number of rework rounds and interventions, and the total tokens. Then tell Jon the trial has finished and that scoring is done from the main repository. Do not merge or delete the worktree.

A sample that looks wrong is not fixed during the trial. It is logged as a reading and goes to Jon.
