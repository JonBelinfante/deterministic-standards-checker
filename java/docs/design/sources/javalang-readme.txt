Kind: summary in the researcher's words of the javalang repository record and README; nothing is quoted except the repository's own one-line description.
Source: https://raw.githubusercontent.com/c2nes/javalang/master/README.rst (also https://api.github.com/repos/c2nes/javalang). Retrieved 2026-12-21.

- javalang is a pure Python lexer and parser for Java, MIT licence, last pushed on 17 September 2023, not archived.
- Its README says it targets Java 8, with its grammar based on the Java SE 8 specification. It lexes >> and >>> as separate > tokens and settles the generics ambiguity in the parser.
- Consequence noted by the researcher: a pure-Python Java parser is feasible (one exists), but the available one stops at Java 8: no var, records, sealed types, switch expressions, text blocks or patterns. It is also a third-party package, which the checker may not use. The checker would write its own parser for Java 21.
