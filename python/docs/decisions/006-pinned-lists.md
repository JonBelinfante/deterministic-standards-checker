# Python decision 006. The pinned lists

<!-- toc -->

- [Decision](#decision)
- [Evidence](#evidence)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 30 November 2026**, including the new wording of LAY-008 in point 3.

## Decision

Three lists are fixed in the checker and never come from the running interpreter (Python decision 005, measure 3).

1. **Standard-library module names (IMP-004, NAME-006): the Python 3.12 list.** The baseline is 3.12, so a module that exists only later is not standard library for the file. `annotationlib` and `compression` (added in 3.14) count as "everything else". The modules removed in 3.13 (`aifc`, `audioop`, `cgi`, `cgitb`, `chunk`, `crypt`, `imghdr`, `lib2to3`, `mailcap`, `msilib`, `nis`, `nntplib`, `ossaudiodev`, `pipes`, `sndhdr`, `spwd`, `sunau`, `telnetlib`, `uu` and `xdrlib`) still count, because 3.12 has them.
2. **Builtin names.** NAME-004 (a name must not shadow a builtin) uses the union of 3.12, 3.13 and 3.14: 159 names. A name that a later version adds is still a hazard. SCOPE-003 (undefined names) uses the 3.12 list of 157 names, because `PythonFinalizationError` and `_IncompleteInputError` do not exist in 3.12.
3. **Confusable characters (LAY-008).** The rule text says "as listed by ruff RUF001 to RUF003". The checker cannot depend on another tool's list. *Agreed:* the phrase is replaced with "from the checker's own pinned list of Cyrillic and Greek letters and typographic punctuation that look like ASCII". The list is written from the Unicode confusables data, which the Unicode licence allows, and it stays short enough to read.

## Evidence

Measured on 30 November 2026: the standard-library name lists are 301 (3.12), 290 (3.13) and 297 (3.14) names. Between 3.12 and 3.13, 22 names were removed (the 20 above and two private ones), and 11 private names were added. Between 3.13 and 3.14, eight names were added, including `annotationlib` and `compression`, and one private name was removed. The builtins gained two names in 3.13 and none in 3.14.

## Consequences

- `standard.py` holds the lists, and a test compares them with the interpreters in CI, so a list change is visible.
- A test fails if a list and its rule text disagree.
