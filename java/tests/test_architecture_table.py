# python-kind: test
"""The table of design 4.5, and the lists of what is banned (C-6).

For every module, the checker modules it may import and the standard
library modules it may import. An entry of the first table allows the
module itself and everything below it. A task that adds a module adds
its row to both tables.
"""

PACKAGE = "javacheck"

SYNTAX = ("syntax",)
FACTS = (
    "nodes",
    "names",
    "jdk",
    "jdktypes",
    "publicity",
    "members",
    "complexity",
    "literals",
    "imports",
    "javadoc",
    "shapes",
    "switch_labels",
    "declared_types",
    "built_text",
    "jdk_use",
    "api_support",
)
FOUNDATION = ("syntax", "standard", "standard_verbs", "exits", "version")
INPUT = ("sources", "catalogue", "deadline", "config")

# A rule module imports the base, the input it reads, the standard, the
# parser and the facts, never another rule module or what runs a check.
FAMILY_CHECKER = ("rules.base", "sources") + FOUNDATION + FACTS
FAMILY_STDLIB = frozenset(
    {
        "abc",
        "collections",
        "collections.abc",
        "dataclasses",
        "enum",
        "functools",
        "itertools",
        "typing",
    }
)
BASE_NAMES = ("__init__.py", "base.py", "registry.py")

STDLIB = {
    "__init__.py": (),
    "__main__.py": ("sys",),
    "catalogue.py": (
        "dataclasses",
        "hashlib",
        "json",
        "pathlib",
        "pkgutil",
        "typing",
    ),
    "cli.py": ("argparse", "collections.abc", "pathlib", "sys", "typing"),
    "complexity.py": ("collections.abc",),
    "config.py": ("dataclasses",),
    "deadline.py": ("collections.abc", "time"),
    "exits.py": (),
    "imports.py": ("collections.abc", "dataclasses"),
    "javadoc.py": ("collections.abc", "dataclasses"),
    "jdk.py": ("collections.abc",),
    "jdktypes.py": (),
    "literals.py": (),
    "members.py": ("collections.abc",),
    "names.py": (),
    "nodes.py": ("bisect", "collections.abc"),
    "orchestrator.py": ("collections.abc", "typing"),
    "publicity.py": ("collections.abc",),
    "rules/__init__.py": (),
    "rules/base.py": ("abc", "collections.abc", "dataclasses", "typing"),
    "rules/registry.py": ("itertools",),
    "shapes.py": ("collections.abc", "dataclasses"),
    "switch_labels.py": ("collections.abc",),
    "declared_types.py": ("collections.abc",),
    "built_text.py": ("collections.abc",),
    "jdk_use.py": ("collections.abc", "typing"),
    "api_support.py": ("collections.abc", "typing"),
    "sources.py": (
        "collections.abc",
        "contextlib",
        "dataclasses",
        "os",
        "pathlib",
        "stat",
    ),
    "standard.py": (),
    "standard_verbs.py": (),
    "trail.py": ("collections.abc", "hashlib", "json", "typing"),
    "verdict.py": ("dataclasses", "json"),
    "version.py": (),
    "syntax/__init__.py": (),
    "syntax/ascii.py": (),
    "syntax/cursor.py": ("collections.abc", "typing"),
    "syntax/decode.py": ("bisect", "codecs", "dataclasses", "re"),
    "syntax/errors.py": ("dataclasses",),
    "syntax/escapes.py": ("dataclasses",),
    "syntax/grammar_annotations.py": (),
    "syntax/grammar_arguments.py": (),
    "syntax/grammar_bodies.py": (),
    "syntax/grammar_control.py": ("collections.abc",),
    "syntax/grammar_creators.py": (),
    "syntax/grammar_declarations.py": (),
    "syntax/grammar_expressions.py": ("dataclasses",),
    "syntax/grammar_files.py": ("bisect",),
    "syntax/grammar_lambdas.py": ("collections.abc",),
    "syntax/grammar_links.py": (),
    "syntax/grammar_locals.py": (),
    "syntax/grammar_members.py": (),
    "syntax/grammar_modules.py": ("collections.abc",),
    "syntax/grammar_parameters.py": (),
    "syntax/grammar_patterns.py": (),
    "syntax/grammar_primary.py": ("collections.abc",),
    "syntax/grammar_simple.py": (),
    "syntax/grammar_statements.py": (),
    "syntax/grammar_types.py": (),
    "syntax/kind.py": (),
    "syntax/lex_numbers.py": (),
    "syntax/lex_text.py": ("re",),
    "syntax/lexer.py": ("re",),
    "syntax/newer.py": (),
    "syntax/parse.py": ("collections.abc", "dataclasses"),
    "syntax/snippet.py": ("collections.abc",),
    "syntax/tokens.py": ("dataclasses",),
    "syntax/tree_base.py": (
        "collections.abc",
        "dataclasses",
        "functools",
        "operator",
    ),
    "syntax/tree_decls.py": (),
    "syntax/tree_exprs.py": (),
    "syntax/tree_modules.py": (),
    "syntax/tree_stmts.py": (),
    "syntax/tree_types.py": (),
}

