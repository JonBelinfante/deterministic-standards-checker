# markdown: state

Where the build is now. Overwritten as it moves; the history is in markdown-journal.md. This is a **dry run on a throwaway flavour**, to prove the methodology.

**Phase:** built, signed off by Jon on 19 December 2026 and merged to `main` (pull request 38) and released as `markdown-v0.1.0` on 19 December 2026. **21 December 2026:** FILE-005 added (decision 017), standard version 7, released as `markdown-v0.2.0`; then bare email addresses in BODY-004 and BODY-005, a blank line around every table (decision 018), standard version 8, 18 rules, checker 0.3.0, released as `markdown-v0.3.0`. **Then (branch `feature/markdown-table-style`, not released):** BODY-006 (one column style for every row of a table) and BODY-007 (the cells of the header) (decision 019), standard version 9, 20 rules, checker 0.4.0 intended. Every task of the delivery plan is done (T0, C, P, F, R, K, A, B, V-1 to V-3); `make py-release` passes on this machine.
**Next action:** none. The release workflow passed and the published checksum is `db1fc1e1…7762`. Jon adds the `markdown-v*` tag protection rule in the repository settings.
**Decided 18 December 2026:** YAML front matter stays a fault; the ban on tables is removed (Markdown decision 013, rule DIALECT-005 deleted, 16 rules); the standard is version 3. **Decided 19 December 2026:** the two table-of-contents markers `<!-- toc -->` and `<!-- tocstop -->` are allowed (Markdown decision 014, DIALECT-003 exception); the standard is version 4; **Decided 19 December 2026 (later):** YAML front matter is allowed (Markdown decision 015, reverses the 18 December decision); the standard is version 5. The parser reads front matter as blank lines. **Decided 19 December 2026 (last):** the markers `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` of a generated rules table are allowed (decision 016); the standard is version 6. **Done 19 December 2026:** sign-off, the V-2 rerun, the live plugin install (AC16), the plugin fixer, CI on pull request 38, the merge to `main`. **Released 19 December 2026.** **Waiting on Jon:** the `markdown-v*` tag protection rule.

## Jon's decisions so far

- 17 December 2026: a throwaway Markdown flavour, small but end to end: about 15 rules in 3 or 4 families, over a narrow dialect of Markdown. Folder `markdown/`, package `markdowncheck`, prefix `MKD-`, suffix `.md`, Python 3.12, branch `build/markdown` (merged to `main` on 19 December 2026).

## Readings

- MKD-BODY-004, **answered by Jon, 17 December 2026**: the text is searched as written, so `http\://example.com` is not a bare URL.
- Autolink definition, **answered by Jon, 17 December 2026**: `<me@example.com>` is an autolink, as in CommonMark.
- MKD-FILE-003, **answered by Jon, 17 December 2026**: a tab split between the indentation of a fenced block or block quote and the content is reported (`Line.split_tab`).
- MKD-DIALECT-002 (C3), **answered by Jon, 17 December 2026**: an indented code block whose first line has six spaces is reported at column 7.
- MKD-DIALECT-005 (D5), **answered by Jon, 18 December 2026**: a `\|` inside a code span is escaped, so it does not separate cells; a `|` directly after any backslash is escaped, so in `a \\| b` it does not separate cells.
- MKD-DIALECT-005 (edges), **accepted by Jon, 18 December 2026**: lines that CommonMark reads as a setext heading are no table; a delimiter row that is a lazy continuation line or is indented four or more spaces is still reported, as the text reads.
- MKD-HEAD-004, **answered by Jon, 17 December 2026**: trailing spaces on inner lines of a multi-line setext heading are part of its text, so two headings differing only by them are different.
- HTML block condition 7, `</pre>` alone on a line: the V-1 comparison with cmark and the spec found no difference.
- MKD-FILE-002, **answered by Jon, 17 December 2026**: in a file that is not UTF-8, the column of the first CR counts each byte as one column.
- MKD-DIALECT-005, **answered by Jon, 17 December 2026**: a tab around a cell of a delimiter row is padding, so the table is reported (against the recommendation first recorded here). The approved text says "optional spaces around", so the standard-drafter amends it (`Stage: amend`) before the DIALECT clause author.
- MKD-HEAD-001, **answered by Jon, 17 December 2026**: a block quote or list item at the start of the file is the first block, so `> # Title` fails, at 1:1.
- MKD-HEAD-004, **answered by Jon, 17 December 2026**: the leading indentation of a setext heading's first line is not part of its text.
- MKD-BODY-003, **answered by Jon, 17 December 2026**: alt text of only spaces, tabs or line endings is blank and fails. Text amended (D2).
- MKD-BODY-004, **answered by Jon, 17 December 2026**: in `git+https://...` the finding is at the `h` of `https`.
- FILE edges, **answered by Jon, 17 December 2026**: a BOM is only EF BB BF at the start, and is not counted in columns even in a non-UTF-8 file; a tab split by a list item's indent in fenced code is reported; `a ` CR LF is no FILE-004 finding; trailing white space and blank lines mean space and tab only.
- Implementers' edges, **answered by Jon, 17 December 2026**, all as built: lines of a setext heading are no table header; a lazy or four-space-indented delimiter row is reported; a last line of only CR LF is a blank line at the end; blank lines at the end with no final LF are reported at the missing LF.

