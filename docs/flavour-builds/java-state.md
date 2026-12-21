# java: state

Where the build is now. Overwritten as it moves; the history is in java-journal.md.

**Phase:** S, the standard.
**Next action:** start the standard-drafter (stage: draft). `java-standard-initial-thoughts.md` still says the proxy set has no Java 21 code (risk 7, decision 8); the drafter is told this is out of date.
**Waiting on Jon:** nothing now. The standard's open decisions come when the drafter reports.

## Readings
None yet.

## Jon's inputs to the researcher and standard-drafter (21 December 2026)
Baseline Java 21 (JDK 21.0.13.1 installed on this machine as the dev-only oracle). The checker stays standard-library Python.

- A. Complexity at most 8 per method, as Python (Repository decision 003).
- B. Interfaces over concrete types: a fixed list of JDK concrete collection types in fields, parameters and returns; same file only.
- C. Modern idioms: records, switch expressions, `instanceof` patterns, text blocks, method references; loop-to-stream only in narrow shapes.
- D. Functional interfaces: custom one-method interfaces that duplicate `java.util.function`; anonymous classes to lambdas; lambdas to method references.
- E. Single responsibility by proxies only (method count, field count, lines, lack of cohesion, names such as Manager and Util). Thresholds tunable. The rationale must not claim to prove single responsibility.
- Firm additions: exceptions (no empty catch, no catch of Throwable or Exception, no printStackTrace, no throws Exception, no bare RuntimeException without a cause); immutability and null (final fields, no public non-final fields, no mutable static state, no Optional as a field or parameter, no null returns for collections or Optional, unmodifiable returns); Optional where null is used (return null in a reference-returning method, null-check ternary with a default, null-check chains, `map.get` then a null check; Optional for return values only); banned legacy APIs (Vector, Hashtable, StringBuffer, Date, Calendar, finalize, System.exit outside main, Runtime.exec, setAccessible); method shape (maximum parameters, length and nesting depth, no boolean flag parameters, no magic numbers).
- Propose, then test with the proxy-tester: raw types; wildcard and unused imports; try-with-resources; `@Override` and `@FunctionalInterface`; naming, one top-level type per file, package matches path, Javadoc on public API, no commented-out code; enums and sealed types with pattern switch; basic concurrency (no raw Thread, no synchronized public method).
- The researcher starts from the Python and Bash rule families (complexity, size, naming, comments).

## Names (confirmed by Jon, 21 December 2026)
Name `java`, folder `java/`, package `javacheck`, rule prefix `JAV-`, suffix `.java`, plugin `java-standard`, tag prefix `java-v`, comment marker `// java-kind:`, interpreter `python3.12`.

## Agent models (Jon, 21 December 2026, commit f249620f)
Drafter and architect on sonnet high; parser builder and rule implementer on sonnet medium.

## Decisions taken (Jon, 21 December 2026)
- One Java 21 baseline; no Java 17 standard version.
- Real files approved: spring-petclinic, jsoup, langchain4j-core, Tomcat (`coyote` and `catalina`, commit b8eff30a) as proxy; Helidon webserver and gson held back. Downloaded under `.agent/real-files/`, 1,539 files in the manifest (proxy 1,332; held-back 207). Held-back files are not opened.

## Families in flight
None yet.
