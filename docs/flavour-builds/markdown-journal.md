# markdown: journal

## 17 December 2026 — Build started (dry run)

Jon asked for a dry run on a throwaway Markdown flavour, confirmed the names and chose a small standard run end to end. The setup check passed: the hooks refused a read outside the repository and an agent's worktree started from `da9457ed`.

Next: the researcher. Nothing needed from Jon.

## 17 December 2026 — Research done

The researcher saved and registered 28 sources (`source_register check` passes), proposed five repositories of real files and recommended CommonMark 0.31.2 with cmark as the parser's oracle. Its registrations were blocked at first by a bug in our hook, which Jon approved fixing (`42c49ac0`, `21da8ea3`).

Next: download the real files. Waiting on Jon to approve the five repositories.

## 17 December 2026 — Real files downloaded

Jon approved all five repositories. 204 `.md` files are in `.agent/real-files/`: 70 in the proxy set (httpx 29, starlette 33, fzf 8) and 134 held back (cli/cli 97, mkdocs 37). Paths, commits, licences and checksums are in `markdown/docs/design/real-files.json`.

Next: the standard drafter. Nothing needed from Jon.

## 17 December 2026 — Standard drafted

17 rules in four families (FILE, DIALECT, HEAD, BODY), with the open decisions, three readings and a draft PRD amendment in `markdown/docs/design/`. `rules_lint --draft` passed first time. The drafter raised that three rule texts rest on facts the saved source summaries do not state (snag 2).

Next: the proxy tester on nine rules, then a revision. Nothing needed from Jon.

## 17 December 2026 — Proxy test done

Nine rules tried on the 70 proxy files: eight recommended keep, FILE-003 not exercised. Tables, raw HTML and second titles in templates flag text a reader would accept, which is Jon's cost to accept. The throwaway detector scripts are kept out of git, in `.agent/proxy/markdown/` (snag 5).

Next: the drafter revises the standard, then Jon's approval. Nothing needed from Jon yet.

## 17 December 2026 — Standard revised

Draft 2: the same 17 rules, with three fix texts extended and templates and licence files proposed as out of scope. The first hand-over report failed `report_check` (gates as strings) and passed after one message to the drafter.

Next: Jon approves the standard, one decision at a time.

## 17 December 2026 — Jon approved the standard

Jon's decisions:

1. B12, B1, B2: keep the bans on tables and on all raw HTML.
2. A10, refused: every `.md` file is in scope, issue templates, pull-request templates and `LICENSE.md` included, and no other file type is. HEAD-001 and HEAD-002 are kept with no exception (B13).
3. Every other open item: the drafter's recommendation is accepted.
4. A2: the PRD is not amended now. The build rests on the draft amendment, and Jon decides at sign-off whether to apply it.

Next: the drafter writes up the approved standard and `rules-approved.json`.

## 17 December 2026 — Phase S finished

The approved standard is written up: 17 rules in `markdown/docs/rules-approved.json` (`rules_lint` passes) and `markdown/docs/markdown-standard.md`. One known cost: a GitHub issue template needs front matter at the top, so it cannot both work and pass.

Next: the architect. Jon's next stops are the design and delivery plan, then the corpus plan.

## 17 December 2026 — Design written

The architect wrote the solution design, test strategy, corpus plan and a 40-task delivery plan (`plan_lint` passes), with 12 decision notes in `markdown/docs/decisions/`. It changed `rule_scope_keys` in the flavour record to `[]`. Later, Jon will need to install cmark 0.31.2 and provide the CommonMark spec examples (task V-1).

Next: Jon approves the design and plan, then, separately, the corpus plan.

## 17 December 2026 — Jon approved the design and the corpus plan

The design, test strategy, delivery plan and 12 decisions are approved as written, including the cmark oracle. Separately, Jon agreed the corpus plan and the 41 whole files. The runbook gained the `make py-bytes` step.

Next: the scaffolder, task T0-1. Nothing needed from Jon.

## 17 December 2026 — Skeleton in place (T0-1)

