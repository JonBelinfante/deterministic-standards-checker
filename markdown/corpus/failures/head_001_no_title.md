![Tests passing](https://example.com/tidyjson/badge.svg)

# tidyjson

tidyjson formats JSON files with two-space indentation and sorted keys,
so that two copies of the same data give the same file.

## Install

```bash
pipx install tidyjson
```

## Use

```bash
tidyjson settings.json
```

The file is rewritten in place. Pass `--check` to report files that would
change without changing them.
