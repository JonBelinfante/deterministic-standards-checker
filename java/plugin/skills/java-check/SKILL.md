---
name: java-check
description: Run the deterministic Java checker on one or more .java files and fix every finding step by step until the file conforms. Use after writing or editing a Java file, when asked to check, lint or validate Java against the house standard, or when a hook reports findings.
---

# Checking Java

The checker is a single file, `bin/javacheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never compiles, runs or evaluates the file, and never judges whether the code works. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --root src/main/java --plan com/example/Order.java
```

- `--root` is the source root: the folder above the first folder of the package. Every file is named relative to it, and the folders of its path must end with its package (STRUCT-009). Every file must be inside the root.
- You choose the files. For a project, pass each `.java` file; each is judged on its own. The checker never guesses which files to judge, never follows an import and never opens a file that a file names.
- Drop `--plan` to get the full JSON verdict: file, kind, line, column, rule, principle, what was found, why, how to fix.
- Exit code 0: every file conforms. 1: at least one does not. 2: usage or input error (a missing file, or one outside the root). 3: there is no verdict, because the checker did not run (it needs Python 3.12 or later on PATH), the checker file is damaged, or the run did not finish in time. Stop and report that.
- A finding names the line, the column and the rule, and never prints a value. Do not paste secret values into the chat to explain a finding.
- A file that does not parse gets STRUCT-001 only, always at line 1 and column 1, so it does not name the line; a Java 21 compiler run on the file does. Nothing else is judged on it until it parses (LAY-001 judges its bytes as well).
- A file with no valid kind line gets STRUCT-003, and only the rules for every kind are judged on it. Add the kind line, then run the check again, because more rules apply after that.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list.

1. **Stage 1, Input.** The file must parse as Java 21 with no newer syntax (STRUCT-001, STRUCT-002), be UTF-8 with no byte order mark (LAY-001), and have LF line endings (LAY-002).
2. **Stage 2, Format.** No tab, no trailing white space, one final newline, lines of at most 100 characters, no control character, one statement and one variable per line, `L` on a `long` and the modifier order (LAY-003 to LAY-011).
3. **Stage 3, Structure.** The kind line, the package, the one top-level type and its file name, the file length (STRUCT-003 to STRUCT-011), names (NAME) and imports (IMP).
4. **Stage 4, Constructs.** Types (TYPE), methods (FUNC), numbers (NUM), control flow (FLOW), idioms (IDIOM), lambdas (LAMBDA), classes (CLS), exceptions (ERR), immutability (IMM), null and Optional (OPT), APIs (API), concurrency (CONC), documentation (DOC), comments (CMT), annotations (ANN), security (SEC) and tests (TEST).

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix. Follow it rather than inventing another.

## Common fixes

| Finding | Fix |
| --- | --- |
| STRUCT-003 | Add `// java-kind: application`, `library` or `test` on line 1. |
| STRUCT-006, STRUCT-009 | Add the `package` declaration, and make the folders of the path end with it. Check `--root`. |
| STRUCT-008 | Name the file after its first top-level type, `Name.java`. |
| LAY-005 | Break the line after an operator or a comma. |
| NAME-001 to NAME-003 | Types in `UpperCamelCase`, methods and variables in `lowerCamelCase`. |
| NAME-011 | Start the method name with a verb: `findOrder`, not `order`. |
| IMP-001, IMP-002 | Import each type by name, and remove an import that nothing uses. |
| IMP-004 | Two blocks, ordinary imports then static imports, each sorted, with one blank line between them. |
| TYPE-001 | Declare `List`, `Map` or `Set`, not `ArrayList`, `HashMap` or `HashSet`. |
| FUNC-001, FUNC-002 | Split the method. Each part gets its own name and its own Javadoc when it is public. |
| NUM-001 | Give the number a `static final` constant with an `UPPER_SNAKE_CASE` name. |
| FLOW-001 | Put braces round the body of the `if`, `else`, `for`, `while` or `do`. |
| ERR-001, ERR-003 | Handle the exception or rethrow it with the cause. Never leave a `catch` empty or call `printStackTrace()`. |
| ERR-006 | Open the resource in a try-with-resources. |
| API-009, API-010 | Pass `Locale.ROOT` to `toLowerCase`, and `StandardCharsets.UTF_8` to `getBytes`. |
| DOC-001 to DOC-007 | Add Javadoc to the public API with a first sentence, `@param` for each parameter in order, `@return` and `@throws`. |
| CMT-002 | Write `TODO(ABC-123): text`, naming a ticket. |
| SEC-001 to SEC-004 | Read keys from the environment or a key store, use a strong digest, and pass values to a query as parameters. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment such as `NOSONAR` or an annotation such as `@SuppressWarnings` to silence a rule: the checker reports it as a fault of its own (CMT-003, CMT-004).
- Do not edit the checker, its data or the checksum file.
- Keep what the code does. If a fix would change that (a secret now read from the environment, a method split in two), say so and ask before changing it.
- To read a rule, look in `skills/java-standard/references/standard.md`, or run the wrapper on a file that breaks it and read the reason and fix.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Java standard, version 1" using the version in the output header. That is a statement about the standard only, not about whether the code works.
