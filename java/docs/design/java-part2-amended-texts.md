# Java Part 2: the 62 amended rule texts

Generated from `java-part2-candidates.json` for Jon to read. Each entry: the amended text, then what changed and why (the Q number).

## JAV-IMP-003

No redundant import: a repeated import (each copy after the first is a finding), a single-type import of a top-level type of `java.lang`, or an import of a top-level type of the file's own package. An import line is one finding at most, even when it is both a `java.lang` import and a repeat. A wildcard import is judged only as a repeat: `import java.lang.*;` is IMP-001's finding and not this rule's. Not judged here: an import of a nested type of the own package, a static import of a member of the own package, and a wildcard import of the own package (IMP-001 bans it).

*Change:* Amendment (edge cases 2.3 and 2.4, as built): two sentences added. Why, fix, position and principles unchanged. Count row to add: import line, IMP-003. A repeated `import java.lang.String;` is two findings, the first as a `java.lang` import and the later copy as a repeat, each at its own `import` keyword. A repeated wildcard `import java.util.*;` is an IMP-003 finding on the later copy, beside IMP-001 on each.

## JAV-IMP-004

Imports are in two blocks, all other imports first and then all static imports, with one blank line between the blocks and none inside one. Each block is sorted in ASCII order of the full name. A comment between two imports, of any form, is allowed inside a block and is not the blank line between the blocks. A blank line is a line that holds only white space, wherever it is, a line inside a comment included.

*Change:* Amendment (edge case 2.1, as built): the sentence on comments is replaced. Why, fix, position and count unchanged. The standard's formatter section names the flag --skip-sorting-imports (see top-level formatter_sentence).

## JAV-NAME-011

