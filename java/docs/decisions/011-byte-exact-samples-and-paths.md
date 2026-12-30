# Java decision 011. Byte-exact samples, and the path of a sample

Status: **proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. **Bytes.** A byte order mark, a CR, a lone CR, a control character, a bidirectional-override character and invalid UTF-8 cannot be written reliably as text by an agent. A sample or corpus file that needs them is listed in a `bytes.json` (the file's path, then its bytes in hexadecimal) in the rule's golden folder, or in `corpus/`, and `make py-bytes` (`tools/write_bytes.py`) writes it. This is Markdown decision 011. `java/.gitattributes` marks `testdata/**` and `corpus/**` as `-text`, so git never changes a CR, trailing white space or a final newline.
2. **Paths.** A golden sample is a flat file under `pass/` or `fail/`, as every golden tool expects. STRUCT-008 and STRUCT-009 judge the path, so a rule's folder may hold a `paths.json`: the sample's name, then the path to judge it under, such as `com/example/orders/Order.java`. A sample not listed is judged under its own file name. The golden runner reads it; no shared tool changes, because the tools list only `*.java` files in `pass/` and `fail/`.
3. **No `.java` file other than a sample** is placed in `testdata/golden/`, `testdata/comfort/` or `corpus/`. Records there are `.json` or `.txt`.

## Why

A nested sample layout would need a change to `tools/agent_tools/golden.py`, which lists `pass/*.java` and `fail/*.java` only, and so to every tool built on it. A sidecar file in the rule's folder is the precedent of `bytes.json`, and keeps the shared tools as they are.

## Check needed

`golden_freeze` and `clause_check` must accept a `paths.json` in a rule's folder. A task of its own (T0-6) tests it on a folder that has one, and raises it if a shared tool refuses.
