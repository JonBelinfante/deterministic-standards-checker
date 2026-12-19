# Markdown standard: proxy rule test

Status: run on 17 December 2026 on draft 1, before any checker exists. It recommends; Jon decides. Nothing in the standard has been changed.

## Method

[proxy/detectors.py](proxy/detectors.py) is a throwaway paper audit, not checker code. It applies a rough version of each of the nine proxy candidates, with an approximate CommonMark scan, to the proxy set: 70 files from fzf (8), httpx (29) and starlette (33), at the commits pinned in [real-files.json](real-files.json). The held-back files were not read.

```bash
python3 -B -m tools.agent_tools.proxy_run --detectors markdown/docs/design/proxy/detectors.py --files markdown/docs/design/real-files.json --seed 1 --sample 20
```

No file was refused or unreadable. For each rule, up to 20 hits were sampled with seed 1 and every sampled hit was read in its file. Each was put in one of three classes:

- **True:** the standard's own fixes apply without losing anything the writer needs.
- **Acceptable:** the fix loses function or meaning.
- **Misfire:** the detector was wrong about the text. No sampled hit was a misfire.

[proxy/diagnostics.py](proxy/diagnostics.py) is a second, cruder run over the same files (`--sample 6`), used only to count how some hits divide and whether two narrowings were exercised. Where a number comes from it, this report says so.

A hit is a finding in the units of the standard's section "How findings are reported". In particular, a DIALECT-003 hit is one HTML block or one inline tag or comment, so `<a href="…">GitHub</a>` is two hits.

**The bar applied.** The Python test kept a proxy rule only if it flagged no acceptable code. Three rules here flag acceptable code and are still recommended as keep: DIALECT-003 and DIALECT-005, because they are deliberate dialect bans (B2, B1), and HEAD-002, because its only hits are templates, which are not documents (reading 3). For these the test measures a cost for Jon to accept or refuse. If Jon applies the Python bar to them unchanged, they do not pass it.

## Results

| Rule | Hits | Files | Read: true, acceptable | Verdict | Reason |
|---|---:|---:|---|---|---|
| DIALECT-003 | 176 | 20 | 20: 12, 8 | **Keep, subject to B2** | The acceptable hits are centred logos and badges, `<kbd>` and table-of-contents markers. They are the price of the ban that B2 proposes, and no one narrowing removes them. See reading 1. |
| DIALECT-004 | 46 | 11 | 20: 20, 0 | **Keep** | Every hit read is a real definition, and writing the link inline renders the same. |
| DIALECT-005 | 15 | 5 | 15: 9, 6 | **Keep, subject to B1** | Every hit is a real table. The list fix works for the 9 two-column tables and loses the column structure of the 6 with three or four columns. A wide table renders two ways just as a narrow one does, so there is no narrowing that keeps the rule's reason. See reading 2. |
| HEAD-001 | 42 | 42 | 20: 19, 1 | **Keep** | Most hits are mkdocs pages with no level-1 heading, where adding one costs nothing. The one acceptable hit is an issue template that must open with front matter, the cost B4 already states. |
| HEAD-002 | 2 | 2 | 2: 0, 2 | **Keep, with templates out of scope** | Both hits are pull-request templates, whose `# Summary` and `# Checklist` are fields of a form. No other document was flagged. See reading 3. |
| HEAD-004 | 0 | 0 | none | **Keep** | No hit among about 1,280 headings (diagnostic count). The narrowing to siblings was exercised: the diagnostic counted 289 headings in 4 files that repeat an earlier heading's text somewhere in the file, such as `### Added` under each release. |
| BODY-001 | 13 | 7 | 13: 13, 0 | **Keep** | Every hit is a command, code or output that takes `sh`, `python` or `text` with no loss. |
| BODY-004 | 47 | 11 | 20: 20, 0 | **Keep** | Every hit read is a URL a reader is meant to follow. 4 of the 47 are the text of an HTML link, in files that already fail DIALECT-003: one fault reported by two rules, not acceptable code. See reading 6. |
| FILE-003 | 0 | 0 | none | **Not tested** | No tab outside a fence, and the diagnostic found no tab inside a fence either. Neither the rule nor its narrowing was exercised. |

Where the sample is the whole list of hits, the split by repository is known:

- DIALECT-005: fzf 14, httpx 0, starlette 1.
- HEAD-002: fzf 0, httpx 1, starlette 1.
- BODY-001: fzf 8, httpx 5, starlette 0.

The runner gives paths only for sampled hits, so the larger rules are not split.

## Evidence

Paths are under `.agent/real-files/proxy/markdown/`.

### DIALECT-003

