# python-kind: library
"""Clauses for the STRUCT rules of the Compose standard.

Version 1 clauses: STRUCT. Each row: rule, 0 (numbered in order), what
that part of the rule requires, a sample that must pass, a sample that
must fail. A case names a file (without .yaml) in
testdata/golden/CMP-<ID>/pass or /fail.
"""

__all__ = ["CLAUSES"]

STRUCT_001 = "STRUCT-001"
MINIMAL_SERVICE = "minimal-service"
UNCLOSED_QUOTE = "unclosed-quote"
STRUCT_002 = "STRUCT-002"
STRUCT_003 = "STRUCT-003"
ONE_SERVICE = "one-service"
NO_SERVICES_KEYS = "no-services-key"
STRUCT_004 = "STRUCT-004"
CLEAN_BYTES = "clean-bytes"
STRUCT_005 = "STRUCT-005"
KIND_COMPLETE = "kind-complete"
NO_KIND_LINE = "no-kind-line"
STRUCT_006 = "STRUCT-006"
NO_INCLUDE_OR_EXTENDS = "no-include-or-extends"
STRUCT_007 = "STRUCT-007"
SERVICES_WRITTEN_OUT = "services-written-out"
ANCHOR_AND_ALIAS = "anchor-and-alias"

CLAUSES = [
    (
        STRUCT_001, 0,
        "A well-formed YAML file parses.",
        MINIMAL_SERVICE,
        UNCLOSED_QUOTE,
    ),
    (
        STRUCT_001, 0,
        "A quotation mark that is never closed is reported at its line and "
        "column.",
        MINIMAL_SERVICE,
        UNCLOSED_QUOTE,
    ),
    (
        STRUCT_001, 0,
        "Tab indentation is reported.",
        MINIMAL_SERVICE,
        "tab-indentation",
    ),
    (
        STRUCT_001, 0,
        "A mapping line indented inconsistently is reported.",
        MINIMAL_SERVICE,
        "inconsistent-indent",
    ),
    (
        STRUCT_001, 0,
        "A feature outside the supported YAML subset (an explicit tag such "
        "as `!!str`, a second document) is reported.",
        MINIMAL_SERVICE,
        "explicit-tag",
    ),
    (
        STRUCT_001, 0,
        "A file nested deeper than the limit is reported.",
        "nested-at-the-limit",
        "nested-over-the-limit",
    ),
    (
        STRUCT_001, 0,
        "When the file does not parse, the tree rules are not applicable and "
        "report nothing.",
        MINIMAL_SERVICE,
        UNCLOSED_QUOTE,
    ),
    (
        STRUCT_002, 0,
        "A file that matches the schema passes.",
        MINIMAL_SERVICE,
        "unknown-top-level-key",
    ),
    (
        STRUCT_002, 0,
        "An unknown top-level key is reported; an `x-` extension key is not.",
        "extension-key",
        "unknown-top-level-key",
    ),
    (
        STRUCT_002, 0,
        "An unknown key inside a service is reported at its line and column.",
        MINIMAL_SERVICE,
        "unknown-service-key",
    ),
    (
        STRUCT_002, 0,
        "A value of the wrong type (`ports` given as a number) is reported.",
        MINIMAL_SERVICE,
        "ports-as-a-number",
    ),
    (
        STRUCT_002, 0,
        "A `depends_on` of the wrong shape is reported.",
        MINIMAL_SERVICE,
        "depends-on-as-a-string",
    ),
    (
        STRUCT_002, 0,
        "A bare `${VAR}` is accepted where the schema expects a number, "
        "integer or boolean; a literal of the wrong type is not.",
        "variable-as-a-number",
        "word-as-a-number",
    ),
    (
        STRUCT_002, 0,
        "A component with no `image` and no `services` is validated like a "
        "complete file and passes.",
        "component-override",
        "component-wrong-type",
    ),
    (
        STRUCT_002, 0,
        "A value that is only partly a variable (`prefix-${VAR}` where a "
        "number is expected) is reported.",
        "variable-as-a-number",
        "variable-inside-a-number",
    ),
    (
        STRUCT_003, 0,
        "A complete file with at least one service passes.",
        ONE_SERVICE,
        NO_SERVICES_KEYS,
    ),
    (
        STRUCT_003, 0,
        "A complete file with no `services:` key is reported.",
        ONE_SERVICE,
        NO_SERVICES_KEYS,
    ),
    (
        STRUCT_003, 0,
        "A complete file whose `services:` is empty is reported.",
        ONE_SERVICE,
        "empty-services",
    ),
    (
        STRUCT_003, 0,
        "A component with no `services:` is not applicable.",
        "component-without-services",
        NO_SERVICES_KEYS,
    ),
    (
        STRUCT_004, 0,
        "UTF-8, LF line endings, no byte-order mark and a final newline pass.",
        CLEAN_BYTES,
        "byte-order-mark",
    ),
    (
        STRUCT_004, 0,
        "A byte-order mark is reported.",
        CLEAN_BYTES,
        "byte-order-mark",
    ),
    (
        STRUCT_004, 0,
        "CRLF line endings are reported.",
        CLEAN_BYTES,
        "crlf-endings",
    ),
    (
        STRUCT_004, 0,
        "A lone CR is reported.",
        CLEAN_BYTES,
        "lone-carriage-return",
    ),
    (
        STRUCT_004, 0,
        "A missing final newline is reported.",
        CLEAN_BYTES,
        "no-final-newline",
    ),
    (
        STRUCT_004, 0,
        "Bytes that are not valid UTF-8 are reported without a crash.",
        CLEAN_BYTES,
        "invalid-utf8",
    ),
    (
        STRUCT_005, 0,
        "A first line `# compose-kind: complete` passes.",
        KIND_COMPLETE,
        NO_KIND_LINE,
    ),
    (
        STRUCT_005, 0,
        "A first line `# compose-kind: component` passes.",
        "kind-component",
        NO_KIND_LINE,
    ),
    (
        STRUCT_005, 0,
        "A file with no kind line is reported.",
        KIND_COMPLETE,
        NO_KIND_LINE,
    ),
    (
        STRUCT_005, 0,
        "A kind other than complete or component is reported.",
        KIND_COMPLETE,
        "kind-unknown-value",
    ),
    (
        STRUCT_005, 0,
        "A kind line that is not the first line (a blank line or another "
        "comment before it) is reported.",
        KIND_COMPLETE,
        "kind-on-second-line",
    ),
    (
        STRUCT_005, 0,
        "The kind is never inferred from the content.",
        "kind-component",
        "complete-looking-without-kind",
    ),
    (
        STRUCT_006, 0,
        "A file with neither `include:` nor `extends:` passes.",
        NO_INCLUDE_OR_EXTENDS,
        "top-level-include",
    ),
    (
        STRUCT_006, 0,
        "A top-level `include:` is reported, and the included file is not "
        "read.",
        NO_INCLUDE_OR_EXTENDS,
        "top-level-include",
    ),
    (
        STRUCT_006, 0,
        "An `extends:` in a service is reported, and the file it names is "
        "not read.",
        NO_INCLUDE_OR_EXTENDS,
        "service-extends",
    ),
    (
        STRUCT_006, 0,
        "The word `extends` as a value or label is not reported.",
        "extends-as-a-label-value",
        "service-extends",
    ),
    (
        STRUCT_007, 0,
        "A file with no anchor, alias, merge key or second document passes.",
        SERVICES_WRITTEN_OUT,
        ANCHOR_AND_ALIAS,
    ),
    (
        STRUCT_007, 0,
        "An anchor (`&name`) is reported at its line and column.",
        SERVICES_WRITTEN_OUT,
        ANCHOR_AND_ALIAS,
    ),
    (
        STRUCT_007, 0,
        "An alias (`*name`) is reported.",
        SERVICES_WRITTEN_OUT,
        "alias-only",
    ),
    (
        STRUCT_007, 0,
        "A merge key (`<<`) is reported.",
        SERVICES_WRITTEN_OUT,
        "merge-key",
    ),
    (
        STRUCT_007, 0,
        "A second YAML document (`---` after content) is reported.",
        SERVICES_WRITTEN_OUT,
        "second-document",
    ),
    (
        STRUCT_007, 0,
        "An `&` or `*` inside a quoted string or a comment is not an anchor "
        "or alias.",
        "ampersand-in-a-string",
        ANCHOR_AND_ALIAS,
    ),
    (
        STRUCT_007, 0,
        "Nothing is resolved: the checker judges the file as written.",
        SERVICES_WRITTEN_OUT,
        "merge-key",
    ),
]