The scaffolder created `markdown/` and added the flavour to the shared tools. `gate markdown test architecture build`, `test_drift` and `test_flavours` pass. For Jon only if the flavour is ever released: add `markdown-v*` to the GitHub rule "Release tags are fixed".

Next: the core and parser tasks, from C-1. Nothing needed from Jon.

## 17 December 2026 — F-1 done

`standard.py` holds the lists the rule texts quote, with a test against `rules-approved.json`. One reading for Jon about tabs in a table delimiter row, to ask before the DIALECT clauses are written.

Next: C-1 and P-1 are running.

## 17 December 2026, evening — samples frozen for all four families

Four clause authors ran in parallel, stopped once by the 5-hour usage limit and resumed with their work intact. Their readings went to Jon and the answers are in the state file; two changed a rule text (D1, D2). The clause files did not meet the Python standard (long lines, two over 500 lines, repeated strings): fixed with the fixers and a split, with every generated `clauses.txt` byte-identical. Findings for the methodology: the clause author agent is not told to write house-standard Python and has no way to check it; an amendment to a rule text broke a test of `standard.py`, and the runbook has no step for that.

Next: rule implementers for R-1 to R-4. Nothing needed from Jon.

## 17 December 2026, evening — freezes re-taken, with Jon's approval

The four freezes had been saved before the samples were committed. `golden_freeze` lists harness files from git, so each manifest lacked the other families' clause files and the first verifier stopped on them as "added". Compared entry by entry: nothing changed or removed, only those clause files added. Jon approved re-taking them from the same commit. Methodology finding: the runbook froze before committing, which only works for one family at a time; step fixed.

- FILE: `629cf574105159f22390892945106d99597ecd2cb23e2eb4f409be0787c94f55` → `f428d24be92e2a274a0d4935d158ad536dceb9bee692fb4f251a4e37b8dc899b`
- DIALECT: `bf6d070a70af3c51f0d064051cfaae90284955ce56b4f2063e997ca7949b7c2c` → `b7a103fbce5541770a76d4ad7c7e59c3797bade9cdfa675157699838a331c1a4`
- HEAD: `be8139aec04858328a8daf19a6dbc50435f005e357f142f30ff192da9ae1af68` → `f651d9d6f18acc59241fd1b061777865a644cb247ae7f95e12fa735fd668bc27`
- BODY: `d1079fb17b9f078a4de93747dded50c93c205c5aa2713bbee289b997dea65dd0` → `44b0b1e9a5ee2a03057b1b2c01b274c2e588f23e68cb53a700a3275d8efa9655`

Next: verify the four families, then merge one at a time.

## 17 December 2026, night — three families merged, DIALECT held

Core coverage closed with tests only (930 tests, 346 arcs, none missed). FILE, HEAD and BODY passed all gates and mutation, and are merged on `build/markdown`. HEAD mutation survivors were applicability-only; a golden `.expected` file cannot show applicability or detail text, and unit tests cover them (methodology finding). DIALECT failed: a code span across a delimiter row, and seven mutation survivors that need samples or unit tests. The cause is the D4 sentence on code spans, which I wrongly said matched GitHub; GitHub splits cells on any unescaped `|`. Put to Jon.

Raised for later: FILE-004 and a blank line of CR before LF at the end of a file (not pinned by a sample); FILE-002 and FILE-003 applicable on every UTF-8 file; the architecture test IndexError.

Next: Jon's answer on DIALECT-005, then A-3.

## 18 December 2026 — DIALECT-005 samples follow D5; DIALECT re-frozen

Jon chose option A (18 December): only an escaped `|` stays in the cell; a `|` in a code span separates cells (decision D5). Jon also read two edges: `\|` inside a code span is escaped, and any `|` straight after a backslash is escaped (`a \\| b` does not split). The clause author changed two samples, added eight, and reworded clause 14; the clause checks, golden lint and house checker pass. Jon had approved a new DIALECT freeze with option A. DIALECT freeze: `b7a103fbce5541770a76d4ad7c7e59c3797bade9cdfa675157699838a331c1a4` → `4440a4241233c9a78fbe604fbb65a74b479843dacd60b2a7c147f79f151c75fa`.

