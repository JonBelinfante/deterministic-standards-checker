# python-kind: library
"""The lists and numbers that the rule texts quote.

Each is written once, here, and `tests/test_standard.py` compares each
with its rule text in `docs/rules-approved.json` (or, for a list that no
rule text spells out, with the pinned lists of `docs/java-standard.md`).
A fact says what is listed; it never judges whether code may use it.
The lists are fixed per version of the checker: none comes from the
running interpreter or from a Java installation.
"""

__all__ = [
    "BIDI_RANGES",
    "BOXED_TYPES",
    "CLOSEABLE_NAMES",
    "CLOSEABLE_SUFFIXES",
    "COLLECTION_TYPES",
    "CONCRETE_COLLECTIONS",
    "CONSTANT_NAMED_TYPES",
    "DATE_TYPES",
    "EXCEPTION_TYPES",
    "FUNCTION_INTERFACES",
    "IMMUTABLE_FACTORY_PREFIXES",
    "INTERNAL_PACKAGES",
    "LAMBDA_INTERFACES",
    "LEGACY_TYPES",
    "MODIFIER_ORDER",
    "NAME_011_UNJUDGED_FIRST_WORDS",
    "NUMBERS_ALLOWED",
    "OPTIONAL_TYPES",
    "PRIMITIVE_TYPES",
    "RAW_TYPES",
    "STATIC_COLLECTIONS",
    "SUPPRESSION_ANNOTATIONS",
    "SUPPRESSION_MARKERS",
    "THRESHOLDS",
    "TODO_WORDS",
    "TUNABLE_DEFAULTS",
    "TUNABLE_KEYS",
    "UTILITY_WORDS",
    "VERBS",
]

# The 43 interfaces of java.util.function (LAMBDA-001).
FUNCTION_INTERFACES: tuple[str, ...] = (
    "BiConsumer", "BiFunction", "BinaryOperator", "BiPredicate",
    "BooleanSupplier", "Consumer", "DoubleBinaryOperator", "DoubleConsumer",
    "DoubleFunction", "DoublePredicate", "DoubleSupplier",
    "DoubleToIntFunction", "DoubleToLongFunction", "DoubleUnaryOperator",
    "Function", "IntBinaryOperator", "IntConsumer", "IntFunction",
    "IntPredicate", "IntSupplier", "IntToDoubleFunction",
    "IntToLongFunction", "IntUnaryOperator", "LongBinaryOperator",
    "LongConsumer", "LongFunction", "LongPredicate", "LongSupplier",
    "LongToDoubleFunction", "LongToIntFunction", "LongUnaryOperator",
    "ObjDoubleConsumer", "ObjIntConsumer", "ObjLongConsumer", "Predicate",
    "Supplier", "ToDoubleBiFunction", "ToDoubleFunction", "ToIntBiFunction",
    "ToIntFunction", "ToLongBiFunction", "ToLongFunction", "UnaryOperator",
)

# LAMBDA-001 adds three to the 43.
LAMBDA_INTERFACES: tuple[str, ...] = FUNCTION_INTERFACES + (
    "Runnable", "Callable", "Comparator",
)

# TYPE-001: the concrete JDK collections.
CONCRETE_COLLECTIONS: tuple[str, ...] = (
    "ArrayList", "LinkedList", "HashMap", "LinkedHashMap", "TreeMap",
    "HashSet", "LinkedHashSet", "TreeSet", "ArrayDeque", "PriorityQueue",
)

# IMM-004: nine names, written out; PriorityQueue is not one of them.
STATIC_COLLECTIONS: tuple[str, ...] = (
    "ArrayList", "LinkedList", "HashMap", "LinkedHashMap", "TreeMap",
    "HashSet", "LinkedHashSet", "TreeSet", "ArrayDeque",
)

# OPT-001 and IMM-005: six interfaces and the nine of IMM-004.
COLLECTION_TYPES: tuple[str, ...] = (
    "Collection", "List", "Set", "Map", "Queue", "Deque",
) + STATIC_COLLECTIONS

# TYPE-002: the JDK generic types that must not be raw.
RAW_TYPES: tuple[str, ...] = (
    "Collection", "List", "Set", "Map", "Queue", "Deque", "Iterable",
    "Iterator", "Optional", "Comparable", "Comparator", "Class",
    "ArrayList", "HashMap", "HashSet",
)

# API-001 and API-002.
LEGACY_TYPES: tuple[str, ...] = (
    "Vector", "Hashtable", "Stack", "Dictionary", "StringBuffer",
)
DATE_TYPES: tuple[str, ...] = ("Date", "Calendar", "GregorianCalendar")