## Families and freezes
All four families (FILE, HEAD, BODY, DIALECT) are verified and merged (R-1 to R-4). DIALECT's table-cell reading was answered by Jon on 18 December 2026 (D5, above). Coverage is 100 per cent. The freezes below were taken before the rules were written. A later addition of three FILE-004 samples (CR LF blank lines at the end, 18 December) is not in the FILE freeze; Jon decided on 18 December 2026 to leave the freeze as it is.

- FILE: freeze `.agent/freeze/FILE.json`, SHA-256 `f428d24be92e2a274a0d4935d158ad536dceb9bee692fb4f251a4e37b8dc899b`
- DIALECT: freeze `.agent/freeze/DIALECT.json`, SHA-256 `4440a4241233c9a78fbe604fbb65a74b479843dacd60b2a7c147f79f151c75fa`
- HEAD: freeze `.agent/freeze/HEAD.json`, SHA-256 `f651d9d6f18acc59241fd1b061777865a644cb247ae7f95e12fa735fd668bc27`
- BODY: freeze `.agent/freeze/BODY.json`, SHA-256 `44b0b1e9a5ee2a03057b1b2c01b274c2e588f23e68cb53a700a3275d8efa9655`

## Methodology findings

Fixes to tools, agents or the runbook are committed on their own, so they can be cherry-picked onto the feature branch.

| Agent run | Tokens | Rework rounds | Result |
| --- | --- | --- | --- |
| Setup check | 22,374 | 0 | Hooks run; a worktree starts from HEAD |
| 1 Researcher | 147,380 | 2, both for the hook | 28 sources registered and checked; 5 repositories proposed |
| 2 Standard drafter, draft | 231,160 | 0 | 17 draft rules in 4 families; 13 minutes |
| 3 Proxy tester | 203,304 | 0 | 9 rules tried: 8 keep, 1 not tested; 11 minutes |
| 2 Standard drafter, revise | 93,681 plus a format fix | 1, a malformed report | 17 rules unchanged, 3 fix texts extended |
| 2 Standard drafter, write-up | 92,440 | 0 | `rules-approved.json`, 17 rules; 5 minutes |
| 4 Architect | 350,293 | 0 | Design, test strategy, corpus plan, 40-task plan, 12 decisions; 23 minutes |
| 5 Scaffolder, T0-1 | 117,252 | 0 | Skeleton; 13 tests, gates pass first time; 9 minutes |
| 6 Facts builder, F-1 | see notification | 0 | `standard.py`, one reading for Jon |

Times Jon had to step in, other than the planned stops: 1, to approve the hook fix.

Snags:

1. The hook refused the researcher's `source_register add`, because the check for network use matched the URL and the word `gh`. The hook's unit tests and live smoke test never registered a real URL. Fixed in `42c49ac0` and `21da8ea3` (a URL with `?` must be quoted).
2. The saved "sources" are summaries written by the fetch tool's model, not copies of the pages, so the SHA-256 pins a summary. Not fixed: the researcher needs a way to save a page as it is.
3. The researcher's definition asks for 5 to 10 repositories, whatever the size of the flavour. Harmless here.
4. The runbook's download script takes every file with the suffix and ignores the `paths` the researcher proposed, so changelogs, issue templates and the like are in both sets. Not fixed.
5. The proxy tester writes its throwaway scripts into `FOLDER/docs/design/proxy/`, where a checkpoint would commit them, and tracked Python must pass the house checker (they do not). The orchestrator moved them to the git-ignored `.agent/proxy/markdown/`, so the report's path to them is stale. Not fixed: the agent should write its scripts under `.agent/`.
6. Samples that are not UTF-8 cannot be written by agents with no shell. The architect's answer is `make py-bytes` (Markdown decision 011), which needs a new step in the runbook. Fixed in the runbook, 17 December.
7. `rule_skeleton` knows only Python's base classes: no `NodeRule`, and its `TreeRule` stub imports `ast`. Found by C-5. Not fixed: needed before the first rule family.
