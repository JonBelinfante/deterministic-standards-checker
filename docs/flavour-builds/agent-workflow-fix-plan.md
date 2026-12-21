# Agent workflow: plan of fixes

18 December 2026. A plan for Jon to approve. It follows [markdown-methodology-review.md](markdown-methodology-review.md) (items 1 to 6 and 11 of its section 4) and adds five goals. Nothing in it has been built.

## 1. Goals

1. Build review items 1 to 6, then 11: `takeback`, briefs read by path, shared rules in one place, agent-to-gates data, plan status commands, a complete scaffold, and a guard that matches what a command does.
2. An agent starts from one sentence and returns what the orchestrator needs, so no extra prompting is needed.
3. Each agent uses the repository's tools at the named steps, and the work shows that it did.
4. Each agent records its progress, so a restarted agent resumes and does not start again.
5. Review whether the agents are the right size, and pull out what is reused.
6. Finish the Markdown plugin and release, up to the steps that are Jon's.

## 2. Ground rules

- **Branch.** All fixes are on `build/markdown`, one commit each, so each can be cherry-picked to `main`. The state file already says tool and agent fixes are committed on their own.
- **Order of work.** Each fix has a test first, or in the same commit. The tools stay on Python 3.9 and the standard library only (`tools/` rule).
- **The guard is security.** Every change to `.claude/hooks/guard.py` has tests for what it must still refuse. No change lets an agent write outside its worktree, read a held-back file, or run an outward action.
- **Flavour-neutral.** Every fix works for any flavour, not only Markdown. Markdown is the first user, not the design. No tool, role, brief, guard rule or test hard-codes `markdown`, `markdowncheck` or `MKD-`. Flavour facts (folder, package, rule prefix, file type, interpreter, gate names, tag prefix) come from `flavours.json`, and `roles.json` uses placeholders (`{flavour}`, `{pkg}`, `{prefix}`) that are filled from it. Each tool's tests run on at least two flavours (Markdown and one released flavour, such as Python) and on a scratch flavour made by `new_flavour`. A fix that passes only on Markdown is not done.
- **Single source for roles.** One data file feeds `brief`, `gate`, `report_check`, `takeback`, `guard` and the agent definitions, so they cannot drift.
- **Release is Jon's.** Merging to `main`, pushing, tagging and publishing are never done without Jon's explicit instruction (`CLAUDE.md`).

## 3. Design

### 3.1 One role file (review item 4)

`tools/agent_tools/roles.json`, one entry per role:

| Field | Used by |
| --- | --- |
| `gates` (and the order to run them) | `brief` (default `--gate`), `takeback` |
| `report_schema` | `report_check`, the agent's last step |
| `tools` (step, command) | the generated "Tool map" in the agent definition, the audit in 3.5 |
| `reads` and `writes` | `guard` |
| `progress_steps` | the progress file in 3.4 |
| `size` (expected tokens) | the review in section 6 |

`gate` refuses a gate name the flavour does not have and lists the valid ones. This is the fix for A-2's `run` gate and the quoting slip.

### 3.2 Starting an agent (items 2 and 3)

- **Launch prompt, one line:** `Task: B-2. Flavour: markdown. Brief: <absolute path to .agent/briefs/B-2.md>. Read it first.`
- **`guard.py` allows a read of exactly `.agent/briefs/<task>.md` in the main checkout.** It finds the main checkout from `git rev-parse --git-common-dir`. A setup check, like the runbook's hook check, proves a worktree agent can read the brief and still cannot read anything else outside its tree.
- **`brief` takes `--extra "line"`** for the orchestrator's lines (flavour, folder, task name, family IDs, import command), and fills them from `flavours.json` when it can.
- **The shared "Never" list moves to `docs/agents/shared-rules.md`.** The brief keeps only the task: role, read first, do, done when, stop and raise, report. Each agent definition's first line says to read the shared rules.
- **One copy of each agent.** `docs/agents/NN-*.md` and `.claude/agents/*.md` are two copies of the same 14 definitions. The plan keeps `.claude/agents/` as the source, generates the long design copy from it, and adds a drift test.