# IMM-006.
OPTIONAL_TYPES: tuple[str, ...] = (
    "Optional", "OptionalInt", "OptionalLong", "OptionalDouble",
)

# NAME-004: the primitive types, their boxed types and ten named types.
PRIMITIVE_TYPES: tuple[str, ...] = (
    "boolean", "byte", "char", "short", "int", "long", "float", "double",
)
BOXED_TYPES: tuple[str, ...] = (
    "Boolean", "Byte", "Character", "Short", "Integer", "Long", "Float",
    "Double",
)
CONSTANT_NAMED_TYPES: tuple[str, ...] = (
    "String", "BigInteger", "BigDecimal", "Duration", "Instant",
    "LocalDate", "LocalTime", "LocalDateTime", "Pattern", "Path",
)

# ERR-002, ERR-004 and ERR-005.
EXCEPTION_TYPES: tuple[str, ...] = (
    "Throwable", "Exception", "RuntimeException",
)

# ERR-006: a java.io name that ends in one of the suffixes, or one of
# the names.
CLOSEABLE_SUFFIXES: tuple[str, ...] = (
    "InputStream", "OutputStream", "Reader", "Writer",
)
CLOSEABLE_NAMES: tuple[str, ...] = ("Scanner", "Socket", "ServerSocket")

# IMM-005: a call whose name begins with one of these is not judged.
IMMUTABLE_FACTORY_PREFIXES: tuple[str, ...] = (
    "copy", "unmodifiable", "immutable",
)

# CMT-002, CMT-003 and CMT-004.
TODO_WORDS: tuple[str, ...] = ("TODO", "FIXME", "XXX")
SUPPRESSION_MARKERS: tuple[str, ...] = (
    "NOPMD", "NOSONAR", "CHECKSTYLE:OFF", "CHECKSTYLE:ON", "noinspection",
    "@formatter:off", "@formatter:on", "fmt:off", "fmt:on",
)
SUPPRESSION_ANNOTATIONS: tuple[str, ...] = (
    "@SuppressWarnings", "@SuppressFBWarnings",
)

# IMP-005.
INTERNAL_PACKAGES: tuple[str, ...] = ("sun.", "com.sun.", "jdk.internal.")

# CLS-004: the last words of a type name that are not allowed.
UTILITY_WORDS: tuple[str, ...] = ("Util", "Utils", "Helper", "Helpers", "Misc")

# LAY-011: the order of the Java Language Specification.
MODIFIER_ORDER: tuple[str, ...] = (
    "public", "protected", "private", "abstract", "default", "static",
    "sealed", "non-sealed", "final", "transient", "volatile",
    "synchronized", "native", "strictfp",
)

# LAY-006: the bidirectional-override code points, first and last of each
# range.
BIDI_RANGES: tuple[tuple[int, int], ...] = ((0x202A, 0x202E), (0x2066, 0x2069))

# NAME-011: a method whose first word is one of these is not judged.
NAME_011_UNJUDGED_FIRST_WORDS: tuple[str, ...] = ("on", "new")

# NUM-001: the numeric literals that need no constant.
NUMBERS_ALLOWED: tuple[int, ...] = (-1, 0, 1, 2)

# The thresholds of the standard. Three are tunable, by these keys.
THRESHOLDS: dict[str, int] = {
    "complexity": 8,
    "file_lines": 500,
    "method_lines": 40,
    "parameters": 5,
    "nesting": 3,
    "returns": 4,
    "class_methods": 15,
    "class_fields": 10,
    "line_length": 100,
    "literal_chain": 4,
    "instanceof_chain": 3,
}
TUNABLE_KEYS: tuple[str, ...] = (
    "max_file_lines", "max_class_methods", "max_class_fields",
)
TUNABLE_DEFAULTS: dict[str, int] = {
    "max_file_lines": THRESHOLDS["file_lines"],
    "max_class_methods": THRESHOLDS["class_methods"],
    "max_class_fields": THRESHOLDS["class_fields"],
}

