# 011. How the schema reads scalars, and the bare reference

Status: **agreed by Jon, 16 November 2026**; built in phase 3. Interprets decision 002 where it does not say.

## Decision

1. A plain scalar is typed as a YAML 1.2 core value: `null`, `~` or empty; `true`/`false` (and their capitalised forms);
   an integer; a number with a fraction or exponent; anything else a string. A quoted or block scalar is always a string.
   An empty value (`key:` with nothing) is `null`.
2. A **bare reference** is a value that is one `${NAME...}` reference (decision 002), quoted or not. It is accepted where
   a string, number, integer or boolean is expected. Its value is unknown until the environment is given, so
   value-based keywords (enum, pattern, minimum, maximum) do not judge it, and `oneOf` accepts it when more than one
   alternative fits.
3. A reference that is only part of the value (`x${NAME}`) is a string, and is judged as one.
4. Numbers are read as exact decimals, and no float is used (the verdict holds no floats).

## Why

Decision 002 says a bare reference is accepted where a number, integer or boolean is expected, and that the file is
judged as written. The typing rules are the YAML core rules the parser's values already imply; the schema needs them
to say whether `ports: 8080` is an integer or a string.

## Consequence

A plain number where the schema wants a string is a failure (`image: 123` fails). If the comfort corpus or a real file
shows this to be wrong, the fix is a checker release (PRD section 12), with a changelog entry.
