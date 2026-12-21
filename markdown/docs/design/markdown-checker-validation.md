# Markdown checker: validation on held-back real files

Version 0.2, 19 December 2026. Task V-2 of the [delivery plan](markdown-checker-delivery-plan.md), rerun on the built 0.1.0 after standard versions 3 to 6. Owner and approver: Jon Belinfante. Version 0.1 (18 December 2026, standard version 2) is in the git history at `14696f58`.

## 1. What was run

- The built file `markdown/dist/markdowncheck.pyz` (SHA-256 `db1fc1e13bde8125bfce187ee050d603e9d3b2ab24b445a22d57dda183f37762`), run as `python3.12 -I markdowncheck.pyz check --root .agent/real-files/held-back/markdown --format json FILE...` on all 134 held-back files of [real-files.json](real-files.json): 97 from `cli/cli` (commit `2f28d66f`) and 37 from `mkdocs/mkdocs` (commit `2862536`).
- Header: checker 0.1.0, Markdown standard version 6, 16 rules checked.
- Exit code **1**, never 2 or 3. 68 files conform and 66 do not. There are 656 findings.
- No file was opened by an agent except to read the lines of a finding, as in version 0.1.

## 2. How the findings were reviewed

1. The findings were compared with version 0.1 rule by rule. Every difference is explained in section 3.
2. The findings that are new in kind or changed in count were read against their source lines: HEAD-001, HEAD-002, HEAD-003, HEAD-004 and BODY-004.
3. The rules whose behaviour did not change (FILE-001 to FILE-004, DIALECT-002, DIALECT-004, BODY-001, BODY-002, BODY-003) report the same counts as before, and the independent checks of version 0.1 still apply to them.
4. The 30 files that open with `---` were checked: all 30 close the block, so none is an unclosed front matter.

## 3. Results by rule

| Rule | Version 0.1 | Now | Files now | Review |
| --- | --- | --- | --- | --- |
| FILE-001, FILE-002, FILE-003 | 0 | 0 | 0 | Unchanged. |
| FILE-004 | 34 | 34 | 15 | Unchanged. |
| DIALECT-001 | 22 | **0** | 0 | Front matter is allowed (decision 015). The 22 setext readings of front matter are gone. |
| DIALECT-002 | 37 | 37 | 13 | Unchanged. |
| DIALECT-003 | 73 | 73 | 17 | Unchanged. Comments, `<details>`, `<table>`, `<div>`, `<img>` and `<a id=...>` in headings. None of the 73 is a table-of-contents or rules marker, and the 134 files hold none of those markers, so versions 4 and 6 changed nothing here. |
| DIALECT-004 | 277 | 277 | 24 | Unchanged. |
| DIALECT-005 | 41 | **gone** | 0 | Tables are allowed (decision 013); the rule was deleted. The 26 files with tables are now read as paragraphs. |
| HEAD-001 | 42 | **18** | 18 | 24 files that opened with front matter now have the first block after it checked. The 18 left are true: no title first (a `##` start, a comment, prose, a snippet include, or a page that starts after the front matter with a comment, a `###` or body text). Line numbers are the real lines (for example `bug_report.md:10`), because front matter becomes blank lines. |
| HEAD-002 | 204 | **24** | 3 | The 180 findings from `#` comment lines inside workflow front matter are gone. The 24 left are real: 2 in `release-process-deep-dive.md` and 11 each in `references_expected.md` and `references_input.md`, all level-1 headings after the first. |
| HEAD-003 | 2 | 2 | 2 | Unchanged: `macos-keyring.md:13` and `source.md:20`. |
| HEAD-004 | 17 | **1** | 1 | The 16 from empty `#` comment lines in front matter are gone, and so is reading 4.2 of version 0.1. The 1 left is the real repeat `source.md:41`, `#### Windows`. |
| BODY-001 | 27 | 27 | 12 | Unchanged. |
| BODY-002 | 143 | 143 | 22 | Unchanged. |
| BODY-003 | 1 | 1 | 1 | Unchanged. |
| BODY-004 | 20 | **19** | 6 | The one bare URL in a YAML `run` block of a workflow's front matter is no longer read. The 19 left are in text and quotes, true as before. |
| **Total** | **940** | **656** | | 284 fewer: 22 + 41 + 24 + 180 + 16 + 1. |

**False positives found: none** under the standard as approved (version 6).
**Misses found:** none in the rules checked independently in version 0.1, whose counts have not changed. The other rules were reviewed from what was reported, so a miss there would not show. This is a limit of the method.

## 4. Readings for Jon

None open. The two readings of version 0.1 are closed: front matter is allowed (Markdown decision 015, 19 December 2026), and the empty-heading reading of HEAD-004 no longer arises, because the empty headings were comment lines in front matter.

## 5. Result

The checker runs on every held-back file with exit 0 or 1, and no finding was a false positive. V-2's own check (exit 0 or 1, never 2 or 3, and each finding reviewed) is met on the built 0.1.0 under standard version 6, with the limit in section 3 stated. 68 of 134 files conform, against 34 before.
