# Java decision 022. IMP-005, API-002 and API-006 allow the one use that needs them

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 5, 6, 7 and 8). The three changes only remove findings. It supersedes one sentence of the Q139 reading of IMP-005 and amends standard decisions C7 and D9.

## Decision

**IMP-005.** An import of a type of the package `com.sun.net.httpserver` itself, or of a member of such a type, is not judged. An import from a package inside it, such as `com.sun.net.httpserver.spi`, is judged. The rule still bans `sun.`, `com.sun.` and `jdk.internal.` otherwise.

**API-002.** A use of `Date`, `Calendar` or `GregorianCalendar` is not judged in the signature or the body of a method or constructor that itself converts between the old types and `java.time`: by a call of `toInstant` or `toZonedDateTime` (any receiver), or of `Date.from` or `GregorianCalendar.from` (JDK names). A lambda in it belongs to it, and a method of a local or an anonymous class is a method of its own. A use in a field, an initialiser or a method that does not convert is judged. The profiles change from every kind to A and L: **a file of kind test is no longer judged**, and API-002 leaves the test-file exemption as API-006 has it.

**API-006.** A call of `setAccessible` or `trySetAccessible` is not judged in a method or constructor that itself calls `getRecordComponents()`. A lambda in it belongs to it, and a method of a local or an anonymous class is a method of its own. A call in a field initialiser or an initialiser block of a local or an anonymous class is judged, even inside such a method (Jon, 31 December 2026).

## What it supersedes or amends

- **Q139**, which says "IMP-005 kept as written (bans every `com.sun` import)". That sentence no longer holds, and the same sentence in the standard's version history for 23 December 2026 stays as history.
- **Standard decision C7**, the list of rules that do not apply to a test file, gains API-002.
- **Standard decision D9**, which says that reflective containers cannot conform to API-006. A file that reads a record by reflection can now conform. Other reflective code still cannot.

## Why

- IMP-005: the package is a documented API of the JDK, in the module `jdk.httpserver`, unlike the internal packages the rule is for. The trial of 0.1.0 on 493 real files had 11 findings.
- API-002: a `Date` is needed only at the boundary with an API that still takes one, where the code converts. The trial had 8 findings.
- API-006: reading a record by reflection needs access to its accessors, because a record class need not be public. The trial had 3 findings.

## Alternatives not taken

- IMP-005 for the subpackage `com.sun.net.httpserver.spi` too. Rejected: name the one package until a finding shows a use of the subpackage.
- API-002 for a file that imports anything from `java.time` (the request, and the prototype). Rejected: a whole-file pass for one import is wider than the stated reason. It is simpler to read and may clear more findings, so the 493 files are to be run again.
- API-002 keeping the test profile and adding an exemption sentence. Rejected: a profile is clearer.
- API-006 for the whole file that calls `getRecordComponents()` (the request). Rejected: one file that reads a record should not be allowed to open the access of everything else it reflects on.

## What it costs

- The method scope is narrower than the request, so it may not clear all of the findings the request cleared. This is not yet shown (the 493 files are not run again). It is a proxy candidate for API-002 and API-006.
- A test file may use `Date` freely.
- The standard names `toZonedDateTime` and `GregorianCalendar.from`, which the source register does not list.

## Settled reading

How one file tells a type of `com.sun.net.httpserver` from a package inside it: the part of the name after `httpserver.` decides. If it starts with an upper-case letter it is a type and is not judged. If it starts with a lower-case letter it is a package inside it, such as `com.sun.net.httpserver.spi`, and is judged (Jon, 30 December 2026). Jon checked that all 11 findings in the reference repository import upper-case types. The text of IMP-005 says so.
