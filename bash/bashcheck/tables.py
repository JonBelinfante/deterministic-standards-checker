# python-kind: library
"""Tables pinned in the program.

They hold lists that the standard names but does not spell out as rules.
"""
from __future__ import annotations

__all__ = [
    "ABSENT_ON_MACOS",
    "BASH_VARIABLES",
    "BUILTINS",
    "LOCATION_ENDINGS",
    "PORTABILITY_COMMANDS",
    "POST50_OPTIONS",
    "POST50_SHOPT",
    "POST50_TRANSFORMS",
    "POST50_VARIABLES",
    "SECRET_WORDS",
    "bash_provided",
    "secret_like",
]

# CFG-001, OBS-007, SEC-005: a name containing any of these (in any
# case) holds a secret.
SECRET_WORDS = (
    "password",
    "passwd",
    "secret",
    "token",
    "apikey",
    "api_key",
    "credential",
    "private_key",
)


# Version 8: a name that ends in one of these says where something is,
# not what it is (`DB_PASSWORD_FILE`).
LOCATION_ENDINGS = ("_file", "_path", "_dir")


def secret_like(name: str) -> bool:
    """Say whether a name looks as if it holds a secret.

    Args:
        name: The name to look at.

    Returns:
        True if the name contains a secret word and does not say where
        something is.
    """
    lowered = name.lower()
    if lowered.endswith(LOCATION_ENDINGS):
        return False
    return any(word in lowered for word in SECRET_WORDS)


# The builtins of Bash 5.0 (REQ-002, REQ-003, SEC-005, PLT-005): a
# command word that is one of these, or a function defined in the file,
# is not an external command.
BUILTINS = frozenset(
    """
. : [ alias bg bind break builtin caller cd command compgen complete
compopt continue declare dirs disown echo enable eval exec exit export
false fc fg getopts hash help history jobs kill let local logout mapfile
popd printf pushd pwd read readarray readonly return set shift shopt
source suspend test times trap true type typeset ulimit umask unalias
unset wait
""".split()
)

# Names Bash itself provides, so reading them inside a function is not a
# read of the environment (CFG-005).
BASH_VARIABLES = frozenset(
    """
FUNCNAME LINENO RANDOM SECONDS PIPESTATUS REPLY IFS UID EUID PPID PWD
OLDPWD SHLVL MAPFILE OPTARG OPTIND OPTERR HOSTNAME HOSTTYPE OSTYPE
MACHTYPE GROUPS COLUMNS LINES SHELLOPTS EPOCHREALTIME EPOCHSECONDS
""".split()
)


def bash_provided(name: str) -> bool:
    """Say whether Bash itself provides a name.

    Args:
        name: The name to look at.

    Returns:
        True if the name is one that Bash sets.
    """
    return name in BASH_VARIABLES or name.startswith("BASH")


# Appendix A of the standard: commands and flags that differ between
# systems (PLT-001, FUN-003). `xargs` is banned by PIP-004 and `mktemp`
# without a template by SEC-001, so neither is repeated under PLT-001.
ABSENT_ON_MACOS = ("timeout", "tac", "shuf", "nproc", "numfmt")
PORTABILITY_COMMANDS = frozenset(
    ("sed", "date", "grep", "find", "stat", "xargs", "base64", "mktemp")
    + ABSENT_ON_MACOS
)

# Introduced after Bash 5.0 (VER-001, standard version 4). Checked
# against the Bash NEWS file for 5.0 to 5.3 on 12 November 2026:
# EPOCHSECONDS, EPOCHREALTIME, BASH_ARGV0, `wait -f` and the shopts
# localvar_inherit, localvar_unset, progcomp_alias and assoc_expand_once
# are in 5.0, so they are allowed. Everything below is 5.1 or later.
POST50_VARIABLES = frozenset(
    ("SRANDOM", "BASH_MONOSECONDS", "BASH_TRAPSIG", "GLOBSORT")
)
POST50_TRANSFORMS = frozenset(
    "UuLKk"
)  # ${var@U}; @Q, @E, @P, @A and @a are older
POST50_SHOPT = frozenset(
    (
        "array_expand_once",
        "patsub_replacement",
        "varredir_close",
        "globskipdots",
        "noexpand_translation",
        "bash_source_fullpath",
    )
)
_ADDED_P = ("p",)
POST50_OPTIONS = {
    "wait": _ADDED_P,
    "local": ("I",),
    "declare": ("I",),
    "trap": ("P",),
    "ulimit": ("R",),
    "source": _ADDED_P,
    ".": _ADDED_P,
    "read": ("E",),
}  # builtin -> option letters added after 5.0
