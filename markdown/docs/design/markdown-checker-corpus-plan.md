# Markdown checker: corpus plan

<!-- toc -->

- [1. Purpose](#1-purpose)
- [2. Sets and sizes](#2-sets-and-sizes)
- [3. The intent file and the record](#3-the-intent-file-and-the-record)
- [4. How the files are written](#4-how-the-files-are-written)
- [5. The files, by name](#5-the-files-by-name)
- [6. Real public files](#6-real-public-files)
- [7. Order of work](#7-order-of-work)
- [8. Open points](#8-open-points)
- [References](#references)

<!-- tocstop -->

Version 0.1, 17 December 2026. **A proposal for Jon, not agreed.** No corpus file exists yet. `CLAUDE.md` says whole files are written only when Jon asks for them: agreeing this plan, as a separate question from the design, is that request. Owner and approver: Jon Belinfante.

The corpus is written from the [standard](../markdown-standard.md) alone, by the corpus author, before the checker exists (guide, phase K). It follows the Python corpus plan, scaled to a 17-rule dry run.

## 1. Purpose

1. Show that the standard can be met, by whole files that pass every rule.
2. Show that each rule fires, by a file that breaks it.
3. Guard against a rule that fires too often, by files that look like a fault and are not.

## 2. Sets and sizes

| Set | Folder | Count | Must |
|---|---|---|---|
| Comfort reference files | `markdown/testdata/comfort/` | 2 | Pass every rule (AC13). The first is the standard's "What good looks like" example, word for word. |
| Good | `markdown/corpus/good/` | 4 | Pass every rule: a tool's README, a user guide, a changelog and an issue template written to the standard (templates are in scope, A10). |
| Near-miss | `markdown/corpus/near-miss/` | 13 | Pass every rule. Each looks like a fault of one rule and is not. |
| Failures | `markdown/corpus/failures/` | 18 | Break the rule the intent names: one for each rule, and two for FILE-001 (a byte order mark, and bytes that are not UTF-8). |
| Poor | `markdown/corpus/poor/` | 2 | Fail, with every rule the intent lists. Untidy documents with several faults. |
| Legacy | `markdown/corpus/legacy/` | 2 | Fail, with every rule the intent lists. Older habits: setext headings, indented code, `*` bullets, reference links, HTML and GFM tables. |

39 corpus files and 2 comfort files.

**Only these files end in `.md`** under `corpus/` and `testdata/comfort/`. There is no `README.md` or `manifest.md` in either: `corpus_lint` and the tests treat every `.md` file there as a sample. What this plan says about the corpus stays in this document.

## 3. The intent file and the record

`markdown/corpus/intent.json` is written by the corpus author and never generated (Jon, 16 December 2026):

```json
{
  "files": [
    {"path": "good/tool-readme.md", "set": "good",
     "purpose": "The README of a small command-line tool."},
    {"path": "near-miss/fence_named_text.md", "set": "near-miss",
     "rule": "MKD-BODY-001", "purpose": "Output in a fence named text."},
    {"path": "failures/body_004_bare_url.md", "set": "failures",
     "rule": "MKD-BODY-004", "breaks": ["MKD-BODY-004"],
     "purpose": "One bare https URL in a paragraph."},
    {"path": "poor/untidy-notes.md", "set": "poor",
     "breaks": ["MKD-BODY-002", "MKD-DIALECT-003", "MKD-HEAD-003"],
     "purpose": "Notes written in a hurry."}
  ]
}
```

- `path` is relative to `corpus/`; `set` is one of the five; `rule` names the rule a failing file breaks or a near-miss guards, as `corpus_lint` requires; `breaks` lists every rule a failing, poor or legacy file is meant to break; `purpose` is one line.
- A failing file should break only its own rule. Where a fault cannot be shown alone, `breaks` lists the others, as Jon accepted for Python on 2 December 2026.
- `tools/make_corpus.py` (delivery plan, A-2) runs the checker and writes `corpus/expected.json`, the record of what each file gives. `tests/test_corpus.py` fails if the record differs from the tool's output, if a good, near-miss or comfort file has a finding, or if a failing, poor or legacy file does not break exactly the rules in its `breaks`.
- `corpus_lint markdown` checks the form before the checker exists: every file listed once, the sets, every rule named, and a failing file for every rule.

## 4. How the files are written

- **By hand, one at a time, from the standard alone.** The corpus author reads the standard, this plan and the corpus and comfort folders, and nothing else.
- **Every file but the HEAD-001 failure opens with a level-1 heading,** so HEAD-001 does not fire on every file. Every file ends with exactly one LF, uses `-` bullets, names each fence's language and writes URLs as links or autolinks, unless that is the fault it shows.
- **Original and short,** 10 to 60 lines, so the licence is ours. Nothing is copied from the real files of the proxy test or the held-back set.
- **Bytes that text cannot hold** (Markdown decision 011). The two FILE-001 failures and the FILE-002 failure are listed in `corpus/bytes.json`, path to hexadecimal, and written by `make py-bytes`. The tab of the FILE-003 failure and the trailing spaces of the FILE-004 failure are written as text; the corpus test shows whether they survived.
- **Git keeps the bytes.** `markdown/.gitattributes` marks `corpus/**` and `testdata/**` as `-text`.
- **Hostile inputs are not corpus files.** A null byte, deep nesting and very large files are made by the tests (`test_encoding`, `test_limits`).

## 5. The files, by name

Near-misses, each with the rule it guards:

| File | Guards | Why it passes |
|---|---|---|
| `tab_in_fenced_code.md` | FILE-003 | A Makefile in a `make` fence, with its tabs |
| `backslash_line_break.md` | FILE-004 | A hard line break written as a backslash |
| `thematic_break_after_blank_line.md` | DIALECT-001 | `---` after a blank line is a thematic break, not a setext underline |
| `list_item_continuation.md` | DIALECT-002 | A second paragraph of a list item, indented under its marker |
| `autolink_and_entity.md` | DIALECT-003 | `<https://example.com>`, `&amp;` and `a < b` are not HTML |
| `bracketed_text_not_definition.md` | DIALECT-004 | `[note]` at the start of a line with no colon after it |
| `pipes_without_delimiter_row.md` | DIALECT-005 | Pipes in a paragraph, and a row of dashes with fewer cells than the line before |
| `heading_levels_going_up.md` | HEAD-003 | `####` followed by `##` skips no level going down |
| `changelog_repeated_subsections.md` | HEAD-004 | `### Added` under each of two releases has a different parent |
| `hash_comment_in_code.md` | HEAD-002 | `# comment` inside a `bash` fence is not a heading |
| `fence_named_text.md` | BODY-001 | Plain output in a fence named `text` |
| `emphasis_at_line_start.md` | BODY-002 | `*word*` at the start of a line is emphasis, not a list |
| `url_in_code_span_and_link.md` | BODY-004 | URLs in a code span, a link destination and an autolink |

Failures, one for each rule, named `<family>_<number>_<fault>.md`: `file_001_byte_order_mark`, `file_001_not_utf8`, `file_002_crlf`, `file_003_tab_in_text`, `file_004_trailing_space`, `dialect_001_setext`, `dialect_002_indented_code`, `dialect_003_html_comment`, `dialect_004_reference_link`, `dialect_005_table`, `head_001_no_title`, `head_002_two_titles`, `head_003_skipped_level`, `head_004_twin_sections`, `body_001_unnamed_fence`, `body_002_star_bullets`, `body_003_no_alt_text`, `body_004_bare_url`.

Good: `tool-readme.md`, `user-guide.md`, `changelog.md`, `bug-report-template.md`. Poor: `untidy-notes.md`, `half-finished-readme.md`. Legacy: `old-style-readme.md`, `old-style-guide.md`. Comfort: `count-lines.md` (the standard's example) and `project-guide.md`.

## 6. Real public files

The authored corpus carries our biases. The finished checker is validated on the **held-back** set of `markdown/docs/design/real-files.json`, which no agent has read: each finding is reviewed for a false positive or a miss, in a written report (delivery plan, V-2). The files stay in `.agent/real-files/held-back/markdown/`, which git ignores; only the manifest is committed. A rule change that follows needs Jon's approval.

## 7. Order of work

1. After the scaffold (T0-1) and Jon's agreement: the comfort files, the good files and the near-misses (K-1).
2. After `tools/write_bytes.py` exists (C-4): the failures, `corpus/bytes.json`, the poor and legacy files, and the complete `corpus/intent.json` (K-2). The orchestrator runs `make py-bytes`, then `corpus_lint markdown`.
3. After the rules: `tools/make_corpus.py` and `tests/test_corpus.py` (A-2). A conflict between a rule and a file is settled by a change to the file, or by a reading for Jon.

## 8. Open points

- **Jon's agreement** to this plan and to the 41 whole files.
- **Whether `make py-bytes` is the route for byte-level files** (Markdown decision 011), which adds one step to the orchestrator's runbook.

## References

- Standard: [markdown-standard.md](../markdown-standard.md)
- Test strategy: [markdown-checker-test-strategy.md](markdown-checker-test-strategy.md), section 6
- Design: [markdown-checker-solution-design.md](markdown-checker-solution-design.md)
- Python corpus plan: `python/docs/design/python-checker-corpus-plan.md`
