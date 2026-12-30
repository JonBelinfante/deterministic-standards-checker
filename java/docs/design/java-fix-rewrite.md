# Java fix rewrite: three examples that broke another rule

Status: proposal of 30 December 2026. **Approved and applied by Jon on 30 December 2026:** the three new fixes below are in `rules-approved.json`, `rules.json` and the generated standard, as written. The checker was run on each new example and found no finding.

A check ran the checker on every code example in the `fix` of every rule in `java/javacheck/data/rules.json`. Exactly three fixes show code that breaks another rule of the standard, so a user who copies the example gets a new finding. This note gives the old and the new `fix` of each. Only the `fix` of these three rules changes: not the `text`, the `why`, the ID, the principles, the tiers or the profiles.

## JAV-CONC-004: a wait is inside a loop

| Item | Text |
| --- | --- |
| Old fix | Write `while (!ready) { lock.wait(); }`. |
| New fix | Write `while (!ready) {`, then `lock.wait();` on a line of its own, then `}` on the line after it. |
| What changed | The statement in the body no longer starts on the line where the `{` ends. |

Why: the example put `lock.wait();` on the line where the `{` ends, which JAV-LAY-008 forbids. The braces stay, because JAV-FLOW-001 requires them, so the only compliant form puts the body on its own line. The fix is a sentence because it is one string with no line breaks, and I could not read how the generated standard shows a `fix`, so I did not put a multi-line example in it.

Checked by reading, with the three parts written out as a loop of four lines in a method body:

- JAV-LAY-008: the call begins on its own line, not on the line where a `{` or another statement ends.
- JAV-CONC-004: the call of `wait()` is in the body of a `while` of the same method.
- JAV-FLOW-001: the body is in braces.
- JAV-NAME-009 and JAV-NAME-003: `ready` and `lock` are words, in lowerCamelCase. NAME-009 does not judge a use of a name, and neither is declared in the example.
- No comment, Javadoc, import, annotation or number is in the example, so the other families have nothing to judge.

## JAV-IDIOM-004: a test and a cast is a pattern

| Item | Text |
| --- | --- |
| Old fix | Write `x instanceof T t` and use `t`. |
| New fix | Write `x instanceof String text` and use `text`. |
| What changed | The one-letter pattern variable `t` is now the word `text`, and the type `T` is now a real type, `String`, so that the name reads as a word for it. |

Why: a pattern variable is a declared name, and JAV-NAME-009 forbids a declared name of one letter. The rule `text` still says `x instanceof T t` for the general form, and that is not code to copy.

Checked by reading:

- JAV-NAME-009 and JAV-NAME-003: `text` has four letters and is lowerCamelCase. The `x` is the tested name, a use and not a declaration, so NAME-009 does not judge it.
- JAV-IDIOM-004: the test has a binding variable, so the rule has nothing to judge.
- JAV-TYPE-002: `String` is not a generic type, so it is not a raw type.
- No other family judges an expression of this form.

## JAV-IDIOM-007: an instanceof chain is a pattern switch

| Item | Text |
| --- | --- |
| Old fix | Write `switch (x) { case A a -> ...; case B b -> ...; }`. |
| New fix | Write `switch (x) { case Circle circle -> ...; case Square square -> ...; }`. |
| What changed | The one-letter pattern variables `a` and `b` are now the words `circle` and `square`, and the types `A` and `B` are now `Circle` and `Square`, so that each name reads as a word for its type. |

Why: both pattern variables are declared names of one letter, which JAV-NAME-009 forbids. The caller reported the one-line form as a LAY-008 finding as well. By my reading it is not one, because the body of an arrow `case` label is exempt as a whole, so I kept the one line. If the run still reports JAV-LAY-008 on it, the fallback is: Write `switch (x) {`, then one `case Circle circle ->` line and one `case Square square ->` line, then `}`.

Checked by reading:

- JAV-NAME-009 and JAV-NAME-003: `circle` and `square` are words and lowerCamelCase. `x` is a use.
- JAV-NAME-001: `Circle` and `Square` are UpperCamelCase. They are used in the example, not declared in it.
- JAV-LAY-008: the arms are arrow `case` labels, whose bodies are exempt as a whole, and no statement follows the `switch` on its line.
- JAV-IDIOM-001: the labels are arrow labels, so there is no colon label.
- JAV-FLOW-009: a `switch` with a pattern label is not judged.
- JAV-IDIOM-007 and JAV-IDIOM-006: the example is a `switch`, not an `if` chain, and it has no `default`, which IDIOM-006 asks of a `switch` that names every permitted subtype.
- The `...` stands as it did in the old fix. It is a placeholder for the body of each arm, and the arms are not tested.

## How I checked

By reading only. I could not run the checker, so the caller will run it on the three new examples. I read the `text` of each of the three rules, of JAV-LAY-008 and of JAV-NAME-009, and the other rules named above. I also could not run the Markdown check of this file (`markdowncheck` on this path), because my commands are limited to two tools. I wrote the file to the Markdown standard by reading it.

Two things the caller may want to settle when applying the change:

- `x` in the second and third examples is a one-letter name, as it was before. It is a use of a name, which NAME-009 does not judge, and the check found nothing in it. If the wrapper that tests the examples declares `x` itself, the finding would come from the wrapper.
- The same text appears in other places than `rules.json` (`rules-approved.json`, the generated standard, and any golden sample that quotes a `fix`). I did not look for them and changed none.

## Not checked

Fifty-five pieces of code in other fixes were bare words or fragments, such as `final`, `<>`, `L` or `default -> { }`, and could not be wrapped into a file the checker can read. They were not tested. The three rules above are the only ones whose examples are whole enough to test and failed.