- True: `starlette/docs/third-party-packages.md` lines 11, 17, 44, 58, 65, 78, 90, 91, 147, 175, 200: tags of links written as `<a href="…" target="_blank">GitHub</a>`. `[GitHub](…)` loses only the new-tab behaviour. 11 of the 20 sampled hits are from this one file.
- True: `fzf/CHANGELOG.md` line 1167: an `<img>` with no attribute that Markdown cannot write.
- Acceptable: `fzf/ADVANCED.md` line 9 and `fzf/README.md` line 106: `<!-- vim-markdown-toc -->` markers. Deleting them stops the tool regenerating the contents list.
- Acceptable: `fzf/ADVANCED.md` line 618 and `fzf/CHANGELOG.md` line 3190: `<kbd>`. Markdown has nothing for a key; a code span says something else. The diagnostic counted 28 `<kbd>` tags in 3 files.
- Acceptable: `fzf/README.md` line 1, `httpx/README.md` line 1, `httpx/docs/index.md` lines 11 and 22: centred logo and badge blocks. Markdown cannot centre an image. Lines 11 and 22 are the opening and closing of one wrapper, counted as two blocks.
- Outside the sample, read for B2: `httpx/docs/third_party_packages.md` line 5 is a note to editors (`Entries are alphabetised`), and `fzf/README.md` line 471 is a `<details>` block that folds away a long command.

### DIALECT-004

- True: `fzf/ADVANCED.md` 54, 169, 342, 467, 477; `fzf/CHANGELOG.md` 1716, 3195; `fzf/README.md` 171, 174; `starlette/README.md` 142, 144, 147, 148, 149; `starlette/docs/config.md` 239; `starlette/docs/index.md` 152, 153, 157, 158; `starlette/docs/schemas.md` 106.
- `starlette/README.md` 147 and `starlette/docs/index.md` 158 define `sqlalchemy`, which nothing in either file uses. There the fix is only to delete the line.

### DIALECT-005

- True, two columns: `fzf/CHANGELOG.md` 702, 1164, 1735; `fzf/README-VIM.md` 223; `fzf/README.md` 164, 461, 889; `fzf/src/algo/SIMD.md` 18; `starlette/docs/routing.md` 247.
- Acceptable, three or four columns: `fzf/CHANGELOG.md` 508 (four), 550, 1671; `fzf/README-VIM.md` 324; `fzf/README.md` 137 (package manager, distribution, command; 13 rows), 403 (token, match type, description).

### HEAD-001

- True, no level-1 heading in an mkdocs page: `httpx/docs/advanced/` `clients.md`, `event-hooks.md`, `proxies.md`, `timeouts.md`, `transports.md`; `starlette/docs/` `background.md`, `database.md`, `endpoints.md`, `graphql.md`, `lifespan.md`, `middleware.md`, `requests.md`, `schemas.md`, `server-push.md`.
- True, a README whose only title is a logo: `fzf/README.md`, `httpx/README.md`.
- True, a title that comes after a logo and badges: `starlette/README.md` (`# Starlette` at line 28), `starlette/docs/index.md` (`# Introduction` at line 31). The fix is to move the heading up.
- True, as a knock-on: `starlette/.github/pull_request_template.md` opens with an HTML comment and then `# Summary`. DIALECT-003's fix deletes the comment, and HEAD-001 then passes. See reading 6.
- Acceptable: `starlette/.github/ISSUE_TEMPLATE/1-issue.md` opens with the YAML front matter that GitHub reads. A `# ` line above it stops it being front matter.
- Outside the sample, read: `httpx/LICENSE.md` and `starlette/LICENSE.md` both open with the copyright line of verbatim licence text. Both would be flagged, and both are acceptable as they are: they are legal text a project copies, not documents it writes. See reading 3.
- Diagnostic split of the 42: 38 files have no level-1 heading at all and 4 have one that is not first. Two files open with front matter, the httpx and starlette issue templates.

### HEAD-002

- Acceptable: `httpx/.github/PULL_REQUEST_TEMPLATE.md` line 10 and `starlette/.github/pull_request_template.md` line 8, both `# Checklist` after `# Summary`. Demoting `# Checklist` makes the checklist a subsection of the summary. Adding a title and demoting both keeps them as siblings, but puts a redundant title into the body of every pull request, which already has a title of its own.

### HEAD-004

- No hits. `httpx/CHANGELOG.md` lines 101 to 138 show the shape the narrowing exists for: `### Added` and `### Fixed` repeated under each `## ` release, not flagged.

### BODY-001

- True, all 13: `fzf/ADVANCED.md` 295, 323 (output); `fzf/CHANGELOG.md` 348, 390, 1456 (output), 1573 (shell session), 3547 (command); `fzf/README.md` 422 (query syntax); `httpx/.github/CONTRIBUTING.md` 200 (Python), 215 (error output); `httpx/docs/advanced/authentication.md` 51 (a `.netrc` file); `httpx/docs/contributing.md` 222 (error output); `httpx/docs/logging.md` 22 (log output).

