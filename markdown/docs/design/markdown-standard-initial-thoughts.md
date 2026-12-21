# Markdown standard: initial thoughts

Status: notes only, 17 December 2026. This is a dry run on a throwaway flavour, to prove the method of building a flavour with agents. Nothing here is decided, and no code is written. The decisions in the last section are Jon's. Each claim cites a saved source by its ID, in `markdown/docs/design/sources/<id>.txt`. The sources are saved but **not yet registered** (see "Raised" in the researcher's report): `sources-to-register.json` lists them.

## Why Markdown fits, and on what terms

- **No parser in the standard library.** Python's markup modules cover HTML and XML only [python-markup-modules]. The checker must write its own parser, as Compose wrote its own YAML parser.
- **The grammar splits cleanly.** CommonMark parses in two phases: the block structure first, read line by line against the open blocks, then the inline structure of paragraphs and headings [commonmark-spec-0.31.2]. The block phase is a small state machine. The inline phase is the hard part: emphasis depends on delimiter runs and Unicode character classes, and links on reference definitions found anywhere in the file [commonmark-spec-0.31.2].
- **A narrow dialect makes it tractable.** As Compose bans anchors and the Dockerfile standard allows only simple shell (PRD section 14), the Markdown standard can allow only the subset its parser fully handles, and fail everything else under a named rule. The subset the style guides already prefer is small: ATX headings only, fenced code only [google-docguide-style] [mdformat-style], and no raw HTML [google-docguide-style].
- **Nothing to run.** Markdown has no execution. The only hazard is the HTML it can carry, and the checker never renders.
- **AC14 does not apply.** The checker is Python, not Markdown.

## Versions and the baseline

- The current CommonMark spec is 0.31.2 (28 January 2024); before it, 0.30 (2021) and 0.29 (2019). There is no 1.0 [commonmark-versions].
- From 0.29 to 0.31.2, the changes that alter what a document means are in three places: HTML block start conditions (`textarea`, `search`, `source`), inline HTML comments, and the Unicode punctuation that decides emphasis (symbols added in 0.31) [commonmark-changelog]. A dialect that bans raw HTML and judges no emphasis would give the same verdict under any of them.
- The GitHub Flavored Markdown (GFM) spec is 0.29-gfm (6 April 2019). It adds tables, task list items, strikethrough, extended autolinks and filtered HTML to CommonMark [gfm-spec]. It has not followed CommonMark's later versions.
- **Unicode drift is the real version risk.** Emphasis flanking uses the Unicode P and S categories, and link labels are matched after Unicode case folding [commonmark-spec-0.31.2]. Python's `unicodedata` follows Unicode 13.0.0 on 3.9 [python-unicodedata-3.9], 15.0.0 on 3.12 [python-unicodedata-3.12] and 16.0.0 on 3.14 [python-unicodedata-3.14]. A rule that asks the interpreter for a category or a case fold could therefore give different verdicts on different interpreters, which PRD section 10 forbids.

## The independent oracle for the parser

1. **cmark, pinned.** cmark is the C reference implementation of CommonMark, BSD-2-Clause, with no dependencies, and it says it passes every conformance test. It can print its syntax tree as XML [cmark-readme]. Its tag 0.31.2 is commit `eec0eeba6d31189fd828314576494566d539b1e3` [cmark-tags], released on 14 February 2026 [cmark-release]. It would play the part shfmt plays for Bash: a development tool, never part of the checker. The test is: for every input, **either the checker refuses it under a dialect rule, or the checker's tree matches cmark's tree**. The inputs are the golden samples, the corpus and the proxy real files.
   - **Compared over a projection, not the whole tree.** The checker builds no emphasis (decision 5), so the comparison is over the block tree plus the inline kinds the checker builds (code spans, links, images, autolinks). cmark's emphasis and strong-emphasis nodes are flattened into their text before comparing. Compare trees, not HTML, so the comparison sees structure.
