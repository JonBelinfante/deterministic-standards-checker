# python-kind: library
"""Clauses for CFG, ERR, OBS and SEC.

Version 2 clauses for CFG, ERR, OBS and SEC (the rules not already in
v2_01). Row: rule, 0, what that part of the rule text requires, a
passing sample, a failing sample.
"""

__all__ = ["CLAUSES"]

CFG_002 = "CFG-002"
IMPORTS_ONLY = "imports-only"
PLAIN_READ = "plain-read"
CFG_003 = "CFG-003"
PLAIN_WORDS = "plain-words"
URL = "url"
FILE_NAMES = "file-names"
HOSTNAME = "hostname"
CFG_004 = "CFG-004"
FIXED_DIRECTORY = "fixed-directory"
VARIABLES_ARE_NOT_CONSTANTS = "variables-are-not-constants"
CFG_005 = "CFG-005"
TOP_LEVEL_CONSTANT = "top-level-constant"
READS_HOME = "reads-home"
CFG_006 = "CFG-006"
CHECKED_FIRST = "checked-first"
NEVER_CHECKED = "never-checked"
ARITHMETIC_AFTER_CHECK = "arithmetic-after-check"

CLAUSES = [
    # CFG-002: environment values are imported once, near the top, as
    # `readonly NAME="${NAME:-default}"`.
    (
        CFG_002, 0,
        "Imports written `readonly NAME=\"${NAME:-default}\"` are accepted.",
        IMPORTS_ONLY,
        "not-readonly-import",
    ),
    (
        CFG_002, 0,
        "An import that is not `readonly` is reported.",
        IMPORTS_ONLY,
        "not-readonly-import",
    ),
    (
        CFG_002, 0,
        "A default that runs a command is reported; it must be a literal or "
        "another environment value.",
        IMPORTS_ONLY,
        "default-is-a-command",
    ),
    (
        CFG_002, 0,
        "A default that is another environment value with its own default "
        "(`${TMPDIR:-/tmp}`) is accepted.",
        "import-with-a-second-variable-default",
        "default-is-a-command",
    ),
    (
        CFG_002, 0,
        "Any other read of an environment variable at the top level is "
        "reported.",
        IMPORTS_ONLY,
        PLAIN_READ,
    ),
    (
        CFG_002, 0,
        "A read inside a command substitution at the top level counts as "
        "well.",
        IMPORTS_ONLY,
        "command-substitution-reads-count",
    ),
    (
        CFG_002, 0,
        "Reading a name the script has already set is not a read of the "
        "environment.",
        "reads-of-names-the-script-set-are-fine",
        PLAIN_READ,
    ),
    (
        CFG_002, 0,
        "Names that Bash provides, such as `BASH_VERSINFO` and `PWD`, are "
        "not environment reads.",
        "bash-provided-names",
        PLAIN_READ,
    ),
    (
        CFG_002, 0,
        "The variable of a top-level loop is set by the loop and may be read.",
        "loop-variable-is-set-by-the-loop",
        PLAIN_READ,
    ),
    (
        CFG_002, 0,
        "Function bodies are left to CFG-005.",
        "function-bodies-are-not-this-rules-business",
        PLAIN_READ,
    ),
    # CFG-003 (a risky rule): no literal URL, IP address or host name.
    (
        CFG_003, 0,
        "A URL with a scheme in an argument is reported.",
        PLAIN_WORDS,
        URL,
    ),
    (
        CFG_003, 0,
        "A URL with another scheme, such as `ssh://`, is reported.",
        PLAIN_WORDS,
        "other-schemes",
    ),
    (
        CFG_003, 0,
        "An IPv4 address is reported.",
        "version-number-three-parts",
        "ip-address",
    ),
    (
        CFG_003, 0,
        "Four numbers separated by dots where a number is above 255 are not "
        "an address.",
        "bad-octets-are-not-an-address",
        "ip-address",
    ),
    (
        CFG_003, 0,
        "A host name whose last part is a known top-level domain is reported.",
        FILE_NAMES,
        HOSTNAME,
    ),
    (
        CFG_003, 0,
        "A host name with a `user@` in front is reported.",
        FILE_NAMES,
        "host-with-user",
    ),
    (
        CFG_003, 0,
        "A host name with a `:port` after it is reported.",
        FILE_NAMES,
        "host-with-port",
    ),
    (
        CFG_003, 0,
        "A host name with a path after it is reported.",
        FILE_NAMES,
        "host-with-path",
    ),
    (
        CFG_003, 0,
        "A name whose last part is not on the pinned list of endings is not "
        "a host name.",
        "host-name-with-unlisted-ending",
        HOSTNAME,
    ),
    (
        CFG_003, 0,
        "File names such as `report.txt` are not host names.",
        "file-names-are-not-host-names",
        HOSTNAME,
    ),
    (
        CFG_003, 0,
        "`localhost`, `127.0.0.1` and `::1` are allowed.",
        "local-addresses",
        "local-and-remote",
    ),
    (
        CFG_003, 0,
        "The loopback forms with a port or brackets are allowed.",
        "loopback-forms",
        "local-and-remote",
    ),
    (
        CFG_003, 0,
        "A literal in a constant is checked as well as one in an argument.",
        "constant-localhost",
        "constant-url",
    ),
    (
        CFG_003, 0,
        "An address inside a double-quoted string is reported.",
        PLAIN_WORDS,
        "address-in-a-double-quoted-string",
    ),
    (
        CFG_003, 0,
        "Comments and here-document bodies are not arguments and are not "
        "checked.",
        "comment-and-here-document",
        URL,
    ),
    (
        CFG_003, 0,
        "The same holds when comments and here-documents are written "
        "together.",
        "comments-and-here-documents-are-not-arguments",
        URL,
    ),
    (
        CFG_003, 0,
        "An IPv6 address inside a URL is reported, and `[::1]` is allowed.",
        PLAIN_WORDS,
        "ipv6-in-a-url",
    ),
    # CFG-004 (a risky rule): no absolute path literal assigned to a
    # `readonly` constant.
    (
        CFG_004, 0,
        "A fixed absolute path assigned to a constant is reported.",
        "relative-and-computed-paths",
        FIXED_DIRECTORY,
    ),
    (
        CFG_004, 0,
        "The plain-text default inside an import (`${DIR:-/var/log}`) is "
        "checked.",
        "relative-default",
        "fixed-default",
    ),
    (
        CFG_004, 0,
        "`/dev/null`, `/dev/stdin`, `/dev/stdout`, `/dev/stderr` and `/tmp` "
        "itself are allowed.",
        "allowed-paths",
        "tmp-subdirectory",
    ),
    (
        CFG_004, 0,
        "The `/dev` paths are allowed.",
        "dev-paths",
        FIXED_DIRECTORY,
    ),
    (
        CFG_004, 0,
        "A path under `/tmp`, such as `/tmp/app`, is reported.",
        "allowed-paths",
        "tmp-subdirectory",
    ),
    (
        CFG_004, 0,
        "Ordinary variables, not made constant, are not covered.",
        VARIABLES_ARE_NOT_CONSTANTS,
        FIXED_DIRECTORY,
    ),
    (
        CFG_004, 0,
        "`declare -r` makes a constant, and its fixed path is reported.",
        VARIABLES_ARE_NOT_CONSTANTS,
        "declare-r-constant",
    ),
    (
        CFG_004, 0,
        "`typeset -r` makes a constant, and its fixed path is reported.",
        VARIABLES_ARE_NOT_CONSTANTS,
        "typeset-r-constant",
    ),
    (
        CFG_004, 0,
        "A variable that is set and later made `readonly` is a constant, and "
        "its fixed path is reported.",
        VARIABLES_ARE_NOT_CONSTANTS,
        "assigned-then-readonly",
    ),
    (
        CFG_004, 0,
        "`declare` without `-r`, and a name whose last value before "
        "`readonly` is not a fixed path, are not reported.",
        "declare-without-r-and-reassigned",
        "assigned-then-readonly",
    ),
    (
        CFG_004, 0,
        "Variables assigned inside functions are not constants.",
        "only-constants-are-checked",
        FIXED_DIRECTORY,
    ),
    # CFG-005: functions do not read the environment directly.
    (
        CFG_005, 0,
        "A name set at the top level may be read inside a function.",
        TOP_LEVEL_CONSTANT,
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "A name that is not set in the script, such as `${HOME}`, is a read "
        "of the environment and is reported.",
        TOP_LEVEL_CONSTANT,
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "A default does not make it local: `${TMPDIR:-/tmp}` is still "
        "reported.",
        TOP_LEVEL_CONSTANT,
        "tmpdir-default",
    ),
    (
        CFG_005, 0,
        "A local, a loop variable or a `read` target of the function may be "
        "read.",
        "locals-loop-variables-and-read-targets",
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "A variable the function sets without `local` may be read by that "
        "function.",
        "variable-set-without-local-in-the-same-function",
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "A name set by a different function does not count.",
        "variable-set-without-local-in-the-same-function",
        "set-by-another-function-is-not-this-ones",
    ),
    (
        CFG_005, 0,
        "A read inside a here-document body in a function is reported.",
        TOP_LEVEL_CONSTANT,
        "here-document-in-a-function",
    ),
    (
        CFG_005, 0,
        "Positional and special parameters, `FUNCNAME` and `LINENO` are "
        "provided by Bash and may be read.",
        "special-parameters",
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "`EPOCHREALTIME` and `EPOCHSECONDS`, which Bash provides, may be "
        "read.",
        "epoch-clock",
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "A script with no functions has nothing to check.",
        "no-functions",
        READS_HOME,
    ),
    (
        CFG_005, 0,
        "The file `runtime.sh` may read `SCRIPT_NAME`, which the importing "
        "script declares (decision 023).",
        "runtime",
        READS_HOME,
    ),
    # CFG-006 (a risky rule): numeric values are checked before first
    # use.
    (
        CFG_006, 0,
        "An option value used before it is checked is reported.",
        CHECKED_FIRST,
        "used-before-check",
    ),
    (
        CFG_006, 0,
        "An option value that is never checked is reported.",
        CHECKED_FIRST,
        NEVER_CHECKED,
    ),
    (
        CFG_006, 0,
        "An environment value used without a check in `check_environment` is "
        "reported.",
        "env-checked",
        "env-unchecked",
    ),
    (
        CFG_006, 0,
        "A check written as a `[[ =~ ${INTEGER_PATTERN} ]]` test counts.",
        "check-by-pattern",
        NEVER_CHECKED,
    ),
    (
        CFG_006, 0,
        "Copying a value to another name is not a use.",
        "copy-is-not-a-use",
        NEVER_CHECKED,
    ),
    (
        CFG_006, 0,
        "Using the value in arithmetic is a use.",
        ARITHMETIC_AFTER_CHECK,
        "arithmetic-use",
    ),
    (
        CFG_006, 0,
        "Using the value inside `$(( ))` is a use as well, with or without "
        "`${ }`.",
        ARITHMETIC_AFTER_CHECK,
        "arithmetic-expansion",
    ),
    (
        CFG_006, 0,
        "Arithmetic on the right of an assignment is a use.",
        ARITHMETIC_AFTER_CHECK,
        "arithmetic-in-an-assignment",
    ),
    (
        CFG_006, 0,
        "A check in only one branch counts.",
        "check-in-one-branch",
        "env-unchecked",
    ),
    (
        CFG_006, 0,
        "The ending of the name may be in any case.",
        "lower-case-name-checked",
        "lower-case-name-unchecked",
    ),
    (
        CFG_006, 0,
        "Only names ending `_DAYS`, `_COUNT`, `_SECONDS`, `_PORT`, `_SIZE`, "
        "`_LIMIT`, `_MAX`, `_MIN` or `_PERCENT` are covered.",
        "other-names",
        NEVER_CHECKED,
    ),
    (
        CFG_006, 0,
        "An imported value with another name is not tracked.",
        "other-names-are-not-tracked",
        NEVER_CHECKED,
    ),
    (
        CFG_006, 0,
        "Each of the nine endings is covered: `_DAYS`, `_COUNT`, `_SECONDS`, "
        "`_PORT`, `_SIZE`, `_LIMIT`, `_MAX`, `_MIN` and `_PERCENT`.",
        CHECKED_FIRST,
        "all-nine-endings",
    ),
]