### 3.3 Finishing an agent: the report

- The agent writes its final report to `.agent/reports/<TASK>.json` in its own worktree, runs `report_check ROLE` on it, fixes any problem, and only then replies with the JSON. The orchestrator no longer copies the report anywhere.
- Report schemas get one new field, `decisions_needed`, kept apart from `raised`, so the orchestrator sees at once what only Jon can answer.

### 3.4 Progress and resuming (goal 4)

- **Progress file.** After each step the agent updates `.agent/progress/<TASK>.md` in its worktree: the steps of its role (from `progress_steps`), a mark on each, the files written, and the last gate result. The first step of every role is "read the progress file, and continue from the first step not marked done".
- **`takeback --salvage TASK`** finds the agent's worktree from `git worktree list`, copies its progress file and changed files into the main checkout, and commits them as `wip: TASK`.
- **`brief --resume TASK`** adds a "Progress so far" section from the salvaged file. The restarted agent reads it, checks the files named, and carries on at the first open step.
- The runbook records each launched agent's id and task in the state file, with a line on resuming (`SendMessage`) and on restarting (`takeback --salvage`, then `brief --resume`). This is the fix for the lost K-2 run.

### 3.5 Agents use the tools, and it is checked (goal 3)

- Each agent definition gets a **Tool map**, generated from `roles.json`: for each step, the exact command. The definitions stop describing a step in words where a tool does it.
- A **logging hook** (PostToolUse on Bash) appends each `tools.agent_tools.*` and `make` command with its exit code to `.agent/progress/<TASK>.log` in the worktree.
- `takeback` checks that the tools `roles.json` lists as required for the role appear in the log with exit 0 (for a corpus author: `corpus_lint`; for an implementer: `gate`; for a releaser: `gate build`, `make py-release`). A missing one stops the take-back and names it.
- An **`agent_lint`** test checks that every definition names every tool its role needs, and that none instructs hand-rolled equivalents.

### 3.6 `takeback` (item 1)

One committed tool, replacing `.agent/takeback.py`:

1. Find the worktree and read its report and log.
2. Run `report_check`, the required-tool check and the role's gates.
3. Check that no file in `files_changed` has changed on `build/markdown` since the worktree's base. For one that has, apply the agent's diff with a three-way merge and report any conflict.
4. Copy the files, add the status row (3.7), and make the checkpoint commit with the trailer.
5. Append the run to `.agent/metrics.jsonl`: task, role, tokens (from the notification, entered once with `--tokens`), gates, and rework rounds.

### 3.7 Plan commands (item 5)