2. **The spec's own examples.** The spec carries over 500 examples, and its runner can dump them as JSON or run a program against them [commonmark-spec-readme]. Running the checker's parser over all of them, under the same "refuse or match the projection" test, is the strongest check that a dialect rule recognises a banned construct by CommonMark's own conditions. The spec text and therefore its examples are CC BY-SA 4.0; only the runner is BSD-style [commonmark-spec-licence]. The spec's tag 0.31.2 is commit `9103e341a973013013bb1a80e13567007c5cef6f` [commonmark-spec-tags].
3. **mdformat, optionally.** mdformat is an MIT-licensed, CommonMark-compliant formatter with a `--check` mode [mdformat-readme] [mdformat-licence]. It could cross-check layout rules, as black does for Python, but it is a third-party package, so it is the weakest of the three.

Recommendation: cmark at 0.31.2 as the oracle, with the spec examples as its input set, kept out of the repository (decision 8 below).

## Where the rules come from

| Source | What it gives us |
| --- | --- |
| CommonMark 0.31.2 [commonmark-spec-0.31.2] | The grammar, and so the exact conditions for every construct the dialect bans. |
| Google's Markdown style guide [google-docguide-style] | ATX headings, one title heading, unique headings, fenced code with a language, no trailing whitespace, line length 80 with exceptions, descriptive link text, alt text, little HTML. Licence unclear [google-styleguide-licence]. |
| markdownlint [markdownlint-rules] [markdownlint-readme] | The widest catalogue: 53 rules, MD001 to MD060, MIT [markdownlint-licence], parsed with micromark. Codes are cited below; no rule text is copied. |
| mdformat's style [mdformat-style] | What a formatter makes uniform: ATX only, `-` bullets, fenced only, one final newline, backslash hard breaks. |
| GFM [gfm-spec] | Only if tables are allowed (decision 2). |

## Candidate families

About 15 to 20 topics in four families, for the drafter to cut to about fifteen rules. Topics only; the drafter writes the rules.

1. **Input and dialect** (P2, P4, P5). UTF-8 with LF line endings; exactly one final newline (MD047, [mdformat-style]); no tabs (MD010); no trailing whitespace (MD009, [google-docguide-style]); no raw HTML, which also bans markdownlint's rule-switching comments, the Markdown form of an inline waiver (F5) [markdownlint-readme]; no setext headings and no indented code blocks (MD003, MD046, [google-docguide-style], [mdformat-style]).
2. **Headings** (P3, P4). One level-1 heading, first in the file (MD025, MD041, [google-docguide-style]); levels rise one at a time (MD001); no two headings with the same text (MD024, because anchors come from heading text [google-docguide-style]); a blank line before and after (MD022); no trailing punctuation (MD026).
3. **Code blocks** (P2, P4). Backtick fences only (MD048); every fence names a language (MD040, [google-docguide-style]); a blank line before and after (MD031).
4. **Lists, links and images** (P3, P4). One bullet marker, `-` (MD004, [mdformat-style]); one numbering scheme for ordered lists (MD029; Google prefers real numbers [google-docguide-style], mdformat numbers every item 1 by default [mdformat-style]; see the readings); alt text on every image (MD045, [google-docguide-style]); no bare URLs and no empty links (MD034, MD042).

Left out on purpose: link fragments (MD051), because anchor generation differs between renderers; reference links (MD052, MD053), because label matching needs Unicode case folding; proper names (MD044), which needs a list; line length (MD013), see decision 9; tables (MD055 to MD060), see decision 2.

## Risks