Next: the DIALECT implementer's worktree is brought up to this commit, then the code is changed to D5 and the readings, then the verifier runs again.

## 18 December 2026 — A-3 determinism and safety tests merged
The rule-implementer wrote `test_determinism.py`, `test_safety.py`, `test_safety_waivers.py` and a helper, `audit_watch.py`. The last two are extra to the plan: the Python standard allows 500 lines a file and the safety tests need about 1,100. Gates test (1,256 tests), architecture and complexity pass, and all four files meet the house Python checker. It raised a checker defect: a file name that is not ASCII gives different output bytes (or exit 3) when the interpreter's stdout encoding is not UTF-8. The test for output encoding therefore uses ASCII names only, with a comment. Test strategy section 4 needs a line about the file split.
Next: Jon decides the stdout encoding fix and the file split.

## 18 December 2026 — A-4 done, A-5 evidence
A-4: `test_encoding.py` (15 byte inputs through the CLI, text and JSON) and `test_limits.py` (10,000 deep quotes, list items, brackets and emphasis; 20,000 lines; the time limit with a controlled clock). The CLI now writes UTF-8 whatever the locale (changelog entry, `eb2558f1`); the encoding test in `test_determinism.py` covers non-ASCII names.
The branch gate had never finished: `audit_watch.py` grew a tuple one event at a time, which was quadratic under covtrace. It keeps a list now (`eebba5dc`).
A-5: branch gate passes (2,307 of 2,307 lines, 410 of 410 arcs, 1,263 tests); the Python checker passes on all 120 tracked `.py` files; no function is over complexity 8. `mutate` on the 17 rules: 10 clean and 7 with survivors, all of them judged by the samples alone. Each survivor was then applied by hand and run against the unit tests: every one is caught by a unit test except one equivalent change.
- DIALECT-002 line 52 (detail text of the fault), DIALECT-003 line 89 (HTML block or inline HTML), DIALECT-005 lines 128 and 167 (a backslash at the start of a cell, the no-cell delimiter row): a golden `.expected` file cannot show detail text or applicability; unit tests catch each.
- HEAD-002, HEAD-003 and HEAD-004 (the early return when a file has too few headings): applicability only; unit tests catch each.
- FILE-003 line 101 (`len(text) + 1` to `+ 2`): an equivalent change. `str.find` clamps its end to the length, so nothing reports it.

## 18 December 2026 — Phase K done
Jon agreed the corpus plan and `make py-bytes` for byte-level samples. K-1 (`14d6fea0`): 2 comfort, 4 good, 13 near-miss files. K-2 (`476fe88f`): 18 failures, 2 poor, 2 legacy, `bytes.json` (3 entries), complete `intent.json` (39 files). `make py-bytes` then `corpus_lint markdown` passes. No file carries a header comment, because none can pass the standard; each purpose is in `intent.json`.
Reading, **answered by Jon, 18 December 2026**: a CR before an LF is not a FILE-004 fault (as on 17 December), so `failures/file_002_crlf.md` breaks MKD-FILE-002 alone.
Next: A-1 and A-2, which run the checker over the comfort files and the corpus.

## 18 December 2026 — A-1, A-2, B-1 and V-2 done
A-1 (`45d2d8c6`): comfort files conform to all 17 rules. A-2 (`546adcde`): `make_corpus`, `expected.json`, `test_corpus.py`; all 39 corpus files match their intent. B-1 (`6df79f1a`): `test_build.py`; two builds give the same bytes (SHA-256 `6ded913d…29ed`). V-2 (`14696f58`): the built file on the 134 held-back files, exit 1, 940 findings, none a false positive; report in `markdown/docs/design/markdown-checker-validation.md`.
Reading, **answered by Jon, 18 December 2026**: a repeated empty heading (a lone `#`, which arises from YAML front matter) stays a HEAD-004 finding, as built.
Open for Jon: whether front matter should stay a fault (A10 says it does; 30 of 100 failing files open with it).
Next: B-2, B-3, B-5 (after B-1) and V-1 (needs cmark 0.31.2 installed by Jon).

