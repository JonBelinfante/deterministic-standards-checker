# python-kind: library
"""Clauses for CFG, ERR, OBS and SEC, part 4."""

__all__ = ["CLAUSES"]

OBS_007 = "OBS-007"
DEFAULT_FORM = "default-form"
SEC_001 = "SEC-001"
TEMPLATE = "template"
NO_TEMPLATE = "no-template"
LITERAL_TMP_PATH = "literal-tmp-path"
SEC_004 = "SEC-004"
NO_PRIVILEGE_CHANGE = "no-privilege-change"
SEC_005 = "SEC-005"
ON_STANDARD_INPUT = "on-standard-input"
PLAIN_ARGUMENT = "plain-argument"
LENGTH_ONLY = "length-only"
SEC_006 = "SEC-006"
LITERAL_FORMAT = "literal-format"
VARIABLE_FORMAT = "variable-format"

CLAUSES = [
    (
        OBS_007, 0,
        "Writing the word `password` in the message text is not an expansion.",
        "the-name-not-the-value-is-fine",
        "secret-in-log",
    ),
    (
        OBS_007, 0,
        "Commands other than `log` and `die` are not log messages.",
        "other-commands-are-not-log-messages",
        "secret-in-log",
    ),
    (
        OBS_007, 0,
        "`passwd`, `secret`, `credential`, `private_key` and `apikey` in a "
        "name are reported.",
        "safe-message",
        "other-secret-names",
    ),
    (
        OBS_007, 0,
        "Any form of expansion counts, such as `${secret:-none}`.",
        "safe-message",
        DEFAULT_FORM,
    ),
    (
        OBS_007, 0,
        "A secret-like name expanded inside a command substitution in the "
        "message is not reported: the substitution is its own command.",
        "command-substitution-is-its-own-command",
        DEFAULT_FORM,
    ),
    # SEC-001: temporary files come from `mktemp` with a template ending
    # in XXXXXX.
    (
        SEC_001, 0,
        "A template ending in `XXXXXX` is accepted.",
        TEMPLATE,
        NO_TEMPLATE,
    ),
    (
        SEC_001, 0,
        "`mktemp` with no template is reported.",
        TEMPLATE,
        NO_TEMPLATE,
    ),
    (
        SEC_001, 0,
        "A template with fewer than six X characters is reported.",
        TEMPLATE,
        "short-template",
    ),
    (
        SEC_001, 0,
        "`mktemp -u`, which only makes up a name, is reported.",
        TEMPLATE,
        "dry-run-name",
    ),
    (
        SEC_001, 0,
        "A template that does not end in the X characters is reported.",
        TEMPLATE,
        "template-that-does-not-end-in-x",
    ),
    (
        SEC_001, 0,
        "A fixed path under `/tmp/` is reported.",
        TEMPLATE,
        LITERAL_TMP_PATH,
    ),
    (
        SEC_001, 0,
        "A file name built from `$$` is reported.",
        TEMPLATE,
        "pid-name",
    ),
    (
        SEC_001, 0,
        "File names built from `$RANDOM` or `date` are reported.",
        TEMPLATE,
        "random-and-date",
    ),
    (
        SEC_001, 0,
        "A template inside quotes, and options before it, are read correctly.",
        "template-in-quotes",
        NO_TEMPLATE,
    ),
    (
        SEC_001, 0,
        "Options such as `-d` and `-p` before the template are skipped.",
        "options-before-the-template",
        NO_TEMPLATE,
    ),
    (
        SEC_001, 0,
        "`/tmp` itself, as in `${TMPDIR:-/tmp}`, is not a file under `/tmp/`.",
        "tmp-itself-is-not-a-file",
        LITERAL_TMP_PATH,
    ),
    (
        SEC_001, 0,
        "A timestamp in a message is not a file name.",
        "a-timestamp-in-a-message-is-not-a-file-name",
        "random-and-date",
    ),
    (
        SEC_001, 0,
        "Text in a here-document is not checked.",
        "text-in-a-here-document",
        LITERAL_TMP_PATH,
    ),
    (
        SEC_001, 0,
        "A `$$` in the template given to `mktemp` is allowed: `mktemp` adds "
        "the random part (decision 024); in any other file name it is still "
        "reported.",
        "process-number-in-the-template",
        "pid-name",
    ),
    # SEC-004: no `sudo`, `su` or `doas`.
    (
        SEC_004, 0,
        "`sudo` is reported.",
        NO_PRIVILEGE_CHANGE,
        "sudo",
    ),
    (
        SEC_004, 0,
        "`su` and `doas` are reported.",
        NO_PRIVILEGE_CHANGE,
        "su-and-doas",
    ),
    (
        SEC_004, 0,
        "`sudo` behind a wrapper such as `env` is reported.",
        NO_PRIVILEGE_CHANGE,
        "behind-env",
    ),
    (
        SEC_004, 0,
        "`sudo` inside a command substitution is reported.",
        NO_PRIVILEGE_CHANGE,
        "inside-a-substitution",
    ),
    (
        SEC_004, 0,
        "The word `sudo` written as text is not a command.",
        "text-is-not-a-command",
        "sudo",
    ),
    # SEC-005 (a risky rule): a secret-like variable is not passed as an
    # argument.
    (
        SEC_005, 0,
        "A secret in a header argument of an external command is reported.",
        ON_STANDARD_INPUT,
        "in-a-header",
    ),
    (
        SEC_005, 0,
        "A secret as a plain argument is reported.",
        ON_STANDARD_INPUT,
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "An external command behind a wrapper is checked.",
        ON_STANDARD_INPUT,
        "through-a-wrapper",
    ),
    (
        SEC_005, 0,
        "Builtins and functions are not external commands.",
        "builtins-and-functions",
        "in-a-header",
    ),
    (
        SEC_005, 0,
        "A value given in the command's own environment is allowed.",
        "environment-prefix",
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "Names are matched in any case and as part of a longer name.",
        "unrelated-names",
        "mixed-case-name",
    ),
    (
        SEC_005, 0,
        "Copies to another variable are not followed (a stated limit of the "
        "rule).",
        "copy-is-not-followed",
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "A script that runs no external command has nothing to check.",
        "nothing-external",
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "The length of a secret, `${#name}`, is not the secret and is "
        "accepted.",
        LENGTH_ONLY,
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "The default form `${name:-}` expands the secret and is reported.",
        LENGTH_ONLY,
        DEFAULT_FORM,
    ),
    (
        SEC_005, 0,
        "An element of a secret array is reported.",
        LENGTH_ONLY,
        "array-element",
    ),
    (
        SEC_005, 0,
        "A command run through `sudo` and `env` is checked as the command.",
        "environment-prefix",
        "through-sudo-and-env",
    ),
    (
        SEC_005, 0,
        "A here-string is standard input and is accepted.",
        "here-string",
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "A secret inside a command substitution is not followed (a stated "
        "limit of the rule).",
        "command-substitution-is-not-followed",
        PLAIN_ARGUMENT,
    ),
    (
        SEC_005, 0,
        "A name that merely contains a secret word, such as `token_count`, "
        "is reported, as in CFG-001.",
        "unrelated-names",
        "name-containing-the-word",
    ),
    # SEC-006: the `printf` format is a string literal.
    (
        SEC_006, 0,
        "A literal format is accepted.",
        LITERAL_FORMAT,
        VARIABLE_FORMAT,
    ),
    (
        SEC_006, 0,
        "A format held in a variable is reported.",
        LITERAL_FORMAT,
        VARIABLE_FORMAT,
    ),
    (
        SEC_006, 0,
        "A double-quoted format with an expansion in it is reported.",
        LITERAL_FORMAT,
        "format-with-expansion",
    ),
    (
        SEC_006, 0,
        "A command substitution as the format is reported.",
        LITERAL_FORMAT,
        "command-substitution-as-format",
    ),
    (
        SEC_006, 0,
        "Percent signs and backslashes in a single-quoted format are fine.",
        "single-quoted-with-percent-and-backslash",
        VARIABLE_FORMAT,
    ),
    (
        SEC_006, 0,
        "`printf` with no format has nothing to check.",
        "no-format-at-all",
        VARIABLE_FORMAT,
    ),
    (
        SEC_006, 0,
        "The format is the first argument after `-v name` and `--`: an "
        "expansion there is reported.",
        LITERAL_FORMAT,
        "format-after-v-and-dashes",
    ),
    (
        SEC_006, 0,
        "A literal format after `-v name` is accepted.",
        "literal-format-after-v",
        "format-after-v-and-dashes",
    ),
]
