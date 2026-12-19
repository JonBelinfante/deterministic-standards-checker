Kind: summary of the page in the researcher's words, from a fetch tool's reading.
Source: https://raw.githubusercontent.com/commonmark/commonmark-spec/master/README.md. Retrieved 2026-12-17.

- The spec embeds over 500 examples that serve as conformance tests.
- The tests are run with `python3 test/spec_tests.py --program PROG`, where PROG is the executable under test; it feeds each example's Markdown to the program and compares the HTML it prints.
- `python3 test/spec_tests.py --dump-tests` prints all the tests as JSON without running them. An npm package (commonmark-spec) exports the tests as objects with the fields markdown, html, section and number.
- The reference implementations are cmark (C) and commonmark.js (JavaScript), both BSD-licensed. The README states no licence for the spec text itself (see the LICENSE file).
