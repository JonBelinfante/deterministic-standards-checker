"""Tables pinned in the program: lists the standard names but does not spell out as rules."""
from __future__ import annotations

# CFG-001, OBS-007, SEC-005: a name containing any of these (in any case) holds a secret.
SECRET_WORDS = ("password", "passwd", "secret", "token", "apikey", "api_key", "credential", "private_key")


def secret_like(name: str) -> bool:
    lowered = name.lower()
    return any(word in lowered for word in SECRET_WORDS)

# The builtins of Bash 4.4 (REQ-002, REQ-003, SEC-005, PLT-005): a command word that is one of these, or a
# function defined in the file, is not an external command.
BUILTINS = frozenset("""
. : [ alias bg bind break builtin caller cd command compgen complete compopt continue declare dirs disown echo
enable eval exec exit export false fc fg getopts hash help history jobs kill let local logout mapfile popd printf
pushd pwd read readarray readonly return set shift shopt source suspend test times trap true type typeset ulimit
umask unalias unset wait
""".split())

# Names Bash itself provides, so reading them inside a function is not a read of the environment (CFG-005).
BASH_VARIABLES = frozenset("""
FUNCNAME LINENO RANDOM SECONDS PIPESTATUS REPLY IFS UID EUID PPID PWD OLDPWD SHLVL MAPFILE OPTARG OPTIND OPTERR
HOSTNAME HOSTTYPE OSTYPE MACHTYPE GROUPS COLUMNS LINES SHELLOPTS
""".split())


def bash_provided(name: str) -> bool:
    return name in BASH_VARIABLES or name.startswith("BASH")

# Appendix A of the standard: commands and flags that differ between systems (PLT-001, FUN-003).
# `xargs` is banned by PIP-004 and `mktemp` without a template by SEC-001, so neither is repeated under PLT-001.
ABSENT_ON_MACOS = ("timeout", "tac", "shuf", "nproc", "numfmt")
PORTABILITY_COMMANDS = frozenset(
    ("sed", "date", "grep", "find", "stat", "xargs", "base64", "mktemp") + ABSENT_ON_MACOS)

# Introduced after Bash 4.4 (VER-001). Checked against the Bash NEWS file for 5.0 to 5.3 on 12 November 2026.
POST44_VARIABLES = frozenset(("EPOCHSECONDS", "EPOCHREALTIME", "SRANDOM", "BASH_ARGV0", "BASH_MONOSECONDS", "BASH_TRAPSIG", "GLOBSORT"))
POST44_TRANSFORMS = frozenset("UuLKk")  # ${var@U}; @Q, @E, @P, @A and @a are in 4.4
POST44_SHOPT = frozenset((
    "localvar_inherit", "localvar_unset", "progcomp_alias", "assoc_expand_once", "array_expand_once", "patsub_replacement",
    "varredir_close", "globskipdots", "noexpand_translation",
    "bash_source_fullpath"))
POST44_OPTIONS = {"wait": ("f", "p"), "local": ("I",), "declare": ("I",), "trap": ("P",), "ulimit": ("R",), "source": ("p",), ".": ("p",), "read": ("E",)}  # builtin -> option letters added after 4.4
