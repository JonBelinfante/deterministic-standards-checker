---
name: markdown-standard
description: Write or change Markdown so it conforms to the house Markdown standard (20 rules checked by a deterministic checker). Use whenever you create, edit or review a .md file, before writing any Markdown, and when asked what the Markdown standard requires.
---

# The Markdown standard

The checker judges whether Markdown is **written to a house standard**. It never renders the file or follows a link, and never judges whether the text is right or well written. Every rule is decided from the one file alone, and the same file always gets the same verdict. There is no configuration, and nothing in a file can switch a rule off, so do not add a comment to silence a rule. Every `.md` file is in scope: READMEs, guides, changelogs, issue templates and `LICENSE.md` too.

The full text of every rule, with its reason and fix, is in `references/standard.md`. Read the section for the family that you are working in. Complete files that conform are in `references/examples/`.

## The shape of a file

1. UTF-8, no byte order mark, LF line endings, one final newline and no blank line after it.
2. A level-1 heading is the first block: the one title.
3. Every other heading is level 2 or deeper, and goes down one level at a time.
4. No HTML (except the two contents markers) and no reference links: those are outside the dialect. YAML front matter between two `---` lines at the top of the file is allowed.

## What the checker requires, by family

| Family | In short |
| --- | --- |
| FILE | UTF-8 with no byte order mark. LF only, no CR. No tab, except inside a fenced code block. No space or tab at the end of a line, and the file ends with exactly one LF. |
| DIALECT | ATX headings only (`## Install`), never text underlined with `=` or `-`. Code is fenced with backticks, never indented and never fenced with tildes. No HTML at all, comments included. No link reference definition (`[label]: url`): write links and images inline. |
| HEAD | The file opens with one level-1 heading and has no other. Each heading is at most one level deeper than the one before. No two sibling headings under one parent have the same text. |
| BODY | Every fenced code block names its language (`text` for plain output). Bullets use `-`. Every image has alternative text. A URL or an email address in text is written as `<https://example.com>` or `<name@example.com>`, as a link, or in backticks. A table has a blank line before and after it, every row of it (the delimiter row too) follows one column style, and every row has as many cells as the header. |

## Fixing a file

After writing or editing, run `bin/fix.py FILE` and then follow the `markdown-check` skill. The fixer clears the mechanical findings (line endings, trailing white space, bullets, unnamed fences, bare URLs and email addresses, blank lines around tables and one-line setext headings) and lists the rest.

## Writing habits that keep a file conforming

- Start with `# Title`, then a sentence, then `## Section` headings.
- To break a line, end it with a backslash, not two spaces.
- A table is allowed, with one blank line before it and one after it (a line of text directly under a table is read as another row). Write its delimiter row in the style of the rows: `| --- | --- |` when each cell has one space around its text, `|---|---|` when it has none, and pipes that line up when the cells are padded. Give every row as many cells as the header, and write a pipe inside a cell as `\|`. Keep its cells free of bare URLs and email addresses, HTML and images with no alternative text.
- For a note to editors, put it in the contributing guide, not in an HTML comment. The only comments allowed are the markers of a contents list, `<!-- toc -->` and `<!-- tocstop -->`, and of a generated table of rules, `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` with NAME in capital letters, each alone on a line at the start of the line.
- Name each section for what it holds, so that two sections never share a name under one parent.

## A small file that conforms

The text between the fences is a whole file. It is the first reference file.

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

## A longer file that conforms

This one has a numbered list with a code block inside an item, nested headings and a link. It is the second reference file.

````markdown
# Project guide

This guide is for anyone who wants to change the code of the weather
station logger. Read it before you open your first pull request.

## Set up

1. Clone the repository and enter its folder.
2. Create a virtual environment and install the tools:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements-dev.txt
   ```

3. Run the tests once to check that everything works.

## Make a change

- Keep each pull request to one change.
- Add a test for every fix.
- Write the changelog entry in the same pull request.

### Run the tests

```bash
.venv/bin/python -m pytest
```

A run on a laptop takes about a minute.

### Check the style

```bash
.venv/bin/ruff check src tests
```

## Ask for help

Open a discussion at <https://example.com/weather-logger/discussions>, or
read the [design notes](docs/design.md) first.

![Diagram of how a reading moves from the sensor to the log](docs/flow.png)
````

## After writing

Run the `markdown-check` skill on the file. It reports the line, the column, the rule and the fix for each fault.
