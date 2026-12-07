# python-kind: library
"""Clauses for the NAMING and ENV rules.

Version 1 clauses: NAMING and ENV.
"""

__all__ = ["CLAUSES"]

NAMING_001 = "NAMING-001"
DESCRIPTIVE_NAMES = "descriptive-names"
NAMING_002 = "NAMING-002"
LABEL_REVERSE_DNS = "label-reverse-dns"
NAMING_003 = "NAMING-003"
LABEL_RESERVED_PREFIX = "label-reserved-prefix"
ENV_001 = "ENV-001"
ALL_VALID_FORMS = "all-valid-forms"
ENV_002 = "ENV-002"
ENV_INJECTED = "env-injected"
ENV_HOST_LITERAL = "env-host-literal"
ENV_003 = "ENV-003"
ENV_FILE_RELATIVE = "env-file-relative"
ENV_005 = "ENV-005"
PORTS_INJECTED = "ports-injected"

CLAUSES = [
    (
        NAMING_001, 0,
        "A descriptive name passes.",
        DESCRIPTIVE_NAMES,
        "single-character-name",
    ),
    (
        NAMING_001, 0,
        "A one-character name is reported.",
        DESCRIPTIVE_NAMES,
        "single-character-name",
    ),
    (
        NAMING_001, 0,
        "Each of foo, bar, baz, test, tmp, temp, thing, stuff, misc, example "
        "and sample is reported.",
        DESCRIPTIVE_NAMES,
        "placeholder-words",
    ),
    (
        NAMING_001, 0,
        "A placeholder word inside a longer name (`foo-cache`, "
        "`test-runner`) is not reported.",
        "placeholder-inside-longer-name",
        "placeholder-words",
    ),
    (
        NAMING_001, 0,
        "The rule applies to services, networks, volumes, secrets and "
        "configs.",
        DESCRIPTIVE_NAMES,
        "placeholder-in-every-section",
    ),
    (
        NAMING_002, 0,
        "A label key with four reverse-DNS parts passes.",
        LABEL_REVERSE_DNS,
        "label-one-part",
    ),
    (
        NAMING_002, 0,
        "A one-part key (`tier`) is reported.",
        LABEL_REVERSE_DNS,
        "label-one-part",
    ),
    (
        NAMING_002, 0,
        "A two-part key (`app.tier`) is reported.",
        LABEL_REVERSE_DNS,
        "label-two-parts",
    ),
    (
        NAMING_002, 0,
        "A three-part key passes.",
        "label-three-parts",
        "label-two-parts",
    ),
    (
        NAMING_002, 0,
        "A part with a capital letter or underscore is reported.",
        LABEL_REVERSE_DNS,
        "label-bad-part",
    ),
    (
        NAMING_002, 0,
        "Labels in list form (`- key=value`) are judged by their key.",
        "label-list-form",
        "label-list-one-part",
    ),
    (
        NAMING_002, 0,
        "Network and volume labels are judged the same way.",
        LABEL_REVERSE_DNS,
        "network-volume-label-one-part",
    ),
    (
        NAMING_003, 0,
        "A service label with its own prefix passes.",
        LABEL_REVERSE_DNS,
        LABEL_RESERVED_PREFIX,
    ),
    (
        NAMING_003, 0,
        "A service label starting `com.docker.compose.` is reported (mapping "
        "and list forms).",
        LABEL_REVERSE_DNS,
        LABEL_RESERVED_PREFIX,
    ),
    (
        NAMING_003, 0,
        "`com.docker.composer.x` and `com.docker.other.x` are not reserved.",
        "label-lookalike",
        LABEL_RESERVED_PREFIX,
    ),
    (
        ENV_001, 0,
        "`${VAR}`, `${VAR:-default}`, `${VAR:?error}` and "
        "`${VAR:+replacement}` pass.",
        ALL_VALID_FORMS,
        "unknown-operator",
    ),
    (
        ENV_001, 0,
        "An unknown operator (`${VAR:unknown}`) is reported.",
        ALL_VALID_FORMS,
        "unknown-operator",
    ),
    (
        ENV_001, 0,
        "A bare `$VAR` is reported.",
        ALL_VALID_FORMS,
        "bare-dollar-name",
    ),
    (
        ENV_001, 0,
        "An unclosed `${VAR` is reported.",
        ALL_VALID_FORMS,
        "unclosed-brace",
    ),
    (
        ENV_001, 0,
        "`$$` (an escaped dollar) is not a reference and passes.",
        "escaped-dollar",
        "bare-dollar-name",
    ),
    (
        ENV_002, 0,
        "A host, name or version variable set to a `${VAR}` passes.",
        ENV_INJECTED,
        ENV_HOST_LITERAL,
    ),
    (
        ENV_002, 0,
        "A variable whose name ends `_HOST` or `_HOSTNAME` with a literal "
        "host that is not a service in the file is reported.",
        ENV_INJECTED,
        ENV_HOST_LITERAL,
    ),
    (
        ENV_002, 0,
        "A `_HOST` set to the name of another service in the same file "
        "passes.",
        "env-host-is-a-service",
        ENV_HOST_LITERAL,
    ),
    (
        ENV_002, 0,
        "A variable ending `_NAME`, `_URL` or `_VERSION` with a literal "
        "value is reported.",
        ENV_INJECTED,
        "env-name-url-version-literal",
    ),
    (
        ENV_002, 0,
        "A value such as `LOG_LEVEL: debug` is not environment-specific "
        "configuration.",
        "plain-settings",
        ENV_HOST_LITERAL,
    ),
    (
        ENV_003, 0,
        "A relative `env_file:` path passes (string and list forms).",
        ENV_FILE_RELATIVE,
        "env-file-absolute",
    ),
    (
        ENV_003, 0,
        "An absolute path is reported, also in the long form with `path:`.",
        ENV_FILE_RELATIVE,
        "env-file-absolute",
    ),
    (
        ENV_003, 0,
        "A `~` path is reported.",
        ENV_FILE_RELATIVE,
        "env-file-home",
    ),
    (
        "ENV-004", 0,
        "`environment:` as a mapping passes.",
        "environment-mapping",
        "environment-list",
    ),
    (
        "ENV-004", 0,
        "`environment:` as a list is reported.",
        "environment-mapping",
        "environment-list",
    ),
    (
        ENV_005, 0,
        "A short-syntax port with two bare references passes when the env "
        "file holds integers.",
        PORTS_INJECTED,
        "ports-literal",
    ),
    (
        ENV_005, 0,
        "A literal host port is reported.",
        PORTS_INJECTED,
        "port-literal-host",
    ),
    (
        ENV_005, 0,
        "A literal container port is reported.",
        PORTS_INJECTED,
        "port-literal-container",
    ),
    (
        ENV_005, 0,
        "A default (`${VAR:-8080}`) is reported.",
        PORTS_INJECTED,
        "port-with-default",
    ),
    (
        ENV_005, 0,
        "Long syntax: `target` and `published` are judged the same way.",
        "ports-long-injected",
        "ports-long-literal",
    ),
    (
        ENV_005, 0,
        "`expose:` entries are judged the same way.",
        "expose-injected",
        "expose-literal",
    ),
    (
        ENV_005, 0,
        "An `environment` key ending `_PORT` is judged the same way (mapping "
        "and list forms).",
        "env-port-injected",
        "env-port-literal",
    ),
    (
        ENV_005, 0,
        "An env-file value that is not a whole number is reported.",
        PORTS_INJECTED,
        "port-value-not-integer",
    ),
    (
        ENV_005, 0,
        "A value of 0 or 65536 is reported; 1 and 65535 pass.",
        "port-values-at-the-limits",
        "port-value-out-of-range",
    ),
    (
        ENV_005, 0,
        "A variable with no value in the env file is reported.",
        PORTS_INJECTED,
        "port-variable-missing",
    ),
    (
        ENV_005, 0,
        "A file with no ports, no `expose` and no `_PORT` variable: the rule "
        "is not applicable.",
        "no-ports",
        "port-literal-host",
    ),
]
