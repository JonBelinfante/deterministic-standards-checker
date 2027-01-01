# Agent tools: specification

<!-- toc -->

- [Why these tools exist](#why-these-tools-exist)
- [The contract every tool keeps](#the-contract-every-tool-keeps)
- [The shared foundation](#the-shared-foundation)
  - [flavours.json: the description of each flavour](#flavoursjson-the-description-of-each-flavour)
  - [common.py: shared helpers](#commonpy-shared-helpers)
- [The tools](#the-tools)
  - [For every agent](#for-every-agent)
  - [For the standard and the design (agents 1 to 4)](#for-the-standard-and-the-design-agents-1-to-4)
  - [For the build (agents 5 to 10)](#for-the-build-agents-5-to-10)
  - [For verification and sign-off (agents 11 to 14)](#for-verification-and-sign-off-agents-11-to-14)
- [Considered and not proposed](#considered-and-not-proposed)
- [What each tool adds, and who runs it](#what-each-tool-adds-and-who-runs-it)
- [Order of building](#order-of-building)
- [Decisions taken before building](#decisions-taken-before-building)

<!-- tocstop -->

Status: **approved by Jon on 16 December 2026. Built so far: `flavours.json`, `common.py`, `gate`, `report_check` (with the schemas for all 14 agents), `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton`, `rules_lint`, `mutate`, `clause_check`, `source_register`, `proxy_run`, `plan_lint`, `touchpoints`, `brief`, `new_flavour`, `corpus_lint` and `dod_evidence`: every tool in it. Added since: `roles.json` with `roles.py` (what each role needs, for any flavour) `agent_defs` (generates the tool map in each agent definition and lints them), `progress`, `events` and `status` (the event log `.agent/events.jsonl`, written by `gate`, `mutate` and `progress`, and the command that shows what is running or stalled in this checkout and its worktrees; `status --summary` adds the seconds each step took; `report` gives the time by agent role from the transcripts and the history `.agent/history.jsonl`; retrospective design step 1), `takeback` (with `--salvage`) and `reuse_map` (writes `docs/agents/reuse-map.md`, the table of what the definitions share, and checks it is current) and `plan_ops` (`ready` lists the tasks that can start and groups those that do not share a path; `status` runs the gates and adds the status row).** It is for whoever builds each tool. It follows [docs/new-flavour-guide.md](../../docs/new-flavour-guide.md), which describes the agents these tools serve.

## Why these tools exist

The agents that build a checker flavour write with a language model, and a model's output cannot be pinned: the same brief can give different files on two runs. The checkers themselves are deterministic, and the way they are built should be as predictable as they are. These tools make it so in three ways:

1. **Generators** produce the mechanical parts (a skeleton, a stub, a brief), so the same inputs always give the same files and nothing mechanical is typed by hand.
2. **Validators** check what an agent produced and answer pass or fail in a fixed form. They are the "done when" of each agent's task, so "done" means the same thing every time, whichever agent and whichever run.
3. **Compact reporters** turn long output into a short, structured summary. This saves tokens in each agent's context and leaves less to interpret.

The rule for this folder is the same as the rule for `tools/`: if a task is repeated and needs no judgement, a tool does it. A model is used only where judgement is needed: what a rule means, how to write a sample, how to implement a rule. Its work is then accepted or refused by a tool.

## The contract every tool keeps

Each tool in this folder meets every line below. A tool that cannot is not added.

| Property | Requirement | Why |
| --- | --- | --- |
| Runtime | Python 3.9 or later, standard library only | The repository tools run on Python 3.9 in continuous integration (CI) (`tools-test.yml`), and nothing is installed (Repository decision 004). |
| How to run | `python3 -B -m tools.agent_tools.NAME ...` from the repository root; `--help` on every tool | One way to call every tool, as for `tools/`. |
| Output | JavaScript Object Notation (JSON) on standard output, keys sorted, indent 2, a final newline. Only `brief` writes Markdown. Messages for people go to standard error. | Agents parse it without guessing. Sorted keys make two runs comparable byte for byte. |
| Exit codes | 0 pass, 1 fail (findings), 2 usage or input error, 3 the tool could not run (a command missing or timed out) | The checkers' own codes, so an agent reads every exit code the same way. |
| Determinism | The same inputs and repository state give the same bytes. No clock is read except to time out a child process; no time, host, user or absolute path appears in output; lists are sorted; paths are relative to the repository root with `/` separators. | The tools gate agent work. A gate that varies between runs is not a gate. |
| Side effects | No network. No writes except to a file the caller names, or to a temporary directory that is removed. No `git commit`, `push`, `tag` or merge. | Agents run these tools freely; the permission rules in `.claude/settings.json` stay the only route to anything outward-facing. |
| Independence | No tool imports a checker package (`bashcheck`, `composecheck`, `dockerfilecheck`, `pythoncheck`). A checker is run as a separate process, as `tools/t.py` does. | Compose decision 001: the flavours stay independent, and so do the tools that drive them. |
| Ambiguity | A tool refuses rather than guesses: a missing anchor, an unknown flavour, a table in the wrong form, or two matches where one is expected is exit 2 with a message. | The tools exist to remove guessing. |
| Own standard | Each file passes the Python checker with its `# python-kind:` line (`script`, `library` or `test`), every function has a complexity of at most 8, and the tests cover 100 per cent of lines and branches. | Every tracked Python file in the repository already passes the checker. The complexity ratchet (`tools/complexity.py`) already measures every file under `tools/`, including this folder. |
| Tests | `tools/agent_tools/tests/`, `unittest` only, with fakes for child processes where a real run would be slow | As for `tools/test_tools.py`. |

## The shared foundation

Two files that the tools share. They are not tools themselves.

### `flavours.json`: the description of each flavour

**Purpose.** One record per flavour (while a flavour is being started, its record is read from `<folder>/docs/design/flavour-record.json`; the scaffolder moves it into this file, because the tests of this file need the package and workflows to exist), so the tools work for any flavour without code changes: `folder`, `package`, `rule_prefix` (`PYT-`), `tag_prefix` (`python-v`), `plugin`, `title`, `interpreter` (`python3` or `python3.12`), `sample_suffixes` (`.py`), `kind_pattern` (the declaration line, or `null` for Dockerfile, which infers its target), `rule_scope_keys` (the extra keys a rule entry may carry: `profiles`, `tiers` or `targets`), `test_workflow` and `release_workflow`.

**Why.** Today four tools hold their own table of flavours (`tools/t.py`, `tools/ship_release.py`, `tools/changelog_check.py`, `tools/test_drift.py`). A fifth and sixth copy would drift. One record that these tools read, with a test that compares it with the existing tables, keeps them in step without editing the existing tools.

**Test.** `tests/test_flavours.py` fails if a record disagrees with `t.py`, `ship_release.py` or `changelog_check.py`, or with the files in the flavour's folder (the package exists, the workflows exist).

### `common.py`: shared helpers

**Purpose.** Load `flavours.json`; run a child process with a timeout and capture its output; write sorted JSON; resolve and check paths inside the repository; read Markdown tables (needed by `brief`, `plan_lint` and `dod_evidence`).

**Why.** These five jobs recur in nearly every tool. Written once, they behave the same in each.

## The tools

Every tool below is specified under the same nine headings: purpose, why, used by, command, input, output, refuses, reuses and done when. The agents are numbered as in the proposal: 1 researcher, 2 standard drafter, 3 proxy tester, 4 architect, 5 scaffolder, 6 parser builder, 7 facts builder, 8 corpus author, 9 clause author, 10 rule implementer, 11 verifier, 12 hardener, 13 release engineer, 14 definition-of-done auditor.

### For every agent

#### 1. `gate`: run the quality gates and report in a fixed form

- **Purpose.** Run one or more named gates for a flavour and print one short JSON summary.
- **Why.** Every agent's "done when" is a gate. Today an agent reads hundreds of lines of test output and decides for itself whether it passed. `gate` makes that decision the same way every time, in about ten lines.
- **Used by.** Every agent that has `Bash`, and the orchestrator.
- **Command.** `gate FLAVOUR GATE...`
- **Gates.** `test` (`make py-test`), `branch` (`make py-branch`), `run` (`make py-run`), `docs` (the flavour's `tools.standard_docs --check`, which compares and writes nothing), `build` (the flavour's `tools.build_zipapp` run twice into temporary folders, and the same checksum), `complexity` (`tools/complexity.py` or the flavour's own copy), `architecture` (the flavour's `tests.test_architecture` alone), `changelog` (`tools/changelog_check.py`), `golden` (the flavour's golden and clause tests alone).
- **Output.** For each gate: its name, passed or not, its exit code, counts (tests run, failures, errors; lines and arcs for `branch`), and at most five first failures (test name and first error line). For `branch`, the missed arcs exactly as the coverage tool prints them (`file:from -> to`), at most twenty. Never a duration.
- **Refuses.** An unknown flavour or gate. A gate the flavour does not have (`branch` on a flavour with no coverage target) is exit 2, not a pass.
- **Reuses.** The parsing in `tools/t.py`; the Makefile targets of each flavour; the coverage tool's own missed-arc lines.
- **Done when.** Tests against fake child processes for every gate, pass and fail; and one real run per gate on Compose, the fastest flavour.

#### 2. `brief`: turn a delivery-plan task into an agent brief

- **Purpose.** Read one task row of a delivery plan and write the brief an agent starts from, under fixed headings: role, from the orchestrator (flavour facts from `flavours.json`, then `--extra` lines), read first, do, never, done when, report. What holds for every agent is in `docs/agents/shared-rules.md`, not in the brief. With `--out` it prints the one line to start the agent with. The gates default to those of the role in `roles.json`.
- **Why.** An agent starts with no context, so its brief is its most important input, and today the orchestrator writes it by hand each time. The same row should always give the same brief.
- **Used by.** The orchestrator, for every task of agents 5 to 14.
- **Command.** `brief PLAN TASK-ID --agent NAME [--gate GATE]... [--jon] [--out FILE]`. The orchestrator names the gates that check the task, and gives `--jon` once Jon has answered a task that waits for Jon.
- **Input.** A delivery plan whose task tables have the columns `ID`, `Task`, `Depends on` and `Done when` (the form of the Python plan), and whose section "Rules for every task" holds the standing rules.
- **Output.** Markdown. "Do" is the task text; "Done when" is the row's text and the `gate` command that checks it; "Never" copies the plan's standing rules word for word; "Read first" lists `CLAUDE.md`, the plan and each file path the row names; "Report" names the schema that `report_check` holds the report to, and says that the agent's final message is only that JSON object, with no code fence or other text. No date.
- **Refuses.** A task ID not found, or found twice. A dependency that is not marked done: a task is done when a table with the columns `ID` and `Done` has a row for it, which the orchestrator adds. A plan that `plan_lint` fails. A task that waits for Jon, without `--jon`. An agent with no report schema.
- **Done when.** Tests on the real Python delivery plan: the same row gives the same bytes on every run, and a row with an unmet dependency is refused.

#### 3. `report_check`: hold an agent's final report to its form

- **Purpose.** Check an agent's final report, saved as JSON, against the schema for its role.
- **Why.** The final report is all that comes back from an agent. If its form varies, the orchestrator has to interpret it, which reintroduces the variation the tools remove. A checked form also makes "readings" and "stop and raise" items impossible to lose.
- **Used by.** The orchestrator, after every agent.
- **Command.** `report_check ROLE REPORT.json`
- **Input.** The schemas in `tools/agent_tools/schemas/ROLE.json`, written in a small subset of JSON Schema (`type`, `required`, `properties`, `items`, `enum`), checked by the tool itself because no package may be installed. Every report has at least `task`, `files_changed`, `gates` (the output of `gate`), `readings` and `raised`.
- **Output.** Each problem with its JSON path.
- **Refuses.** A schema keyword outside the subset.
- **Done when.** Tests for each keyword and each role's schema, pass and fail.

### For the standard and the design (agents 1 to 4)

#### 4. `source_register`: pin what the research relied on

- **Purpose.** Record each source the researcher used (its address, the date it was retrieved, and the SHA-256 and size of the saved text), and later check that the saved copies are unchanged.
- **Why.** A standard cites style guides and linter documentation that change over time. Without a pinned copy, a later agent may read a different page and draw a different conclusion, and the reason for a rule cannot be checked. The date is given by the caller, so the tool never reads a clock.
- **Used by.** Agents 1 and 2.
- **Command.** `source_register add REGISTER --id ID --url URL --retrieved YYYY-MM-DD --file SAVED.txt` · `source_register check REGISTER`
- **Input and output.** A register file the caller names (for example `<flavour>/docs/design/sources.json`), entries sorted by ID. The tool reads only the saved file; the agent fetches the page with its own tools.
- **Refuses.** An ID used twice; a date not in the form `YYYY-MM-DD`; a saved file outside the repository.
- **Done when.** Tests for adding, a changed file, a missing file.

#### 5. `rules_lint`: apply the constitution's admission test to rule entries

- **Purpose.** Check every rule entry of a flavour's `rules.json`, or of a draft candidate list, mechanically.
- **Why.** The constitution admits a rule only if it cites a principle, says why, and says how to fix it. These are checked today by each flavour's catalogue tests, which exist only once the package exists. The drafter needs the same check while the standard is still a draft, and the implementer needs it when importing a family.
- **Used by.** Agents 2 and 10; the verifier (11).
- **Command.** `rules_lint FLAVOUR [--file PATH] [--draft --register PATH]`
- **Checks.** The header (standard name, an integer version, the constitution version); the principles equal P1 to P8 as headed in `docs/deterministic-standards-constitution.md`; for each rule: the ID has the form `PREFIX-FAMILY-NNN` with the flavour's prefix, `family` matches the ID, `stage` is 1 to 4, `principles` is a non-empty list of known principles, `text`, `why` and `fix` are non-empty, the ID is unique, and only the flavour's known keys appear. Where the flavour has `docs/rules-approved.json`, every row of `data/rules.json` must be identical to its row there. With `--draft`, each candidate also needs `decidable` (true or false, with a reason when false) and `sources` (IDs in the source register).
- **Done when.** Tests for each check, and a clean run on the four existing `rules.json` files.

#### 6. `proxy_run`: run rough detectors over pinned real code

- **Purpose.** Run the proxy tester's throwaway detectors over a fixed list of real files and report the number of hits per rule, with a sample of hits chosen by a fixed seed.
- **Why.** The proxy test decides whether a rule is kept, narrowed or dropped, by reading its hits on real code (`python/docs/design/python-standard-proxy-test.md`). If the files or the sample change between runs, two readers judge different evidence. Pinning both makes the evidence repeatable.
- **Used by.** Agent 3, and Jon when he reviews the result.
- **Command.** `proxy_run --detectors FILE.py --files LIST --seed N --sample K`
- **Input.** The flavour's `real-files.json`: an object whose `files` each have a `path` from the root of the repository, a `set` of `proxy` or `held-back`, and a `sha256` (the researcher's proposed `repositories` sit beside it). Only the `proxy` set is opened. The detectors file defines `DETECTORS`, a dictionary from a rule to a function that takes a file's text and returns line numbers; it is run in a child process in isolated mode (`proxy_child.py`). The detectors are throwaway research code and are never part of a checker.
- **Output.** For each rule: the hit count, the number of files with a hit, and `K` hits chosen with `random.Random(N)` from the sorted list of hits.
- **Refuses.** A file whose checksum differs from the list, and any file of the `held-back` set.
- **Reuses.** The approach of `python/corpus/proxy_audit.py`.
- **Done when.** Tests with a small fixed set of files and detectors, giving the same sample on every run.

#### 7. `plan_lint`: check that a delivery plan can be run

- **Purpose.** Check a delivery plan's task tables, and print the tasks in an order that respects their dependencies.
- **Why.** The orchestrator runs tasks from the plan. A missing dependency, a cycle or a task with no "done when" stalls agents or lets them finish without a gate. Checking the plan once, before any agent starts, removes that risk.
- **Used by.** Agent 4, and the orchestrator before every phase.
- **Command.** `plan_lint PLAN`
- **Checks.** Unique task IDs; every dependency is a task ID, a range of them (`A-3 to A-5`), `none` or `Jon`, so a dependency on a phase or on "all" is a problem; no cycles; every task has a non-empty "done when"; no row with the wrong number of cells.
- **Output.** The problems, and the tasks in dependency order, ties broken by ID with numbers compared as numbers.
- **Done when.** Tests on the real Python and Dockerfile plans, which pass, on the real Compose plan, which has a dependency cycle, a broken row and dependencies on phases, and on plans with each fault.

#### 8. `touchpoints`: list the places outside a flavour's folder that name it

- **Purpose.** Search the tracked files outside the flavour folders for an existing flavour's identifiers, and list each file and line. Show whether the new flavour already appears in that file, so the list doubles as a progress checklist.
- **Why.** A new flavour must be added to 14 places outside its folder (the guide, Part B). The list was made by hand, and it changes as the repository grows. A search finds them every time.
- **Used by.** Agents 4 and 5.
- **Command.** `touchpoints --like EXISTING [--new NEW]`. `--new` needs the new flavour's record, so the architect runs it without and the scaffolder with.
- **Input.** The identifiers of both flavours from `flavours.json`; the file list from `git ls-files`.
- **Output.** For each file: the lines that name the existing flavour, and whether the new one appears.
- **Limits.** Report only. It does not edit the shared files: each is different (a tuple in Python, a list of paths in a workflow), and an agent makes each change with `tools/edit_text.py`. The GitHub tag rule is outside the repository and is always listed as a manual step for Jon.
- **Done when.** A test that its output for Dockerfile includes every file in the guide's checklist.

### For the build (agents 5 to 10)

#### 9. `new_flavour`: create a flavour's skeleton from an existing one

- **Purpose.** Create a new flavour folder by copying the flavour-neutral files of an existing flavour under a rename map, and writing the rest from templates, including the test workflow and a placeholder release workflow. The source is Python by default: its registry lists family modules, which `rule_skeleton` and `mutate` need (the specification first said Compose).
- **Why.** The scaffold is the largest piece of mechanical work in a new flavour, and the place where an agent is most likely to copy something it should not, or miss a name. A generator gives the same skeleton every time. It also starts the release tools as renamed copies, for the release engineer to finish.
- **Used by.** Agent 5.
- **Command.** `new_flavour NEW [--from python] [--apply]` (without `--apply`, a dry run that lists what it would write)
- **Input.** The new flavour's record, already in `flavours.json`; `skeleton.json`, an explicit list of the files to copy, each marked `copy` (renamed) or `template` (written from `templates/*.tmpl`, for files whose existing version is flavour-specific, such as `rules/base.py`, `rules/registry.py`, `data/rules.json` and `tests/test_clauses.py`). The template of `test_clauses.py` checks that each clause belongs to a rule in `docs/rules-approved.json`, not in the catalogue, because clauses are written before their rules are built.
- **Rename.** Whole identifiers only, in a fixed order (package, then folder, then prefixes, then title). After renaming, any remaining identifier of the source flavour is listed as a leftover.
- **Output.** The files written, the leftovers, and the next command to run (`touchpoints`).
- **Refuses.** A target folder that contains anything but `docs/` (the researcher, drafter and architect have written there before the scaffolder runs, but a package or a Makefile means an earlier attempt); a file it would write that already exists, named in the message, because it never overwrites; a flavour missing from `flavours.json`; a file in `skeleton.json` that does not exist in the source. Every check is made before the first write, so a refusal leaves nothing behind.
- **Writes.** Only inside the new folder and `.github/workflows/`.
- **Done when.** A test that creates a flavour in a temporary copy of the repository, where the target already holds a `docs/` folder, and the copy's `make py-test` passes with the empty skeleton; and a test for each refusal, which also shows that nothing was written.

#### 10. `rule_skeleton`: add the stubs for one rule

- **Purpose.** For one rule ID: add the class stub to its family module, the module's import and entry in `rules/registry.py` when the module is new, and a test-class stub in the family's test file. It works on a registry that lists family modules, as Python's does (Python's architecture test allows any family module, so no import-table row is needed). Bash, Compose and Dockerfile list every class, and the tool refuses them.
- **Why.** These four edits are the same for every rule and are where small slips (an unsorted import, a forgotten registry line, an architecture-table entry) cost an agent a whole test cycle. The implementer should spend its effort on the rule's logic only.
- **Used by.** Agent 10.
- **Command.** `rule_skeleton FLAVOUR RULE-ID --base BASECLASS --module NAME [--apply]` · `rule_skeleton FLAVOUR RULE-ID... --register [--apply]`
- **Register mode.** For rules whose classes and tests already exist, because they were copied from a verified family's worktree: add only the registry entries. It writes no class and no test. It is how the orchestrator merges a family without merging the shared files.
- **Rules.** The class is named family plus number (`Doc001`), has one hook and does not override `check`. Imports and registry entries go in sorted order. Every edit is an exact text insertion at an anchor, as `tools/edit_text.py` does.
- **Refuses.** A rule ID not in `rules.json`; a class that already exists (except with `--register`, which refuses a class that does not); a result in which a rule registered before is no longer registered; a base class the flavour does not have; an anchor not found or found twice.
- **Done when.** Tests that add rules to a temporary copy of Python: the architecture and registry tests then pass, and the rule's golden tests fail until the logic is written. For register mode, a test that merges two families built from the same commit, one after the other, and ends with both registered.

#### 11. `golden_lint`: check a rule's golden samples before any code

- **Purpose.** Check that the clause author's work is complete and well formed, without running the checker.
- **Why.** The clause author finishes before any rule code exists, so the flavour's golden tests cannot judge its work yet. A broken `.expected` file or an orphan sample found later costs the implementer a cycle, and the fault is blamed on the wrong agent.
- **Used by.** The orchestrator, as agent 9's "done when" (the clause author has no `Bash`, so it cannot run tools: see `docs/agents/09-clause-author.md`), and the verifier. It reads `clauses.txt`, so the orchestrator runs the flavour's `make py-clauses` first.
- **Command.** `golden_lint FLAVOUR RULE-ID...`
- **Checks.** Every clause in `clauses.txt` names a passing and a failing sample that exist; every sample belongs to a clause; every sample has an `.expected` file; a passing sample's `.expected` is empty and a failing sample's is not; each `.expected` line has the form `line:column` and points inside the sample. The `.expected` checks apply only to flavours whose `flavours.json` record has `positions` true (Bash and Python). The declaration line is not checked: some samples leave it out on purpose.
- **Done when.** Tests for each check, and a clean run on every rule of the four flavours. A rule that fails is reported, not fixed.

#### 12. `golden_freeze`: prove the samples did not change after hand-over

- **Purpose.** `save` records the SHA-256 of every golden file and clause file of the named rules, and of the tracked files that decide how the work is tested (the flavour's Makefile, its golden, clause and architecture tests, its `tools/`, `tools/agent_tools/`, and the agents' hooks, definitions and settings); `check` reports any file added, removed or changed since.
- **Why.** The separation of duties is the heart of the workflow: the implementer must make the clause author's samples pass, never change them. A hook can stop the edit (the guide's section on hooks), and this tool is the evidence that nothing slipped through, for example through a shell command.
- **Used by.** The orchestrator (`save`, when agent 9 finishes) and agent 11 (`check`).
- **Command.** `golden_freeze save FLAVOUR RULE-ID... --out MANIFEST` · `golden_freeze check MANIFEST [--root DIR]`, where `--root` is the checkout to compare, such as an agent's worktree
- **Where the manifest goes.** A file the caller names, outside the golden folders. Inside them it would be an orphan sample, and a change to them needs a changelog entry (AC18).
- **Done when.** Tests for each kind of change.

#### 13. `golden_one`: run one rule's golden samples and show the difference

- **Purpose.** Run the flavour's checker on one rule's samples and print, for each sample, the expected and actual positions of that rule's findings.
- **Why.** The implementer's loop is "change the rule, see if its samples pass". The full suite takes from 10 seconds (Compose) to about a minute (Bash), and its failure messages are not shaped for one rule. A one-rule loop is faster and shows exactly what is wrong.
- **Used by.** Agent 10 (in its loop) and `mutate`.
- **Command.** `golden_one FLAVOUR RULE-ID [--root DIR]`
- **How.** It runs `INTERPRETER -B -m PACKAGE check --root GOLDEN-FOLDER --format json SAMPLES` as a separate process, keeps only the findings of the named rule, and compares their positions with each `.expected`. The checker's command line cannot select a rule, by design (PRD section 12), so the tool filters the output instead.
- **Output.** For each sample: passed or not, and the missing and unexpected positions. For a flavour whose samples record no positions (Compose, Dockerfile), whether the rule fired.
- **Limits.** A Bash rule limited to the medium or large tier cannot be shown by fragments in a whole run (Bash test strategy, section 5.4). For those the tool says so (exit 3) and points to the flavour's own test class.
- **Done when.** Agreement with the flavour's golden test on every rule of Compose and Dockerfile, and on a sample of Bash and Python rules.

#### 13a. `clause_check`: check that clause lists are data before they are run

- **Purpose.** Parse every file in a flavour's `tools/clauses/`, without running it, and refuse anything but a docstring and assignments of constants, names, lists and tuples.
- **Why.** The clause lists are Python that `make py-clauses` executes, and the clause author writes them. Without this check, an agent with no `Bash` could have code run by the orchestrator.
- **Used by.** The orchestrator, before `make py-clauses`.
- **Command.** `clause_check FLAVOUR [--root DIR]`
- **Done when.** A clean run on the four existing flavours, and a test for each kind of thing refused.

#### 14. `corpus_lint`: check corpus files before the checker exists

- **Purpose.** Check the corpus author's files against an intent file that records, for each file, its set (`good`, `near-miss`, `failures`, `poor`, `legacy`) and the rule it guards or breaks.
- **Why.** The corpus is written from the standard before the checker exists (guide, phase K), so it cannot be checked by running the checker. Its form can. Later, the flavour's `make_corpus.py` records the real verdicts, and the intent becomes something those verdicts can be compared with.
- **Used by.** The orchestrator, as agent 8's "done when" (the corpus author has no `Bash`: see `docs/agents/08-corpus-author.md`).
- **Command.** `corpus_lint FLAVOUR`
- **Checks.** Every file is in the intent file once, and every entry has a file; sets are the five named; each failing and near-miss entry names a rule in `rules-approved.json`; each file has the declaration line where the flavour has one; every rule has a failing file.
- **The intent file** is `corpus/intent.json` (Jon, 16 December 2026). Python's `expected.json` and `manifest.md` are records of the checker's output, and are generated, so they cannot hold the author's intent.
- **Done when.** Tests for each check.

### For verification and sign-off (agents 11 to 14)

#### 15. `mutate`: show that the golden samples would notice a wrong rule

- **Purpose.** For each named rule, report the lines and branches its golden samples never reach, and the small changes to its logic that they do not notice.
- **Why.** Coverage shows that code ran, not that its result was checked. With a rule "at most 79 characters" and samples of 50 and 120 characters, coverage is complete, yet the samples still pass if the rule says 80.
- **Used by.** Agent 11, and the hardener (12) for the whole flavour before release.
- **Command.** `mutate FLAVOUR RULE-ID... [--root DIR]` (Python's layout only; other flavours are refused). `--root` is the checkout to examine, such as an agent's worktree
- **How.** The package and the rule's samples are copied to a temporary folder, and nothing in the repository is changed. The samples must pass unbroken. They are then run under covtrace. Then each break is made in the copy, one at a time, and `golden_one`'s comparison is run again.
- **Breaks.** In the rule's class and what it uses from the same module: a comparison moved (`<` and `<=`, `==` and `!=`, and their like), a whole number raised by one, `and` and `or` swapped, a condition negated, and a `return`, `break` or `continue` inside an `if` removed. They are listed by `mutants`, which runs under the flavour's interpreter, because only that can parse the flavour's code. A break to the reported line and column was rejected: Python's samples record both, so such a break is always caught (Jon, 16 December 2026).
- **Output.** For each rule: the lines and branches not reached, the number of breaks, and each survivor with its line and the text before and after.
- **Exit.** 1 if anything was not reached or a break survived.
- **Reading a survivor.** Either a sample is missing, or the break changes nothing the rule reports. A person or the verifier decides which; the tool cannot.
- **Done when.** End-to-end tests on a very small checker: samples either side of a limit catch every break, samples without the boundary let it survive, and a path no sample takes is named.

#### 16. `dod_evidence`: gather the evidence for a definition of done

- **Purpose.** Read a flavour's definition-of-done document, run the commands its tables name (from a fixed allow-list), check that every test file it cites as evidence exists, and print the result per row.
- **Why.** The auditor's job is to check evidence, not to have opinions. If it reruns commands by hand it may run different ones, or misread the output. This tool gives two audits of the same commit the same result, and leaves the auditor to judge only the rows that need a person.
- **Used by.** Agent 14.
- **Command.** `dod_evidence FLAVOUR`
- **Allow-list.** `make py-test`, `py-branch`, `py-run`, `py-docs`, `py-build`, `py-reference`, `py-release` and `python3 tools/complexity.py`. A command outside the list is reported as "not run", never run: a document is not a script.
- **Output.** For each row (F1 to F11, AC1 to AC24, the gates): the status the document claims, the commands run with their exit codes and headline figures (through `gate`), and any cited test file that does not exist.
- **Limits.** It never edits the document; the auditor and Jon do.
- **Done when.** A clean run on the Compose definition of done, and tests with a document that cites a missing test.

## What you can watch

A person can see what the build is doing without waiting for an agent's final report. Two things write the event log (`.agent/events.jsonl` in each checkout, and `.agent/history.jsonl` in the main checkout, which outlives a worktree):

- **The hook `.claude/hooks/call_trace.py`** (registered in `.claude/settings.json`) writes a `start` and an `end` for every `Bash`, `Write`, `Edit`, `Task` and `Agent` call of the main session and of every agent, with the seconds, whether it succeeded and the agent's name. A notification (a permission prompt, for example) becomes a `wait` event. A command that is refused before it runs leaves its `start` open, so it shows as running, then as `STALLED`.
- **The tools themselves** write `start`, `end` and `progress` events for the steps that take long, and `step` events when an agent marks a progress step done.

Read it with `python3 -B -m tools.agent_tools.status` (state of each checkout), `status --recent 20` (the last events), `status --summary` (seconds by tool) and `python3 -B -m tools.agent_tools.report` (time by role, from the transcripts and the history). A `gate` result carries its `seconds`, says when it took more than one and a half times its usual time (`slower_than_usual`), and the branch gate lists its ten slowest test classes (`slowest_classes`).

| Tool | What it shows while it runs |
| --- | --- |
| `gate` | Start and end of each gate, with the seconds, the flavour and the checkout |
| `mutate` | Start, end, and a progress line every 10 mutants |
| `dod_evidence` | Start and end of each command it runs, and each gate inside it |
| `takeback` | Start and end of the whole take-back, and each gate it runs again |
| `proxy_run` | Start and end of the run |
| `progress` | A `step` event each time an agent marks a step done |
| `status`, `report` | Read the log. They write nothing |
| `agent_defs`, `brief`, `clause_check`, `common`, `corpus_lint`, `events`, `flavours`, `gate_pace`, `gate_scope`, `golden`, `golden_freeze`, `golden_lint`, `golden_one`, `mutants`, `new_flavour`, `plan`, `plan_lint`, `plan_ops`, `proxy_child`, `reuse_map`, `report_check`, `roles`, `rule_skeleton`, `rules_lint`, `skeleton_text`, `source_register`, `touchpoints` | Quick (a few seconds at most) or a library: the hook records each command with its seconds, so no tool-side event is needed |

## Considered and not proposed

| Idea | Why not here |
| --- | --- |
| A list of uncovered branches | The coverage tool already prints each missed arc, one sorted line each (`vendor/python_code_coverage_check/covtrace/arcs.py`). `gate branch` passes them on. |
| A generator for table-driven tests | `unittest`'s `subTest` over a list of rows already does this, in a test the agent writes. A tool would save little. |
| A workflow generator | Part of `new_flavour`, which copies the two workflows with their pinned actions. |
| A parser cross-check, a tree printer, a fuzz harness, a plugin comparison | Each depends on one language or one flavour, so each belongs in that flavour's own `tools/` (the rule in `tools/README.md`). The precedents are `bash/tools/compare_shfmt.py`, `bash/bashcheck/outline/dumping.py`, `docker-compose/tests/test_parser_fuzz.py` and `bash/tools/plugin_compare.py`. |
| An automatic patcher for the shared files | Each shared file is different, and an automatic edit to a tuple or a workflow is the kind of change that needs a look. `touchpoints` lists them, and `tools/edit_text.py` makes each change exactly. |

## What each tool adds, and who runs it

A tool earns its place only if something specific goes wrong without it. If a tool cannot keep its line in the last column, it should be dropped. The agents do not read this file: each agent's own document in `docs/agents/` has a **Tools** section saying what it runs, when, and what to do if it fails. Change both together.

| Tool | Built | Run by | When | Without it |
| --- | --- | --- | --- | --- |
| `gate` | Yes | 5, 6, 7, 10, 11, 12, 13, orchestrator | Before an agent reports, and before its work is passed on | The agent reads long test output and decides for itself that it passed |
| `brief` | Yes | Orchestrator | Before starting an agent | Briefs are written by hand, and a standing rule is left out of one |
| `report_check` | Yes | Orchestrator | After every agent | A report omits its readings or raised items, and a question for Jon is lost |
| `source_register` | Yes | 1, 2 | When a source is saved, and before it is cited | A source page changes, and nobody can check why a rule was made |
| `rules_lint` | Yes | 2, 10, 11 | While drafting rules, after importing them, and at verification | A rule with no principle or fix gets in, or an agent rewords an approved text |
| `proxy_run` | Yes | 3 | When testing candidate rules on real code | Two runs look at different hits, so a keep-or-drop decision cannot be repeated |
| `plan_lint` | Yes | 4, orchestrator | When a plan is written, and before each phase | A missing dependency or a cycle is found half-way through a phase |
| `touchpoints` | Yes | 4, 5 | When planning and scaffolding | One of the 14 places outside the folder is missed, for example a workflow path |
| `new_flavour` | Yes | 5 | Once per flavour | An agent copies another flavour by hand and brings its names or rules with it |
| `rule_skeleton` | Yes, Python layout | 10, orchestrator | Before writing a rule, and when merging a family | A rule is written but never registered, so it silently never runs |
| `golden_lint` | Yes | Orchestrator, 11 | When samples are handed over, and at verification | A malformed sample reaches the implementer, who is blamed for failing it |
| `golden_freeze` | Yes | Orchestrator (`save`), 11 (`check`) | At hand-over, and first thing at verification | The implementer makes a failing sample pass by editing the sample |
| `golden_one` | Yes | 10 | After each change to a rule | The implementer runs the whole suite on every change and searches its output for one rule |
| `clause_check` | Yes | Orchestrator | After the clause author finishes, before `make py-clauses` | An agent with no shell writes code into a clause list, and the orchestrator runs it |
| `corpus_lint` | Yes | Orchestrator | When the corpus author finishes | A rule has no failing file, and it is found only after the checker is built |
| `mutate` | Yes, Python layout | 11, 12 | After a family passes its gates, and before release | Weak samples look complete: coverage is 100 per cent and a wrong rule still passes |
| `dod_evidence` | Yes | 14 | At sign-off | A row is signed off on a claim in a document, with no command run |

## Order of building

The order follows Phase T in [docs/agents/README.md](../../docs/agents/README.md#phase-t-building-the-agents-and-tools). Each step is useful on its own, and the later ones use the earlier ones.

**Before the trial of the rule loop:**

1. **The foundation and the two tools every agent uses:** `flavours.json`, `common.py`, `gate`, `report_check`.
2. **The rule loop:** `golden_lint`, `golden_one`, `rule_skeleton`, `golden_freeze`.
3. **Verification:** `mutate`, `rules_lint`.

Then the trial: rebuild the Python DOC family with agents 9, 10 and 11. The Python package uses 3.12 syntax, so any part of these tools that reads its syntax tree (`rule_skeleton`, `mutate`) runs that part under the flavour's interpreter.

**After the trial,** in the order of a flavour build, one stage at a time (Jon, 16 December 2026):

4. **Write the standard:** `source_register`, `proxy_run`, with agents 1, 2 and 3. Built.
5. **Design and plan:** `plan_lint`, `touchpoints`, `brief`, with agent 4. Built.
6. **Set up and build the core:** `new_flavour`, with agents 5, 6 and 7. Built.
7. **Sample files:** `corpus_lint`, with agent 8. Built.
8. **Harden, release, sign off:** `dod_evidence`, with agents 12, 13 and 14. Built.

## Decisions taken before building

Settled by Jon on 16 December 2026:

1. **This specification is approved.**
2. **Coverage is 100 per cent for this folder,** as for `python/tools/fixer/`. It needs a coverage run for `tools/agent_tools/`, which `tools/` does not have today.
3. **Changes to existing files** that adding the folder needs: a row in `tools/README.md`; the new test modules in the test command of `.github/workflows/tools-test.yml`; and `.agent/` in `.gitignore`, for the files the tools write (briefs, freeze manifests, reports, downloaded real files).
4. **The intent file of the corpus** is `corpus/intent.json`.
5. **`dod_evidence` may run `make py-release`,** although it takes several minutes for Bash: sign-off runs the real gate.
