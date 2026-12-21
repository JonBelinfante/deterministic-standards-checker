# Markdown standard

<!-- toc -->

- [What every Markdown file must do](#what-every-markdown-file-must-do)
- [Definitions](#definitions)
- [How findings are reported](#how-findings-are-reported)
- [1. What good looks like](#1-what-good-looks-like)
- [2. File (FILE rules)](#2-file-file-rules)
- [3. Dialect (DIALECT rules)](#3-dialect-dialect-rules)
- [4. Headings (HEAD rules)](#4-headings-head-rules)
- [5. Body (BODY rules)](#5-body-body-rules)
- [Not tested on real code](#not-tested-on-real-code)
- [Open questions](#open-questions)
- [Principles](#principles)
- [Version history](#version-history)

<!-- tocstop -->

Status: **version 9, approved by Jon Belinfante on 21 December 2026** (version 1 was approved on 17 December 2026, versions 2 and 3 on 18 December 2026, versions 4 to 6 on 19 December 2026, versions 7 to 9 on 21 December 2026). This is a dry run on a throwaway flavour. There are 20 rules in 4 families; the approved rows are in [rules-approved.json](rules-approved.json). Every choice is recorded in [markdown-standard-decisions.md](design/markdown-standard-decisions.md) and cited here by its letter and number (A1, B3, C5). Jon took every recommendation there except two: he refused A10, so every `.md` file is in scope, and he left the Product Requirements Document (PRD) unamended for now (A2). He also kept HEAD-001 and HEAD-002 although B12 had tied them to A10. Four rules flagged acceptable text in the proxy test and are kept by Jon's decision, which departs from the Python flavour's bar on purpose (B12, B13): DIALECT-003, HEAD-001 and HEAD-002. The reasons for each rule, and the rules dropped, are in [markdown-standard-rule-families.md](design/markdown-standard-rule-families.md). Owner and approver: Jon Belinfante.

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Baseline: CommonMark 0.31.2, narrowed (A1). The checker runs on Python 3.12 or later, and its output is the same on every supported interpreter, because no rule asks the interpreter for Unicode data (A5).

## What every Markdown file must do

| A Markdown file must | Rules |
| --- | --- |
| Be UTF-8 with no byte order mark, LF line endings, no tabs outside fenced code, no trailing white space, one final newline and no two blank lines in a row | FILE-001 to FILE-005 |
| Keep to the dialect: ATX headings, code fenced with backticks, no HTML, links and images written inline | DIALECT-001 to DIALECT-004 |
| Open with one title, and give its headings an outline with no skipped levels and no two sibling sections of one name | HEAD-001 to HEAD-004 |
| Name the language of each code block, mark bullets with `-`, describe each image, write URLs and email addresses as links, and put a blank line around each table, write every row of a table in one column style, and give every row the cells of its header | BODY-001 to BODY-007 |

**Every rule runs on every file.** The caller cannot choose, skip or add rules, and a failure in one rule never stops another from being checked. A file passes only if no rule has a finding. There is one kind of Markdown file, and nothing in a file declares a kind (A4).

**What this standard covers (A10, decided by Jon).** Every Markdown file with the suffix `.md`: READMEs, guides, changelogs and documentation pages, and also issue and pull-request templates and a `LICENSE.md`. No `.md` file is out of scope, and every rule applies to each one in the same way. A template whose headings are the fields of a form, or a licence that opens with its copyright line, fails HEAD-001 or HEAD-002 until it is edited to have one title first. Front matter is not Markdown (decision 015): when the first line is exactly `---`, the second line has text, and a later line is exactly `---`, the lines from the first to that one are not read as blocks, so they are no heading, no thematic break and no text. The rules about bytes (FILE-001 to FILE-004) still judge them; the other rules never see them. Files of other types are not covered by this standard. The caller chooses the files; the checker never reads a file's name to decide whether a rule applies.

**Applicability.** A rule applies only where the file has something for it to check. A rule with nothing to check is *not applicable*: it produces no finding and cannot fail the file. HEAD-001 always applies to a UTF-8 file, because it requires a title. A byte order mark is reported by FILE-001 alone, and the other rules judge the file as if it were absent. A file that is not UTF-8 is judged by FILE-001 and FILE-002 only, and every other rule is not applicable to it (A7). Nothing a file says can switch a rule off.

**No dependence on the environment.** Every rule is decided from the one file alone. The file is parsed and never rendered; no link is followed and no other file is opened.

## Definitions

- **Dialect.** CommonMark 0.31.2, with the constructs that the DIALECT rules ban. The checker recognises every banned construct by CommonMark's own conditions, so that it judges the document a CommonMark renderer shows.
- **Block, container.** As in CommonMark: headings, paragraphs, code blocks, HTML blocks, link reference definitions and thematic breaks are blocks; block quotes and list items are containers that hold blocks.
- **Heading.** An ATX or a setext heading, wherever it is, block quotes and list items included (B8). The HEAD rules count both forms; DIALECT-001 judges the form.
- **Heading text.** The characters of a heading's content as written in the file: for an ATX heading, after the opening `#`s and before any closing `#`s, with the spaces and tabs around it removed. Two heading texts are the same only if they are the same characters; letter case is not changed and nothing is normalised (A5).
- **Parent heading.** For a heading of level *n*, the nearest heading before it whose level is less than *n*. Headings before any such heading share "no parent".
- **Content of a fenced code block.** The text CommonMark gives the code block: the lines between its opening and closing fences, without the fences and without the indentation that belongs to its container. A fence that is never closed runs to the end of its container.
- **Text.** The literal text of a paragraph or heading, outside code spans, autolinks, links and images, raw HTML, and link destinations and titles. Emphasis does not hide text: text inside `*…*` is still text.
- **Autolink.** `<`, an absolute URI, `>`, as CommonMark defines it, such as `<https://example.com>`. It is not HTML.
- **Empty file.** A file of zero bytes. A file of blank lines is not empty.

## How findings are reported

These are decisions C1 to C15, taken by Jon as recommended on 17 December 2026. Samples and code follow them exactly.

**Position.** A finding has a line and a column, both counted from 1.

- **Lines** are counted by LF only. A CR does not start a new line (C1).
- **Columns** count the Unicode code points of the decoded line. A tab counts as one column. A byte order mark is removed before the file is parsed, so it is not counted (C2).
- **A block finding** sits at the block's first character, after any container markers and indentation: the first `#` of an ATX heading; the first character of a setext heading's first line of text; the first backtick or tilde of a fence; the first character of an indented code block's first line, after its indentation; the `<` of an HTML block; the `[` of a link reference definition; the marker of a list's first item (C3).
- **An inline finding** sits at the construct's first character: the `<` of inline HTML, the `!` of an image, the first letter of the scheme of a bare URL and the first character of the name of a bare email address (C4).

**Count.** By default a rule reports **once per fault**: each offending construct is one finding, at the position above (C5). These rules differ:

| Rule | Reports | At |
| --- | --- | --- |
| FILE-001 | Once per file | 1:1 (C6) |
| FILE-002 | Once per file | The first CR (C7) |
| FILE-003 | Once per line | The line's first tab outside the content of a fenced code block (C8) |
| FILE-004 | Once per line with trailing white space, and once for the ending | The first space or tab of the trailing run. A missing final newline: the last line, at the column after its last character. Blank lines at the end: column 1 of the first of them, once; a file of blank lines only fails at 1:1. A last line with both faults gives both (C9). |
| FILE-005 | Once per run of blank lines | Column 1 of the second blank line of the run. A run is two or more blank lines in a row. Blank lines at the end of the file, inside fenced code and in YAML front matter are not counted. |
| DIALECT-002, DIALECT-003 | Once per code block, HTML block or inline HTML element (each tag or comment) | The block or element's first character |
| HEAD-001 | Once per file | The first block, or 1:1 if the file has none (C11) |
| HEAD-002, HEAD-004 | Once per later heading | Each level-1 heading after the first; each repeat after the first heading of that text (C12) |
| BODY-002 | Once per list | The first item's marker (C13) |
| BODY-005 | Once per missing blank line of a table, so up to twice | Before: the first character of the header row. After: the first character of the last row (Markdown decision 018) |
| BODY-006 | Once per row of a table that is out of the style the table is closest to | The first character of the row (Markdown decision 019) |
| BODY-007 | Once per row of a table that has other cells than its header | The first character of the row (Markdown decision 019) |

**One construct, several rules.** Each rule reports its own faults and no rule skips a construct because another rule bans it (C15). An HTML comment before the title is a DIALECT-003 finding and a HEAD-001 finding; a URL written as the text of an `<a>` link is a DIALECT-003 finding for each tag and a BODY-004 finding for the URL. An opening and a closing tag are two inline HTML elements, so two DIALECT-003 findings (C10).

Findings are sorted by the shared verdict contract, not by this standard (C14).

## 1. What good looks like

This file is meant to pass every rule. No checker exists yet to confirm it.

````markdown
# Count lines

A small tool that prints how many lines each named file has.

## Install

Download the release and check its checksum:

```bash
sha256sum --check count-lines.sha256
```

## Use

- Pass one or more file names.
- Read the counts on standard output.

![Output of a run on two files](docs/run.png)

The source is at <https://example.com/count-lines>.
````

## 2. File (FILE rules)

Bytes, line endings and white space.

<!-- rules:begin FILE -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| FILE-001 | The file is UTF-8 with no byte order mark. A byte order mark is reported here only: the other rules judge the file as if it were absent. A file that is not UTF-8 fails here, and of the other rules only FILE-002 is judged on it. | A byte order mark or another encoding makes the same bytes read differently, so the checker, an editor and a renderer could each see a different document. | Save the file as UTF-8 with no byte order mark. | P1, P4 |
| FILE-002 | Lines end in LF only. No CR appears in the file, alone or before an LF. | CommonMark accepts LF, CR and CR LF as line endings, so a file with mixed endings still renders, but its diffs are noisy and two copies of the same text differ byte for byte. | Convert the file to LF line endings. | P1, P4 |
| FILE-003 | No tab character, except inside the content of a fenced code block. | Where indentation decides structure, CommonMark reads a tab as spaces up to the next multiple of four, so a tab can make a list item or a code block that the text on screen does not show. | Replace each tab with spaces. A tab that belongs to the code shown, as in a Makefile or Go source, may stay inside a fenced code block. | P2, P4 |
| FILE-004 | No line ends in a space or a tab. The file ends with exactly one LF, with no blank line before it. An empty file has nothing to end and passes this rule. | Trailing white space cannot be seen, and two trailing spaces make a hard line break in CommonMark, so the file means something the reader cannot see. A missing or doubled final newline makes noisy diffs. | Remove the trailing spaces and tabs. Write a hard line break as a backslash at the end of the line. End the file with one newline. | P2, P3 |
| FILE-005 | No two blank lines follow one another, except inside the content of a fenced code block. Blank lines at the end of the file are judged by FILE-004, and the lines of YAML front matter are not judged. | Blank lines make no difference to what a renderer shows, so a second blank line only adds noise to the text and to every diff. One blank line already separates two blocks. | Delete the extra blank lines so that one remains. | P3, P4 |
<!-- rules:end FILE -->

## 3. Dialect (DIALECT rules)

The constructs outside the narrowed dialect. Each is banned by name, so that a file the checker passes means the same to every CommonMark renderer.

<!-- rules:begin DIALECT -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| DIALECT-001 | Every heading is an ATX heading, written with one to six `#` characters. No setext heading (text underlined with `=` or `-`). | One form is one way to write a heading. A setext underline of `-` looks like a thematic break or the start of a list, so the reader must know CommonMark's order of precedence to see that it is a heading. | Write one `#` per level and a space before the heading text, for example `## Install`, and delete the underline. | P4, P5 |
| DIALECT-002 | Every code block is fenced with backticks. No indented code block as CommonMark defines it (four or more spaces of indentation beyond those of its container, never interrupting a paragraph), and no fence of tildes. | An indented code block is made by indentation alone, which also nests list content, so a reader cannot tell code from text by looking, and it cannot name its language. One fence character is one way to write a fence. | Fence the code with three backticks and name its language on the opening fence, as in ```` ```python ````. | P2, P4 |
| DIALECT-003 | No raw HTML: no HTML block and no inline HTML as CommonMark defines them, HTML comments included. An autolink such as `<https://example.com>` and an entity such as `&amp;` are not HTML. There are two exceptions, each a line that holds exactly the marker and starts at the first column: `<!-- toc -->` and `<!-- tocstop -->`, the markers of a table of contents; and `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->`, where NAME is capital letters and hyphens, the markers of a generated table of rules. | HTML is a second language inside the file, and its block rules changed between CommonMark versions. A comment hides text from the reader of the rendered page, and can switch another tool's rules off, which is an inline waiver. The four markers are the exceptions because the tools that keep a contents list and a table of rules find their place by them, and they say nothing else. | Write it in Markdown: an image as `![description](path.png)`, a link as `[text](https://example.com)`, a line break as a backslash at the end of the line, and a key by its name in the text, as in Ctrl+C. Markdown cannot centre an image or fold a section away, so leave the image uncentred and the section open. Delete comments, tool markers included, but keep the four markers on lines of their own: put a note for the reader in the text, and a note for editors in the project's contributing guide. | P2, P5 |
| DIALECT-004 | No link reference definition (`[label]: destination`), so no reference link or reference image: every link and image is written inline. | Whether `[text][label]` is a link depends on a definition that may be anywhere in the file, matched after Unicode case folding, so the reader must search for it, and its meaning can change with the Unicode version. | Write each link inline, as `[text](https://example.com/page)`, and delete the definition. | P3, P6 |
<!-- rules:end DIALECT -->

## 4. Headings (HEAD rules)

One title, and an outline a reader can follow.

<!-- rules:begin HEAD -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| HEAD-001 | The first block of the file is a level-1 heading. An empty file, or one of blank lines only, fails. | A title tells the reader at once what the document is, and renderers and indexes take it as the page title. | Start the file with `# ` and a title naming what the document is, above any logo or badges. | P3 |
| HEAD-002 | The file has at most one level-1 heading. | A document has one title. A second level-1 heading gives the outline two roots, as if two documents shared one file. | Make every heading after the title level 2 or deeper, or split the file in two. | P3, P4 |
| HEAD-003 | Each heading after the first is at most one level deeper than the heading before it. | A skipped level leaves a section with no parent in the outline, so the reader cannot tell where it belongs. | Use the next level down, for example `###` under `##`. | P3 |
| HEAD-004 | No two headings of the same level under the same parent heading have the same heading text. The text is compared exactly as written, with no change of letter case. | Two sections with one name under one parent cannot be told apart in an outline or in a link to the section. | Name each section for what it holds, for example `## Install on Linux` and `## Install on macOS`. | P3 |
<!-- rules:end HEAD -->

## 5. Body (BODY rules)

Code blocks, lists, images and links.

<!-- rules:begin BODY -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| BODY-001 | Every fenced code block names its language: the info string after the opening fence has a first word. | The language tells the reader, and any highlighter, how to read the code. Output named `text` is still named. | Name the language on the opening fence, as in ```` ```bash ````, or ```` ```text ```` for plain output. | P2 |
| BODY-002 | Every bullet list uses `-` as its marker. | One marker is one way to write a list. A `*` also opens emphasis and can make a thematic break, so `-` leaves less to read twice. | Write `- ` before each item. Two neighbouring lists that differed only in their marker become one list when both use `-`, so put a sentence between them if they must stay apart. | P4 |
| BODY-003 | Every image has alternative text: the text between `![` and `]` is not empty and not only spaces, tabs and line endings. | A reader who cannot see the image, and every reader when it fails to load, gets only the alternative text. | Describe the image, as in `![Diagram of the request flow](flow.png)`. | P3 |
| BODY-004 | No bare URL and no bare email address: `http://` or `https://`, in any letter case, and a name, an `@` and a domain with a dot, do not appear in text outside a link, an image, an autolink or a code span. A word that holds `://` is judged as a URL only. | CommonMark shows a bare URL or email address as plain text, while GitHub turns it into a link, so the same file renders two ways. An autolink is a link everywhere. | Write the URL or the address as an autolink, `<https://example.com>` or `<name@example.com>`, as a link with descriptive text, or in backticks if it is not meant to be followed. | P2, P4 |
| BODY-005 | Every table has a blank line before it, unless it begins the file (after any front matter) or begins its list item or block quote on the same line, and a blank line after it, unless it ends the file. A table is a header row and a delimiter row with the same number of cells (`\| a \| b \|` over `\| --- \| --- \|`, as the GitHub Flavored Markdown specification reads it), and every line directly under them, up to the next blank line or the next block, is a row. | Without a blank line, a renderer may read the table as part of the paragraph above it, or the text below it as another row. GitHub and CommonMark renderers do not agree, so the same file shows two things. | Put one blank line before the header row and one after the last row. | P2, P4 |
| BODY-006 | Every row of a table follows one column style, the delimiter row too. The styles are `compact` (one space between each pipe and the text of a cell, or one space in all for a cell with no text, as in `\| a \| b \|` over `\| --- \| --- \|`), `tight` (no space there, as in `\|a\|b\|` over `\|---\|---\|`) and `aligned` (the pipes stand in the same columns on every row, where a wide character such as a CJK character or an emoji counts for two columns). A pipe at the start or the end of a row is optional. A table that fits none of the three styles breaks the one that fewer of its rows break, and a tie goes to `compact`, then `tight`, then `aligned`. | A table that is padded one way on one row and another way on the next is harder to read and to edit, and one change to a cell means a different change to each row. One style per table makes each row look like the others. | Write every row of the table, the delimiter row included, in the style it is closest to: one space around each cell, or none, or pad each cell so that the pipes line up. | P3, P4 |
| BODY-007 | Every row of a table after its delimiter row has as many cells as its header row. Cells are split at the pipes that no backslash escapes, and a pipe at the start or the end of a row is optional. | A row with more cells than the header loses the extra ones in the rendered table, and a row with fewer leaves holes. The data is lost or looks forgotten, and no renderer warns about it. | Give the row the same number of cells as the header: delete the extra ones, or add the missing ones, and escape a pipe that is text with a backslash. | P1, P2 |
<!-- rules:end BODY -->

## Not tested on real code

The [proxy test](design/markdown-standard-proxy-test.md) of 17 December 2026 tried nine rules on 70 files from three projects (fzf, httpx, starlette) with rough detectors, before any checker exists. The held-back files were not used.

Not tested on real code:

- **FILE-003.** The proxy set had no tab outside a fence and none inside one, so neither the rule nor its narrowing for fenced code was exercised.
- **FILE-001, FILE-002, FILE-004, DIALECT-001, DIALECT-002, HEAD-003, BODY-002 and BODY-003.** They were not proxy candidates and were not tried.

Tried, with a gap:

- **HEAD-002.** Its two hits were pull-request templates, whose `# Summary` and `# Checklist` are fields of a form. They are in scope (A10, refused by Jon), so such templates fail until they are edited. Its named risk, a changelog with a level-1 heading for each release, was not met.
- **HEAD-004.** No hit. It did not flag changelogs that repeat `### Added` under each release, but it was not shown to catch a real pair of sibling sections with one name.
- **BODY-001.** A fence inside an mkdocs admonition (`!!! note` with content indented four spaces) is not a CommonMark fence, and the detector may not have seen such fences.

## Open questions

Every choice in [markdown-standard-decisions.md](design/markdown-standard-decisions.md) is decided except one. The PRD names no Markdown flavour, and Jon has not amended it (A2): the build rests on the amendment drafted in [markdown-prd-amendment-draft.md](design/markdown-prd-amendment-draft.md), and Jon decides at sign-off whether to apply it.

P7 and P8 are served by no rule, and P6 by one. A Markdown file holds no configuration and leaves no run trail, so this is expected, not a gap.

## Principles

The count is the number of rules that cite each principle.

| Principle | Rules |
| --- | --- |
| P1 | 2 |
| P2 | 7 |
| P3 | 7 |
| P4 | 9 |
| P5 | 2 |
| P6 | 1 |
| P7 | 0 |
| P8 | 0 |

## Version history

- **Draft 1** (17 December 2026): 17 draft rules in 4 families, for Jon's decisions and the proxy test. Not approved.
- **Draft 2** (17 December 2026): revised after the proxy test. No rule dropped or narrowed. The fixes of DIALECT-003 (keys, centred images, tool markers, notes for editors), DIALECT-005 (three or more columns) and HEAD-001 (a title above the logo) now say what to do in the cases the test met. Added: the scope statement (A10), the reporting of one construct under several rules (C15), and the rules not tested on real code. Not approved.
- **Version 1** (17 December 2026): approved by Jon. The 17 rules of draft 2, with their texts unchanged, are written to [rules-approved.json](rules-approved.json). Jon refused A10: every `.md` file is in scope, templates and `LICENSE.md` included, files of other types are not covered, and HEAD-001 and HEAD-002 keep no exception (B13). He kept the bans on GFM tables and on all raw HTML (B1, B2, B12), took every other recommendation, and left the PRD unamended until sign-off (A2).
- **Version 1, amended** (17 December 2026): Jon decided that a tab around a cell of a delimiter row is padding, as a space is (D1). The DIALECT-005 text now reads "optional spaces or tabs around" in place of "optional spaces around", here and in [rules-approved.json](rules-approved.json), so a table whose delimiter row is padded with tabs is reported by DIALECT-005, as well as by FILE-003 for each line with a tab (C15). Jon also decided that alternative text of only spaces, tabs and line endings is blank (D2): the BODY-003 text now reads "not empty and not only spaces, tabs and line endings" in place of "not empty and not only spaces", so such an image fails BODY-003. And Jon decided that tabs around an ATX heading's text are removed as spaces are, as in CommonMark (D3): the definition of heading text now reads "with the spaces and tabs around it removed" in place of "with the spaces around it removed". It is a definition, not a rule text, so rules-approved.json is unchanged by it. Last, Jon approved three sentences added to the end of the DIALECT-005 text (D4): a `|` that is escaped or inside a code span does not separate cells, a line that CommonMark reads as the start of another block is not a delimiter row, and a table takes the rest of its paragraph, so a paragraph holds at most one finding. On 18 December 2026 Jon replaced the first of those sentences (D5), because GitHub splits cells on every unescaped `|`: it now reads "A `|` that is escaped does not separate cells; any other `|` does, including one inside a code span." The other two sentences of D4 stand. No rule text changed other than those of DIALECT-005 and BODY-003, and the version stayed 1 until Jon decided, on 18 December 2026, that the amended standard is version 2.
- **Version 2** (18 December 2026): approved by Jon. It is version 1 as amended above, with no further change to any rule text: the amended texts of BODY-003 and DIALECT-005 and the amended definition of heading text. The version number moves from 1 to 2 so that a verdict saying "conforms to the Markdown standard, version 1" never means two different texts. Jon also decided that YAML front matter stays a fault (DIALECT-001): no change. Nothing had been released as version 1. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
- **Version 3** (18 December 2026): approved by Jon. Jon decided to remove the ban on tables (B1 is reversed). DIALECT-005 is deleted, with its golden samples, clauses and corpus files, so there are 16 rules. The checker does not parse tables: CommonMark has none, so a table is read as a paragraph of pipes, and the other rules judge what they find in it, such as a bare URL or an image with no alternative text. No other rule text changed. Nothing had been released as version 2. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header (Markdown decision 013).
- **Version 4** (19 December 2026): approved by Jon. DIALECT-003 has one exception: a line that holds exactly `<!-- toc -->` or `<!-- tocstop -->`, at the start of the line, is not HTML. The markers were left out by oversight; the table-of-contents tool needs them. No other rule text changed. Nothing had been released as version 3. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header (Markdown decision 014).
- **Version 5** (19 December 2026): approved by Jon. YAML front matter is allowed (decision 015, which reverses the decision of 18 December that it stays a fault). No rule text changed. A file opens with front matter when its first line is exactly `---`, its second line has text and is not `---`, and a later line is exactly `---`. The parser reads those lines as blank lines, so no rule but FILE-001 to FILE-004 sees them, and every later line keeps its number. Nothing had been released as version 4. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
- **Version 6** (19 December 2026): approved by Jon. DIALECT-003 has two more exceptions: a line that holds exactly `<!-- rules:begin NAME -->` or `<!-- rules:end NAME -->`, at the first column, where NAME is capital letters and hyphens. They are the markers of a generated table of rules, and the standards generators need them (decision 016). No other rule text changed. Nothing had been released as version 5. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
- **Version 7** (21 December 2026): approved by Jon. New rule FILE-005: no two blank lines in a row, except inside the content of a fenced code block. Blank lines at the end of the file stay with FILE-004, and the lines of YAML front matter are not judged. This reverses the part of decision A9 that left blank lines alone: only a run of blank lines is judged, and blank lines around blocks still are not. There are 17 rules. Checker 0.1.0 was released with version 6, and checker 0.2.0 is released with this version (Markdown decision 017). The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
- **Version 8** (21 December 2026): approved by Jon. Two changes. BODY-004 also bans a bare email address in text: a name, an `@` and a domain with a dot, which GitHub turns into a link and CommonMark does not (the second half of markdownlint MD034; the URL half was already BODY-004). New rule BODY-005: every table has a blank line before and after it (markdownlint MD058). A table is found from the lines of a paragraph by the GitHub Flavored Markdown rule: a header row and a delimiter row with the same number of cells (Markdown decision 018, which reverses the part of decision 013 that said the checker never knows a table). The markers of a generated table of rules may stand directly against a table. There are 18 rules. Checker 0.2.0 was released with version 7, and checker 0.3.0 is released with this version. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
- **Version 9** (21 December 2026): approved by Jon. Two new rules for tables. BODY-006: every row of a table, the delimiter row included, follows one column style, compact, tight or aligned, the three styles of markdownlint MD060 with its default `any`; a table is judged by the style that has the fewest rows out of style, and a tie goes to compact, then tight, then aligned. BODY-007: every row has as many cells as the header row (markdownlint MD056). Jon chose the strict reading of MD060, in which a delimiter row of `|---|---|` fails a table written with spaces, so every table in the repository was written again (Markdown decision 019). There are 20 rules. Checker 0.4.0 is released with this version. The standard, `rules-approved.json` and the packaged `rules.json` carry the same header.
