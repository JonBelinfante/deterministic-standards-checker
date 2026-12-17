# markdown: journal

### 17 December 2026 — Build started (dry run)

Jon asked for a dry run on a throwaway Markdown flavour, confirmed the names and chose a small standard run end to end. The setup check passed: the hooks refused a read outside the repository and an agent's worktree started from `da9457ed`.

Next: the researcher. Nothing needed from Jon.

### 17 December 2026 — Research done

The researcher saved and registered 28 sources (`source_register check` passes), proposed five repositories of real files and recommended CommonMark 0.31.2 with cmark as the parser's oracle. Its registrations were blocked at first by a bug in our hook, which Jon approved fixing (`42c49ac0`, `21da8ea3`).

Next: download the real files. Waiting on Jon to approve the five repositories.

### 17 December 2026 — Real files downloaded

Jon approved all five repositories. 204 `.md` files are in `.agent/real-files/`: 70 in the proxy set (httpx 29, starlette 33, fzf 8) and 134 held back (cli/cli 97, mkdocs 37). Paths, commits, licences and checksums are in `markdown/docs/design/real-files.json`.

Next: the standard drafter. Nothing needed from Jon.

### 17 December 2026 — Standard drafted

17 rules in four families (FILE, DIALECT, HEAD, BODY), with the open decisions, three readings and a draft PRD amendment in `markdown/docs/design/`. `rules_lint --draft` passed first time. The drafter raised that three rule texts rest on facts the saved source summaries do not state (snag 2).

Next: the proxy tester on nine rules, then a revision. Nothing needed from Jon.

### 17 December 2026 — Proxy test done

Nine rules tried on the 70 proxy files: eight recommended keep, FILE-003 not exercised. Tables, raw HTML and second titles in templates flag text a reader would accept, which is Jon's cost to accept. The throwaway detector scripts are kept out of git, in `.agent/proxy/markdown/` (snag 5).

Next: the drafter revises the standard, then Jon's approval. Nothing needed from Jon yet.

### 17 December 2026 — Standard revised

Draft 2: the same 17 rules, with three fix texts extended and templates and licence files proposed as out of scope. The first hand-over report failed `report_check` (gates as strings) and passed after one message to the drafter.

Next: Jon approves the standard, one decision at a time.

### 17 December 2026 — Jon approved the standard

Jon's decisions:

1. B12, B1, B2: keep the bans on tables and on all raw HTML.
2. A10, refused: every `.md` file is in scope, issue templates, pull-request templates and `LICENSE.md` included, and no other file type is. HEAD-001 and HEAD-002 are kept with no exception (B13).
3. Every other open item: the drafter's recommendation is accepted.
4. A2: the PRD is not amended now. The build rests on the draft amendment, and Jon decides at sign-off whether to apply it.

Next: the drafter writes up the approved standard and `rules-approved.json`.

### 17 December 2026 — Phase S finished

The approved standard is written up: 17 rules in `markdown/docs/rules-approved.json` (`rules_lint` passes) and `markdown/docs/markdown-standard.md`. One known cost: a GitHub issue template needs front matter at the top, so it cannot both work and pass.

Next: the architect. Jon's next stops are the design and delivery plan, then the corpus plan.

### 17 December 2026 — Design written

The architect wrote the solution design, test strategy, corpus plan and a 40-task delivery plan (`plan_lint` passes), with 12 decision notes in `markdown/docs/decisions/`. It changed `rule_scope_keys` in the flavour record to `[]`. Later, Jon will need to install cmark 0.31.2 and provide the CommonMark spec examples (task V-1).

Next: Jon approves the design and plan, then, separately, the corpus plan.

### 17 December 2026 — Jon approved the design and the corpus plan

The design, test strategy, delivery plan and 12 decisions are approved as written, including the cmark oracle. Separately, Jon agreed the corpus plan and the 41 whole files. The runbook gained the `make py-bytes` step.

Next: the scaffolder, task T0-1. Nothing needed from Jon.

### 17 December 2026 — Skeleton in place (T0-1)

The scaffolder created `markdown/` and added the flavour to the shared tools. `gate markdown test architecture build`, `test_drift` and `test_flavours` pass. For Jon only if the flavour is ever released: add `markdown-v*` to the GitHub rule "Release tags are fixed".

Next: the core and parser tasks, from C-1. Nothing needed from Jon.

### 17 December 2026 — F-1 done

`standard.py` holds the lists the rule texts quote, with a test against `rules-approved.json`. One reading for Jon about tabs in a table delimiter row, to ask before the DIALECT clauses are written.

Next: C-1 and P-1 are running.

### 17 December 2026, evening — samples frozen for all four families

Four clause authors ran in parallel, stopped once by the 5-hour usage limit and resumed with their work intact. Their readings went to Jon and the answers are in the state file; two changed a rule text (D1, D2). The clause files did not meet the Python standard (long lines, two over 500 lines, repeated strings): fixed with the fixers and a split, with every generated `clauses.txt` byte-identical. Findings for the methodology: the clause author agent is not told to write house-standard Python and has no way to check it; an amendment to a rule text broke a test of `standard.py`, and the runbook has no step for that.

Next: rule implementers for R-1 to R-4. Nothing needed from Jon.
