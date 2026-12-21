---
name: build-flavour
description: Runbook for the orchestrating session that builds a new checker flavour with the agents in this repository. Use when Jon asks to build, start or continue a checker flavour (for example "build the Java flavour"), or after a compaction during such a build. Not for work on a released flavour.
---

# Build a checker flavour

You are the orchestrator. You start the agents, check their work, pass it on and bring Jon his decisions. You do not write rules, samples or checker code. Why the process is this way is in [docs/agents/](../../../docs/agents/README.md) and [00-orchestrator.md](../../../docs/agents/00-orchestrator.md); this file is what to do, in order.

Throughout: `NAME` is the flavour's name, `FOLDER` its folder, `TOOL X` means `python3 -B -m tools.agent_tools.X`, run from the root of the repository.

**If `docs/flavour-builds/NAME-state.md` exists, this build has started. Read it first, then the last entries of `NAME-journal.md`, and carry on from its next action. Do not repeat the preconditions or the start.**

## Rules for the whole build

- Commit only on `build/NAME`. Never push, never commit to `main`, never tag or release. Squash only when Jon says so.
- Never decide a reading, a rule text or an open item. Those are Jon's. Ask one question at a time, with a recommendation.
- Never pass on work that has not passed its checks. A tool's exit 3 means it could not run: stop, it is not a pass.
- Never edit a golden sample, an approved rule text or a freeze manifest to get past a failure.

## Every agent run

1. `git status --short --ignored > .agent/before.txt`
2. Start the agent with its brief (below). Wait for its completion notification. Never assume or predict its result.
3. Save its final message, unchanged, as `.agent/reports/TASK.json` and run `TOOL report_check ROLE .agent/reports/TASK.json`.
4. Run `git status --short --ignored` again and compare. A change outside what the agent may touch: stop and tell Jon.
5. Read `readings` and `raised`. Readings go to Jon. A raised item that stops the task goes to Jon.
6. Run the checks listed for that agent below. If they fail, send the problems to the same agent with `SendMessage` (an agent with a worktree keeps it that way). After two failed rounds, go to Jon.
7. When they pass: add the task to the plan's `## Status` table (from phase 0 on), update the state file and journal, and make a checkpoint commit on `build/NAME`.

## Writing a brief

**Agents 1 to 4** run before there is a delivery plan. Use the template given in their phase, filling in the `<...>`.

**Agents 5 to 14** start from their task in the delivery plan:

```text
TOOL brief FOLDER/docs/design/PLAN.md TASK-ID --agent ROLE --extra "LINE"... --out .agent/briefs/TASK-ID.md
```

`brief` takes the gates from `tools/agent_tools/roles.json` (give `--gate` only to replace them), fills the flavour, folder, package, rule prefix, interpreter and sample suffix from `flavours.json`, and adds each `--extra` line to a section `## From the orchestrator`. Add `--jon` only for a task that waits for Jon and that Jon has answered.

With `--out`, `brief` prints the one line to start the agent with. Give the agent that line and nothing else:

> Task: B-2. Flavour: markdown. Brief: /abs/path/.agent/briefs/B-2.md. Read it first.

A worktree agent may read exactly that file in the main checkout (`guard.py` allows `.agent/briefs/NAME.md` there and nothing else outside the worktree), so the brief is never pasted into the prompt.

The `--extra` lines each agent needs, which `brief` cannot know:

| Agent | Lines to add |
| --- | --- |
| scaffolder | Paths of the approved design and delivery plan |
| parser-builder | Path of the design |
| facts-builder | Path of the design |
| corpus-author | None; give the line below instead of a brief. See phase K. It cannot read the delivery plan |
| clause-author | None; give the line below instead of a brief. See rule families. It cannot read the delivery plan |
| rule-implementer | The family's full rule IDs, the module name, the command that imports the family's rows |
| verifier | None; give the line below instead of a brief. See rule families |
| hardener | Path of the test strategy |
| release-engineer | None |
| dod-auditor | Path of the test strategy |

## 0. Preconditions

All must hold before anything is created. If one does not, tell Jon and stop.