### BODY-004

- True: `fzf/ADVANCED.md` 159, 160; `fzf/CHANGELOG.md` 304, 788, 869, 1025, 1433, 1437, 1726, 2871, 2887, 2894; `fzf/README.md` 193, 968, 1157; `fzf/RELEASE.md` 10; `httpx/CHANGELOG.md` 188, 504; `starlette/CHANGELOG.md` 851. `<…>` around each one works.
- True, as a knock-on: `starlette/docs/index.md` 27, `<a href="https://github.com/Kludex/starlette" target="_blank">https://github.com/Kludex/starlette</a>`. DIALECT-003's fix, an inline link or an autolink, clears both findings.
- Three more of the same shape, found by the diagnostic and read: `starlette/docs/index.md` 25, `starlette/README.md` 22 and 24.

### FILE-003

- No hits, and no tabs inside fences (diagnostic).

## Open readings

1. **Raw HTML (B2, DIALECT-003).** Ban all, as drafted; or ban all but an inline `<kbd>` and `</kbd>` with no attributes. Recommended: as drafted for version 1. The `<kbd>` exception would remove one of the three kinds of acceptable hit and leave the other two, and allowing comments would let back in the inline waiver that F5 forbids.
2. **Tables (B1, DIALECT-005).** Ban, as drafted; or allow and grow the parser to read GFM tables. Recommended: ban for version 1, with the fix text extended to say what to write for three or more columns (for example one item per row, with a nested item per column). Most tables met have two columns and convert cleanly, and allowing them needs a second specification and oracle. The cost is the wide tables, which read worse as lists.
3. **Files that are not documents (HEAD-001, HEAD-002).** Issue and pull-request templates and `LICENSE.md` are `.md` files that are forms or copied legal text. Say in the standard that a caller does not give them to this checker; or narrow the two rules for them, which one file cannot do reliably without reading its name. Recommended: out of scope, stated in the standard.
4. **Front matter (B4).** 2 of 70 files open with it, both issue templates (diagnostic count). A rule of its own; or B4 as drafted, no rule in version 1. Recommended: as drafted.
5. **Titles held outside the file (HEAD-001).** mkdocs can take a page's title from its navigation, and most httpx and starlette pages flagged have no level-1 heading. Keep the rule, since a heading in the file costs nothing and no rule may read `mkdocs.yml`; or narrow it to "if the file has a level-1 heading, it is the first block", which would pass 38 of the 42 files flagged here, including READMEs with no title at all. Recommended: keep.
6. **One piece of HTML, several findings (DIALECT-003 with HEAD-001, BODY-004 and itself).** A leading HTML comment fails DIALECT-003 and HEAD-001; a URL as the text of an `<a>` link fails DIALECT-003 and BODY-004; and C10 counts an opening and a closing tag as two DIALECT-003 findings. Accept these as drafted; or exempt them, so that HEAD-001 skips leading HTML blocks, BODY-004 skips text between `<a …>` and `</a>`, and paired tags count once. Recommended: as drafted while B2 bans HTML. Every such file fails anyway and the DIALECT-003 fix clears the other finding, and the exemptions would make other rules parse a construct the dialect bans. If B2 is changed to allow HTML links, revisit the BODY-004 case.

## What this does not prove

- Three repositories only, two of them from one organisation and written for mkdocs. Nothing here represents, for example, a wiki, a book or documentation for another site generator.
- A sample of 20 per rule. For DIALECT-003, DIALECT-004, HEAD-001 and BODY-004 the unread hits could contain other kinds of acceptable text. 11 of the 20 DIALECT-003 hits came from one file, and 14 of the 15 tables came from one repository, fzf.
- The detectors are rough. Block quotes, list items, lazy continuation, link parsing and tables are approximated, and misses (false negatives) were not looked for. In particular, mkdocs admonitions (`!!! note` with content indented four spaces) are not CommonMark containers, so a fence or URL inside one is paragraph text or indented code, and BODY-001 may not see such a fence at all.
- HEAD-002's named risk, a changelog with a level-1 heading for each release, was not met in the proxy set.
- HEAD-004 had no hits, so it is shown not to flag changelogs here, but not shown to catch a real pair of sibling sections with one name.
- FILE-003 was not exercised at all. The narrowing for tabs inside fences, the reason for the rule's present wording, is untested.
- The eight rules that were not candidates were not tried.
- The classes "true" and "acceptable" are one reader's judgement, made without rendering any file.
- The held-back set was not used.
