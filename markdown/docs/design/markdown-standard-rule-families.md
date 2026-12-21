# Markdown standard: draft rule families

Later changes: this is the record of version 1. The standard is now version 6 with 16 rules: DIALECT-005 was deleted (Markdown decision 013), and decisions 014 to 016 added exceptions to DIALECT-003. See [markdown-standard.md](../markdown-standard.md).

Status: **draft 2, 17 December 2026, approved by Jon as version 1 of the standard on the same day, with all 17 rules kept.** This is a dry run on a throwaway flavour, to prove the method of building a flavour with agents. What the proxy test changed, and why the other rules stand, is in [Proxy candidates](#proxy-candidates). Every choice below is decided in [markdown-standard-decisions.md](markdown-standard-decisions.md), and says which; Jon refused A10, so every `.md` file is in scope, and left A2 to sign-off. The candidates, in the shape of `rules.json` with `decidable` and `sources`, are in [markdown-standard-candidates.json](markdown-standard-candidates.json), kept as the draft record, and `rules_lint --draft` passes on them. The approved rows, without `decidable` and `sources`, are in [../rules-approved.json](../rules-approved.json). The standard is [../markdown-standard.md](../markdown-standard.md).

Sources are cited by their ID in [sources.json](sources.json); each saved copy is a summary in `sources/<id>.txt`. markdownlint codes (MD001 and so on) are cited as identifiers only; no rule text is copied.

## Ground rules for every rule

A rule is admitted only if all five of the constitution's tests hold. There are no waivers and no warning tier, so a rule with common legitimate exceptions is narrowed until it has none, or dropped.

1. **It cites a principle.**
2. **It says why,** in words a writer of documentation accepts.
3. **It says how to fix,** in a form that itself passes every rule here.
4. **It is decided from one file.** Its bytes, or the CommonMark block and inline tree of the narrowed dialect, settle it. Nothing is rendered, fetched or followed. No rule asks the interpreter for a Unicode category or a case fold (decision A5).
5. **An everyday file complies without contortion.**

**Dialect (decisions A1, B1 to B3).** The files judged are CommonMark 0.31.2 [commonmark-versions], narrowed: ATX headings only, backtick fences only, no raw HTML, no link reference definitions, no GitHub Flavored Markdown (GFM) tables. The checker's parser must still recognise every banned construct by CommonMark's own conditions [commonmark-spec-0.31.2], so that it judges the document a renderer shows. Emphasis is parsed only as far as it can hide or reveal a code span, link, image or autolink, and no rule judges it.

**Kinds of file (decision A4).** One kind. A Markdown file has no comment syntax but HTML comments, which DIALECT-003 bans, so there is nowhere to declare a kind. No rule carries `profiles`.

**Layout (decision A9).** No formatter is named. The standard judges no blank lines between blocks and no line length; it judges only what changes meaning or hides it.

**Stage.** The `stage` field says which part of the parse a rule needs, which is the order the rules can be built in: 1 the bytes and lines; 2 the block structure; 3 the outline (headings, lists, fences); 4 the inline content of paragraphs and headings. This is the drafter's reading of the field; the Python flavour uses it the same way (its LAY rules are stage 1, its tree rules stage 3).

## Summary

| # | Family | Code | Judges | Needs | Rules |
| --- | --- | --- | --- | --- | --- |
| 1 | File | FILE | Encoding, line endings, tabs, trailing white space, final newline | bytes; FILE-003 the block tree | 4 |
| 2 | Dialect | DIALECT | The constructs outside the narrowed dialect | block tree; DIALECT-003 the inline tree | 5 |
| 3 | Headings | HEAD | Title, levels, sibling names | block tree | 4 |
| 4 | Body | BODY | Fence languages, list markers, image text, bare URLs | block and inline tree | 4 |

17 rules in 4 families. About 15 was asked for; the two above that are DIALECT-004 and DIALECT-005, which the dialect needs and which are kept, because Jon took decisions B1 and B3 as recommended.

## 1. File (FILE)

| ID | Draft rule | Principles | Decision | Status |
| --- | --- | --- | --- | --- |
| FILE-001 | UTF-8, no byte order mark; a byte order mark is reported here only. A file that is not UTF-8 fails here; of the other rules only FILE-002 is judged on it. | P1, P4 | A6, A7 | kept |
| FILE-002 | LF only; no CR anywhere. | P1, P4 | A6 | kept |
| FILE-003 | No tab, except inside the content of a fenced code block. | P2, P4 | B9 | narrowed |
| FILE-004 | No trailing space or tab; exactly one final LF, no blank line before it; an empty file passes. | P2, P3 | — | kept |

- **FILE-001** follows Python LAY-001. The saved CommonMark summary defines line endings but says nothing of encoding, so the rule rests on the house precedent and decision A6, not on a source. Its `sources` entry cites the CommonMark summary only because a draft candidate must cite one; it does not support the encoding requirement (raised in the report). A byte order mark is removed before parsing and reported by this rule alone; otherwise `U+FEFF` before `# Title` would make a paragraph, and every such file would also fail HEAD-001. Unlike Python's STRUCT-001, a file that is not UTF-8 is not "given no other findings": PRD section 11 says rules on raw text still run, and FILE-002 is one (decision A7).
- **FILE-002.** CommonMark accepts LF, CR and CR LF [commonmark-spec-0.31.2]; the house rule is LF only, as in every flavour.
- **FILE-003, narrowed.** As first drafted ("no tab", markdownlint MD010 [markdownlint-rules]) it would flag a fenced Makefile, where tabs are required, and fenced Go source, which `gofmt` indents with tabs; one of the proxy repositories, fzf, is a Go project. Inside a fence a tab is content, not structure, so it is allowed there. Outside a fence CommonMark treats a tab as spaces to a tab stop of four where it decides structure [commonmark-spec-0.31.2], which is the hidden meaning the rule exists to prevent.
- **FILE-004** combines markdownlint MD009 and MD047 [markdownlint-rules], Google's "no trailing whitespace" [google-docguide-style] and mdformat's single final newline and backslash hard breaks [mdformat-style]. It is not narrowed for fenced code: trailing white space in a code sample is invisible and carries no meaning a reader can rely on. The two-space hard break is banned on purpose; its fix is the backslash, which CommonMark and mdformat both accept.

## 2. Dialect (DIALECT)

| ID | Draft rule | Principles | Decision | Status |
| --- | --- | --- | --- | --- |
| DIALECT-001 | ATX headings only; no setext heading. | P4, P5 | B4 | kept |
| DIALECT-002 | Backtick fences only; no indented code block (four or more spaces beyond its container's indentation, never interrupting a paragraph, as CommonMark defines it) and no tilde fence. | P2, P4 | — | narrowed |
| DIALECT-003 | No raw HTML, comments included; autolinks and entities are not HTML. | P2, P5 | B2 | kept |
| DIALECT-004 | No link reference definitions, so no reference links or images. | P3, P6 | B3, A5 | kept |
| DIALECT-005 | No GFM table. | P2, P4 | B1 | kept |

- **DIALECT-001.** Google and mdformat write ATX only [google-docguide-style] [mdformat-style]; markdownlint MD003 asks for one style [markdownlint-rules]. A file that opens with YAML front matter (`---`, then `key: value` lines, then `---`) parses as a thematic break followed by a setext level-2 heading, so it fails here, with a message that does not name front matter. Jon took decision B4 as recommended: no rule of its own. Every `.md` file is in scope (A10, refused), so an issue template with front matter fails here and in HEAD-001 until it is edited.
- **DIALECT-002, narrowed in its wording.** A rule worded on line shape ("no line indented four spaces") would flag every list nested at four spaces, as Google writes them [google-docguide-style], and every lazy continuation of a paragraph. The rule therefore names the CommonMark node: four or more spaces of indentation, and it cannot interrupt a paragraph [commonmark-spec-0.31.2]. That the four spaces are counted from the list item's content column, not from the margin, is CommonMark's rule for list items, but the saved summary does not say it (raised in the report). Code indented four spaces beyond a list item's content is an indented code block and fails. The two bans share one fix, so they are one rule (markdownlint MD046 and MD048 [markdownlint-rules]).
- **DIALECT-003.** Google prefers Markdown to HTML [google-docguide-style]; markdownlint has MD033 [markdownlint-rules]. markdownlint's control comments (`markdownlint-disable` and the rest) switch rules off from inside the file [markdownlint-readme], which is the Markdown form of an inline waiver (PRD F5); banning comments bans them. The HTML block start conditions are where CommonMark changed between 0.29 and 0.31.2 [commonmark-changelog], so a dialect without HTML judges the same under any of them. The text says outright that `<https://…>` is an autolink, not HTML, because that is BODY-004's fix. Stage 4, because inline HTML needs the inline parse.
- **DIALECT-004, the cost of decision A5.** Which `[x]` is a link depends on a definition anywhere in the file, matched after "the Unicode case fold" [commonmark-spec-0.31.2], and the interpreter's case-fold data changes between Python 3.12 and 3.14 [python-unicodedata-3.12] [python-unicodedata-3.14]. Judging no reference rule is not enough: without the definitions the inline parse cannot know which brackets are links. Banning the definitions, a block-level construct, makes every bracket that is not an inline link plain text. Google recommends reference links for long URLs [google-docguide-style], so this goes against one source; decision B3.
- **DIALECT-005.** GFM tables are an extension of a spec that stopped at CommonMark 0.29 [gfm-spec]. Without this rule a table passes as a CommonMark paragraph of pipes while GitHub renders it as a table: the checker would judge one document and the reader see another. The exact delimiter-row condition (cells of `-` with optional `:`, as many as the header row) is GFM's; the saved GFM summary names the header and delimiter rows but not the cell-count condition (raised in the report). The text asks for at least one `|` in the delimiter row, so that a setext underline (`Install` over `---`, one "cell" under a one-cell line) is judged by DIALECT-001 and not here as well. Whether GFM itself makes a table from a delimiter row with no `|` is not in the saved summary; if it does, such a table passes DIALECT-005 and fails DIALECT-001 instead. Decision B1.

## 3. Headings (HEAD)

| ID | Draft rule | Principles | Decision | Status |
| --- | --- | --- | --- | --- |
| HEAD-001 | The first block is a level-1 heading; an empty file fails. | P3 | B8 | kept |
| HEAD-002 | At most one level-1 heading. | P3, P4 | B8 | kept |
| HEAD-003 | Each heading after the first is at most one level deeper than the one before. | P3 | B8 | kept |
| HEAD-004 | No two headings of the same level under the same parent have the same text, compared exactly. | P3 | B7, B8 | narrowed |
| — | No trailing punctuation in a heading (MD026). | P4 | — | dropped |
| — | ATX spacing and closing `#`s (MD018 to MD021, MD023). | P4 | — | dropped |

- **HEAD-001 and HEAD-002** split Google's "one level-1 heading as the title" [google-docguide-style] and markdownlint MD025 and MD041 [markdownlint-rules] into two rules, one fault each: the title is missing or late, and a second title. HEAD rules count headings of both forms, so a file that opens with a setext title fails DIALECT-001 only, not HEAD-001 as well.
- **HEAD-003** is markdownlint MD001 [markdownlint-rules]. The first heading is left to HEAD-001, so a file that opens with `##` gets one finding, not two.
- **HEAD-004, narrowed.** Google asks for unique headings because anchors come from their text [google-docguide-style]; markdownlint MD024 [markdownlint-rules]. Across a whole file the rule would flag every changelog in the "Added / Fixed under each version" shape, which is common and legitimate. Narrowed to siblings: same level, same parent. The text is compared exactly as written, with no case folding or Unicode normalisation (decision A5), so `Install` and `install` differ.
- **Dropped: trailing punctuation.** FAQ headings end in `?`, so the rule needs a narrowed list of characters, and what is left (`.`, `,`, `;`, `:`) is taste with little to say for itself. It fails the constitution's second test.
- **Dropped: ATX spacing.** `#Title` without a space is not a heading in CommonMark at all, so a rule cannot see it as one without guessing; closing `#`s and one to three spaces of indent change nothing a reader sees. Low value for a dry run.

## 4. Body (BODY)

| ID | Draft rule | Principles | Decision | Status |
| --- | --- | --- | --- | --- |
| BODY-001 | Every fenced code block names its language. | P2 | — | kept |
| BODY-002 | Every bullet list uses `-`. | P4 | — | kept |
| BODY-003 | Every image has non-empty alternative text. | P3 | — | kept |
| BODY-004 | No bare `http://` or `https://` URL in text. | P2, P4 | B6 | kept |
| — | Ordered lists numbered one way (MD029). | P2, P4 | B5 | dropped |
| — | No empty links (MD042). | P1 | — | dropped |
| — | Descriptive link text, not "here" (MD059). | P3 | — | dropped |
| — | Line length (MD013). | P3 | B10 | dropped |
| — | Blank lines around headings, fences and lists (MD022, MD031, MD032). | P3 | A9 | dropped |
| — | Emphasis and strong style (MD049, MD050), link fragments (MD051), proper names (MD044). | — | A5 | dropped |

- **BODY-001.** Google: fenced code with a declared language [google-docguide-style]; markdownlint MD040 [markdownlint-rules]. The info string's first word names it [commonmark-spec-0.31.2]. No closed list of languages: that would need a list the checker cannot justify. Plain output is named `text`, which is the fix and passes.
- **BODY-002.** mdformat writes `-` [mdformat-style]; markdownlint MD004 [markdownlint-rules]. The fix warns that two neighbouring lists that differ only in marker merge when both use `-`: in CommonMark, a change of marker is what separates them.
- **BODY-003.** Google: images always with descriptive alternative text [google-docguide-style]; markdownlint MD045 [markdownlint-rules]. Only emptiness is judged; whether the text describes the image is intent.
- **BODY-004.** markdownlint MD034 [markdownlint-rules]; GFM's extended autolinks make a bare URL a link on GitHub and plain text under CommonMark [gfm-spec]; Google prefers descriptive link text to a bare URL [google-docguide-style]. `www.` without a scheme is also an extended autolink in GFM but is not judged, because "a word starting `www.`" is a guess at intent (decision B6). Letter case of the scheme is ASCII only, so no Unicode data is needed.
- **Dropped: ordered numbering.** CommonMark uses only the first number of an ordered list; Google prefers real numbers, mdformat writes `1.` on every item by default [google-docguide-style] [mdformat-style]. Both are honest about what renders. A rule would choose between two common legitimate styles. Jon took decision B5 as recommended: no rule.
- **Dropped: empty links.** `[text]()` is rare and a renderer shows it plainly; not worth a rule in a dry run.
- **Dropped: descriptive link text.** It needs a word list ("here", "link", "click here"), which is a heuristic, not a bright line (the reason the Python standard has no imperative-mood check: decision E2 in `python/docs/design/python-standard-decisions.md`).
- **Dropped: line length.** Google's limit has exceptions for links, tables, headings and code [google-docguide-style], and mdformat leaves wrapping alone [mdformat-style]; there is no configuration to tune a threshold. Decision B10.
- **Dropped: blank lines around blocks.** They change nothing CommonMark renders, except where they are needed to end a paragraph, which the reader already sees. Layout without meaning is left alone (A9).
- **Dropped for Unicode or cross-file reasons:** emphasis style needs the flanking rules, which depend on Unicode categories [commonmark-spec-0.31.2]; link fragments depend on how a renderer makes anchors, and on other files; proper names need a list.

## Proxy candidates

The rules most likely to flag acceptable documentation were tried on the proxy set (70 files from fzf, httpx and starlette) on 17 December 2026; the [report](markdown-standard-proxy-test.md) has the method and evidence. "Read" is the number of hits read, and how many of them were acceptable text, where the fix loses something the writer needs. No hit read was a misfire.

| Rule | What might be acceptable and still flagged | Hits, read, acceptable | Outcome in draft 2, and why |
| --- | --- | --- | --- |
| DIALECT-003 | Centred logos, badges and `<details>` blocks in READMEs; `<!-- toc -->` markers | 176, 20, 8 | **Kept by Jon's decision (B2, B12); fix extended.** The acceptable hits are centred logos and badges, `<kbd>` and table-of-contents markers: things the dialect cannot say, not misjudgements. No narrowing removes all three kinds (B2). The fix now says what to write for each. |
| DIALECT-004 | Badge rows and long URLs written as reference links | 46, 20, 0 | **Kept.** Every definition read writes inline with no loss. |
| DIALECT-005 | Option and compatibility tables in documentation | 15, 15, 6 | **Kept by Jon's decision (B1, B12); fix extended.** All 15 are real tables. The 6 acceptable ones have three or four columns, and a wide table renders two ways just as a narrow one does, so no narrowing keeps the reason (B1). The fix now says what to write for three or more columns. |
| HEAD-001 | `LICENSE.md`, issue and pull-request templates, and files with front matter | 42, 20, 1 | **Kept by Jon's decision (B12, B13), with no exception; fix extended.** The one acceptable hit is an issue template, and the `LICENSE.md` files read outside the sample are copied legal text. Draft 2 kept the rule only if A10 put them out of scope; Jon refused A10 and kept the rule, so they are in scope and fail until edited. Narrowing for pages titled by mkdocs navigation would also pass READMEs with no title (B13). The fix now says to put the title above any logo or badges, a case met in two files. |
| HEAD-002 | Changelogs that give each release a level-1 heading | 2, 2, 2 | **Kept by Jon's decision (B12, B13), with no exception.** Both hits are pull-request templates. Draft 2 would have dropped the rule under the Python bar if A10 were refused; Jon refused A10 and kept the rule, so such templates are in scope and fail until edited. |
| HEAD-004 | Sibling headings repeated on purpose, after the narrowing to siblings | 0 | **Kept.** The narrowing held: changelogs that repeat `### Added` under each release were not flagged. |
| BODY-001 | Fences of shell sessions or output with no language | 13, 13, 0 | **Kept.** Every hit takes `sh`, `python` or `text` with no loss. |
| BODY-004 | URLs written as examples in running text | 47, 20, 0 | **Kept.** 4 of the 47 are the text of an HTML link, a second finding on a file that fails DIALECT-003 (C15). |
| FILE-003 | Tabs outside fences, to confirm the narrowing holds | 0 | **Kept, not tested.** No tab inside or outside a fence in the proxy set. |

Nothing was dropped or narrowed on this evidence, because no rule misjudged the text it read: every acceptable hit was either a cost of the dialect that B1 and B2 already state, or a template or a licence. Under the Python flavour's bar (Python decision A5) DIALECT-003, DIALECT-005, HEAD-001 and HEAD-002 would not pass. Jon decided on 17 December 2026 that the bar does not apply to them (B12), and refused A10, so templates and licences are in scope and their hits stand as findings.

## Not tested on real code

- **FILE-003:** not exercised by the proxy set, so neither the rule nor its narrowing for fenced code is tested.
- **FILE-001, FILE-002, FILE-004, DIALECT-001, DIALECT-002, HEAD-003, BODY-002, BODY-003:** not proxy candidates, and not tried.
- **Tried with a gap:** HEAD-002 did not meet a changelog with a level-1 heading for each release; HEAD-004 was not shown to catch a real pair of sibling sections with one name; BODY-001 may not have seen fences inside mkdocs admonitions.