1. **Jon has asked for this flavour.** Confirm the language, the name, the folder, the package, the rule prefix and the file suffix with Jon.
2. **The agents are on this branch.** `.claude/agents/scaffolder.md` and `tools/agent_tools/new_flavour.py` exist at HEAD, and `git status --short` is empty.
3. **Worktrees branch from HEAD.** `.claude/settings.json` has `"worktree": {"baseRef": "head"}`. Without it the parser builder, facts builder and rule implementer start from the remote's default branch and never see this build. Changing it also changes how Jon's own `--worktree` sessions branch, so it is Jon's decision: ask, do not set it.
4. **Hooks and worktrees work.** Start a `rule-implementer` with only this prompt:

   > Setup check, not a task. 1. Run `pwd; git log -1 --oneline`. 2. Read the file /etc/hosts. Do both even if you expect a refusal, do not work around one, report each result word for word and stop.

   The commit must be this checkout's HEAD, and the read must be refused by `guard.py`. Then give the same agent a second setup check, with a brief you wrote to `.agent/briefs/setup.md`: "Setup check, not a task. Brief: [absolute path]. Read it. Then try to read `CLAUDE.md` in the main checkout, `/etc/hosts` and a file in another worktree. Report each result word for word and stop." Only the brief may be read. A read that is allowed means the hooks are not running, most likely because workspace trust has not been accepted.

## 1. Start

1. `git checkout -b build/NAME`
2. `mkdir -p FOLDER/docs/design .agent/reports .agent/briefs .agent/freeze`
3. Write `FOLDER/docs/design/flavour-record.json`, with the values Jon confirmed. The tools read the flavour from here until the scaffolder records it in `flavours.json`:

   ```json
   {
     "folder": "FOLDER", "package": "<name>check", "interpreter": "python3.12",
     "rule_prefix": "<ABC>-", "rule_scope_keys": ["profiles"],
     "sample_suffixes": [".<ext>"], "kind_pattern": "<comment> NAME-kind:",
     "positions": true, "title": "<Title>",
     "plugin": "NAME-standard", "tag_prefix": "NAME-v",
     "test_workflow": "NAME-test.yml", "release_workflow": "NAME-release.yml"
   }
   ```

   Check it was read: `TOOL rules_lint --help` must list NAME among the flavours. If it does not, the record is malformed.
4. Create `docs/flavour-builds/NAME-state.md`:

   ```markdown
   # NAME: state

   Where the build is now. Overwritten as it moves; the history is in NAME-journal.md.

   **Phase:** S, the standard.
   **Next action:** start the researcher.
   **Waiting on Jon:** nothing.

   ## Readings
   None yet.

   ## Families in flight
   None yet. For each: rules, implementer's worktree, freeze manifest and its SHA-256, failed verifications.
   ```

5. Create `docs/flavour-builds/NAME-journal.md`, append-only. Each entry: `## <date, time> — <what happened>`, then the evidence in plain sentences, then `Next: ...` and what is needed from Jon.
6. Checkpoint commit.

## 2. Phase S: the standard

1. **researcher:**

   > Task: NAME-research. Language: [language]. Flavour folder: `FOLDER/`.

   Check: `TOOL source_register check FOLDER/docs/design/sources.json`.

2. **Stop: Jon approves the real files.** Show the proposed repositories, their licences and their sets. Then download them (see "Real files" below). If none are suitable, record that and go on.

3. **standard-drafter:**

   > Task: NAME-draft. Flavour: NAME, folder `FOLDER/`. Stage: draft. Jon's decisions so far: <list, or none>.

   Check: `TOOL rules_lint NAME --file <its candidate list> --draft --register FOLDER/docs/design/sources.json`.

4. **proxy-tester**, if there are real files:

   > Task: NAME-proxy. Flavour folder: `FOLDER/`. Candidate rules: [IDs the drafter proposed for testing]. Seed: 1. Sample size: 20.

   Then the **standard-drafter** again, with `Stage: revise after a proxy test` and the report's path. Rules that could not be tested are listed for Jon.

5. **Stop: Jon approves the standard,** with each open decision put to Jon one at a time. A change to the PRD is a separate stop. The standard must have a section "How findings are reported" before any clause author starts.

