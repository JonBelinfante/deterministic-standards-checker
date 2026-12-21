Kind: summary in the researcher's words of the README of google/google-java-format, and of GitHub's licence record for the repository; nothing is quoted.
Sources, both retrieved 2026-12-21:
- https://raw.githubusercontent.com/google/google-java-format/master/README.md (the URL registered for this file)
- https://api.github.com/repos/google/google-java-format/license

- The tool reformats Java source to the Google Java Style, as a command, a library or an editor and build plugin.
- Its layout decisions are fixed. Options: google style (default) or aosp (four-space indentation), a maximum line length (default 100), and switches to turn off import sorting and unused-import removal, modifier reordering, string splitting and Javadoc formatting.
- It parses with the JDK's jdk.compiler module, so it needs a full JDK at least as new as the language version of the files; the tool itself needs Java 21.
- GitHub reports the repository's licence as "other" (SPDX NOASSERTION); the researcher did not read the licence file. Nothing from the tool is copied, so this matters only if the tool is ever redistributed.
- Consequence noted by the researcher: like Black for Python, a fixed formatter can own layout, leaving the checker few layout rules. It cannot be part of the checker (it is Java, not standard-library Python), but it could be recommended to users and used as a development-time oracle for layout rules.