- **A narrow parser that misreads.** The parser must recognise each banned construct by CommonMark's own conditions, or it judges a different document from the one a renderer shows. For example, an indented code block cannot interrupt a paragraph [commonmark-spec-0.31.2], so a line indented four spaces after a paragraph line is not code. The oracle above is the defence.
- **Inline parsing.** Emphasis is the costliest part of the grammar and the one that depends on Unicode [commonmark-spec-0.31.2]. Judging no emphasis rule keeps the inline parser to code spans, links, images and autolinks. The parser must still know where emphasis cannot hide a link or a code span; the projection comparison above tests exactly that.
- **Unicode drift** across interpreters (above).
- **Real files will mostly fail the dialect.** The proposed repositories document projects whose sites are built from Markdown [repo-httpx] [repo-mkdocs]. They may use extensions that the dialect bans (tables, HTML, site-generator syntax). The proxy run will show how many files fail only on dialect; that count is the measure of whether rule 5 of the constitution ("comply without contortion") holds.
- **This repository's own documents would fail.** They use tables throughout and HTML comments to mark the table of contents (for example `docs/agents/README.md`, lines 3 and 21). That is acceptable for a throwaway flavour, and it is evidence for decision 2.
- **Front matter** is not a CommonMark block [commonmark-spec-0.31.2]; a file that opens with YAML front matter would fail under a dialect rule.
- **Licences.** The spec examples are CC BY-SA 4.0 [commonmark-spec-licence]; the Google guide's licence is unclear [google-styleguide-licence].

## Real files

Five repositories, as Jon asked, in `real-files.json` with empty `files`. The two `encode` projects share an organisation and a documentation style, so both are in the proxy set; splitting them would leak the proxy set into the held-back set.

| Repository | Licence | Commit | Markdown | Set |
| --- | --- | --- | --- | --- |
| encode/httpx | BSD-3-Clause | `e347fb5e` | `docs/`, 13 files at the top and `docs/advanced/` [repo-httpx] | proxy |
| encode/starlette | BSD-3-Clause | `2cbdcfb5` | `docs/`, 24 files [repo-starlette] | proxy |
| junegunn/fzf | MIT | `22bf713b` | 7 files at the top [repo-fzf] | proxy |
| cli/cli | MIT | `2f28d66f` | `docs/`, 24 files [repo-gh-cli] | held-back |
| mkdocs/mkdocs | BSD-2-Clause | `28625367` | `docs/` and three subfolders [repo-mkdocs] | held-back |

mkdocs has had no commit since 20 October 2025 [repo-mkdocs]; that does not matter for pinned files. ripgrep was considered and dropped: GitHub reports it as Unlicense, which is not in the agreed MIT, Apache 2.0 or BSD set. pipx was dropped because its documentation is reStructuredText.

## Decisions for Jon

1. **Baseline.** Recommendation: CommonMark 0.31.2, the current version, which has a matching cmark tag for the oracle [commonmark-versions] [cmark-tags].
2. **GFM tables.** Recommendation: out of version 1. They bring a second spec that stopped at 2019 [gfm-spec] and need their own oracle. The cost is that most real documentation, this repository's included, fails.
3. **Raw HTML, including comments.** Recommendation: ban all of it. That bans markdownlint's waiver comments (F5) [markdownlint-readme] and avoids the HTML block rules that changed between versions [commonmark-changelog].
4. **Interpreter.** Recommendation: Python 3.12 or later, because the scaffolder copies the Python flavour by default (`tools/agent_tools/README.md`, `new_flavour`). With decision 5, the verdict does not depend on the interpreter's Unicode data.
5. **Unicode.** Recommendation: no rule may depend on `unicodedata` or case folding; judge no emphasis and no reference labels. The alternative, a table pinned in the checker from one named Unicode version, is more work for a dry run.
6. **Profiles (F7).** Markdown has no comment syntax except HTML comments, which decision 3 bans. Recommendation: one kind of file, no declaration, and F7 recorded as not applicable.
7. **Line endings and encoding (AC4).** Recommendation: UTF-8 and LF only, anything else failing under its own rule, as the other flavours do. CommonMark itself accepts CR and CRLF [commonmark-spec-0.31.2].
8. **The spec examples.** Recommendation: do not commit them (CC BY-SA 4.0 in an Apache 2.0 repository) [commonmark-spec-licence]; download them at the pinned tag into a git-ignored folder, as the real files are, for a development-only oracle run.
9. **Line length.** Recommendation: no line-length rule in version 1. Google's limit has exceptions for links, tables, headings and code [google-docguide-style], mdformat leaves wrapping alone by default [mdformat-style], and the other flavours have no configuration to tune a threshold.
