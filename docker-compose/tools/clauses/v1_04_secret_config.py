# python-kind: library
"""Clauses for the SECRET and CONFIG rules.

Version 1 clauses: SECRET and CONFIG.
"""

__all__ = ["CLAUSES"]

SECRETS_001 = "SECRET-001"
SECRETS_UNDEFINED = "secret-undefined"
SECRETS_003 = "SECRET-003"
SECRETS_FILE = "secret-file"
SECRETS_BOTH_SOURCES = "secret-both-sources"
SECRETS_004 = "SECRET-004"
SECRETS_FILE_RELATIVE = "secret-file-relative"
SECRETS_005 = "SECRET-005"
PASSWORDS_LITERAL = "password-literal"
PASSWORDS_FILE_PATH = "password-file-path"
SECRETS_006 = "SECRET-006"
USER_INJECTED = "user-injected"
USER_LITERAL = "user-literal"
CONFIG_001 = "CONFIG-001"
CONFIG_UNDEFINED = "config-undefined"
CONFIG_003 = "CONFIG-003"
CONFIG_FILE = "config-file"
CONFIG_TWO_SOURCES = "config-two-sources"
SECRETS_007 = "SECRET-007"
BUILD_ARGS_PLAIN = "build-args-plain"
COMMAND_PASSWORDS_FILE = "command-password-file"
COMMAND_PASSWORDS_LITERAL = "command-password-literal"
SECRETS_008 = "SECRET-008"
SECRETS_NOT_MOUNTED = "secret-not-mounted"

