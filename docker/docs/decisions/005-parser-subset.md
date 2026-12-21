# Dockerfile decision 005. What the parser reads, and what it only reports

Status: **agreed by Jon, 21 November 2026.** Follows the Compose subset decision (decision 008) for YAML Ain't Markup Language (YAML) in spirit: read what the standard needs, report what it cannot judge, never resolve or run anything.

## Decision

The parser (`dockerfilecheck/parser/`) reads a Dockerfile as BuildKit does, for the parts the standard judges, and no more.

| Construct | The parser | Reported or judged by |
| --- | --- | --- |
| Logical lines | Joins lines ending in the escape character (`\` by default). Drops comment lines inside a continued instruction. Keeps the first physical line and column of each instruction. | STRUCT-001 on a broken continuation |
| Parser directives | Reads `syntax`, `escape` and `check` only from the top of the file, before any instruction, comment or blank line. `escape` must be `\` or a backtick; another value is a STRUCT-001 finding. | STRUCT-005 (`syntax`), STRUCT-007 (backtick `escape`). `# check=...` is Docker's own build-check setting: it is read and **never honoured** (F5: nothing inside a file switches a rule off). |
| Instructions | The eighteen Docker instructions. An unknown keyword is a finding at the keyword. Keywords are case-insensitive to the parser; STRUCT-004 judges the case. | STRUCT-001, STRUCT-004 |
| Flags | Leading `--name` or `--name=value` tokens of `FROM`, `COPY`, `ADD`, `RUN` and `HEALTHCHECK`, in any order. | The rules that name a flag (`--from`, `--mount`, `--chmod`, `--link`) |
| Exec and shell form | An argument that starts with `[` and parses as a JavaScript Object Notation (JSON) array of strings is exec form; anything else is shell form (as Docker does). | CMD-001, CMD-002 |
| Here-documents | After `RUN`, `COPY` or `ADD`: `<<WORD`, `<<-WORD`, `<<'WORD'`, `<<"WORD"`. The body runs to a line equal to `WORD` and is kept as data with its first line. A `RUN` body is shell; a `COPY` or `ADD` body is content. | RUN-003 (a `RUN` here-document). A `COPY` body is never judged as shell. |
| Variables | A `FROM` reference is resolved with the defaults of `ARG`s declared before the first `FROM` (`$NAME`, `${NAME}`, `${NAME:-default}`). Nothing else is expanded; a variable that cannot be resolved leaves the text as written. | BASE-001 to BASE-004, ENV-002 |
| `SHELL` | Recorded with its position. The effective shell of a stage is `/bin/sh` until a `SHELL` names another. | RUN rules apply only when the effective shell is `/bin/sh` or bash. |
| `ONBUILD` | The trigger instruction is parsed (one level; `ONBUILD ONBUILD` is a finding) and recorded. | STRUCT-006 |
| Shell inside `RUN` (shell form) | A small tokeniser (`parser/shell.py`) splits the command into simple commands at `&&`, `\|\|`, `;`, `\|` and newlines. It reads quotes, `$(...)` and backticks. It recognises the keywords `if`, `for`, `while`, `until`, `case`, `function`, a `name()` definition, and the words `eval`, `sudo` and `cd`. It records pipes with the command on each side. The contents of `$(...)` and backticks are scanned for the same constructs and counted as commands, so nothing hides inside one. It does not interpret the shell: no expansion, no evaluation, no sourcing. | RUN-001 to RUN-008, PKG, MODE, SEC-002, SEC-004 |
| `RUN` exec form | The JSON array is the command; there is no shell to judge, only the program name and arguments. | The same rules, over the argument list |
| Windows | The target is read from the base image and the `escape` directive (decision 006). | STRUCT-007 |

**Limits.** Command substitution nested deeper than 64 levels is a finding under STRUCT-001 (as Bash decision 016 and Compose decision 009). The per-file time limit is 5 seconds, then exit 3 with no verdict.

**Never done.** Nothing is run, built, pulled or fetched. `COPY` and `ADD` sources are not opened. A `FROM` image is not looked up. `# check=skip=` is not honoured. Included files do not exist in this format.

## Why

A line-by-line regular expression would count a comment inside a continuation as an instruction and a `COPY` here-document body as shell. The corpus has files for both (57, 52, N-02). Parsing as Docker does, with a tokeniser for the one place the standard looks inside shell, keeps the rules as pure functions over a tree (constitution rule: parse, don't grep).