## 18 December 2026 — Phase V done, stale documents fixed, F7 decided
V-1 (`3966ad77`): cmark 0.31.2 comparison, 1,097 alike, 2 known differences, 0 differing; spec SHA-256 pinned. B-6: `make py-release` passes. V-3 (`4a877458`): definition of done drafted. Three FILE-004 samples added for CR LF blank lines at the end (`103220d9`); **Jon decided to leave the FILE freeze as it is.** Stale documents fixed.
Reading, **answered by Jon, 18 December 2026**: F7 is not applicable to Markdown (one kind of file, nothing to declare; the `.md` suffix only lets the caller choose the checker). The PRD amendment itself is still undecided.
Open for Jon: sign-off, the PRD amendment, the standard's version number, front matter, pushing for CI, a live plugin run, known gaps.

## 18 December 2026 — PRD amendment applied
Jon agreed the PRD amendment. PRD v1.8 and Repository decision 009 (`docs/decisions/009-markdown-flavour.md`) add the Markdown flavour to sections 1, 4.3, 8, 11, 14 and 18, and record F7 and AC14 as not applicable. The draft stays in `markdown/docs/design/`, marked applied. The definition of done now has no PRD item open.

## 18 December 2026 — Version 2 and front matter decided
Jon decided that the amended standard is version 2 and that YAML front matter stays a fault (DIALECT-001, no change). The standard, `rules-approved.json`, `rules.json`, the changelog and the plugin skill say version 2. `plugin_compare` is ported (`make plugin-compare`, 35 folders agree), the version is bumped to 0.1.0, and `make py-release` passes. The dry run waits for the merge to `main`: the release tool requires it.

## 18 December 2026 — Tables allowed, standard version 3
Jon asked for the ban on tables to be removed ("essential"), and approved deleting DIALECT-005 with its golden samples, and version 3. Tables are read as paragraphs (no GFM parser). Deleted: the rule and its tests, the `DELIMITER_*` constants, the golden folder and clauses, two corpus files. Changed: rule data, standard, plugin skills, changelog, definition of done, Markdown decision 013. The freeze record `.agent/freeze/DIALECT.json` is local and was not changed. The V-2 validation predates this (definition of done, open item 15).

## 19 December 2026 — Two TOC markers allowed, standard version 4
Jon found that no table-of-contents block was allowed and said the markers must be there: leaving them out was an oversight. DIALECT-003 now has one exception, a line that is exactly `<!-- toc -->` or `<!-- tocstop -->` at column 1 (Markdown decision 014). Version 4. Four golden samples with clauses, three corpus files (good, near-miss, poor), and tests, including one that shows the marker hides no finding. Also on 19 December: the DIALECT-001 finding says "front matter" and its fix says to delete the block. About 60 of the repository's 77 failing documents should now pass; this was not yet rechecked.