CLAUSES = [
    (
        SECRETS_001, 0,
        "In a complete file, a secret defined at the top level passes.",
        "secret-defined",
        SECRETS_UNDEFINED,
    ),
    (
        SECRETS_001, 0,
        "A service secret that is not defined is reported (short and long "
        "syntax).",
        "secret-defined",
        SECRETS_UNDEFINED,
    ),
    (
        SECRETS_001, 0,
        "A secret marked `external: true` passes.",
        "secret-external",
        SECRETS_UNDEFINED,
    ),
    (
        SECRETS_001, 0,
        "A component may refer to a secret another file defines.",
        "component-secret-elsewhere",
        SECRETS_UNDEFINED,
    ),
    (
        "SECRET-002", 0,
        "Secret names that are DNS label names pass.",
        "secret-names-valid",
        "secret-underscore",
    ),
    (
        "SECRET-002", 0,
        "A capital letter, underscore or dot in a top-level secret name is "
        "reported.",
        "secret-names-valid",
        "secret-uppercase",
    ),
    (
        SECRETS_003, 0,
        "A secret with `file` only passes.",
        SECRETS_FILE,
        SECRETS_BOTH_SOURCES,
    ),
    (
        SECRETS_003, 0,
        "A secret with `environment` only passes.",
        "secret-environment",
        SECRETS_BOTH_SOURCES,
    ),
    (
        SECRETS_003, 0,
        "A secret with both `file` and `environment` is reported.",
        SECRETS_FILE,
        SECRETS_BOTH_SOURCES,
    ),
    (
        SECRETS_003, 0,
        "A secret with neither is reported.",
        SECRETS_FILE,
        "secret-no-source",
    ),
    (
        SECRETS_003, 0,
        "A secret with `content` is reported.",
        SECRETS_FILE,
        "secret-content",
    ),
    (
        SECRETS_004, 0,
        "A relative `file:` path passes.",
        SECRETS_FILE_RELATIVE,
        "secret-file-absolute",
    ),
    (
        SECRETS_004, 0,
        "An absolute `file:` path is reported.",
        SECRETS_FILE_RELATIVE,
        "secret-file-absolute",
    ),
    (
        SECRETS_004, 0,
        "A `~` path is reported.",
        SECRETS_FILE_RELATIVE,
        "secret-file-home",
    ),
    (
        SECRETS_005, 0,
        "A sensitive name whose value is a path under `/run/secrets/` passes.",
        "sensitive-name-secret-path",
        PASSWORDS_LITERAL,
    ),
    (
        SECRETS_005, 0,
        "A sensitive name with a literal value is reported (mapping form).",
        PASSWORDS_FILE_PATH,
        PASSWORDS_LITERAL,
    ),
    (
        SECRETS_005, 0,
        "A sensitive name with a literal value is reported (list form `- "
        "NAME=value`).",
        "password-file-path-list",
        "password-literal-list",
    ),
    (
        SECRETS_005, 0,
        "A bare `${VAR}` is reported: the value comes from the host "
        "environment, not a secret file.",
        PASSWORDS_FILE_PATH,
        "password-reference",
    ),
    (
        SECRETS_005, 0,
        "A bare `${VAR}` is reported in the list form.",
        "password-file-path-list",
        "password-reference-list",
    ),
    (
        SECRETS_005, 0,
        "`${VAR:?message}` is reported.",
        PASSWORDS_FILE_PATH,
        "password-reference-required",
    ),
    (
        SECRETS_005, 0,
        "`${VAR:-default}` is a literal and is reported.",
        PASSWORDS_FILE_PATH,
        "password-with-default",
    ),
    (
        SECRETS_005, 0,
        "A `_FILE` variable pointing outside `/run/secrets/` is reported.",
        PASSWORDS_FILE_PATH,
        "password-file-elsewhere",
    ),
    (
        SECRETS_005, 0,
        "A variable listed with no value is reported.",
        PASSWORDS_FILE_PATH,
        "password-listed-without-value",
    ),
    (
        SECRETS_005, 0,
        "Each of PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, "
        "CREDENTIALS and PRIVATE as a `_` part is recognised: `DB_PASSWORD`, "
        "`API_KEY`, `SSH_PRIVATE_KEY`.",
        PASSWORDS_FILE_PATH,
        "all-sensitive-words",
    ),
    (
        SECRETS_005, 0,
        "The name match ignores letter case.",
        PASSWORDS_FILE_PATH,
        "lowercase-name",
    ),
    (
        SECRETS_005, 0,
        "A word that only contains a sensitive word (`KEYCLOAK_URL`, "
        "`MONKEY`) is not sensitive.",
        "lookalike-names",
        "all-sensitive-words",
    ),
    (
        SECRETS_005, 0,
        "The contents of a file named by `env_file:` are not read.",
        "env-file-named",
        PASSWORDS_LITERAL,
    ),
    (
        SECRETS_006, 0,
        "`USER`, `USERNAME`, `*_USER` and `*_USERNAME` with a bare `${VAR}` "
        "pass.",
        USER_INJECTED,
        USER_LITERAL,
    ),
    (
        SECRETS_006, 0,
        "A literal value is reported (mapping and list forms).",
        USER_INJECTED,
        USER_LITERAL,
    ),
    (
        SECRETS_006, 0,
        "A default `${VAR:-admin}` is reported.",
        USER_INJECTED,
        "user-with-default",
    ),
    (
        SECRETS_006, 0,
        "`${VAR:?message}` passes.",
        "user-required-message",
        USER_LITERAL,
    ),
    (
        SECRETS_006, 0,
        "A variable listed with no value passes.",
        "user-listed-without-value",
        USER_LITERAL,
    ),
    (
        SECRETS_006, 0,
        "A name that only contains `USER` (`USERID`, `SUPERUSERS`) is not "
        "covered.",
        "lookalike-names",
        USER_LITERAL,
    ),
    (
        CONFIG_001, 0,
        "In a complete file, a config defined at the top level passes.",
        "config-defined",
        CONFIG_UNDEFINED,
    ),
    (
        CONFIG_001, 0,
        "A service config that is not defined is reported (short and long "
        "syntax).",
        "config-defined",
        CONFIG_UNDEFINED,
    ),
    (
        CONFIG_001, 0,
        "A config marked `external: true` passes.",
        "config-external",
        CONFIG_UNDEFINED,
    ),
    (
        CONFIG_001, 0,
        "A component may refer to a config another file defines.",
        "component-config-elsewhere",
        CONFIG_UNDEFINED,
    ),
    (
        "CONFIG-002", 0,
        "Config names that are DNS label names pass.",
        "config-names-valid",
        "config-underscore",
    ),
    (
        "CONFIG-002", 0,
        "A capital letter, underscore or dot in a top-level config name is "
        "reported.",
        "config-names-valid",
        "config-uppercase",
    ),
    (
        CONFIG_003, 0,
        "A config with `file` only passes.",
        CONFIG_FILE,
        CONFIG_TWO_SOURCES,
    ),
    (
        CONFIG_003, 0,
        "A config with `environment` only passes.",
        "config-environment",
        CONFIG_TWO_SOURCES,
    ),
    (
        CONFIG_003, 0,
        "A config with `content` only passes.",
        "config-content",
        CONFIG_TWO_SOURCES,
    ),
    (
        CONFIG_003, 0,
        "A config with two of the three is reported.",
        CONFIG_FILE,
        CONFIG_TWO_SOURCES,
    ),
    (
        CONFIG_003, 0,
        "A config with none is reported.",
        CONFIG_FILE,
        "config-no-source",
    ),
    (
        "CONFIG-004", 0,
        "A relative `file:` path passes.",
        "config-file-relative",
        "config-file-absolute",
    ),
    (
        "CONFIG-004", 0,
        "An absolute `file:` path is reported.",
        "config-file-relative",
        "config-file-absolute",
    ),
    (
        SECRETS_007, 0,
        "A build argument with a plain name passes.",
        BUILD_ARGS_PLAIN,
        "build-arg-password",
    ),
    (
        SECRETS_007, 0,
        "A build argument with a sensitive name is reported, whatever its "
        "value (mapping and list forms).",
        BUILD_ARGS_PLAIN,
        "build-arg-password",
    ),
    (
        SECRETS_007, 0,
        "A build argument with a sensitive name is reported in the list form.",
        BUILD_ARGS_PLAIN,
        "build-arg-token-list",
    ),
    (
        SECRETS_007, 0,
        "A `NAME=value` or `--name=value` word in `command` with a sensitive "
        "name and a literal is reported.",
        COMMAND_PASSWORDS_FILE,
        COMMAND_PASSWORDS_LITERAL,
    ),
    (
        SECRETS_007, 0,
        "A value that is a path under `/run/secrets/` passes.",
        COMMAND_PASSWORDS_FILE,
        COMMAND_PASSWORDS_LITERAL,
    ),
    (
        SECRETS_007, 0,
        "A name ending FILE, PATH or DIR is a location and passes.",
        "command-password-location",
        COMMAND_PASSWORDS_LITERAL,
    ),
    (
        SECRETS_007, 0,
        "A sensitive word in `entrypoint` is reported.",
        COMMAND_PASSWORDS_FILE,
        "entrypoint-api-key-literal",
    ),
    (
        SECRETS_007, 0,
        "A sensitive word in `healthcheck.test` is reported.",
        "healthcheck-clean",
        "healthcheck-pgpassword",
    ),
    (
        SECRETS_007, 0,
        "A sensitive label key is reported; a plain one passes.",
        "label-plain",
        "label-token",
    ),
    (
        SECRETS_007, 0,
        "A value in a separate word (`--password x`) is not judged.",
        "command-separate-word",
        COMMAND_PASSWORDS_LITERAL,
    ),
    (
        SECRETS_008, 0,
        "A `/run/secrets/NAME` value is accepted when the service mounts "
        "`NAME` (short form).",
        "secret-mounted",
        SECRETS_NOT_MOUNTED,
    ),
    (
        SECRETS_008, 0,
        "The long form is read by `source`.",
        "secret-mounted-long",
        SECRETS_NOT_MOUNTED,
    ),
    (
        SECRETS_008, 0,
        "The long form is read by `target` when there is one.",
        "secret-mounted-target",
        "secret-wrong-target",
    ),
    (
        SECRETS_008, 0,
        "A secret that is not mounted by the service is reported.",
        "secret-mounted",
        SECRETS_NOT_MOUNTED,
    ),
    (
        SECRETS_008, 0,
        "A component file is not judged (the secrets may be elsewhere).",
        "component-secret-elsewhere",
        SECRETS_NOT_MOUNTED,
    ),
]
