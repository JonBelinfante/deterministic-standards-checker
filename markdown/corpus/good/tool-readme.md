# csvslice

![Build status](https://example.com/csvslice/badge.svg)

csvslice prints chosen columns of a CSV file, in the order you name them.
It reads from a file or from standard input and never changes the file.

## Install

csvslice needs Python 3.11 or later.

```bash
pipx install csvslice
```

## Use

Name the file and the columns you want:

```bash
csvslice --columns name,email people.csv
```

The output is CSV, so you can pipe it into another tool:

```text
name,email
Ada Lovelace,ada@example.com
Alan Turing,alan@example.com
```

## Options

- `--columns`: the columns to print, separated by commas. Required.
- `--delimiter`: the field separator of the input. The default is a comma.
- `--no-header`: leave out the header row.

## Exit codes

- 0: the columns were printed.
- 1: a named column is not in the file.
- 2: the command line was wrong.

## Licence

csvslice is released under the MIT licence. See [LICENSE](LICENSE) for the
full text, and report problems at <https://example.com/csvslice/issues>.