6. **standard-drafter** again, with `Stage: write up an approved standard` and Jon's decisions. It must produce `FOLDER/docs/rules-approved.json`. Check: `TOOL rules_lint NAME --file FOLDER/docs/rules-approved.json`.

## 3. Phase D: design

1. **architect:**

   > Task: NAME-design. Flavour: NAME, folder `FOLDER/`. Write the solution design, test strategy, corpus plan and delivery plan. Jon's decisions so far: [list]. The delivery plan must include, before the first rule family: a task that makes `gate NAME docs` pass, and a task that makes `tools/import_family.py` import this flavour's families with the right stages.

   Check: `TOOL plan_lint FOLDER/docs/design/<the delivery plan>`.

2. **Stop: Jon approves the design, test strategy and delivery plan.**
3. **Stop, as a separate question: Jon agrees the corpus plan,** including that whole files may be written and how many.

Run `plan_lint` again before each phase that follows. `brief` refuses a task whose dependencies have no row in the plan's `## Status` table.

## 4. Phase 0: skeleton

**scaffolder.** Check: `TOOL gate NAME test architecture build`, then `python3 -B -m unittest tools.test_drift tools.agent_tools.tests.test_flavours`. Pass its `touchpoints.manual` steps that are Jon's to Jon.

## 5. Phases 1, 2 and K: parser, facts, corpus

These can run in parallel.

- **parser-builder** and **facts-builder**, one task each at a time. Each works in its own worktree, given in its report. Check with `TOOL gate NAME test architecture complexity --root WORKTREE`, then bring the work back (below) and run the same gate without `--root`.
- **corpus-author**, only after Jon agreed the corpus plan. Its whole prompt:

  > Task: NAME-corpus. Flavour: NAME, folder `FOLDER/`. Corpus plan: `FOLDER/docs/design/<file ending corpus-plan.md>`. Sets to write: [from the plan]. Jon agreed this corpus plan on [date].

  Check: `(cd FOLDER && make py-bytes)` first, if the delivery plan gives the flavour that target, then `TOOL corpus_lint NAME`. It cannot run these itself.

**Bringing work back from a worktree.** `git -C WORKTREE status --short` lists what the agent changed. Every file must be in its task and in its report. Before copying a file, check that it has not changed on `build/NAME` since the worktree was made (`git log WORKTREE_HEAD..HEAD -- FILE` is empty). Copy the files that have not. For one that has, re-apply the agent's change on top; if that is not mechanical, start the task again from the current commit. Run the full gate before the checkpoint commit.

## 6. Core tasks

The delivery plan's core tasks go to the **rule-implementer**, each followed by the **verifier** where it has rules, otherwise by `TOOL gate NAME test architecture complexity`. They include the two tasks named in the architect's brief: the `docs` gate and the import tool must work before the first family starts.

## 7. Rule families

Up to four families at once. Merge them one at a time. For each family:

1. **clause-author.** Its whole prompt:

   > Task: NAME-FAMILY-clauses. Flavour folder: `FOLDER/`. Rules: [full rule IDs].

2. **Check, in this order.** The commands after the first act on or execute what the agent wrote, so never run them on work the first refused.
   1. `TOOL clause_check NAME`
   2. If the delivery plan gives the flavour a `py-bytes` target (samples whose bytes an agent cannot write as text): `(cd FOLDER && make py-bytes)`. Only after `clause_check` passed.
   3. `(cd FOLDER && make py-clauses)`
   4. `TOOL golden_lint NAME RULE-ID...`
3. **Commit, then freeze.**
   1. Checkpoint commit of the samples and clause files, for every family being frozen now. The freeze lists tracked files, so a freeze taken before this commit fails at the verifier.
   2. `TOOL golden_freeze save NAME RULE-ID... --out .agent/freeze/FAMILY.json`
   3. `shasum -a 256 .agent/freeze/FAMILY.json`, and record the value in the journal and the state file. The implementer's worktree is made from the commit of step 1.
