# Java decision 021. ERR-002 and ERR-004 judge less

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 3, 4 and 9). Both changes only remove findings.

## Decision

**ERR-004.** Two more cases are not judged, and in each the `throws` clause names `Throwable` and does not name `Exception`:

1. A method, never a constructor, whose access is not public or protected: one declared `private`, or one with no access modifier in a class, enum, record, anonymous class or enum constant body. A method of an interface with no access modifier is public, so it does not qualify.
2. The one abstract method of an interface annotated `@FunctionalInterface`. A `default`, `static` or `private` method of that interface is judged as before. `FunctionalInterface` must be a JDK name.

A `throws Exception` is judged in every case. A clause that lists both names is judged, and is still one finding.

**ERR-002.** A `catch` of a `try` whose body is only one call of `close()` with no arguments, with or without a receiver, is not judged, as ERR-001 reads it. The other clause of ERR-001, a `try` with a resource header, is not copied.

## Why

- ERR-004: a method that is not public API is called by code that can see its body, and the one method of a functional interface exists so that a lambda may throw what its body throws. The trial of 0.1.0 on 493 real files had 26 findings of this kind.
- ERR-002: a `try` that only closes a resource has no other fault to hide. ERR-001 already lets its `catch` pass, and the two rules should agree. The trial had one finding.

## Alternatives not taken

- ERR-004 for a constructor with a non-public access. Rejected: the request says "method", and the prototype's wider reading exempted constructors too.
- ERR-004 for any method of a `@FunctionalInterface`, a `default` or `static` one included (the prototype). Rejected: the reason fits the abstract method only.
- ERR-002 with the resource-header clause of ERR-001 as well. Rejected: the request names the `close()` clause only.

## What it costs

- The asymmetry is as requested: `throws Throwable` is exempt in these cases and `throws Exception`, the narrower type, is not. Jon approved the request as written. It is recorded here because a reader will find it odd.
- A package-private method that declares `throws Throwable` is no longer reported, although other files of its package may call it and one file cannot see them.

## Settled reading

A method with no access modifier in the body of an anonymous class is package-private like the same method in the four other bodies, so it is exempt too (Jon, 30 December 2026). The text of ERR-004 names the anonymous class body beside the others.