- `plan status add TASK` checks the task's gates passed and appends the status row.
- `plan ready` lists the tasks whose dependencies are done, and marks pairs that edit the same file (read from each task's "Do" paths), so parallel batches are chosen by the tool.
- `plan_lint` warns when a task row is only a command, or is under a size threshold, so small tasks are merged when the plan is written.

### 3.8 Complete scaffold (item 6)

`new_flavour --from FLAVOUR` copies from any existing flavour (Python by default; the manifest is written per source, so a later flavour can copy from the closest one) using `tools/agent_tools/port_manifest.json`: each file with its name substitutions. It creates every Makefile target, the release tools, `release_common.py`, both workflows, the plugin skeleton, the CHANGELOG with its first heading and the `bump_version` places, then runs `test_drift` and `touchpoints`. The architect's plan template then lists B-1 to B-5 as "adapt and test" only where the copy needs a decision.

### 3.9 Guard (item 11)

`guard.py` matches the verb of a command, not words inside it: `release` in a path, a grep pattern or a file name is allowed, `git tag`, `git push`, `gh release` and the release tool run as a command are not. A table of harmless and refused commands is the test.

## 4. Work, in order

| # | Fix | Needs | Tests and done when | Effort |
| --- | --- | --- | --- | --- |
| 1 | `roles.json`, and `gate` refusing unknown gates | none | each existing role loads; `gate markdown run` exits 2 with the valid list | S |
| 2 | Guard: verb matching (item 11) | none | table of about 40 commands; the two blocked in B-4 and B-5 now pass; every outward command still refuses | S to M |
| 3 | Brief by path: guard rule, `brief --extra`, one-line launch, setup check | 1, 2 | a worktree agent reads its brief and cannot read the next file; `brief` output has no shared boilerplate | S |
| 4 | `docs/agents/shared-rules.md`, agent definitions generated and linted, one copy of each agent | 1, 3 | `agent_lint` and the drift test pass | M |
| 5 | Progress file, the log hook, `takeback` with `--salvage`, `brief --resume` | 1, 3 | replay test on a past worktree; kill-and-resume test (3.10) | M |
| 6 | `plan status add`, `plan ready`, `plan_lint` size warning | 1 | run on the Markdown plan: reproduces the real order and flags the Makefile pairs | S |
| 7 | Complete scaffold with `port_manifest.json` | 1, 4 | `new_flavour` into a scratch folder builds, and `test_drift`, `touchpoints` and the flavour's `gate build test` pass with no agent | M to L |
| 8 | Report schema `decisions_needed`, agents run `report_check` themselves | 1, 4 | all 14 schemas updated; `report_check` accepts the old and the new form until the next flavour | S |

Items 1 to 3 come first because everything else uses them. Items 5 and 7 are the largest. Item 7 is last in the tooling list, because it can be proved only on a new flavour or a scratch one.

### 3.10 How the fixes are tested

- **Replay.** `takeback` is run on the seven finished Markdown worktrees still in `.claude/worktrees/` (A-1, A-2, B-1 to B-5) and must reproduce the files that were committed. It is also run on a fixture worktree for a second flavour (built from the Python flavour's history or a scratch flavour), so nothing depends on Markdown paths.
- **Flavour matrix.** Every tool test (`gate`, `brief`, `report_check`, `takeback`, `guard`, `plan`, `new_flavour`) is parametrised over the flavours in `flavours.json` plus one scratch flavour. A new flavour added to `flavours.json` is covered with no test change.
- **Kill and resume.** Start a release-engineer on a small task, stop it after its second step, run `takeback --salvage` and `brief --resume`, restart, and check that it skips the finished steps and finishes with the same gates.
- **Brief by path.** One setup-check agent reads its brief, then tries to read a held-back path, a path in another worktree and `/etc/hosts`; only the first succeeds.
- **Tool audit.** Run a role without one of its required tools and check that `takeback` refuses and names the tool.

## 5. Agent size review (goal 5)

Method: decide with data, from `.agent/metrics.jsonl` and the numbers already known, not by judgement alone.

What is known now:

| Finding | Size or cost | Proposed action |
| --- | --- | --- |
| Definitions are small (450 to 830 words each) | 14 roles | Size is not the problem; duplication and breadth are |
| Two copies of each definition (`docs/agents/` and `.claude/agents/`) | 24,000 words in all | One source (item 4) |
| `release-engineer` does six jobs: build, CI, release tools, plugin, plugin comparison, release documents | 28 to 79 thousand tokens a run when split by task | Split into `build-engineer` (build, workflows), `plugin-builder` (plugin, hook, comparison) and the documents to the orchestrator or a `docs-writer`; the release tools stop being agent work once item 7 lands |
| `dod-auditor` gathers evidence and writes the document, and ran 15 minutes | 166 thousand tokens | The evidence is already a tool (`dod_evidence`); make the agent draft only, and run `dod_evidence` in the background with a cache |
| `clause-author` and `corpus-author` both write samples from the standard alone and never read code | 450 to 740 words each | One shared "blind author" include (what it may read, the byte-sample rule, how to raise a reading), kept as two roles |
| `parser-builder`, `facts-builder`, `rule-implementer` share "build to a design with tests under gates" | 430 to 800 words each | Share the gates and report sections; keep three roles, because they differ in what they may read |
| `scaffolder`, V-1 and B-6 | mostly commands | Tool work (items 7 and 6), no agent |

After the next flavour, the metrics decide the rest: any role whose runs are under 30 thousand tokens and always run next to another is a merge candidate; any role whose runs are over 150 thousand tokens, or that stops for Jon more than twice, is a split candidate.

Deliverable: `docs/agents/reuse-map.md`, a table of every shared section and which roles use it, kept by the drift test.

## 6. Final plugin and release (goal 6)

This section is Markdown-specific by nature; it is the first real run of the flavour-neutral tools. Step 3 ports `plugin_compare.py` as a shared tool that takes the flavour from `flavours.json`, so the next flavour does not port it again. Done by the orchestrator and the new tools, in this order. Steps marked **Jon** wait for Jon.

| # | Step | Who |
| --- | --- | --- |
| 1 | Decide the standard's version number (1 or 2), whether YAML front matter stays a fault, and sign off the definition of done | **Jon** |
| 2 | If the version is 2, update the standard, `rules.json` header and the changelog together, with `rules_lint`, `standard_docs --check` and `make py-docs` | orchestrator |
| 3 | Port `bash/tools/plugin_compare.py` to Markdown (the release-engineer definition asks for it; B-5 left it out) and run it | `plugin-builder`, or the orchestrator |
| 4 | `make plugin-build`, then `make plugin-install` and one live run in Claude Code, recorded in the definition of done (closes AC16) | **Jon** runs the install (it needs `claude` on the path); I record the result |
| 5 | `make bump VERSION=0.1.0 FIRST=--first` with the CHANGELOG heading, and commit | orchestrator |
| 6 | `make py-release` on a clean tree, then `make release TAG=markdown-v0.1.0 DRY=--dry-run` | orchestrator |
| 7 | Merge `build/markdown` to `main`, push, add the `markdown-v*` GitHub tag rule, and let CI run | **Jon** |
| 8 | `make ship-release VERSION=0.1.0` (tags, pushes, creates the GitHub Release) | **Jon** asks; I run it only then |

I stop at step 6 and give Jon a checklist for steps 7 and 8. The first CI run is also the first test of `markdown-test.yml` on other platforms.

## 7. Order of everything

1. Fixes 1 to 3 (roles, guard, brief by path).
2. Fixes 4 and 5 (shared rules, progress, `takeback`), then the replay and kill-and-resume tests.
3. Fixes 6 to 8 (plan commands, scaffold, report schema).
4. Use the new tools for the release steps in section 6 (steps 2 to 6), which is the first real use of `takeback` and the briefs.
5. Record the first metrics, review agent size (section 5), and write the reuse map.
6. Hand the release steps (7 and 8) to Jon.

## 8. Decisions for Jon

0. **Flavour-neutral rule** (section 2). The tools are built for any flavour and tested on two flavours and a scratch one. Markdown only supplies the first real run.
1. **Approve this plan,** or say which fixes to drop. Section 4 can stop after any row.
2. **One copy of each agent definition.** `.claude/agents/` as the source and `docs/agents/` generated. The alternative is to keep two copies and test that they match.
3. **A narrow guard exception** so a worktree agent can read its own brief in the main checkout.
4. **A logging hook** that writes the tool commands an agent ran to a file in its worktree, used to check that required tools were run.
5. **Release split.** Whether the release engineer is split as proposed in section 5, or left until the metrics are in.
6. **Release handover.** That I stop at the dry run (section 6, step 6) and Jon does the merge, push and tag.
