# python-kind: library
"""The house lists that the rule texts quote (design 4.1).

The parser imports only the instruction list from here. A test fails
when a list and the standard's text disagree.
"""

__all__ = [
    "ADD",
    "ADMIN_PORTS",
    "ARCHIVE_SUFFIXES",
    "COMMAND_LIMIT",
    "COPY",
    "FLAG_INSTRUCTIONS",
    "FLAG_VALUES",
    "HEREDOC_INSTRUCTIONS",
    "INSTRUCTIONS",
    "LOCATION_ENDINGS",
    "MANIFESTS",
    "NESTING_LIMIT",
    "RUN",
    "SECRETS_PATH",
    "SECRET_FILE_NAMES",
    "SECRET_FILE_PREFIXES",
    "SECRET_FILE_SUFFIXES",
    "SENSITIVE_WORDS",
    "SHELL_KEYWORDS",
    "SHELL_NAMES",
    "WINDOWS_PREFIX",
]

ADD = "ADD"
COPY = "COPY"
RUN = "RUN"

# The eighteen instructions of the Dockerfile reference, upper case.
INSTRUCTIONS = (
    ADD,
    "ARG",
    "CMD",
    COPY,
    "ENTRYPOINT",
    "ENV",
    "EXPOSE",
    "FROM",
    "HEALTHCHECK",
    "LABEL",
    "MAINTAINER",
    "ONBUILD",
    RUN,
    "SHELL",
    "STOPSIGNAL",
    "USER",
    "VOLUME",
    "WORKDIR",
)

# Instructions that take leading flags (decision 005).
FLAG_INSTRUCTIONS = (ADD, COPY, "FROM", "HEALTHCHECK", RUN)

# Instructions whose argument may start a here-document (decision 005).
HEREDOC_INSTRUCTIONS = (ADD, COPY, RUN)

# The shell keywords the tokeniser recognises (decision 005).
SHELL_KEYWORDS = ("if", "for", "while", "until", "case", "function")

# The most levels of command substitution the parser follows (Bash
# decision 016; design 8a).
NESTING_LIMIT = 64

# The house lists the rule texts quote (design 4.1).

# Sensitive name (standard, definitions): a whole `_` part, in any
# letter case.
SENSITIVE_WORDS = (
    "PASSWORD",
    "PASSWD",
    "SECRET",
    "TOKEN",
    "KEY",
    "CREDENTIAL",
    "CREDENTIALS",
    "PRIVATE",
)
# A name whose last part is one of these says where something is or what
# it hashes, and is not sensitive.
LOCATION_ENDINGS = (
    "FILE",
    "PATH",
    "DIR",
    "SHA256",
    "SHA512",
    "CHECKSUM",
    "DIGEST",
)
# SEC-005: a value that is a flag, not a secret.
FLAG_VALUES = ("0", "1", "true", "false", "yes", "no", "")
# SEC-001, SEC-005: where run-time secrets are mounted.
SECRETS_PATH = "/run/secrets/"
# SEC-003: secrets files by exact name, suffix and prefix (`.env`,
# `*.pem`, `*.key`, `id_rsa*`, `.npmrc`, `.netrc`).
SECRET_FILE_NAMES = (".env", ".npmrc", ".netrc")
SECRET_FILE_SUFFIXES = (".pem", ".key")
SECRET_FILE_PREFIXES = ("id_rsa",)

# Simple shell (standard, definitions; RUN-001): at most five commands.
COMMAND_LIMIT = 5
# RUN-004: a pipe into one of these never passes.
SHELL_NAMES = ("sh", "bash", "zsh", "dash")
# COPY-001: a local archive that ADD may unpack.
ARCHIVE_SUFFIXES = (".tar", ".tar.gz", ".tgz", ".tar.xz", ".tar.bz2")
# LAYER-001: dependency manifests.
MANIFESTS = (
    "requirements.txt",
    "package.json",
    "package-lock.json",
    "go.mod",
    "Cargo.toml",
    "Gemfile",
    "pom.xml",
)
# MISC-003: administration ports.
ADMIN_PORTS = (22, 23, 3389)
# STRUCT-007: a Windows base image.
WINDOWS_PREFIX = "mcr.microsoft.com/windows"
