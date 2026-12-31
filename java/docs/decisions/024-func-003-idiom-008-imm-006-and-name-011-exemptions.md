# Java decision 024. FUNC-003, IDIOM-008, IMM-006 and NAME-011 each gain one exemption

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 12 and 13, and Jon's request for NAME-011). Each change only removes findings.

## Decision

- **FUNC-003.** A constructor of a record whose whole body is one call `this(...)` is exempt from the limit of 5 parameters, as the explicit canonical constructor already is. The trial of 0.1.0 on 493 real files had one finding.
- **IDIOM-008.** A `public` class whose constructor is `private` is not judged. A record's canonical constructor is as accessible as the record (JLS 8.10.4), so the class could not become a record without giving up the private constructor. One finding.
- **IMM-006.** A type written `Optional<?>`, with the simple name and an unbounded wildcard, is not judged. `Optional<? extends T>`, `java.util.Optional<?>`, `Optional` with any other argument and the three primitive forms are judged. An array of `Optional<?>` is judged by its element type, so it is not judged either. The exemption holds for a field, a record component and a parameter alike. One finding.
- **NAME-011.** A method named exactly `flatMap`, `andThen` or `orElse`, with any parameters, is not judged, as `builder(...)` is not. `orElseGet`, `orElseThrow` and every other name are judged as before, and `flat`, `and` and `or` are not added to the verb list. These are the JDK's own names for the methods that chain `Optional` and `Function` values. This was Jon's request.

## Alternatives not taken

- FUNC-003 for any statement that begins with the token `this` (the prototype). It also matches `this.x = y;`, which only a canonical constructor can have, and that is exempt already, so the practical effect is nil. The text says what is meant.
- IDIOM-008 for any constructor less accessible than its class, which also covers a package-private class with a private constructor, and a public class with a package-private or protected constructor. It is correct in principle but goes beyond the request and the evidence.
- IMM-006 for a parameter only. Rejected: the one finding is not visible to the drafter, so all three places stay. The qualified `java.util.Optional<?>` is not exempt.
- NAME-011 by adding `flat`, `and` and `or` to the verb list. Rejected: Jon asked for an exact-name exemption, like `builder(...)`, not a change to the verb list.

## What it costs

- NAME-011 still fails `orElseGet`, `orElseThrow` and `flatMapToInt`, which a type that offers the same chain would also use. Jon asked for three names only.
- IMM-006: a reader may ask why `Optional<?>` is exempt and `Optional<? extends T>` is not. The reason says that an `Optional<?>` names no element type and can only be tested for a value, so it is allowed. That is the standard's reading and not the JDK's.
- IDIOM-008 stays narrow: a package-private class with a private constructor is still reported.