# NAME-011: the verbs, in the order of the standard.
VERBS: tuple[str, ...] = (
    "abort", "accept", "access", "accumulate", "acquire", "activate", "add",
    "adjust", "advance", "aggregate", "align", "allocate", "analyse",
    "analyze", "annotate", "append", "apply", "approve", "archive",
    "arrange", "as", "assemble", "assert", "assign", "assume", "attach",
    "authenticate", "authorise", "authorize", "await", "begin", "bind",
    "break", "build", "bypass", "calculate", "call", "can", "cancel",
    "capture", "cast", "catch", "change", "chat", "check", "chomp", "clean",
    "cleanup", "clear", "clone", "close", "collect", "combine", "commit",
    "compare", "compile", "complete", "compose", "compress", "compute",
    "configure", "confirm", "connect", "construct", "consume", "contains",
    "continue", "convert", "copy", "count", "create", "customise",
    "customize", "cut", "debug", "decide", "decode", "decompress",
    "decorate", "decrement", "decrypt", "defer", "define", "delete",
    "deliver", "deny", "deploy", "deregister", "derive", "describe",
    "deserialize", "destroy", "detach", "detect", "determine", "digest",
    "disable", "discard", "disconnect", "dismiss", "dispatch", "display",
    "divide", "do", "does", "download", "drain", "drop", "embed", "emit",
    "enable", "encode", "encrypt", "end", "ends", "enforce", "enqueue",
    "enrich", "ensure", "enter", "enumerate", "erase", "escalate", "escape",
    "establish", "estimate", "evaluate", "evict", "examine", "exclude",
    "execute", "exists", "exit", "expand", "expect", "expire", "export",
    "expose", "extend", "extract", "fail", "fetch", "fill", "filter",
    "finalise", "finalize", "find", "finish", "fire", "fix", "flatten",
    "flush", "fold", "follow", "forget", "format", "forward", "free",
    "freeze", "from", "gather", "generate", "get", "grab", "grant", "group",
    "guess", "halt", "handle", "has", "hash", "help", "hide", "hold",
    "identify", "ignore", "import", "include", "increment", "index",
    "inflate", "ingest", "inherit", "init", "initialise", "initialize",
    "initiate", "inject", "insert", "inspect", "install", "interpret",
    "interrupt", "intern", "introspect", "invalidate", "invert", "invoke",
    "is", "iterate", "join", "keep", "kill", "launch", "leave", "let",
    "lift", "limit", "link", "list", "listen", "load", "locate", "lock",
    "log", "make", "manage", "map", "mark", "match", "matches", "measure",
    "merge", "migrate", "mkdir", "moderate", "modify", "monitor", "mount",
    "move", "negate", "negotiate", "normalise", "normalize", "notify",
    "obtain", "of", "offer", "omit", "open", "optimise", "optimize",
    "order", "organise", "organize", "override", "overwrite", "park",
    "parse", "pause", "peek", "perform", "persist", "pick", "poll", "pop",
    "populate", "post", "prefer", "prepare", "prepend", "preserve",
    "prevent", "print", "probe", "process", "produce", "promote", "prompt",
    "propagate", "protect", "provide", "prune", "publish", "pull", "purge",
    "push", "put", "query", "queue", "raise", "reach", "read", "rebase",
    "rebind", "rebuild", "receive", "reclaim", "recognise", "recognize",
    "recompute", "reconfigure", "reconnect", "record", "recover",
    "recreate", "recycle", "redirect", "reduce", "refer", "reflect",
    "refresh", "refuse", "regenerate", "register", "rehash", "reinitialize",
    "reject", "relay", "release", "reload", "remap", "remember", "remove",
    "rename", "render", "repeat", "replace", "replicate", "report",
    "request", "require", "rerun", "reschedule", "reserve", "reset",
    "resize", "resolve", "respond", "restart", "restore", "resume",
    "retain", "retrieve", "retry", "return", "reuse", "reverse", "revert",
    "revoke", "rewrite", "roll", "rollback", "rotate", "round", "route",
    "run", "sanitise", "sanitize", "save", "scan", "schedule", "score",
    "scrub", "seal", "search", "seek", "select", "send", "separate",
    "serialise", "serialize", "set", "setup", "shift", "should", "show",
    "shrink", "shuffle", "shutdown", "sign", "simplify", "skip", "sleep",
    "slice", "solve", "sort", "spawn", "specify", "split", "spread",
    "start", "starts", "stop", "store", "stream", "strip", "submit",
    "subscribe", "substitute", "suggest", "summarise", "summarize",
    "supply", "suppress", "suspend", "swap", "sync", "synchronise",
    "synchronize", "take", "tear", "teardown", "terminate", "test", "throw",
    "to", "toggle", "tokenize", "tolerate", "trace", "track", "transfer",
    "transform", "transition", "translate", "traverse", "trigger", "trim",
    "truncate", "try", "tune", "unbind", "unescape", "uninstall", "unlock",
    "unmanage", "unmark", "unmount", "unpack", "unregister", "unset",
    "unsubscribe", "unwind", "unwrap", "unzip", "update", "upgrade",
    "upload", "use", "utilise", "utilize", "validate", "verify", "visit",
    "vote", "wait", "wake", "walk", "wants", "warn", "watch", "with",
    "withdraw", "wipe", "wrap", "write", "zip",
)
