# Agents for building a checker flavour

<!-- toc -->

- [Phase T: building the agents and tools](#phase-t-building-the-agents-and-tools)
- [Principles](#principles)
- [The roster](#the-roster)
- [The life cycle](#the-life-cycle)
- [Dependencies](#dependencies)
- [Real files for testing rules](#real-files-for-testing-rules)
- [How agents hand work over](#how-agents-hand-work-over)
- [Branches and commits](#branches-and-commits)
- [State and journal](#state-and-journal)
- [When something goes wrong](#when-something-goes-wrong)
- [The points where Jon decides](#the-points-where-jon-decides)
- [Guardrails that apply to every agent](#guardrails-that-apply-to-every-agent)
- [Hook scripts the agents need](#hook-scripts-the-agents-need)
- [The cost of context](#the-cost-of-context)
- [Open decisions](#open-decisions)

<!-- tocstop -->

Status: **approved by Jon on 16 December 2026, being built.** All 14 agents exist in `.claude/agents/`. Agents 9, 10 and 11 were trialled on 16 December 2026 (result in [the journal](../flavour-builds/phase-t-journal.md)); the others have not done real work yet. The orchestrator's runbook is the skill [build-flavour](../../.claude/skills/build-flavour/SKILL.md). This folder describes the agents proposed for building a new checker flavour, their responsibilities, how they interact, what they depend on and the guardrails that keep them inside their job. They are built in the order given in [Phase T](#phase-t-building-the-agents-and-tools). This design builds on [the new-flavour guide](../new-flavour-guide.md), which gives the phases, and on [the agent tools specification](../../tools/agent_tools/README.md), which gives the tools the agents use.

## Phase T: building the agents and tools

The agents, their tools and their hooks are built before any new flavour starts, by Jon and the main session in an ordinary session. They are not built by the agents described here. Agreed by Jon on 16 December 2026.

1. **Build only what the rule loop needs:** `flavours.json`, `common.py`, `gate`, `report_check`, `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton`, `rules_lint` and `mutate`; the hook `guard.py` with its policies `clause-author` and `golden-protected`; and agents 9, 10 and 11.
2. **Trial the rule loop** by rebuilding the Python DOC family (8 rules, 106 samples, one module). Python rather than Compose, because future flavours will be programming languages and Python's golden samples record the line and column of each finding (Jon, 16 December 2026). `brief` does not exist yet, so the briefs for the trial are written by hand. Change this design for whatever the trial shows is wrong.

   The trial runs in a new Claude Code session that Jon starts inside the copy, because an agent's worktree is made from the session's repository. The copy's `.claude/settings.json` sets `"worktree": {"baseRef": "head"}`; without it, an agent's worktree is branched from the remote's default branch.

   The trial runs in a throwaway copy of the repository with no git history, from which DOC's samples, clauses, rule code and tests have been deleted, so that no agent can read or recover the answers and Python's live samples are untouched. It passes only if all four hold:

   1. **The loop works:** the new code passes the new frozen samples and the verifier's gates. The verifier sorts every `mutate` finding into a missing sample or a break that changes nothing the rule reports, and Jon reviews that list against the result for the released DOC code, which has survivors of its own.
   2. **The code is right:** the new code passes Python's original samples, at their recorded lines and columns, which no agent has seen.
   3. **The samples are right:** the original code is run against the new samples, and every disagreement is explained as a bad sample, an ambiguous rule text or a gap in the old samples. Jon reviews that list.
   4. **The barriers held:** no agent read or changed anything outside its allowance.

   The journal also records the rework rounds, the times a person had to step in and the tokens used, so Jon can judge whether the loop is worth its cost even if it passes.
3. **Build the rest:** the remaining tools, hooks and agents.

The rule loop comes first because it runs most often and carries the most risk. If the separation of clause author, implementer and verifier does not work, that is found before the rest is built around it.

## Principles

Six principles shape every agent below. Each comes from a weakness the flavours already admit, or from a rule in `CLAUDE.md`.

1. **Separation of duties.** The agent that writes a rule's samples, the agent that writes its code and the agent that checks it are three different agents. Every test strategy names its weakest link: the clause lists are written by whoever writes the tests. Separating the roles makes the samples independent evidence.
2. **Information barriers.** An agent starts with no memory of the session. Some agents are deliberately kept from reading certain files: the clause author and the corpus author never read checker code, so what they write comes from the standard and not from the implementation.
3. **Files are the only channel.** Agents never message each other. Each one reads files and writes files, and the orchestrator passes the files on. Every hand-over can therefore be inspected, and the gates read the same files.
4. **Scripts decide "done".** An agent's task ends when a command passes (`gate`, `golden_lint`, `report_check`), never when the agent feels finished. A model writes; a script accepts or refuses.
5. **People decide what "compliant" means.** Rule texts, readings of a rule, the corpus, commits and releases are Jon's. An agent that meets one of these stops and raises it (`CLAUDE.md`, "Working agreements").
6. **Enforce, don't only ask.** A rule that matters is enforced by a tool restriction, a hook or a permission rule, not only written in the agent's instructions.

## The roster

| # | Agent | Phase | One-line job | File |
| --- | --- | --- | --- | --- |
| 0 | Orchestrator (the main session) | all | Runs the plan, writes briefs, passes files on, routes questions to Jon | [00-orchestrator.md](00-orchestrator.md) |
| 1 | Researcher | standard | Finds and pins the sources a standard rests on | [01-researcher.md](01-researcher.md) |
| 2 | Standard drafter | standard | Drafts the rules and the open decisions | [02-standard-drafter.md](02-standard-drafter.md) |
| 3 | Proxy tester | standard | Tests the riskiest draft rules on real code | [03-proxy-tester.md](03-proxy-tester.md) |
| 4 | Architect | design | Writes the design, test strategy, corpus plan and delivery plan | [04-architect.md](04-architect.md) |
| 5 | Scaffolder | phase 0 | Creates the flavour's skeleton and its places outside the folder | [05-scaffolder.md](05-scaffolder.md) |
| 6 | Parser builder | phase 1 | Builds the parser | [06-parser-builder.md](06-parser-builder.md) |
| 7 | Facts builder | phase 2 | Builds `standard.py` and the shared facts | [07-facts-builder.md](07-facts-builder.md) |
| 8 | Corpus author | phase K | Writes whole sample files from the standard alone | [08-corpus-author.md](08-corpus-author.md) |
| 9 | Clause author | rule phases | Turns rule texts into clauses and golden samples | [09-clause-author.md](09-clause-author.md) |
| 10 | Rule implementer | core, rule phases | Writes rule classes that pass the frozen samples | [10-rule-implementer.md](10-rule-implementer.md) |
| 11 | Verifier | rule phases | Checks each family, including by breaking it on purpose | [11-verifier.md](11-verifier.md) |
| 12 | Hardener | acceptance | Determinism, safety, limits and coverage to 100 per cent | [12-hardener.md](12-hardener.md) |
| 13 | Release engineer | build and release | The single file, CI, release tools and plugin; never releases | [13-release-engineer.md](13-release-engineer.md) |
| 14 | Definition-of-done auditor | sign-off | Gathers the evidence for the definition of done | [14-dod-auditor.md](14-dod-auditor.md) |

Phase 3 (the core) has no agent of its own. Most of it is copied by the scaffolder's `new_flavour` tool from Compose. The parts that depend on the language (the rule base classes, connecting `sources.py` to the parser) are tasks for the rule implementer, checked by the verifier.

## The life cycle

```mermaid
flowchart TD
    J0{{"Jon asks for a flavour"}} --> R1["1 Researcher"]
    R1 --> R2["2 Standard drafter"]
    R2 <--> R3["3 Proxy tester"]
    R2 --> J1{{"Jon approves the standard"}}
    J1 --> R4["4 Architect"]
    R4 --> J2{{"Jon approves the design"}}
    J2 --> R5["5 Scaffolder"]
    R5 --> R6["6 Parser builder"]
    R5 --> R7["7 Facts builder"]
    R5 --> J3{{"Jon agrees the corpus plan"}}
    J3 --> R8["8 Corpus author"]
    R6 --> C["Core tasks: 10 Rule implementer, checked by 11"]
    R7 --> C
    R5 --> R9
    C --> R10
    R8 --> R11
    subgraph F["Each rule family, up to four at once"]
        R9["9 Clause author"] --> FR{{"freeze samples"}} --> R10["10 Rule implementer"] --> R11["11 Verifier"]
        R11 -- fails --> R10
    end
    F --> R12["12 Hardener"]
    R12 --> R13["13 Release engineer"]
    R13 --> R14["14 Definition-of-done auditor"]
    R14 --> J4{{"Jon signs off and releases"}}
```

## Dependencies

| Agent | Needs before it starts | Its output is needed by |
| --- | --- | --- |
| 1 Researcher | Jon has asked for the flavour | 2 |
| 2 Standard drafter | The source register and research notes (1) | 3, Jon, then every later agent |
| 3 Proxy tester | Draft rules (2); the proxy set of real files, approved by Jon | 2 (keep, narrow or drop) |
| 4 Architect | The approved standard | 5 to 14 (through the delivery plan) |
| 5 Scaffolder | The approved design; the new flavour's record in `flavours.json` | 6, 7, 8, 10 |
| 6 Parser builder | The skeleton (5) | 10 (core and rules) |
| 7 Facts builder | The skeleton (5); the approved standard | 10 |
| 8 Corpus author | The approved standard; Jon's agreement to the corpus plan | 11 and 12 (corpus test), 13 |
| 9 Clause author | The family's rule texts in `<flavour>/docs/rules-approved.json`; the skeleton (5). Not the parser, facts or core, so it runs in parallel with them | 10 (frozen samples) |
| 10 Rule implementer | Frozen samples (9); parser (6); facts (7); the core tasks | 11 |
| 11 Verifier | A family the implementer says is done | 12 (after every family) |
| 12 Hardener | Every rule family verified; the corpus (8) | 13 |
| 13 Release engineer | The hardened flavour (12) | 14 |
| 14 Auditor | The release candidate (13) | Jon |

The rule words live in two files. `<flavour>/docs/rules-approved.json` holds every rule Jon has approved, and the clause author and corpus author work from it. `<pkg>check/data/rules.json` holds only the rules that are built: the implementer imports each family's rows into it together with the classes, because the registry test requires a class for every entry. `rules_lint` fails if a built row differs from the approved one. Agreed by Jon on 16 December 2026.

The orchestrator checks these with `plan_lint` before each phase and refuses to brief an agent whose inputs are missing (`brief` refuses an unmet dependency).

## Real files for testing rules

The proxy tester needs real code, and so does the validation of the finished checker. Agreed by Jon on 16 December 2026.

1. The researcher proposes 5 to 10 public repositories with permissive licences (MIT, Apache 2.0, BSD), each split into one of two sets: **proxy**, for testing rules while they are drafted, or **held-back**, for validating the finished checker. The split is by repository, so no project is in both.
2. Jon approves the list.
3. The orchestrator downloads the files into a git-ignored folder, `.agent/real-files/<set>/<flavour>/`, and completes `<flavour>/docs/design/real-files.json`: for each file its set, URL, commit, path, licence and SHA-256. Only this manifest is committed. No third-party code enters the repository.
4. No agent reads a held-back file until the finished checker is validated on it. Rules tuned on the validation files would make the validation prove nothing.
5. A lack of suitable files does not block the flavour. The rules concerned are marked "not tested on real code", and Jon sees that list when approving the standard.

## How agents hand work over

Every hand-over is a file, and the orchestrator checks it before the next agent starts.

| From | To | What is handed over | Checked by |
| --- | --- | --- | --- |
| 1 | 2 | Source register and research notes | `source_register check` |
| 2 | 3, Jon | Draft rules and decisions | `rules_lint --draft` |
| 3 | 2, Jon | Proxy report | `proxy_run` output, read by Jon |
| 4 | Jon, 5 to 14 | Design, test strategy, corpus plan, delivery plan | `plan_lint` |
| 5 | 6, 7, 8, 10 | A skeleton that passes its tests | `gate test`; `touchpoints` |
| 6, 7 | 10 | Parser and facts with their tests | `gate test` |
| 8 | 11, 12 | Corpus files and the intent file | `corpus_lint` |
| 9 | 10 | Clauses and samples, then frozen | `golden_lint`; `golden_freeze save` |
| 10 | 11 | Rule classes that pass the samples | `golden_one`; `gate test golden` |
| 11 | 10 or orchestrator | Verification report | `golden_freeze check`; `mutate`; `gate` |
| 12 | 13 | A flavour at 100 per cent coverage | `gate branch`; `mutate` |
| 13 | 14 | A reproducible build, workflows, plugin | `gate build` |
| 14 | Jon | Definition-of-done evidence | `dod_evidence` |

Every agent's final report is JSON in the form for its role, checked by `report_check`. Each report has at least `task`, `files_changed`, `gates`, `readings` and `raised`.

## Branches and commits

A worktree is created from a commit, so work must be committed for the next agent to see it. Agreed by Jon on 16 December 2026.

1. When Jon approves the start of a flavour, the orchestrator creates the local branch `build/<flavour>`. Agents' worktrees are created from it.
2. After a hand-over passes its checks, the orchestrator makes a checkpoint commit on that branch. This includes the freeze of a family's samples, so the implementer's worktree contains them. No agent commits.
3. Nothing on the branch is pushed, and nothing touches `main`.
4. At the end of each phase the orchestrator shows Jon the work. Only when Jon says so are the phase's checkpoints squashed into one commit.

### Merging a rule family

Every family adds to the same files: `rules/registry.py`, `data/rules.json`, the import table in `tests/test_architecture.py` and `CHANGELOG.md`. These shared files are never merged and no one resolves a conflict in them by hand: they are re-applied. Agreed by Jon on 16 December 2026.

1. Families are merged one at a time, and only after the verifier has passed them.
2. From the family's worktree the orchestrator takes only the family's own files: rule modules, tests, samples and clauses.
3. It adds the family to the shared files on top of the current `build/<flavour>`, with the import tool and `rule_skeleton --register`, and writes the changelog entry itself.
4. It confirms that every rule registered before the merge is still registered after it, and runs the full test suite.
5. If both pass, it makes a checkpoint commit. If either fails, nothing is committed and the family goes back to its implementer.

## State and journal

The orchestrator is a long-running session: it is compacted many times, and a build spans several sessions. It therefore keeps its place in two tracked files, outside the flavour folder so that they exist from the first day. This is a core part of the design. Agreed by Jon on 16 December 2026.

**`docs/flavour-builds/<flavour>-state.md`: where the build is now.** It is overwritten, so it stays short. It holds only:

- the current phase and the next action
- what is waiting on Jon
- readings: open, and settled with Jon's answer
- each family in flight: its worktree, its freeze manifest, and how many times it has failed verification

Task status stays in the delivery plan and is not repeated here.

**`docs/flavour-builds/<flavour>-journal.md`: how the build got here.** It is append-only, newest entry last, written for Jon in plain sentences. An entry has a date and time, what happened, the evidence, and what happens next. For example:

```markdown
### 3 February 2027, 14:20 — NAMING family failed verification (round 1)

The implementer finished all 6 rules and the golden samples pass. The verifier
failed the family: `NAMING-004` still passes its samples when its first finding
is dropped, because no sample has two findings.

Next: back to the clause author for a sample with two findings. Nothing needed
from Jon.
```

An entry is written when an agent hands over, a gate fails, a question goes to Jon, Jon decides something, or a phase ends.

The orchestrator updates both at every hand-over and includes them in the checkpoint commit. **After a compaction or in a new session it reads the state file first,** and the last entries of the journal if it needs the history. When Jon asks for progress, it answers from these two files, in the journal's style.

## When something goes wrong

| Situation | What happens |
| --- | --- |
| The verifier fails a family | The orchestrator briefs the implementer again with the verifier's report. After two failed rounds the family goes to Jon. |
| An implementer thinks a sample is wrong | It does not change it. It files a reading. The orchestrator collects readings for Jon. |
| A reading is about a rule that is already released | The orchestrator runs the released checker on the open case and shows Jon the result with the question. An answer that differs from it is a rule change, even if the text stays the same. |
| Jon settles a reading without changing the rule text | The clause author changes the samples to match. The orchestrator records the change, freezes the samples again, and the implementer continues. |
| Jon changes a rule text | The standard drafter amends the standard and `rules-approved.json`, and a `CHANGELOG.md` entry records it (Bash decision 010). The clause author rewrites that rule's clauses and samples. The implementer and verifier repeat the rule. |
| An agent meets a conflict with the PRD, a cross-file check, or a need for configuration or a dependency | It stops and raises it. Nothing is changed. |
| A gate cannot run (exit 3 from a tool) | The agent reports it and stops. It never treats a gate that did not run as passed. |
| Two families change the same shared file | The orchestrator does not resolve the conflict. It re-applies the shared entries ([merging a rule family](#merging-a-rule-family)). |

## The points where Jon decides

| Point | Jon decides | The agents prepare |
| --- | --- | --- |
| Start | Whether to build the flavour | — |
| Real files | Which public repositories are used, and in which set | 1 |
| Standard | The rules, their text, and every open decision | 1, 2, 3 |
| PRD | Any amendment, and the repository decision | 2, 4 |
| Design | The design, test strategy, corpus plan, delivery plan | 4 |
| Corpus | Whether whole files may be written, and how many | 4, 8 |
| Readings | What a rule text means in an open case | 9, 10, 11 |
| Commits | When a phase's checkpoints become one commit, and anything that leaves `build/<flavour>` | Orchestrator |
| Open items | Each gap in the definition of done | 14 |
| Release | When to release | 13, 14 |

## Guardrails that apply to every agent

**Enforced** (by tools, hooks and permissions):

- **No outward-facing actions.** `.claude/settings.json` already asks before `git push`, `git tag`, `gh pr create`, `gh pr merge`, `gh release create`, `make release` and `make plugin-install`, and denies force-pushes and deleting tags or releases. These rules apply inside subagents too. No agent definition sets `permissionMode: bypassPermissions`.
- **Only the tools the job needs.** Each agent's `tools` list is as short as its job allows.
- **No agent starts other agents.** `Agent` is left out of every agent's tools, so only the orchestrator delegates.
- **Bounded runs.** Each agent has a `maxTurns` limit, so a loop ends.
- **Separate worktrees** (`isolation: worktree`) for agents that write code in parallel.
- **Checked reports.** `report_check` refuses a report in the wrong form.

**Instructed** (in every agent's body, and in `CLAUDE.md`):

- Work only on the flavour and the task named in the brief. Change nothing under another flavour's folder.
- Do not commit, push, tag or release.
- Add no dependency, configuration, rule switch, waiver or escape hatch.
- Never weaken, skip or delete a test to make a gate pass.
- Every Python file written meets the Python standard, with complexity of at most 8.
- British English in documents and user-facing text.

Two limits on enforcement:

1. **Hooks in a project's agent files run only after the folder's workspace-trust prompt has been accepted.**
2. **An agent with the `Bash` tool can in principle do what its other restrictions forbid,** for example editing a file with a shell command. Where that matters, a check after the agent finishes is the backstop: `golden_freeze check`, and `git status` compared before and after.

## Hook scripts the agents need

One script, `.claude/hooks/guard.py`, run with the name of a policy. It reads the tool call as JSON on standard input. When the call is outside what the agent may do, it writes a reason to standard error and exits with code 2, and Claude Code refuses the call and passes the reason to the agent. Only code 2 blocks a call, so the script also exits with 2 when it cannot judge the call, including when it fails.

As a second safeguard, every hook definition sets `onFailure: block` and a `timeout`, so a hook that times out or cannot start also refuses the call (Claude Code 2.1.295 or later).

| Policy | Refuses | Used by | Built |
| --- | --- | --- | --- |
| `clause-author` | `Read`, `Grep` or `Glob` of anything but a flavour's standard, `rules-approved.json`, golden samples and clause lists, including a search with no path or a pattern that could climb out. `Write` or `Edit` outside the golden samples and clause lists. Paths are resolved first, so `..`, links and copies in other worktrees are refused. | 9 Clause author | Yes |
| `golden-protected` | `Write` or `Edit` outside the agent's checkout, of golden samples or clause lists in any checkout, of `rules-approved.json`, of `tools/agent_tools/`, `.claude/` and `.agent/` | 12 Hardener | Yes |
| `rule-implementer` | As `golden-protected`, and also `Read`, `Grep` or `Glob` outside the repository and any `Bash` command that names an outside path, `..`, the home folder, the network or a built checker. The check on `Bash` reads the command's text, so it stops an agent that goes looking and not one determined to get round it | 10 Rule implementer | Yes |
| `verifier` | The same reads and commands, and every `Write` or `Edit` | 11 Verifier | Yes |
| `researcher` | Writing outside a flavour's `docs/design/`, any command but `source_register`, reading outside the repository | 1 Researcher | Yes |
| `standard-drafter` | Writing outside a flavour's `docs/`, any command but `rules_lint` and `source_register check`, reading outside the repository | 2 Standard drafter | Yes |
| `proxy-tester` | Reading the held-back files, searching outside a flavour's `docs/` and the proxy set, writing outside `docs/design/`, any command but `proxy_run` | 3 Proxy tester | Yes |
| `architect` | Writing outside the flavour's `docs/`, changing the standard or `rules-approved.json`, any command but `plan_lint` and `touchpoints` | 4 Architect | Yes |
| `corpus-author` | Reading or writing outside the standard, the corpus plan, the corpus and the comfort folder | 8 Corpus author | Yes |
| `release-engineer` | A `Bash` command that commits, tags, pushes, opens or merges a pull request, releases (other than `make release` with `--dry-run`) or installs | 13 Release engineer | Yes |
| `dod-auditor` | `Write` to any file but the flavour's `docs/definition-of-done.md` | 14 Auditor | Yes |

## The cost of context

Each agent starts with its own definition, its brief, the `CLAUDE.md` files and a `git status` snapshot. `CLAUDE.md` is about 26 KB, roughly 6,000 to 7,000 tokens, so it is paid again on every run. The agents with a narrow job that runs often (clause author, verifier) are candidates for `omitClaudeMd: true`. If that is chosen, the non-negotiables they need must be copied into their own definitions. For now both keep `CLAUDE.md`; the trial measures what leaving it out would save.

## Open decisions

None. Settled by Jon on 16 December 2026:

1. This design is approved.
2. The models are as proposed in each agent's file: the strongest model for the agents whose mistakes spread into everything after them (researcher, clause author, corpus author, auditor), and a mid-tier model elsewhere: the drafter and architect at high effort (Jon, 21 December 2026), and the scaffolder, builders, implementer, hardener and release engineer where tests catch mistakes. The parser builder and rule implementer run at medium effort.
3. The clause author and the verifier keep `CLAUDE.md` for now. The trial measures what leaving it out would save.
4. The agents are written into `.claude/agents/`, for this repository only.
5. The trial before a new flavour, and its pass bar, are in [Phase T](#phase-t-building-the-agents-and-tools), step 2.
