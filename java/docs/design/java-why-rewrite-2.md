# Java standard: proposed wording, second set

Status: proposal of 30 December 2026. **Approved by Jon one question at a time on 30 December 2026 and applied**, with these differences from the proposal below: the fix sentences go in the fix (as proposed); the MD2 and MD4 sentence of JAV-SEC-002 is the strict one from RFC 6149 and RFC 6150 ("MD2 and MD4 are obsolete: the IETF has retired both because of known attacks on their collision and one-way resistance."); JAV-IDIOM-011 and JAV-API-010 are left as they are.

This follows `java/docs/design/java-why-rewrite.md`, whose 22 reasons and `java-fix-rewrite.md`, whose 3 fixes Jon approved and applied. It settles the open items of that note, in four groups: wording of a `text` or a `fix`, build notes in a `text`, three reasons left as they were, and harm gaps.

## How to read this

- **Copied exactly.** The "Current" fields are the values in `java/docs/rules-approved.json`, with the JSON escapes removed (`"AES"`, not `\"AES\"`).
- **Unchanged** under a "Proposed" field means that field stays as it is.
- **Where a new sentence goes.** A new sentence goes in the `fix` wherever it can, because the `text` has a golden sample for each clause (AC6), and a new clause in a `text` would need new samples. The `text` changes in this note only by losing a sentence, and a deleted sentence is not a clause of the behaviour.
- **Behaviour.** Every proposed wording describes what the checker already does. I read the rule's code for SEC-001 to SEC-003, DOC-007, API-010 and the first-word function of NAME-011, and the standard's pinned list. Nothing here changes what a rule finds. A change that would is listed apart, under "Needs a decision".
- **Word counts** of the proposed reasons were made by hand, and each is at most 63 words.

## 1. Wording of a text or a fix

### JAV-NAME-011: A method name starts with a verb

- **Change:** the `fix` says where the verb list is, that a word not on it is reported, and that the check cannot judge the choice of verb. `text` and `why` are unchanged.

**Current text:**

