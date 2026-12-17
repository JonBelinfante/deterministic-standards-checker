# Markdown standard: decisions to make

Status: **open, 17 December 2026.** Drawn from the researcher's [initial thoughts](markdown-standard-initial-thoughts.md) and the [draft rule families](markdown-standard-rule-families.md). Each choice has a recommendation and a short reason. Jon decides. Nothing here is decided except where it says "decided by Jon".

## A. Foundations

| # | Decision | Options | Recommendation |
|---|---|---|---|
| A1 | Baseline | CommonMark 0.31.2; an older CommonMark; GFM 0.29-gfm | **CommonMark 0.31.2, narrowed.** It is current, and cmark has a matching tag for an oracle [commonmark-versions] [cmark-tags]. Without HTML and emphasis rules, 0.29 to 0.31.2 give the same verdict [commonmark-changelog]. |
| A2 | The PRD | Amend it for a sixth flavour; or treat the dry run as outside it | **Amend it, as drafted in [markdown-prd-amendment-draft.md](markdown-prd-amendment-draft.md).** Section 8 names five binaries and section 14 has no Markdown part. The PRD is authoritative, so a flavour it does not name should not be built quietly, even as a dry run. |
| A3 | Interpreter | Python 3.12 or later | **Decided by Jon, 17 December 2026: Python 3.12.** |
| A4 | Kinds of file (F7) | One kind, no declaration, F7 recorded as not applicable; or a declaration line | **One kind.** Markdown has no comment syntax but HTML comments, which DIALECT-003 bans, so there is nowhere to declare a kind without breaking the dialect. The flavour record then needs no `profiles` scope key. |
| A5 | Unicode | No rule depends on Unicode categories or case folding; or a table pinned in the checker | **No dependence.** It keeps the verdict identical on Python 3.12 to 3.14, whose Unicode data differ [python-unicodedata-3.12] [python-unicodedata-3.14]. The costs are no emphasis rules and DIALECT-004 (B3). |
| A6 | Encoding and line endings (AC4) | UTF-8 and LF only; or accept what CommonMark accepts | **UTF-8 and LF only** (FILE-001, FILE-002), as every flavour does. CommonMark itself accepts CR and CR LF [commonmark-spec-0.31.2]. |
| A7 | A file that is not UTF-8, and a byte order mark | FILE-001 and the byte rules only; or FILE-001 only. A byte order mark removed before parsing; or kept as a character | **FILE-001 fails at 1:1, FILE-002 is still judged on the bytes, and every other rule is not applicable. A byte order mark is removed before parsing and reported by FILE-001 alone,** so a file with one is not also told it lacks a title (`U+FEFF` before `# Title` would otherwise make a paragraph). PRD section 11 says rules on raw text still run on a file that cannot be parsed. This follows Python LAY-001 and LAY-002. Markdown has no other way to fail parsing: every UTF-8 text is a CommonMark document. |
| A8 | The parser's oracle | cmark 0.31.2 and the spec examples, kept out of the repository; or mdformat; or none | **cmark 0.31.2, with the spec examples downloaded into a git-ignored folder** [cmark-readme] [commonmark-spec-licence]. The examples are CC BY-SA 4.0 and must not be committed. This is for the architect's design; it is listed so Jon sees it with the standard. |
| A9 | Layout | No formatter named, no blank-line or wrapping rules; or name mdformat and judge its layout | **No formatter, no layout rules in version 1.** Blank lines and wrapping change nothing a reader cannot see, and naming a third-party formatter adds a dependency to the house style [mdformat-readme]. |

## B. The dialect and the rules

| # | Decision | Options | Recommendation |
|---|---|---|---|
| B1 | GFM tables | Ban (DIALECT-005); or allow | **Ban.** They come from a second spec that stopped at 2019 [gfm-spec] and would need their own parser and oracle. The cost: most real documentation, this repository's included, fails. If allowed, DIALECT-005 is dropped and the parser must implement GFM tables. |
| B2 | Raw HTML, comments included | Ban all (DIALECT-003); or allow comments | **Ban all.** That also bans markdownlint's rule-switching comments, the Markdown form of an inline waiver (F5) [markdownlint-readme], and the HTML block conditions that changed between versions [commonmark-changelog]. |
| B3 | Reference links | Ban link reference definitions (DIALECT-004); allow them with labels in ASCII only, matched by ASCII case; or allow all | **Ban.** Matching labels needs the Unicode case fold (A5). The ASCII-only option is a second rule and a second matching algorithm for little gain. The cost: Google recommends reference links for long URLs [google-docguide-style], and badge rows use them. |
| B4 | Front matter (`---`, `key: value` lines, `---` at the top) | No rule: it fails DIALECT-001 and HEAD-001 as a thematic break and a setext heading; a rule of its own with a clear message; or allow it as a non-CommonMark block | **No rule in version 1.** Front matter is outside CommonMark [commonmark-spec-0.31.2]; a rule of its own would have to guess that a thematic break and a heading were meant as metadata. Revisit if the proxy test shows it common. The cost: the two findings do not say "front matter". |
| B5 | Ordered list numbering | No rule; consecutive from the first number; `1.` on every item | **No rule.** CommonMark reads only the first number, so both common styles render the same; Google prefers real numbers and mdformat writes `1.` throughout [google-docguide-style] [mdformat-style]. A rule would pick between two legitimate habits. |
| B6 | Bare URLs (BODY-004) | `http://` and `https://` only; also `www.` | **`http://` and `https://` only.** A scheme is a bright line; "a word starting `www.`" is a guess at intent. GFM links both [gfm-spec]. |
| B7 | Duplicate headings (HEAD-004) | Same level under the same parent; anywhere in the file | **Same level, same parent.** Across the file the rule flags every changelog that repeats "Added" and "Fixed" under each release, which is common and legitimate. |
| B8 | Which headings the HEAD rules count | Every heading, in document order, including those in block quotes and list items; top-level headings only | **Every heading.** It is the simplest definition and the one an outline shows; a heading inside a quote is rare. |
| B9 | Tabs and trailing white space in fenced code | Tabs allowed, trailing white space not (draft); both allowed; neither | **As drafted.** A tab in a Makefile or Go sample is content and can be required; trailing white space in a sample never carries meaning a reader can see. |
| B10 | Line length | No rule; a fixed number with exceptions | **No rule in version 1.** Google's 80 has exceptions for links, tables, headings and code [google-docguide-style], mdformat leaves wrapping alone [mdformat-style], and there is no configuration. |
| B11 | Family names and IDs | FILE, DIALECT, HEAD, BODY; or others | **As drafted.** They are the drafter's names and can change freely until approval. |