A method name starts with a verb: its first word, the letters before the first upper-case letter, digit or underscore, is one of the verbs of the pinned list (Definitions). A name that does not start with a lower-case letter has an empty first word, which is not a verb, so it is a finding. Not judged: a constructor; a method annotated `@Override`; a method named `main`; `equals(Object)`, `hashCode()` and `toString()`, with or without `@Override`, and the exemptions for `equals(Object)` and `@Override` also apply when they are written `equals(java.lang.Object)` and `@java.lang.Override`; `builder(...)` with any parameters; a method declared in an annotation type (`@interface`), such as `String[] value()`; a method whose first word is `on` or `new` (`onResponse`, `newBuilder`); a method with no parameters that returns a value (its return type is not `void`), so that only a `void` method and a method with parameters are judged; a method with no parameters whose name is the name of a field or record component of its own class (a record's accessors); and every method of a type whose name ends in `Builder`, because a fluent builder names a method for what it sets, `name(String)`. A method of an anonymous class or of an enum constant body is judged like any other method.

*Change:* Amendment (edge case 2.2, as built): one sentence added to the text and one to the fix. Why, position and count unchanged. A method of an anonymous class that has `@Override` passes; one that has none and is not named for a verb is a finding.

## JAV-TYPE-001

The declared type of a field, parameter, return value or record component is not a concrete JDK collection: `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque` or `PriorityQueue`. The name must be a JDK name from `java.util` (Definitions). An array is judged by its element type, as TYPE-002 does, so `ArrayList<String>[] f` is a finding. A concrete collection inside a type argument (`List<ArrayList<String>>`) is not judged.

*Change:* Amendment (Part 4, item 4.1, Jon: add both): `ArrayDeque` and `PriorityQueue` added to the list and to the fix. This reopens decision B2 and needs a TYPE-A re-freeze. The register has no source for either name: they are house choices, like the two lists B2 already added. A file that needs `PriorityQueue.comparator()` cannot conform. The Definitions list 'Concrete JDK collections (TYPE-001)' gains the same two names, and its sentence on IMM-004 is reworded (see top-level definitions_change).

## JAV-FUNC-004

No more than 3 control statements are nested one inside another in a method: `if`, `for`, `while`, `do`, `switch`, `try` and `synchronized` count, and an `else if` is not a new level. Every `switch`, whether a statement or an expression, is a level. Code in a `catch` or `finally` block is nested in its `try`. An `if` that is alone inside an `else` block (`else { if (...) { ... } }`) is a new level. A lambda body continues the count of its method. A method of a class declared inside it (a local class, an anonymous class, or a local record, enum or interface) starts again at 0, and each such class is counted on its own. The rule judges methods only, not constructors, compact constructors or initialiser blocks.

*Change:* Amendment (1.17, Q148; Q148 supersedes Q92, which counted a statement only): three sentences added. Why, fix and position unchanged.

## JAV-FUNC-005

A method has at most 4 `return` statements. The returns of its lambdas and of classes declared inside it are not counted. A method named `equals` or `compareTo` is exempt, judged by its name alone and whatever its parameters. The rule judges methods only, not constructors, compact constructors or initialiser blocks.

*Change:* Amendment (1.17, Q148): the exemption is by name alone. Why, fix and position unchanged.

## JAV-FUNC-006

A `boolean` parameter of a method or constructor is not used, on its own or negated with `!`, as the condition of an `if`, `?:`, `while`, `for` or `do` in that method's body. Parentheses are transparent: `(flag)` and `!(flag)` count. A use inside a lambda or a class in the body counts. Only the primitive `boolean` is judged, not `Boolean`. A compact constructor of a record has no parameter list and is not judged. A method annotated `@Override` is not judged.

*Change:* Amendment (1.17, Q148): four sentences added. Why, fix and position unchanged.

## JAV-NUM-001

A numeric literal whose value is not -1, 0, 1 or 2 appears only in the initialiser of a `static final` field or a `final` local variable, as an argument of an enum constant, in an annotation, as an array subscript, in the initialiser of an instance field, in the initialiser of a field of an interface, as a `case` label, as a hexadecimal or binary literal, or as a direct operand of `&`, `|`, `^`, `<<`, `>>`, `>>>`, `&=`, `|=`, `^=`, `<<=`, `>>=` or `>>>=`. A literal that is an array dimension (`new byte[13]`), and a literal in a table of rows such as `codes[17] = new Code(0xfffffee, 28)`, are judged like any other. A unary minus directly before a literal is part of the literal: `-2` is a finding and `-1` is not. The numeric value is compared, so `0.0`, `1.0` and `2.0` are allowed. An enum argument, an array subscript and a `case` label are allowed only when the whole expression is the literal. The default value of an element of an annotation type (`int size() default 10;`) is judged.

*Change:* Amendment (1.17, Q149, Q154): four sentences added. Why, fix and position unchanged (a negative literal is reported at its minus sign).

## JAV-FLOW-002

A conditional expression (`?:`) has no other conditional expression as an operand. A parenthesised conditional counts as an operand.

*Change:* Amendment (1.17, Q146): one sentence added. One finding for each conditional that has a conditional operand (already in the count table).

## JAV-FLOW-003

`if (c) { return true; }` followed by `return false;`, and its mirror image, with or without an `else`, is `return c;` or `return !c;`. The form without braces is judged too.

*Change:* Amendment (1.17, Q146): one sentence added.

## JAV-FLOW-004

A boolean value is not compared with `true` or `false` by `==` or `!=`. Only the literals `true` and `false` count: a comparison with `Boolean.TRUE` is not judged.

*Change:* Amendment (1.17, Q146): one sentence added. A `Boolean` operand compared with the literal is judged.

## JAV-FLOW-005

`==` and `!=` never have a string literal or a text block as an operand. Parentheses are transparent. A concatenation (`"a" + b`) is not a literal. A comparison of two literals (`"a" == "b"`) is two findings, one for each literal.

*Change:* Amendment (1.17, Q146): three sentences added. Position and count rows unchanged (the first token of each literal).

## JAV-FLOW-006

A `void` method or a constructor does not end with `return;`. Only the last statement of the body itself is judged: a `return;` inside a block or an `if` at the end of the body is not.

*Change:* Amendment (1.17, Q146): one sentence added.

## JAV-FLOW-007

An `if` / `else if` chain of 4 or more branches that each compare the same simple name with a string, `char` or integer literal (by `.equals` for a string, `==` for the others) is a `switch`. A final `else` is not counted as a branch. The literal may be on either side of the comparison, and a unary minus directly before an integer literal is part of it (`code == -1`). If one branch compares something else, the chain is not judged.

*Change:* Amendment (1.17, Q147, Q151): three sentences added. Q147 reads 'every comparing branch must match, one other branch clears the chain'; the last sentence is the drafter's wording of it.

## JAV-IDIOM-002

A `switch` statement that is the last statement of its method, and whose every arm, `default` included, is one `return` with a value or one `throw`, is `return switch ... ;`. A `default` arm is not required. The arms may be in arrow or colon form, and stacked colon labels count as one arm. At least one arm is a `return`. Only the last statement of the body of a method is judged, and a constructor or a lambda is not.

*Change:* Amendment (1.17, Q155, Q159): four sentences added. Why, fix and position unchanged.

## JAV-IDIOM-003

A `switch` statement with a `default` arm, whose every arm is one assignment to the same variable or field, or one `throw`, is an assignment of a `switch` expression. Only the plain `=` counts, and `this.x` and `x` are the same field. Only the arrow form is judged. A `switch` whose arms all throw is not judged.

*Change:* Amendment (1.17, Q155). Q155 (arrow form only) is later than Q90, which made the colon form strict for this rule, and wins. Why, fix and position unchanged.

## JAV-IDIOM-004

A test `x instanceof T`, with no binding variable and `x` a simple name, whose true branch (the `if` body, or the right operand of `&&`) casts `x` to the same type `T`, is `x instanceof T t`. The test is judged only when it is the whole condition of the `if`, or the direct left operand of the `&&` that holds the cast.

*Change:* Amendment (1.17, Q157): one sentence added. Position row exists (Q152).

## JAV-IDIOM-005

A concatenation (`+`) of three or more string literals, of which at least two end in `\n`, is a text block. Every operand of the concatenation must be a string literal.

*Change:* Amendment (1.17, Q157): one sentence added. Position row exists (Q152).

## JAV-IDIOM-006

A `switch` whose case labels name every constant of an enum declared in the same file, or every permitted subtype of a sealed type declared in the same file, has no `default`. A sealed type with no `permits` clause permits the subtypes declared in the same file. A label may be qualified (`Colour.RED`), and the `switch` may use colon labels. `case null, default` is a `default`. A label with a guard does not name its type.

*Change:* Amendment (1.17, Q155, Q159, Q163): five sentences added. The why is reworded (Jon, 28 December 2026): the old why overstated for a plain `switch` statement over an enum, where a `default` does not turn off a compiler check (PMD's ExhaustiveSwitchHasDefault speaks of a switch over an enum or sealed type). The new why names FLOW-009 for the statement.

## JAV-IDIOM-007

An `if` / `else if` chain of 3 or more branches that each test the same simple name with `instanceof` is a pattern `switch`. A branch tests when its whole condition is `x instanceof T`, with or without a binding variable. `x instanceof T && flag` and `!(x instanceof T)` are not tests, and an `else { if ... }` is not an `else if`. A final `else` is not counted as a branch. If one branch tests anything else, the chain is not judged.

*Change:* Amendment (1.17, Q156, Q159): four sentences added. Q156 reads 'any other branch clears the chain'; the last sentence is the drafter's wording of it.

## JAV-IDIOM-008

A `final` class with no `extends` clause and no annotation on the class, whose instance members are only these, is a record: private final instance fields (at least one); one constructor whose parameters are the fields in the order declared and whose body is only the assignment of each field from the parameter of the same name, in the same order; for every field a method named like the field that returns it; and `equals`, `hashCode` and `toString`. Static members are not judged, and an annotation on a field or a method does not stop the rule: only an annotation on the class does.

*Change:* Amendment (1.14, Q158): the proposal's text, with no change of meaning.

## JAV-IDIOM-009

A local variable declared and initialised as one statement with `new ArrayList` or `new LinkedList` and no arguments (the diamond or explicit type arguments, either way), followed at once by an enhanced `for` loop whose body is only `name.add(expression)`, or one `if` with no `else` around it, is a stream.

*Change:* Amendment (1.15, Q158): the proposal's text, with no change of meaning.

## JAV-IDIOM-010

A `for` loop of the form `for (int i = 0; i < a.length; i++)` or `i < list.size()` whose body uses `i` only to read `a[i]` or `list.get(i)`, reads at least one element, and uses `list` or `a` only so, is an enhanced `for`. A body that reads no element is not judged.

*Change:* Amendment (1.16, Q157): the proposal's text, with no change of meaning.

## JAV-LAMBDA-001

An anonymous class that implements a functional interface and declares only that interface's one method is a lambda. The interface is a JDK name that is one of the 43 interfaces of `java.util.function`, `Runnable`, `Callable` or `Comparator`, or an interface declared in the same file with one abstract method, counting only its own abstract methods. A qualified name of a same-file interface (`new Outer.Handler() { ... }`) is not judged. Not judged: a body that has a `this` or `super` token, or calls its own method (an unqualified call, or a call on `this`); and a body that declares a parameter or local with the same name as a parameter, an earlier local or a pattern variable (`instanceof String s`, `case Foo f ->`) that is in scope in the nearest enclosing method.

*Change:* Amendment (1.17, Q164, Q165): the text is rewritten to say them. Why, fix and position unchanged. Choices recorded only as the author's or implementer's (for example `outerObject.new Inner() {...}` not judged) are not in the text; see the report.

## JAV-LAMBDA-002

An expression lambda whose body is one call that passes the lambda's parameters, unchanged and in order, as its only arguments, is a method reference when the call is `Type.method(...)`, an unqualified `method(...)`, or `new Type(...)`. A lambda with no parameter and a call with no argument is judged too. In `Type.method(...)` every name before the method starts with an upper-case letter (`Outer.Inner.make(x)` is judged, `System.out.println(x)` is not). In `new Type(...)` the first name of the type starts with an upper-case letter (`new Box<>(x)` is judged, `new java.util.ArrayList<>(x)` is not). `this.method(x)` is not judged. A call whose method name is declared more than once in the file, as a method and counted by name anywhere in the file, is not judged.

*Change:* Amendment (1.17, Q162, Q170, Q172). Q170 and Q172 supersede the 'first name' and 'any upper-case receiver' readings of Q162 and Q165 item 4. Why, fix and position unchanged (the first token of the lambda, Q162).

## JAV-CLS-001

A class, enum or record has at most 15 distinct method names. Constructors, methods annotated `@Override`, and methods of one statement named `getX`, `isX` or `setX` (`X` an upper-case letter or a digit, then any rest), are not counted, and overloads of one name count once. An interface or annotation type is not judged, and nor is an anonymous class. A record counts only the methods it declares. The methods of a nested class count for that class only, not for the class that holds it.

*Change:* Amendment (1.17, Q167; Jon, 28 December 2026): two sentences added, and one more for the nested class. Q91's reading of the accessor name is written as 'an upper-case letter or a digit' only. Why, fix and position unchanged.

## JAV-CLS-002

A class has at most 10 instance fields. Only a class declaration is judged: an enum, a record, an interface and an annotation type are not. The fields of a nested class count for that class only, not for the class that holds it. Each declarator is one field: `int a, b;` is two fields.

*Change:* Amendment (Jon, 28 December 2026): two sentences added to the approved text, to match CLS-001 for a nested class and to say how a declaration of several names is counted. Why, fix and position unchanged. The rule was not among the first amendments in this file and is added here; the register source is the one CLS-001 uses.

## JAV-CLS-004

A type is not named with a last word of `Util`, `Utils`, `Helper`, `Helpers` or `Misc`. A word ends at an upper-case letter, a digit or an underscore, so the words of `OrderHelper` are `Order` and `Helper`.

*Change:* Amendment (1.17, Q168): one sentence added.

## JAV-CLS-005

A class that declares `equals(Object)` declares `hashCode()`, and a class that declares `hashCode()` declares `equals(Object)`. This is judged in every body that can declare both: a class, an enum, a record, a local class and an anonymous class, but not an interface. `equals(java.lang.Object)` counts as `equals(Object)`.

*Change:* Amendment (1.17, Q167): two sentences added. Why, fix and position unchanged.

## JAV-CLS-006

A method carries `@Override` if it is `equals(Object)`, `hashCode()` or `toString()`, or has the name and parameter types of a method of an interface or class declared in the same file that its class extends or implements, directly or through other types of the file. A private or static method is exempt. Parameter types are compared as written, by simple name. A class that extends or implements only types declared elsewhere is judged only for the first part, and a class with one supertype in the file and another elsewhere is judged against the one in the file.

*Change:* Amendment (1.17, Q166, Q168): four sentences added. Position: the name token of the method, once per fault (Q168; the row is in 1.1). Why and fix unchanged.

## JAV-ERR-001

No `catch` clause has an empty body. A body that is only `;` is empty, and a comment inside does not make a body non-empty. Exempt: a `catch` of a `try` whose body is only one call of `close()` with no arguments, with or without a receiver, and a `catch` of a `try` that has a resource header (`try (...)`).

*Change:* Amendment (1.17, Q173): the text says what was agreed. Why, fix and position unchanged.

## JAV-ERR-002

A `catch` clause does not name `Throwable` or `Exception`, alone or in a multi-catch, unless its body contains a `throw` statement, or passes the bare caught variable as an argument of a call (for example to a logger), or it is in the `public static void main` method of the top-level type, whose parameter is `String[]`, `String...` or `String args[]`. Passing the variable inside another expression (`new Wrapper(e)`, a concatenation) is not passing it. A `throw` or a call inside a lambda or a nested class in the body does not exempt the clause. A `throw` in an inner `catch` clause exempts the outer clause, and the inner clause is judged on its own body. The name must be a JDK name (Definitions).

*Change:* Amendment (1.17, Q173, Q181): the text says what was agreed. Why, fix and position unchanged.

## JAV-ERR-004

No method or constructor declares `throws Exception` or `throws Throwable`, except a method annotated `@Override`. The name must be a JDK name (Definitions). A method of an anonymous class or of an enum constant body is judged like any other. A method or constructor whose `throws` clause lists both (`throws Exception, Throwable`) is one finding.

*Change:* Amendment (1.17, Q174): two sentences added. Count row to add: method or constructor, however many exception types its `throws` clause lists, ERR-004 (1.1).

## JAV-ERR-005

A `throw new RuntimeException(...)` inside a `catch` clause passes the caught exception as an argument, the bare variable of the nearest enclosing `catch`. The name `RuntimeException` must be a JDK name (Definitions). A `throw new RuntimeException(...) { ... }` with a class body is not judged, and neither is a `throw` inside a lambda or an anonymous class in the body of the `catch`.

*Change:* Amendment (1.17, Q174): two sentences added and one clause. Why, fix and position unchanged.

## JAV-ERR-006

A local variable that is assigned `new` of a JDK name from `java.io` that ends in `InputStream`, `OutputStream`, `Reader` or `Writer`, or of the JDK names `Scanner`, `Socket` or `ServerSocket`, in its declaration or in an assignment anywhere in the same method, and is closed by a `close()` call in a `finally` block of that method, is declared in a try-with-resources header instead. A constructor and an initialiser block count as a method, and a lambda belongs to the method that holds it. The `close()` call may stand anywhere in the `finally` block. A parameter is not a local variable, and each declaration of a name is a variable of its own.

*Change:* Amendment (1.17, Q174): three sentences added. Why, fix and position unchanged (the name token of the variable's declaration).

## JAV-ERR-007

A `finally` block contains no `return`, `break`, `continue` or `throw` that leaves it. Each jump statement is one finding. A `throw` inside the `try` block of an inner `try` that has a `catch` clause is not judged; a `throw` in that inner `try`'s `catch` clause or `finally` block is judged like any other, and so is every other `throw`. A jump that leaves only a lambda or a method of an anonymous class does not leave the `finally`.

*Change:* Amendment (1.17, Q174, Q176): three sentences added. Position row to add: the keyword of the jump statement (1.1). Why and fix unchanged.

## JAV-IMM-001

A private instance field with no annotation, and with an initialiser or an assignment in a constructor or initialiser, is `final`, unless the file assigns, increments or decrements that name anywhere else (as `name`, `this.name` or `other.name`) outside constructors and initialisers. Names are matched across the whole file, and a lambda in a constructor counts as part of the constructor. A field that is initialised and also assigned in a constructor, or assigned twice in one, is judged like any other.

*Change:* Amendment (1.17, Q178): `--` counts like `++`, and three sentences added. Why, fix and position unchanged.

## JAV-IMM-002

No `public` field is non-final, unless it has an annotation. A field of an interface or annotation type is `final` without the modifier.

*Change:* Amendment (1.17, Q178): one sentence added (implicit modifiers count).

## JAV-IMM-003

No `static` field is non-final. A field of an interface or annotation type is `static` and `final` without the modifiers.

*Change:* Amendment (1.17, Q178): one sentence added (implicit modifiers count).

## JAV-IMM-004

A `static final` field is not initialised with `new` of a JDK collection (`ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet`, `ArrayDeque`). The name must be a JDK name (Definitions). Only the initialiser expression itself is judged, not a `new` nested in a call. A field of an interface counts as `static final`.

*Change:* Amendment (1.17, Q178): two sentences added. Why, fix and position unchanged. IMM-004 keeps its own list, which has `ArrayDeque` and not `PriorityQueue`.

## JAV-IMM-005

A non-private method whose return type is a JDK collection (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or `ArrayDeque`) does not return a field of its own class directly: a bare `field` or `this.field` returned by the method itself, where a `return` inside a lambda is not counted. A static field counts, and a record component is not a field. A field initialised, or assigned in a constructor, with `List.of`, `Set.of`, `Map.of`, `Map.ofEntries`, or with a call whose name begins with `copy`, `unmodifiable` or `immutable` (`List.copyOf(x)`, `Collections.unmodifiableList(x)`, `copy(x)`), is not judged; only its initialiser and its constructors are looked at.

*Change:* Amendment (1.2 and 1.17, Q178): `Map.ofEntries` added to the exempt list, and the readings written. Why and fix unchanged (the fix of IMM-004 already names `Map.ofEntries`). The frozen IMM-A pass samples for `Map.ofEntries` contradict the approved text until this is applied.

## JAV-IMM-006

No field, record component or parameter has the type `Optional`, `OptionalInt`, `OptionalLong` or `OptionalDouble`. The name must be a JDK name (Definitions). An array or a varargs parameter is judged by its element type. A lambda parameter and the variable of an enhanced `for` are not judged. A declaration of several names (`Optional<String> a, b;`) is one finding.

*Change:* Amendment (1.17, Q178, Q180): Q180 (one finding for a declaration, at the type token) replaces the per-declarator part of Q178. Count row: add IMM-006 to the declaration row (1.1).

## JAV-OPT-001

A method whose return type is a JDK collection (`Collection`, `List`, `Set`, `Map`, `Queue`, `Deque`, `ArrayList`, `LinkedList`, `HashMap`, `LinkedHashMap`, `TreeMap`, `HashSet`, `LinkedHashSet`, `TreeSet` or `ArrayDeque`) or `Optional` has no `return null;`. The collection and `Optional` names count only as JDK names (Definitions): a `List` of another package is judged by OPT-002. Only the literal `return null;` is judged. A `return` in a lambda is not counted, and a `return null;` in a method of a local or an anonymous class belongs to that method. A method annotated `@Override` or `@Nullable`, simple or qualified, is exempt; a type-use annotation inside the type does not exempt it.

*Change:* Amendment (1.17, Q175): four sentences added. Why, fix and position unchanged.

## JAV-OPT-002

A method whose return type is a reference type other than the ones JAV-OPT-001 judges has no `return null;`, unless it is annotated `@Override` or `@Nullable`, simple or qualified. A `return` in a lambda is not counted. An array and `Map.Entry` are reference types, and a `List` that is not a JDK name is judged here. Only the literal `return null;` is judged, and a `return null;` in a method of a local or an anonymous class belongs to that method.

*Change:* Amendment (1.17, Q175): three sentences added. Why, fix and position unchanged.

## JAV-OPT-003

A conditional expression of the form `x != null ? x : d` or `x == null ? d : x`, as written, with `x` a name or a chain of field accesses from a name or `this` (`a.b.c`), is `Objects.requireNonNullElse(x, d)`. No other shape is judged.

*Change:* Amendment (1.17, Q175, Q183): two sentences added. Position row to add: the first token of the conditional expression (1.1).

## JAV-OPT-004

A `&&` chain of two or more tests of the form `a != null`, with `null` on the right, in which a later tested expression is built from an earlier tested one by its path (`a != null && a.b() != null`), is an `Optional` chain. A test written `null != a` and a bracketed operand are not tests. A chain is one finding, at its first test.

*Change:* Amendment (1.17, Q175, Q183): three sentences added. Position row to add: the first token of the first `!= null` test of the chain (1.1). Count row: add OPT-004 to the row for a `switch`, chain or loop. Not folded in (the author's, not Jon's): a run of tests cut by another operand is still a chain.

## JAV-OPT-005

A `get` on a variable declared in the file as a JDK `Map` is not compared with `null` in the same expression (`map.get(k) != null`, `map.get(k) == null`, `null != map.get(k)`). A name counts as a `Map` if any declaration of it in the file has the type `Map`, wherever that declaration is, and `this.name` is the same variable as `name`. The name must be a JDK name (Definitions).

*Change:* Amendment (1.17, Q175, Q183): two sentences added. Position row to add: the first token of the comparison; for `null != m.get(k)` the `null` (1.1).

## JAV-API-001

No use of the JDK types `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer`, as a declared type (an array by its element type), in `new`, in `extends` or `implements`, as a type argument, or as the bound of a type variable (`<T extends Vector<String>>`). No other use is judged: not a cast, an `instanceof`, a class literal, a static member access or a method reference (`Vector::new`). The name must be a JDK name (Definitions). Only the signature of a method annotated `@Override` is not judged, and its body is. This is a house choice resting on the JDK's own advice.

*Change:* Amendment (1.17, Q177, Q182): the text says the listed positions and the type-variable bound. Why, fix and position unchanged.

## JAV-API-002

No use of `java.util.Date`, `java.util.Calendar` or `java.util.GregorianCalendar`. The name must be a JDK name (Definitions). Every use of the name counts: a declared type (an array of the type too), `new`, a static call (`Calendar.getInstance()`), a class literal (`Date.class`), a method reference (`Date::new`), a type argument, the bound of a type variable and a pattern variable. The import line is not a use. This is a house choice resting on the JDK's own advice.

*Change:* Amendment (1.17, Q177, Q179): two sentences added. Position: the first token of the name. Why and fix unchanged.

## JAV-API-004

`System.exit`, `Runtime.getRuntime().exit` and `Runtime.getRuntime().halt` are called only in the `main` method of an application: the `main` declared directly in the top-level type. A lambda in `main` belongs to `main`, and a method of an anonymous or local class in it is a method of its own. The `Runtime` forms are judged only as written. `System` and `Runtime` must be JDK names (Definitions): `java.lang.System.exit(1)` is judged, and a type of the file that is called `System` is not the JDK type.

*Change:* Amendment (1.17, Q177): four sentences added. Why and fix unchanged. Position row to add: default, restated (1.1).

## JAV-API-005

No call of `exec` on `Runtime.getRuntime()` or on a variable declared `Runtime` in the file. A variable counts by the type written in its declaration, resolved over the whole file, and there is no inference for `var`. `this.runtime.exec(...)` is judged like `runtime.exec(...)`. `Runtime` must be a JDK name (Definitions).

*Change:* Amendment (1.17, Q177): three sentences added. Why and fix unchanged. Position row to add: default, restated (1.1).

## JAV-CONC-001

No `new Thread(...)` and no class that `extends Thread`. `Thread.ofVirtual()`, `Thread.ofPlatform()`, `Thread.startVirtualThread` and `Thread::new` are not judged. Also not judged: a `new Thread(...)` written as an argument of `addShutdownHook` on `Runtime.getRuntime()` (matched by name; `java.lang.Runtime` is accepted); a class of the file that `extends Thread` when the file passes `new` of that class to such a call, even if the file creates it elsewhere too; and a `new Thread(...)` in a method named `newThread`, where the innermost method that holds the creation decides (a lambda inside the method counts as the method, and a method of a local or anonymous class is a method of its own). A thread held in a variable and passed to the hook later is not followed. The names must be JDK names (Definitions).

*Change:* Amendment (1.7, Q188, Q189): the proposal's text. Why, fix and position unchanged.

## JAV-CONC-002

A `public` method is not declared `synchronized`. The modifiers decide: a method that has both is a finding in any type, a local or anonymous class included.

*Change:* Amendment (1.8, Q189): the proposal's text. Position row to add: the name token of the method (1.1).

## JAV-DOC-001

A `public` or `protected` type, method, constructor or field that is a member of a public or protected type (or is a public top-level type) has a Javadoc comment (`/** ... */`). A member of an interface or annotation type is public without the modifier, so it is covered. A method annotated `@Override` or `@java.lang.Override`, and an enum constant, are exempt. A `///` comment is an ordinary comment under Java 21 and does not count. A Javadoc comment belongs to a declaration when the token that follows the comment is the declaration's first token or one of its annotations or modifiers: blank lines and `//` and `/* */` comments before that token do not break the link, and a Javadoc comment placed between the annotations and the modifiers still belongs to the declaration. Of several Javadoc comments before one declaration, only the last belongs to it. `/**/` is an ordinary comment, and `/*** x */` is a Javadoc comment. A declaration of several variables (`public int a, b;`) with no Javadoc comment is one finding for each name.

*Change:* Amendment (1.9, Q185, Q187): the proposal's text, without the Q reference. Why, fix and position unchanged.

## JAV-DOC-002

The first sentence of every Javadoc comment, one that belongs to a declaration or a dangling one, is not empty, and every `@param`, `@return` and `@throws` tag has a description. A first sentence that consists only of an inline tag such as `{@inheritDoc}`, or only of HTML, is not empty. An `@exception` tag is not judged. A dangling empty comment is therefore a finding of DOC-002 and of DOC-005.

*Change:* Amendment (1.10, Q185, Q186): the proposal's text. Why, fix and position unchanged. Note: DOC-007 accepts an `@exception` tag as a `@throws` tag, while this rule does not judge its description.

## JAV-DOC-003

The Javadoc of a method or constructor that DOC-001 covers has one `@param` for each parameter, in order, and no other `@param` for a value. A tag for a type parameter, written `@param <T>`, is not counted and is allowed. The parameters of a compact constructor of a record are the components of the record, and a receiver parameter (`Type this`) is not a value parameter. A method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt.

*Change:* Amendment (1.11, Q186): the proposal's text. Why, fix and position unchanged.

## JAV-DOC-004

The Javadoc of a method that DOC-001 covers and that returns a value has a `@return` tag or an inline `{@return ...}` tag. A method returns a value when its return type is anything other than `void`: `Void` counts, and so does the element of an annotation type. A method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt.

*Change:* Amendment (1.12, Q186): the proposal's text. Why, fix and position unchanged.

## JAV-DOC-005

A `/** ... */` comment appears only directly before a declaration, and only a package, a type (a local type included), a field, a constructor, a method, an enum constant or an element of an annotation type may take one. A Javadoc comment anywhere else (before an initialiser block, an import, a parameter, a record component or a local variable) is dangling. A Javadoc comment belongs to a declaration as DOC-001 says: the token that follows it is the declaration's first token or one of its annotations or modifiers, and a comment between the annotations and the modifiers still belongs to it. Of several Javadoc comments before one declaration, only the last belongs to it and the others are dangling. A `package` declaration is a declaration, so a comment directly before it, as in `package-info.java`, is attached.

*Change:* Amendment (1.13, Q185 to Q187): the proposal's text, without the Q reference. Why, fix and position unchanged. The 'six confirmed assumptions' of Q186 are not in java-state.md and are not folded in.

## JAV-CMT-001

No commented-out code. The comment text is read after the comment markers. A run of `//` comments on adjacent lines, each alone on its line, is joined and read as one text; a `/* ... */` comment that is alone on its line is read as one text, with a leading `*` on each of its lines removed. A text is code when it parses completely as one or more Java statements or declarations (an `import` or a `package` is a declaration) and ends in `;` or `}`. A fragment that does not parse on its own, such as `// if (x) {`, is not judged. A run that mixes prose and code is judged as one text, so it does not parse and passes. A comment that follows code on the same line, a Javadoc comment (`/** ... */`) and a `///` comment are not judged.

*Change:* Amendment (1.3, Q190): the proposal's text; the `{` is dropped because a complete parse never ends with it, so no verdict changes. Why, fix and position unchanged.

## JAV-CMT-002

`TODO`, `FIXME` and `XXX` in a comment take the form `TODO(ABC-123): text`, naming a ticket and never a person, wherever the word stands in any comment (`//`, `/* */` or Javadoc). Each of the three words keeps its own name: the word, then `(`, a ticket, `)` and a colon. A ticket matches `[A-Z][A-Z0-9]*-[0-9]+`. The text after the colon may be empty. Only a whole upper-case word is judged: it is not next to a letter, a digit, `_` or `$` (`todo`, `TODOS` and `XXXL` are not judged).

*Change:* Amendment (1.4, Q191): the proposal's text. The word boundary (letter, digit, `_`, `$`) is as built and Jon confirmed it on 27 December 2026. Why, fix and position unchanged.

## JAV-CMT-003

No comment contains a marker that silences a tool, in any letter case: `NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`, `@formatter:on`, `fmt:off`, `fmt:on`. A marker counts anywhere in any comment (Javadoc included), as a substring written without a space inside it. A comment with one or more markers is one finding, at its first character.

*Change:* Amendment (1.5, Q192): the proposal's text. Count row to add: comment (a comment with several markers is one finding), CMT-003. Why and fix unchanged.

## JAV-CMT-004

No `@SuppressWarnings` and no `@SuppressFBWarnings` annotation, with any value, written simply or qualified (an annotation is judged by the last part of its name, so `@java.lang.SuppressWarnings` is judged). Each annotation is one finding, at its `@`.

*Change:* Amendment (1.6, Q192): the proposal's text. Why and fix unchanged.
