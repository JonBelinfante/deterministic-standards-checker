# The Markdown standards checker

Version 0.3.0 is the latest release (21 December 2026). The standard is version 9 on the branch `feature/markdown-table-style`, with BODY-006 and BODY-007 for tables (Markdown decision 019), not yet released. Earlier: 0.2.0 (standard version 7, FILE-005) the same day, and 0.1.0 (standard version 6) on 19 December 2026.

The checker judges whether a Markdown file (`.md`) is written to the Markdown standard in [docs/markdown-standard.md](docs/markdown-standard.md). It never runs or renders the file. It has 20 rules in four families, each with the prefix `MKD-`: HEAD (headings), BODY (body text), FILE (the file as a whole) and DIALECT (constructs that read differently in different Markdown dialects). It reads the file with its own CommonMark 0.31.2 parser ([decision 001](docs/decisions/001-own-commonmark-parser.md)). It needs Python 3.12 or later and uses only the standard library.

The rules live in the checker. There is no configuration, no rule switch and no inline waiver.

## Run it

From this folder:

```bash
python3.12 -B -m markdowncheck check --root testdata/comfort FILE.md
```

A file that conforms prints "conforms to the Markdown standard, version N". A file that does not prints one entry per finding, with the line and column, the rule, the principle and the reason.

## The single file

`make py-build` writes `dist/markdowncheck.pyz` and `dist/markdowncheck.pyz.sha256`. The build is reproducible: the same source gives the same bytes. `make release-check` builds it twice, compares the bytes and runs the file alone on the reference files.

## The Claude plugin

`make plugin-build` writes `dist/plugin/`, a marketplace that holds the plugin `markdown-standard` with the checker built in. It has two skills (`markdown-standard` and `markdown-check`), a wrapper that verifies the checker's checksum before it runs, an optional hook that is switched on by `MARKDOWNCHECK_HOOK=1`, and a fixer, `bin/fix.py`, that fixes the findings with one right answer (line endings, trailing white space, bullets, unnamed fences, bare URLs, one-line setext headings) and lists the rest. `make plugin-install` installs it into Claude Code; that was done and checked on 19 December 2026.

## Tests

Run the whole suite with `make py-test`. Other targets: `make py-branch` (line and branch coverage), `make py-complexity` (no function over complexity 8), `make py-run` (the comfort files), `make py-corpus` (the corpus record) and `make py-reference` (the parser against cmark, which needs cmark installed).

## Releasing

See [docs/releasing.md](docs/releasing.md). A release is made only when Jon Belinfante asks.

## Where things are

| Where | What |
| --- | --- |
| [docs/markdown-standard.md](docs/markdown-standard.md) | The standard: the rules, their reasons and how findings are reported. |
| [docs/decisions/](docs/decisions/) | The decisions taken. |
| [docs/design/](docs/design/) | The design, the test strategy and the delivery plan. |
| [CHANGELOG.md](CHANGELOG.md) | What changed in each version. |