## 19 December 2026 — Front matter allowed, standard version 5
The Markdown checker failed all 14 agent definitions and the 11 skill files, which cannot work without front matter. Jon chose to allow front matter and to fix the files (Markdown decision 015). `syntax/front_matter.py` reads the lines from an opening `---` (second line with text) to the next `---` as blank lines, so every later line keeps its number and only the byte rules see them. No rule text changed. Golden samples moved from fail to pass for DIALECT-001 and HEAD-001, and failing samples were added; three corpus files; the cmark comparison gives cmark the same blanked text and lists front matter as a known difference for the specification examples. Then the 14 agent definitions were fixed: each has a level-1 title, the report template sits in a ```json fence, and the generated tool map has no comment markers (`agent_defs` finds it by its heading and still reads the old markers); `build-flavour/SKILL.md` and four released plugins' check skills got fence languages and square-bracket placeholders. Every file with front matter now conforms.

## 19 December 2026 — Rules-table markers allowed, standard version 6
The four released flavours' approved standards failed on the markers their generators need. Jon chose to allow them, as with the contents markers: a line that is exactly `<!-- rules:begin NAME -->` or `<!-- rules:end NAME -->` with NAME in capital letters and hyphens (Markdown decision 016). Version 6. Three golden samples with clauses, three corpus files, and tests; the rule tests for the contents markers, which had not been saved earlier, were added too. `docker-compose/docs/compose-standard.md` also got a language on its `.env.example` fence.

## 19 December 2026 — V-2 rerun on the built 0.1.0
Jon asked for the validation to be rerun. Built file `dfda12b9…e1914`, standard version 6, 134 held-back files: exit 1, 656 findings (940 before), 68 files conform (34 before), no false positive. The 284 fewer come from DIALECT-001 (22), the deleted DIALECT-005 (41), and front matter now allowed (HEAD-001 24, HEAD-002 180, HEAD-004 16, BODY-004 1). Report: `markdown/docs/design/markdown-checker-validation.md` version 0.2. Open item 15 closed.

## 19 December 2026 — the plugin fixer
Jon asked for the plugin to have tooling to fix Markdown errors, and for the skill files to be to standard. Added `markdown/plugin/bin/fix.py` (mechanical fixes only, loops with the checker until stable, refuses non-`.md`, outside-root, non-UTF-8 and damaged-checker cases) with `markdown/tests/test_plugin_fix.py` (13 tests). `markdown-check` skill: new fixer section, and the stale "version 2" wording replaced. `markdown-standard` skill points to the fixer. Both skills conform to standard version 6.

The build changed after a CI fix for file names outside ASCII (hash now `db1fc1e13bde…`). The V-2 run was repeated on it and gave the same bytes of output as before.

## 21 December 2026 — FILE-005, standard version 7, checker 0.2.0

Jon reported that a file with two blank lines in a row passed. Decision A9 had left layout out on purpose, so the checker was right by its own standard. Jon approved a new rule on the recommended shape: MKD-FILE-005, no two blank lines in a row, except inside the content of a fenced code block; blank lines at the end of the file stay with FILE-004; YAML front matter is not judged (Markdown decision 017). Built on `feature/markdown-file-005`: the rule, eighteen golden samples and fifteen clauses, two corpus files, tests, the plugin fixer and skills, the standard (version 7, 17 rules). 1,450 tests, 100 per cent line and branch coverage. Six findings in five tracked files of the other flavours (Bash and Dockerfile changelogs, the Bash and Python standards, one Python design note) were fixed with the plugin fixer at Jon's request, one deleted blank line each. Released as 0.2.0 by Jon's request.

## 21 December 2026 — BODY-004 emails, BODY-005 tables, standard version 8, checker 0.3.0

Jon asked for two markdownlint rules: MD034 (no bare URLs) and MD058 (blank lines around tables). BODY-004 already banned a bare URL, so Jon chose to extend it to a bare email address, and chose to add a GFM table finder for BODY-005, reversing the part of decision 013 that said the checker never knows a table (Markdown decision 018). He chose checker 0.3.0 and standard version 8. The table is found from the lines of a paragraph, so the parser and its cmark comparison are unchanged; the finder is checked against the examples of GFM specification section 4.10. The generated tables of the five standards sit directly against their `rules:begin` and `rules:end` markers, so those markers are allowed against a table. The plugin fixer writes emails as autolinks and the blank lines around a table, in a new module `bin/blank_lines.py` (the fixer file had reached the 500-line limit). 1,504 tests, 277 clauses, 100 per cent line and branch coverage; all 230 tracked Markdown files of the repository conform to version 8.

## 21 December 2026 — BODY-006 and BODY-007, standard version 9

Jon asked for a rule for a table whose pipes do not line up (his link named MD058, which is BODY-005; the rule is MD060). He chose both the consistent column style and the cell count (MD056), and the strict reading of MD060, in which the delimiter row follows the style of the table. The cost was known: every table in the repository (479) failed, so the five standards generators write `| --- |`, the documents were written again from their data, and the other tables were changed by a fixer that works on BODY-006 findings only. Five rows with an unescaped pipe in a code span were real BODY-007 faults and now escape it. The rules are BODY-006 and BODY-007 (Markdown decision 019), with a width table of their own for wide characters. The standard is version 9 with 20 rules; the work is on `feature/markdown-table-style` and is not released.
