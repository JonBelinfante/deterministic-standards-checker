# Java decision 020. A `module-info.java` is parsed, and LAY-001 judges it

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 1 and 2). It supersedes standard decision C11 for `module-info.java`, and it amends the table of Java decision 005 and one line of Java decision 017.

## Decision

A file named exactly `module-info.java` is read as a modular compilation unit (JLS 7.3: its imports, then one module declaration, and nothing else). The body of the module declaration is parsed: the directives `requires`, `exports`, `opens`, `uses` and `provides` (JLS 7.7).

- When the file reads so, JAV-STRUCT-001 reports nothing and no other rule judges the file, except JAV-LAY-001, which judges the bytes of every file, and JAV-STRUCT-002 for a newer form in it (see "Settled reading"). LAY-001 is the only rule that judges a `module-info.java` with no newer form.
- When it does not read so, for example `module a.b { requires }`, it fails STRUCT-001 like any file that does not parse: at line 1, column 1, with a detail that names the kind of error and no line (Java decision 017).
- A module declaration in a file with any other name, such as `Foo.java` or `x-module-info.java`, fails STRUCT-001.

## What it supersedes

- **Standard decision C11**, which said that `module-info.java` is out of scope and fails STRUCT-001 as expected. This is withdrawn for that file. The rest of C11 stands: `package-info.java` is still exempt from STRUCT-007 and STRUCT-008.
- **Java decision 005**: the row "Not parsed" no longer includes "the file is a `module-info.java`". A fifth state is added, "Module declaration": the bytes are UTF-8, the file is named exactly `module-info.java` and it reads as a modular compilation unit. LAY-001 judges it, and STRUCT-002 judges a newer form in it. A `module-info.java` that does not read so stays in the row "Not parsed".
- **Java decision 017**, second bullet: it lists a `module-info.java` among the errors that have no line to name. That is now true of a broken one only.

## Why

- The constitution and PRD F4 say that unparseable input fails under its own rule. The version 1 checker failed every `module-info.java`, which is a file that a Java compiler accepts. The trial of 0.1.0 on 493 real files had 6 such findings.
- Reading the body keeps F4. A module declaration that is not read would pass broken input silently.
- The standard has no rule for a module declaration, and the other rules do not fit it: STRUCT-003 asks for a kind line, STRUCT-006 for a package and STRUCT-007 for a top-level type, and a module file has none of them. Judging it by LAY-001 (and STRUCT-002 for a newer form), as a file that does not parse is judged by LAY-001, avoids three findings that no author can fix.

## Alternatives not taken

1. **The prototype.** Pass any file whose path ends in `module-info.java` and whose parse stops at the `module` keyword, without reading the body. A broken module body also passes, and so does a file named `x-module-info.java`. Rejected: it is a silent pass.
2. **Judge it by every rule of one kind.** Rejected: there is no kind line, and STRUCT-006 and STRUCT-007 fail by construction.

## What it costs

- A passing `module-info.java` means only that the file is UTF-8 and is a module declaration. A tab, a trailing space or a long line in it is not reported, because LAY-002 to LAY-006 do not judge it. The standard says so, so that no one reads more into the pass.
- The checker needs a small grammar for the directives. The register's summary of JLS chapter 7 names the modular unit but not the directives, so a source for JLS 7.7 is still to be added.
- The first line of the file is not a kind line. STRUCT-003 does not judge it.

## Settled reading

An `import module` line (a preview form, STRUCT-002) inside `module-info.java` fails STRUCT-002, as in any other file, so the same form gets the same finding (Jon, 30 December 2026). The file is then in the state "Newer form" of Java decision 005, judged by STRUCT-002 and LAY-001. A `module-info.java` with `import module` and another syntax error is not parsed and fails STRUCT-001 only (Q118). The texts of STRUCT-001 and its reason say so.
