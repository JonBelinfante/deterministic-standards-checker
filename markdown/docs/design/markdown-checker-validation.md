# Markdown checker: validation on held-back real files

Version 0.1, 18 December 2026. Task V-2 of the [delivery plan](markdown-checker-delivery-plan.md). Owner and approver: Jon Belinfante.

## 1. What was run

- The built file `markdown/dist/markdowncheck.pyz` (SHA-256 `6ded913d024f48d3d927f9ea1eac1d6454e87d57fd6ef9b3744197abe11729ed`), run as `python3.12 -I markdowncheck.pyz check --root .agent/real-files/held-back/markdown --format json` on all 134 held-back files of [real-files.json](real-files.json): 97 from `cli/cli` (commit `2f28d66f`) and 37 from `mkdocs/mkdocs` (commit `2862536`).
- Exit code **1**, never 2 or 3. 34 files conform and 100 do not. There are 940 findings.
- The held-back files had not been opened by any agent before this task.

## 2. How the findings were reviewed

1. Every rule's findings were read against their source lines, grouped by rule and then by cause.
2. Four rules that can be checked independently were compared with a crude line-based check, written for this review and not kept: DIALECT-004 (link reference definitions), BODY-001 (unnamed fences), FILE-004 and FILE-003. Each difference was explained below.
3. The findings of the rules with a count over 100 (HEAD-002, DIALECT-004, BODY-002) were read as causes, not one by one: each cause is a file or a construct that repeats.

## 3. Results by rule

| Rule | Findings | Files | Review |
|---|---|---|---|
| FILE-001, FILE-002, FILE-003 | 0 | 0 | No finding. The independent check also found no tab outside a fence. |
| FILE-004 | 34 | 15 | 26 are trailing spaces, found independently. The other 8 are endings: a missing final LF (for example `macos-keyring.md:37`) or a blank line at the end (`triage.md:102`). All true. |
| DIALECT-001 | 22 | 22 | All 22 files open with `---`, which is YAML front matter. The first `---` is a thematic break, and the lines up to the closing `---` become a setext heading. All true to the standard (A10 says front matter fails DIALECT-001). |
| DIALECT-002 | 37 | 13 | Indented code, mostly in `mkdocs` test fixtures and `references_*.md`. All true. |
| DIALECT-003 | 73 | 17 | HTML comments, `<details>`, `<table>`, `<div>` and `<a id=...>` inside headings. All true. |
| DIALECT-004 | 277 | 24 | The independent check agrees on 275 of 277. The 2 it missed in `mkdocs/README.md` (lines 61 and 68) follow an HTML comment line, which ends its own HTML block, so a definition may follow: the checker is right. The 2 it found and the checker did not (`references_*.md:158`) are `[bad angle]: <./login.png`, an unclosed angle bracket, which is not a definition: the checker is right. |
| DIALECT-005 | 41 | 26 | Pipe tables. All true. |
| HEAD-001 | 42 | 42 | Files with no title first: front matter, a licence, templates, fixtures. True to the standard (A10). |
| HEAD-002 | 204 | 7 | 180 come from 4 workflow and shared files in `cli/.github/workflows/`, where a long `# comment` block in YAML front matter reads as level-1 headings. The rest are `references_*.md` and `spam-criteria.md`. True to the standard, and a consequence of front matter (see 4.1). |
| HEAD-003 | 2 | 2 | `macos-keyring.md:13` and `source.md:20`. True. |
| HEAD-004 | 17 | 5 | 16 are repeated headings in the 4 workflow files, which are `#` comment lines in YAML front matter (each a lone `#`, an empty heading); 1 is a real repeat (`source.md:41`, `#### Windows`). See reading 4.2. |
| BODY-001 | 27 | 12 | 25 found independently, plus 2 fences indented inside a list (`install_linux.md:18` and `:24`). All true. |
| BODY-002 | 143 | 22 | `*` bullets, 91 of them in `mkdocs/docs/about/release-notes.md`. All true. |
| BODY-003 | 1 | 1 | `references_input.md:37`, `![](./repro.mp4)`. True. |
| BODY-004 | 20 | 7 | Bare URLs in text, quotes and a YAML run block. All true. In `references_expected.md:77` and `:79` the outer destination of a nested link, `[[a](u1)](u2)`, is read as text: true to CommonMark, which does not allow a link inside a link. |

**False positives found: none** under the standard as approved.
**Misses found:** none in the four rules checked independently. The other rules were reviewed from what was reported, so a miss there would not show. This is a limit of the method.

## 4. Readings for Jon

### 4.1 YAML front matter dominates the failures

30 of the 100 failing files open with `---`, YAML front matter (agent skills, workflow files, issue templates), and 22 of them get DIALECT-001. Front matter alone gives each of them HEAD-001 and DIALECT-001, and in the workflow files hundreds of HEAD-002 and HEAD-004 findings from `# comment` lines. The standard decided this in A10 and says so, so these findings are correct, not defects. Whether front matter should stay a fault is a scope question for you; this report does not propose a change.

### 4.2 Empty headings and HEAD-004

A lone `#` (an empty heading) in front matter repeats, and HEAD-004 reports each repeat as a heading "with the text of an earlier sibling". The rule text says no two sibling sections of one name; an empty heading has no name. Two readings:

1. **As built:** two empty headings are two headings of the same (empty) text, so HEAD-004 reports the second.
2. **Narrower:** an empty heading has no name, so HEAD-004 does not apply to it.

**Decided by Jon, 18 December 2026: leave it as built.** Recommendation was the same: An empty heading is already a fault a reader would meet, the case arises only through front matter (4.1), and a change to a rule's behaviour needs your approval and a changelog entry for no gain in real files.

## 5. Result

The checker runs on every held-back file with exit 0 or 1, and no finding was a false positive. V-2's own check (exit 0 or 1, never 2 or 3, and each finding reviewed) is met, with the limit in section 3 stated.