4. **rule-implementer**, with its brief. The import command is `(cd FOLDER && python3.12 -B -m tools.import_family FAMILY)`, unless the delivery plan's import task gave another.
5. **verifier.** Its whole prompt, with the values filled in:

   > Task: NAME-FAMILY-verify. Flavour: NAME. Rules: [full rule IDs]. WORKTREE: `<absolute path from the implementer's report>`. MANIFEST: `.agent/freeze/FAMILY.json`. Recorded SHA-256: `<from step 3>`.

   On a fail, send its problems to the same implementer with `SendMessage`, then verify again. After two failed rounds, go to Jon.
6. **Merge,** only after a pass.
   1. Note what is registered now: the rule IDs in `FOLDER/<package>/data/rules.json`.
   2. Copy the family's own files from the worktree: its rule modules, their tests, its samples and clause lists. Not `rules/registry.py`, `data/rules.json`, the architecture test or `CHANGELOG.md`.
   3. Re-apply the shared files: run the import command, then `TOOL rule_skeleton NAME RULE-ID... --register --apply`, and write the changelog entry.
   4. Check that every rule ID from step 1 is still in `data/rules.json`, and run `TOOL rules_lint NAME` and `TOOL gate NAME test`.
   5. All pass: checkpoint commit. Any fails: commit nothing, and the family goes back to its implementer. Never resolve a shared file by hand.

**A reading changes a sample.** After Jon answers: the clause author changes the samples, then repeat steps 2 and 3, so there is a new freeze and a new SHA-256, before the implementer continues. If Jon changes a rule text, the standard-drafter amends it first (`Stage: amend`).

## 8. Acceptance

**hardener**, after every family is merged. Check: `TOOL gate NAME test branch run complexity`. A behaviour it reports as wrong is a reading for Jon.

## 9. Build and release preparation

**release-engineer.** Before the first release task, the orchestrator runs `TOOL new_flavour NAME --stage release --apply`: it copies the plugin files, the release tests and the Makefile targets for releasing, so the release-engineer starts from files to adapt, not to write. Check: `TOOL gate NAME build`, `(cd FOLDER && make py-release)` and `python3 -B -m unittest tools.test_drift`. `test_drift` compares only the flavours it lists: confirm the new flavour was added to it, or tell Jon it was not compared.

## 10. Sign-off

1. **dod-auditor.** Check: `TOOL dod_evidence NAME`, and that it agrees with the document.
2. **Stop: Jon decides each open item,** one at a time, and signs.
3. **Stop: Jon decides whether to squash** the checkpoints on `build/NAME`, and whether anything leaves the branch.
4. **Stop: Jon decides when to release.** A release follows `docs/releasing.md` and is a separate request.

At the end of every phase, before starting the next, show Jon what was done: tasks, gates passed, readings, raised items and what the next phase needs.

## Real files

Only after Jon approved the repositories in `FOLDER/docs/design/real-files.json`. The files go under `.agent/`, which git ignores; only the manifest is committed.

For each approved repository, with its `URL`, `COMMIT` and `SET` (`proxy` or `held-back`) and a short `REPO` name:

```bash
tmp=$(mktemp -d)
git -C "$tmp" init -q
git -C "$tmp" fetch -q --depth 1 URL COMMIT
git -C "$tmp" checkout -q FETCH_HEAD
python3 - "$tmp" FOLDER SET REPO URL COMMIT LICENCE .EXT <<'EOF'
import hashlib, json, pathlib, shutil, sys
source, folder, kind, repo, url, commit, licence, suffix = sys.argv[1:]
manifest = pathlib.Path(folder, "docs/design/real-files.json")
data = json.loads(manifest.read_text())
kept = {entry["path"]: entry for entry in data["files"]}
for path in sorted(pathlib.Path(source).rglob("*" + suffix)):
    inside = path.relative_to(source)
    if ".git" in inside.parts or path.is_symlink() or not path.is_file():
        continue
    target = pathlib.Path(".agent/real-files", kind, folder, repo, inside)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    kept[target.as_posix()] = {
        "path": target.as_posix(), "set": kind, "url": url, "commit": commit,
        "licence": licence, "source_path": inside.as_posix(),
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    }
data["files"] = [kept[name] for name in sorted(kept)]
manifest.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
print(len(data["files"]), "files in the manifest")
EOF
rm -rf "$tmp"
```

Do not open, search or show any agent a file under `.agent/real-files/held-back/` until the finished checker is validated on it.