## C. How findings are reported

A rule text does not settle where a finding sits or how many findings a fault gives, and the agents that write samples and code must not guess. These are recorded in the standard's section "How findings are reported". The recommendations follow the Python flavour's golden samples where a precedent exists (`python/testdata/golden/PYT-LAY-002`, `PYT-LAY-004`).

| # | Decision | Options | Recommendation |
|---|---|---|---|
| C1 | Line numbers | Lines counted from 1, ended by LF only; or by any CommonMark line ending | **LF only.** A file with a CR fails FILE-002 in any case, and LF-only numbering is what an editor shows for a conforming file. |
| C2 | Column unit | Unicode code points of the decoded line, from 1; bytes; display width | **Code points, from 1.** A tab counts as one column, and a byte order mark is not counted. This is the Python precedent (`PYT-LAY-002` clauses c6 and c7) and needs no Unicode data. |
| C3 | Where a block finding sits | The first character of the block's own marker or text, after any container markers and indentation; or column 1 of the line | **The block's first character:** the first `#` of an ATX heading; the first character of a setext heading's first text line; the first backtick or tilde of a fence; the first character of an indented code block's first content line, after its indentation; the `<` of an HTML block; the `[` of a link reference definition; the first character of a table's header row; the marker of a list's first item. |
| C4 | Where an inline finding sits | The construct's first character | **Its first character:** the `<` of inline HTML; the `!` of an image; the first character of the scheme of a bare URL. |
| C5 | How many findings a fault gives | Once per fault; once per line; once per file; once per construct such as a list or table | **Once per fault, as the default:** each offending construct is one finding. The rules that differ are named below. |
| C6 | FILE-001 | Once per file, at 1:1 | **Once per file at 1:1,** whether the fault is a byte order mark or bytes that are not UTF-8. |
| C7 | FILE-002 | Once per file, at the first CR; or every line with a CR | **Once per file, at the first CR** (Python `PYT-LAY-002` clause c5). One finding is enough to say "convert the file". |
| C8 | FILE-003 | Once per line, at its first tab outside fenced content; or every tab | **Once per line, at the line's first tab** that is outside the content of a fenced code block. |
| C9 | FILE-004 | Per line, and once for the ending | **Once per line with trailing white space, at the first space or tab of the trailing run.** And once for the ending: a missing final newline at the last line, at the column after its last character; blank lines at the end once, at column 1 of the first of them. A file of blank lines only fails at 1:1. Both faults of a last line are reported (Python `PYT-LAY-004` clauses c6 to c12). |
| C10 | DIALECT-002, DIALECT-003, DIALECT-005 | Once per construct | **Once per code block, once per HTML block, once per inline HTML element (each tag or comment), once per table** at its header row. |
| C11 | HEAD-001 | Once per file | **Once per file, at the first block,** or at 1:1 when the file has no block. |
| C12 | HEAD-002 and HEAD-004 | At the later heading; at both | **At each later heading,** never the first: the first title, or the first of a name, is the one that stands. |
| C13 | BODY-002 | Once per list, at its first item's marker; or once per item | **Once per list, at the first item's marker.** In CommonMark every item of one list has the same marker, so one finding names the whole fault. |
| C14 | Order of findings | — | Not a choice for this standard: the shared verdict contract sorts findings by file, line, column and rule ID. |

## Not a decision, for Jon's information

- **Proxy candidates:** DIALECT-003, DIALECT-004, DIALECT-005, HEAD-001, HEAD-002, HEAD-004, BODY-001, BODY-004 and FILE-003. Until the proxy test has run, every rule is "not tested on real code".
- **This repository's documents would fail the draft:** they use tables and `<!-- toc -->` comments throughout. That is expected for a throwaway flavour and is evidence for B1 and B2.