CHECKER = {
    "__init__.py": (),
    "__main__.py": ("cli",),
    "catalogue.py": (),
    "cli.py": (
        "exits",
        "orchestrator",
        "rules",
        "trail",
        "verdict",
        "version",
    )
    + INPUT,
    "config.py": SYNTAX,
    "deadline.py": (),
    "exits.py": (),
    "orchestrator.py": ("exits", "rules.base", "syntax", "verdict") + INPUT,
    "rules/__init__.py": (),
    "rules/base.py": FOUNDATION + FACTS + ("sources", "config", "deadline"),
    "rules/registry.py": ("rules", "config", "standard"),
    "sources.py": ("syntax", "standard", "deadline", "exits"),
    "standard.py": (),
    "standard_verbs.py": (),
    "trail.py": ("verdict",),
    "verdict.py": ("catalogue", "config", "version", "exits", "standard"),
    "version.py": (),
    **{f"{fact}.py": FOUNDATION + FACTS for fact in FACTS},
    **{name: SYNTAX for name in STDLIB if name.startswith("syntax/")},
}

BANNED_CALLS = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "__import__",
        "float",
        "globals",
        "locals",
        "vars",
        "breakpoint",
        "input",
    }
)
BANNED_ATTRIBUTES = frozenset(
    {
        "system",
        "popen",
        "environ",
        "getenv",
        "gethostname",
        "setrecursionlimit",
    }
)
BANNED_IMPORTS = frozenset(
    {
        "subprocess",
        "socket",
        "importlib",
        "runpy",
        "urllib",
        "http",
        "ast",
        "tokenize",
        "symtable",
        "unicodedata",
        "locale",
    }
)
CLOCK_IMPORTS = frozenset({"time", "datetime", "sched"})
CLOCK_ATTRIBUTES = frozenset(
    {
        "monotonic",
        "monotonic_ns",
        "perf_counter",
        "perf_counter_ns",
        "process_time",
        "time_ns",
        "now",
        "utcnow",
        "today",
        "sleep",
    }
)
FILE_NAMES = frozenset({"open"})
FILE_ATTRIBUTES = frozenset(
    {"open", "read_bytes", "read_text", "write_bytes", "write_text"}
)
UNICODE_METHODS = frozenset(
    {
        "splitlines",
        "casefold",
        "lower",
        "upper",
        "isspace",
        "isalpha",
        "isalnum",
        "isdigit",
        "isdecimal",
        "isnumeric",
        "isidentifier",
        "isprintable",
        "title",
        "swapcase",
        "capitalize",
    }
)
BARE_METHODS = frozenset({"split", "strip", "lstrip", "rstrip"})
REGEX_FUNCTIONS = frozenset(
    {
        "compile",
        "match",
        "search",
        "fullmatch",
        "sub",
        "subn",
        "split",
        "findall",
        "finditer",
    }
)
FILE_MODULES = ("sources.py", "catalogue.py")
HASH_MODULES = ("catalogue.py", "trail.py")
TEXT_MODULES = (
    "javadoc.py",
    "names.py",
    "sources.py",
    "standard.py",
    "standard_verbs.py",
)