> A method name starts with a verb: its first word, the letters before the first upper-case letter, digit or underscore, is one of the verbs of the pinned list (Definitions). A name that does not start with a lower-case letter has an empty first word, which is not a verb, so it is a finding. Not judged: a constructor; a method annotated `@Override`; a method named `main`; `equals(Object)`, `hashCode()` and `toString()`, with or without `@Override`, and the exemptions for `equals(Object)` and `@Override` also apply when they are written `equals(java.lang.Object)` and `@java.lang.Override`; `builder(...)` with any parameters; a method declared in an annotation type (`@interface`), such as `String[] value()`; a method whose first word is `on` or `new` (`onResponse`, `newBuilder`); a method with no parameters that returns a value (its return type is not `void`), so that only a `void` method and a method with parameters are judged; a method with no parameters whose name is the name of a field or record component of its own class (a record's accessors); and every method of a type whose name ends in `Builder`, because a fluent builder names a method for what it sets, `name(String)`. A method of an anonymous class or of an enum constant body is judged like any other method.

**Current why:**

> A method does something, so a name that starts with a verb tells the reader what it does. A name with no verb, such as `account`, could belong to a field or a type as well as a method, so the reader cannot tell them apart by the name.

**Current fix:**

> Rename the method to start with a verb that says what it does: `setAccount(Account account)`, not `account(Account account)`; `addItem(Item item)`, not `item(Item item)`. A method that implements a method of a supertype carries `@Override`.

**Proposed text:** Unchanged.

**Proposed why:** Unchanged.

**Proposed fix:**

> Rename the method so that its first word is a word on the standard's verb list (Definitions, Pinned lists, Verbs): `setAccount(Account account)` and `addItem(Item item)` start with `set` and `add`. The check compares the first word with that fixed list and nothing else. It cannot tell whether the verb you chose says what the method does, and a real verb that is not on the list is reported too. A method that implements a method of a supertype carries `@Override`.

Notes:

- The old fix showed a name that fails (`account(Account account)`) in backticks. The proposed fix shows only code that passes, so a copied example gives no finding.
- "A word on the standard's verb list" and not "a verb": the list also holds `as`, `can`, `from`, `has`, `is`, `of`, `should`, `to` and `with`, which are not verbs.
- Behaviour matches: `names.first_word` takes the letters before the first capital, digit or underscore, and the rule compares it with the pinned list. I did not find the module that holds the NAME-011 class, so its code and its golden samples are not read (see the end).

### JAV-SEC-002: No weak digest in `MessageDigest.getInstance`

- **Change:** the `fix` says that a digest used only as a checksum is flagged too, and why. `text` and `why` are unchanged.

**Current text:**

> `MessageDigest.getInstance` is not called with a string literal that names `MD2`, `MD4`, `MD5`, `SHA-1` or `SHA1`, in any letter case. A text block counts as a string literal. `MessageDigest` must be a JDK name (Definitions).

**Current why:**

> Someone can build two different inputs that give the same SHA-1 or MD5 digest (a short fingerprint of the input). That is why neither should be used for a digital signature.

**Current fix:**

> Use `MessageDigest.getInstance("SHA-256")` or a stronger digest. NIST names the SHA-2 and SHA-3 families as approved.

**Proposed text:** Unchanged.

**Proposed why:** Unchanged.

**Proposed fix:**

> Use `MessageDigest.getInstance("SHA-256")` or a stronger digest. NIST names the SHA-2 and SHA-3 families as approved. This holds for a digest used only as a checksum too: one file cannot tell a checksum from a signature, so the rule flags the algorithm name either way.

Notes:

- The code reads only the algorithm name given as a literal (`_weak_digest`), so a checksum use is flagged, as the sentence says.
- **MD2 and MD4.** No registered source names either: RFC 6151 speaks of MD5 only and NIST's page does not mention MD2, MD4 or MD5. The reason therefore gives none for them, and a user flagged for `MD2` is told nothing about it. The options, with the recommended one first:
  - **Option 1 (recommended): find a source, then write the reason.** The researcher registers and reads the IETF documents that, as I recall, moved MD2 (RFC 6149) and MD4 (RFC 6150) to historic status. I have not read them and they are not in the register, so they are leads to verify and not citations. If they say so, the reason gains one sentence for the two names. No behaviour changes. Until then, the rule stays as it is.
  - **Option 2: say plainly that no separate reason is given.** Add to the `fix`: "`MD2` and `MD4` are flagged by name with the others; the standard gives no separate reason for them." It is honest, and it leaves the gap in view.
  - **Option 3: remove `MD2` and `MD4` from the rule.** Every name left then has a source. This changes behaviour (the list, the goldens, a changelog entry), so it is under "Needs a decision" and not proposed here.

### JAV-SEC-003: No `new ObjectInputStream(...)`

- **Change:** the `fix` says that every `new` of `ObjectInputStream` is a finding and that a serialisation filter does not satisfy the rule. The `why` gains one sentence that the sources support. `text` is unchanged.

**Current text:**

> No `new ObjectInputStream(...)`. `ObjectInputStream` must be a JDK name (`java.io`). A named class that extends it is not judged; an anonymous class `new ObjectInputStream(in) { ... }` is judged like the plain `new`.

**Current why:**

> Turning bytes back into objects (deserialising) is inherently dangerous when the bytes come from a source that is not trusted, and should be avoided.

**Current fix:**

> Read a data format that carries no code, such as JSON, with a library that reads it.

**Proposed text:** Unchanged.

**Proposed why** (36 words):

> Turning bytes back into objects (deserialising) is inherently dangerous when the bytes come from a source that is not trusted, and should be avoided. A program that reads untrusted data this way is open to attack.

**Proposed fix:**

> Read a data format that carries no code, such as JSON, with a library that reads it. Every `new` of `ObjectInputStream` is a finding, because one file cannot show that the bytes it reads are trusted. A serialisation filter does not satisfy the rule.

Notes:

- **Not "every use of the constructor".** The rule sees a `new` expression only (`Sec003` handles `ClassCreation`). A constructor reference (`ObjectInputStream::new`) and a named subclass that calls `super(in)` are not judged, and the `text` says the second. So the wording is "every `new` of `ObjectInputStream`". This differs from the brief's words and is raised.
- **A filter.** The code never looks for a filter, so one set on the stream or in the program changes nothing. The sentence matches.
- **A concrete harm.** The sources support only "open to attack" (the JDK page on serialisation filtering) and "inherently dangerous" (the `ObjectInputFilter` page). The register says that the filtering page "does not explain the mechanics of the vulnerability". A harm such as the running of an attacker's code is not in any registered source, so I did not add it. It is a question for Jon (see the end).

### JAV-DOC-007: Javadoc has a `@throws` for each type in the `throws` clause

- **Change:** the `fix` says that every type in the `throws` clause needs a tag, a checked exception or not. `text` and `why` are unchanged.

**Current text:**

> The Javadoc of a method or constructor that DOC-001 covers has a `@throws` (or `@exception`) tag for each type named in its `throws` clause, by simple name or qualified. A method annotated `@Override` or `@java.lang.Override`, and a comment that contains `{@inheritDoc}`, are exempt. A type named twice in the clause needs one tag.

**Current why:**

> Without a `@throws` tag, a caller must open the code to learn why the method can fail with that exception.

**Current fix:**

> Write `@throws IOException when the file cannot be read`.

**Proposed text:** Unchanged.

**Proposed why:** Unchanged.

**Proposed fix:**

> Write one `@throws` tag for each type in the `throws` clause, whether the exception is checked or not: `@throws IOException when the file cannot be read`.

Notes:

- The code (`_thrown_names`, `_tagged_types`) reads the names in the clause and the tags, and never asks whether a type is checked, so the wording matches.
- The rule judges the types in the clause only. An unchecked exception that the method throws but does not declare is not judged, and the fix does not say so.
- The code makes one finding for each comment that lacks a tag, at the comment, and not one for each missing type. The `text` says "for each type", so a user with two missing tags sees one finding. This note does not change that, and the standard's "How findings are reported" section should say it if it does not already.

## 2. Build notes removed from a text

In each of these the proposed `text` is the current `text` less one sentence. `why` and `fix` are unchanged.

### JAV-API-001: No use of the JDK legacy types

- **Change:** the last sentence of the `text` is deleted.

**Current text:**

> No use of the JDK types `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer`, as a declared type (an array by its element type), in `new`, in `extends` or `implements`, as a type argument, or as the bound of a type variable (`<T extends Vector<String>>`). No other use is judged: not a cast, an `instanceof`, a class literal, a static member access or a method reference (`Vector::new`). The name must be a JDK name (Definitions). Only the signature of a method annotated `@Override` is not judged, and its body is. This is a house choice resting on the JDK's own advice.

**Current why:**

> The JDK documentation itself recommends `ArrayList`, `HashMap`, `ConcurrentHashMap` and `StringBuilder` over these, which lock every call whether or not it needs it.

**Current fix:**

> Declare `List`, `Deque` or `Map` and create `new ArrayList<>()`, `new ArrayDeque<>()` or `new HashMap<>()`, or use `StringBuilder`; use `ConcurrentHashMap` for a map shared between threads.

**Proposed text:**

> No use of the JDK types `Vector`, `Hashtable`, `Stack`, `Dictionary` or `StringBuffer`, as a declared type (an array by its element type), in `new`, in `extends` or `implements`, as a type argument, or as the bound of a type variable (`<T extends Vector<String>>`). No other use is judged: not a cast, an `instanceof`, a class literal, a static member access or a method reference (`Vector::new`). The name must be a JDK name (Definitions). Only the signature of a method annotated `@Override` is not judged, and its body is.

**Proposed why:** Unchanged.

**Proposed fix:** Unchanged.

### JAV-API-002: No `java.util.Date`, `Calendar` or `GregorianCalendar`

- **Change:** the last sentence of the `text` is deleted.

**Current text:**

> No use of `java.util.Date`, `java.util.Calendar` or `java.util.GregorianCalendar`. The name must be a JDK name (Definitions). Every use of the name counts: a declared type (an array of the type too), `new`, a static call (`Calendar.getInstance()`), a class literal (`Date.class`), a method reference (`Date::new`), a type argument, the bound of a type variable and a pattern variable. The import line is not a use. This is a house choice resting on the JDK's own advice.

**Current why:**

> The `java.time` package replaces them, and its types are immutable and say what they hold.

**Current fix:**

> Use `Instant`, `LocalDate`, `LocalDateTime` or `ZonedDateTime` from `java.time`.

**Proposed text:**

> No use of `java.util.Date`, `java.util.Calendar` or `java.util.GregorianCalendar`. The name must be a JDK name (Definitions). Every use of the name counts: a declared type (an array of the type too), `new`, a static call (`Calendar.getInstance()`), a class literal (`Date.class`), a method reference (`Date::new`), a type argument, the bound of a type variable and a pattern variable. The import line is not a use.

**Proposed why:** Unchanged.

**Proposed fix:** Unchanged.

### JAV-STRUCT-007: One top-level type in a file

- **Change:** the last sentence of the `text` is deleted, "house convention" and the note on the language with it.

**Current text:**

> The file declares exactly one top-level type (class, interface, enum, record or annotation). A file named `package-info.java`, which declares none, is exempt; any other file with no top-level type fails. Each top-level type after the first is a finding. This is a house convention: the language requires a file name only for a public type.

**Current why:**

> One type per file means a type is found by its file name, and a file has one subject.

**Current fix:**

> Move each further top-level type into its own file, or nest it in the main type.

**Proposed text:**

> The file declares exactly one top-level type (class, interface, enum, record or annotation). A file named `package-info.java`, which declares none, is exempt; any other file with no top-level type fails. Each top-level type after the first is a finding.

**Proposed why:** Unchanged.

**Proposed fix:** Unchanged.

Notes:

- I deleted the whole sentence and not only "This is a house convention". The rest ("the language requires a file name only for a public type") is the same kind of note: it says how the rule differs from the language and is not a rule.
- Decision B6 says the convention is "stated in the rationale". The `why` does not state it, and after the earlier rewrite no text shown to the user does. The statement then lives only in the decisions file. An alternative is to keep "The language requires a file name only for a public type." as a plain fact. I recommend the deletion.

### JAV-ANN-001: Annotations stand on a line of their own

- **Change:** the sentence that compares the rule with the Google Java Style Guide and Checkstyle is deleted.

**Current text:**

> The annotations that stand before the modifiers of a type, method or constructor declaration are each on a line of their own: nothing but white space or a comment is on the line before the annotation's first token, and nothing but a comment is after its last token. A type or a constructor that has no modifier is judged too (`@Entity class Order {`, `@Inject Service(Dep dep) {`). This is stricter than the Google Java Style Guide and than the defaults of Checkstyle's `AnnotationLocation`, which let one annotation without parameters share the line. Not judged: an annotation that follows a modifier (`public @Nullable String name()`); a leading annotation of a method that has no modifier (`@Nullable String find(String key);` in an interface); an annotation on a parameter, a local variable, a record component, an enum constant or a field; and an annotation inside a type (`List<@Nullable String>`).

**Current why:**

> When an annotation shares a line with the declaration, adding or removing the annotation changes the declaration's line as well. On its own line, a diff that adds or removes it touches that one line.

**Current fix:**

> Put each annotation on a line of its own, above the modifiers.

**Proposed text:**

> The annotations that stand before the modifiers of a type, method or constructor declaration are each on a line of their own: nothing but white space or a comment is on the line before the annotation's first token, and nothing but a comment is after its last token. A type or a constructor that has no modifier is judged too (`@Entity class Order {`, `@Inject Service(Dep dep) {`). Not judged: an annotation that follows a modifier (`public @Nullable String name()`); a leading annotation of a method that has no modifier (`@Nullable String find(String key);` in an interface); an annotation on a parameter, a local variable, a record component, an enum constant or a field; and an annotation inside a type (`List<@Nullable String>`).

**Proposed why:** Unchanged.

**Proposed fix:** Unchanged.

### JAV-FUNC-001: Cyclomatic complexity of at most 8

- **Change:** "(Repository decision 003)" is deleted. The Checkstyle version stays, on a reading of Jon's: see the notes.

**Current text:**

> The cyclomatic complexity of a method, constructor or initialiser (static or instance) is at most 8 (Repository decision 003). It is counted as Checkstyle 14.5.0 counts it with its default settings: 1, plus 1 for each `switch` (statement or expression), each `case` label (a label that lists several constants counts once, and `case null, default` counts once; a plain `default` counts 0), each `when` guard, each `if`, `for` (plain or enhanced), `while`, `do`, `catch`, `?:`, `&&` and `||` in its body. `else`, `try`, `finally`, `break` and `continue` count 0. The decision points in the bodies of its lambdas count in the method that holds them. The body of a class declared inside it (a local class, an anonymous class, or a local record, enum or interface) is not counted in it, and each such body is counted on its own. A compact constructor of a record is a constructor.

**Current why:**

> Each branch is another path a reader must hold in mind, and a method with many is hard to read and to test.

**Current fix:**

> Split the method, or replace a chain of branches with a `switch` expression or a small method.

**Proposed text:**

> The cyclomatic complexity of a method, constructor or initialiser (static or instance) is at most 8. It is counted as Checkstyle 14.5.0 counts it with its default settings: 1, plus 1 for each `switch` (statement or expression), each `case` label (a label that lists several constants counts once, and `case null, default` counts once; a plain `default` counts 0), each `when` guard, each `if`, `for` (plain or enhanced), `while`, `do`, `catch`, `?:`, `&&` and `||` in its body. `else`, `try`, `finally`, `break` and `continue` count 0. The decision points in the bodies of its lambdas count in the method that holds them. The body of a class declared inside it (a local class, an anonymous class, or a local record, enum or interface) is not counted in it, and each such body is counted on its own. A compact constructor of a record is a constructor.

**Proposed why:** Unchanged.

**Proposed fix:** Unchanged.

Notes:

- **Does the count need the version?** No. The text lists every construct that counts 1 and every one that counts 0, and the code says the same of itself ("the Checkstyle 14.5.0 count that FUNC-001 spells out"). The list is the definition.
- **Why I keep it.** Decision B1 and reading E6 record Jon's instruction to name the version in the rule text. Removing it reverses that, so it is Jon's to decide. Recommended: keep it and drop the decision number only.
- **Reading, if Jon prefers it without the version:** "It is counted as follows: 1, plus 1 for each `switch` ...". The standard's own "Complexity" definition names the version too, and would be changed to match.

## 3. Reasons left as they were

These three were not in the 22 reasons. Each new reason is at most 63 words, has no build note and makes no claim the old reason did not.

### JAV-CLS-007: A private member is used

- **Change:** the reason loses the cross-reference to API-006 and the two tools. `text` and `fix` are unchanged.

**Current text:**

> A `private` field or method of a type is used somewhere in the file: its name appears as an identifier outside its own declaration (`name`, `this.name`, `other.name`, `name(...)`, `::name`). A local variable or parameter of the same name counts as a use, and all overloads of one method name count together, so only a name that appears nowhere else is reported. Not judged: a member that has any annotation, a field named `serialVersionUID`, a method named `readObject`, `readObjectNoData`, `readResolve`, `writeObject` or `writeReplace`, and a constructor. A field that is assigned but never read is not judged.

**Current why:**

> No other file can refer to a private member, so one that this file never refers to is dead code, unless reflection or a framework reaches it. The exemption for an annotated member covers the usual frameworks. A reflective use with no annotation cannot conform, as for API-006. PMD (`UnusedPrivateField`, `UnusedPrivateMethod`) and Checkstyle (`UnusedPrivateField`) have checks of this kind.

**Current fix:**

> Delete the member.

**Proposed text:** Unchanged.

**Proposed why** (50 words):

> No other file can refer to a private member, so one that this file never refers to is dead code, unless reflection or a framework reaches it. An annotated member is not judged, which covers the usual frameworks. A member that only reflection reaches, with no annotation, is still reported.

**Proposed fix:** Unchanged.

Notes: the last sentence is the old "cannot conform" put plainly, so a user whose member is reached by reflection knows why it is reported. The serialisation names of the `text` are not repeated: the `text` says them.

### JAV-ANN-003: A single `value` argument has no name

- **Change:** the reason loses the section number and Checkstyle.

**Current text:**

> An annotation whose only argument is named `value` is written without the name: `@Retention(RetentionPolicy.RUNTIME)`, not `@Retention(value = RetentionPolicy.RUNTIME)`.

**Current why:**

> The language defines a short form for exactly this case: one value in parentheses stands for a pair named `value` (JLS 9.7.3), so the longer form says the same in more words. Checkstyle's `AnnotationUseStyle` prefers the short form by default.

**Current fix:**

> Delete `value =`.

**Proposed text:** Unchanged.

**Proposed why** (34 words):

> The language gives a short form for an annotation with one argument named `value`: the value alone in the parentheses stands for the whole pair. The longer form says the same in more words.

**Proposed fix:** Unchanged.

### JAV-ANN-004: A one-element array has no braces

- **Change:** the reason loses the section number and Checkstyle, and the trailing comma that only Checkstyle supported.

**Current text:**

> An annotation argument that is an array with exactly one element is written without braces: `@Target(ElementType.TYPE)`, not `@Target({ElementType.TYPE})`, and `roles = "admin"`, not `roles = {"admin"}`. A trailing comma does not make a second element. An empty array `{}` and an array of two or more elements are not judged. The same holds for the default value of an element in an annotation type.

**Current why:**

> The language lets a single value stand for an array of one element (JLS 9.7.1), so the braces add nothing. Checkstyle's `AnnotationUseStyle` reports them by default, in its style `compact_no_array`, and also reports a trailing comma in an array value.

**Current fix:**

> Delete the braces, and the trailing comma if there is one.

**Proposed text:** Unchanged.

**Proposed why** (21 words):

> The language lets a single value stand for an array of one element, as in `@Target(ElementType.TYPE)`, so the braces add nothing.

**Proposed fix:** Unchanged.

Notes: the old reason gave the trailing comma only as something Checkstyle reports. The rule treats `{A,}` as an array of one element, so the same sentence covers it, and the `fix` still says to delete the comma. I added no claim about the comma.

## 4. Harm gaps

### JAV-SEC-001: No key, password or initialisation vector in the file

- **Change:** the reason now speaks of a key or a password, and of an initialisation vector, as the rule judges all three. The `fix` says "key or password". `text` is unchanged.

**Current text:**

> The key, password or initialisation vector of a cipher is not written in the file: the first argument of `new SecretKeySpec(...)`, `new PBEKeySpec(...)` and `new IvParameterSpec(...)` is not a string literal, a call of `getBytes` or `toCharArray` on a string literal, or an array creation with an initialiser. A text block counts as a string literal. A call of `getBytes` on a call, as in `"..".trim().getBytes()`, is not judged. The names must be JDK names (Definitions).

**Current why:**

> A key in the source goes into every copy of the program and of its history, so anyone with a copy can read it, and it cannot be changed without a release. Keep keys outside the code or generate them randomly, and generate an initialisation vector (the starting value of a cipher) randomly.

**Current fix:**

> Read the key from a key store or the environment and pass it in: `new SecretKeySpec(keyBytes, "AES")`. Generate an initialisation vector with `SecureRandom`.

**Proposed text:** Unchanged.

**Proposed why** (63 words):

> A key or password in the source goes into every copy of the program and its history, so anyone with a copy can read it, and it cannot be changed without a release. Keep both outside the code, or generate a key randomly. An initialisation vector (the starting value of a cipher) in the source is the same every time: generate it randomly.

**Proposed fix:**

> Read the key or password from a key store or the environment and pass it in: `new SecretKeySpec(keyBytes, "AES")`. Generate an initialisation vector with `SecureRandom`.

Notes:

- **Key and password.** The harm ("every copy", "anyone with a copy can read it", "cannot be changed without a release") is the mechanism of a value held in the source, and it holds for a password as it does for a key. The PMD page, as the register reads it, speaks of keys, and its passing examples load "a key or password" from external properties. So a password is covered by the same sentence, on that support.
- **Initialisation vector.** No registered source gives a harm. PMD's `InsecureCryptoIv` gives only the guidance to generate it randomly. So the reason says what is true of the written value ("the same every time") and gives the guidance, and names no harm. This is a question for Jon (see the end).
- The count is exactly at the limit of 63.

### JAV-API-010: A character set is named where text and bytes meet

- **Change:** none proposed. The current wording can stand.

The reason describes what the checker finds: text turned into bytes, or bytes into text, with no character set named, relying on a default the code does not show. That matches the code (`getBytes()` on a `String`, `new FileReader(x)` and `new FileWriter(x)` with no set, and `new String(x)` of a `byte[]` name). The reason names no harm other than that the reader cannot see which set is meant, and that is the old claim: from Java 18 the default is UTF-8, so the rule asks for it to be written. A stronger harm is in the sources (the default can be changed with `file.encoding`, and `COMPAT` brings back a platform default; `getBytes()` is unspecified for text the default cannot encode), but the old reason did not claim it, so it would be a new claim for Jon to choose. I recommend leaving the wording.

### JAV-IDIOM-011: No `+=` on a `String` in a loop

- **Change:** none proposed. The current wording can stand.

The reason gives the old claim and no more: a `String` cannot be changed, each `+=` makes a new one, and a `StringBuilder` is made for text that changes. The `String` page of the JDK supports each of those, and it gives no cost, so the reason claims none. One point is open: the reason says "in a loop of many steps it is the clearer form", while the rule flags a `+=` in any loop, and one file cannot know how many steps it takes. Dropping "of many steps" would match the rule better, but it changes the old claim, so I leave it for Jon (see the end).

## Needs a decision

These would change what a rule finds, or reverse an earlier decision. They are out of scope for this note and none is proposed as wording.

- **JAV-SEC-002, remove `MD2` and `MD4`** (option 3 above). Changes the list the rule judges, its goldens and the changelog.
- **JAV-FUNC-001, drop the Checkstyle version from the rule text.** Reverses Jon's instruction in decision B1 and reading E6. A wording change only, but his to make.
- **JAV-SEC-003, judge `ObjectInputStream::new` and a subclass that calls `super(in)`, or allow a `new` when a filter is set.** Either would change the rule. The brief's wording ("every use of the constructor is banned") fits the first change and not what the checker does today. Not proposed.
- **JAV-NAME-011, add a verb to the pinned list.** A user whose method starts with a real verb that is not listed gets a finding and has no way round it but another word. Changing the list is a change to the rule.

## Questions for Jon

- **JAV-SEC-002, MD2 and MD4.** Option 1 (find a source first, recommended), option 2 (say no separate reason is given) or option 3 (remove the names)?
- **JAV-SEC-003, the harm.** The sources support "open to attack" only, and that is in the proposed reason. A concrete harm such as the running of an attacker's code needs a source: the `ObjectInputFilter` page points to the serialisation section of the Secure Coding Guidelines for Java SE, which the researcher could register. Add the sentence "open to attack" (recommended), and ask for the source if a concrete harm is wanted?
- **JAV-SEC-001, the initialisation vector.** No source gives the harm of a fixed one. Accept a reason that says it is "the same every time" and gives the guidance (recommended), or ask the researcher for a source?
- **JAV-SEC-001, the password.** Accept that the harm of a key in the source is also the harm of a password, on the support of PMD's passing examples (recommended)?
- **JAV-FUNC-001.** Keep "Checkstyle 14.5.0" and drop the decision number (recommended, as B1 and E6), or drop both?
- **JAV-STRUCT-007.** Delete the whole sentence (recommended), or keep "The language requires a file name only for a public type."?
- **JAV-NAME-011, SEC-002, SEC-003 and DOC-007.** Is it right to put the new sentences in the `fix` and not in the `text`? A new clause in a `text` needs a golden sample, a sentence in a `fix` does not. Recommended: the `fix`.
- **JAV-IDIOM-011.** Leave "in a loop of many steps" (recommended, the old claim) or write "in a loop"?
- **JAV-API-010.** Leave the reason (recommended), or add the stronger harm from the sources as a new claim?

## What was and was not checked

- The source register check (`source_register check`) passed.
- I read the code of SEC-001 to SEC-004, DOC-001 to DOC-007, API-009, API-010 and `names.first_word`. I did not find the module that holds the NAME-011 class or the IDIOM-011 class, so their code is not read, and their wording rests on the rule text and the standard. I read no golden sample.
- The Markdown check of this file was not run, and `rules_lint` was not run on the proposed wording: my commands do not include them for this file. The file was written to the Markdown standard by reading it.
- If Jon approves a change to a `text`, it needs a changelog entry, a check that each clause still has a sample, a re-freeze if a freeze covers it, and the regeneration of `rules.json` and the standard's tables. A change to a `why` or a `fix` needs the regeneration.
