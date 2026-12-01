# python-kind: library
"""The numbers and lists that the rules quote, fixed in the checker.

There is no configuration (PRD section 12). A test compares each number
and list with the standard, so the two cannot drift apart. The three
pinned lists never come from the running interpreter (Python decisions
005 and 006).
"""

__all__ = [
    "BANNED_MODULES",
    "BIDI_CONTROLS",
    "CONFUSABLES",
    "PYTHON_DUNDERS",
    "BUILTINS_3_12",
    "BUILTINS_UNION",
    "CHECKSUM_ENDINGS",
    "SENSITIVE_WORDS",
    "STANDARD_LIBRARY",
    "SUPPRESSIONS",
    "THRESHOLDS",
    "TYPE_FACTORIES",
    "TYPING_NAMES",
    "BARE_GENERICS",
    "UNITTEST_HOOKS",
    "ALLOWED_NUMBERS",
]

THRESHOLDS = {
    "complexity": 8,
    "file lines": 500,
    "function lines": 40,
    "parameters": 5,
    "nesting": 3,
    "returns": 4,
    "try body": 5,
    "class methods": 15,
    "class attributes": 10,
    "pattern length": 40,
    "repeated string": 2,
    "code line": 79,
    "comment line": 72,
}

# Numbers that need no name (NUM-001).
ALLOWED_NUMBERS = (0, 1, -1, 2)

# Whole `_`-separated parts that make a name sensitive (SEC-006).
SENSITIVE_WORDS = frozenset(
    {"PASSWORD", "PASSWD", "SECRET", "TOKEN", "KEY", "CREDENTIAL",
     "CREDENTIALS", "PRIVATE"}
)
# A last part that says where something is or what it hashes (SEC-006).
CHECKSUM_ENDINGS = frozenset(
    {"FILE", "PATH", "DIR", "SHA256", "SHA512", "CHECKSUM", "DIGEST"}
)

# Comments that switch a tool off (HDR-005), in lower case with no spaces.
SUPPRESSIONS = (
    "noqa", "type:ignore", "pyright:ignore", "mypy:", "pylint:disable",
    "nosec", "fmt:off", "fmt:skip", "isort:skip", "pragma:nocover",
)

# The characters that change the direction of text (LAY-007): the marks, the
# embeddings and overrides, and the isolates.
BIDI_CONTROLS = frozenset(
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
    "\u2066\u2067\u2068\u2069"
)

# The Cyrillic and Greek letters and the typographic punctuation that look
# like an ASCII character, with the character they look like (LAY-008).
# The list is fixed here and never comes from the running interpreter.
CONFUSABLES = {
    # Cyrillic capital letters.
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X", "\u0405": "S",
    "\u0406": "I", "\u0408": "J", "\u04c0": "I",
    # Cyrillic small letters.
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0443": "y", "\u0445": "x", "\u0455": "s",
    "\u0456": "i", "\u0458": "j", "\u04cf": "l", "\u0501": "d",
    "\u051b": "q", "\u051d": "w", "\u04bb": "h",
    # Greek capital letters.
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z",
    "\u0397": "H", "\u0399": "I", "\u039a": "K", "\u039c": "M",
    "\u039d": "N", "\u039f": "O", "\u03a1": "P", "\u03a4": "T",
    "\u03a5": "Y", "\u03a7": "X",
    # Greek small letters.
    "\u03b9": "i", "\u03bf": "o", "\u03bd": "v", "\u03c1": "p",
    "\u03c5": "u", "\u03f2": "c", "\u03f3": "j",
    # Typographic punctuation.
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2026": "...",
    "\u2032": "'", "\u2033": '"',
}

# The names of the form `__x__` that Python defines, and the two that every
# project uses by convention (NAME-010). The list is fixed here.
PYTHON_DUNDERS = frozenset(
    """
    __abs__ __add__ __aenter__ __aexit__ __aiter__ __all__ __and__
    __annotations__ __anext__ __await__ __bases__ __bool__ __buffer__
    __builtins__ __bytes__ __cached__ __call__ __ceil__ __class__
    __class_getitem__ __complex__ __contains__ __copy__ __debug__
    __deepcopy__ __del__ __delattr__ __delete__ __delitem__ __dict__
    __dir__ __divmod__ __doc__ __enter__ __eq__ __exit__ __file__
    __firstlineno__ __float__ __floor__ __floordiv__ __format__ __fspath__
    __ge__ __get__ __getattr__ __getattribute__ __getitem__ __getnewargs__
    __getnewargs_ex__ __getstate__ __gt__ __hash__ __iadd__ __iand__
    __ifloordiv__ __ilshift__ __imatmul__ __imod__ __imul__ __index__
    __init__ __init_subclass__ __instancecheck__ __int__ __invert__ __ior__
    __ipow__ __irshift__ __isub__ __iter__ __itruediv__ __ixor__ __le__
    __len__ __length_hint__ __loader__ __lshift__ __lt__ __main__ __matmul__
    __missing__ __mod__ __module__ __mro__ __mro_entries__ __mul__ __name__
    __ne__ __neg__ __new__ __or__ __package__ __path__ __pos__ __pow__
    __prepare__ __qualname__ __radd__ __rand__ __rdivmod__ __reduce__
    __reduce_ex__ __release_buffer__ __repr__ __reversed__ __rfloordiv__
    __rlshift__ __rmatmul__ __rmod__ __rmul__ __ror__ __round__ __rpow__
    __rrshift__ __rshift__ __rsub__ __rtruediv__ __rxor__ __set__
    __set_name__ __setattr__ __setitem__ __setstate__ __sizeof__ __slots__
    __spec__ __static_attributes__ __str__ __sub__ __subclasscheck__
    __subclasses__ __truediv__ __trunc__ __version__ __xor__ __replace__
    """.split()
)

# Calls that make a type, a type variable or a class, so that the name they
# are assigned to is written like a class (NAME-001, NAME-002).
TYPE_FACTORIES = frozenset(
    {"TypeVar", "ParamSpec", "TypeVarTuple", "NewType", "NamedTuple",
     "namedtuple", "TypedDict"}
)

# Names of `typing` that the standard replaces with built-in forms
# (TYPE-004).
TYPING_NAMES = frozenset(
    {"List", "Dict", "Set", "FrozenSet", "Tuple", "Type", "Text",
     "Optional", "Union"}
)

# Generic types that are written with their parameters (TYPE-009).
BARE_GENERICS = frozenset(
    {"list", "dict", "set", "frozenset", "tuple", "type", "Sequence",
     "Mapping", "Iterable", "Iterator", "Callable", "Generator"}
)

# Method names that the `unittest` module asks a test class to define.
UNITTEST_HOOKS = frozenset(
    {"setUp", "tearDown", "setUpClass", "tearDownClass", "asyncSetUp",
     "asyncTearDown"}
)

# Exception classes that have no `Error`, `Exception` or `Warning` ending
# (ERR-011).
OTHER_EXCEPTIONS = frozenset(
    {"KeyboardInterrupt", "StopIteration", "StopAsyncIteration",
     "SystemExit", "GeneratorExit", "BaseExceptionGroup", "ExceptionGroup"}
)

# The methods of a logger that write a record (LOG-001 to LOG-006).
LOG_METHODS = frozenset(
    {"debug", "info", "warning", "warn", "error", "exception", "critical",
     "fatal", "log"}
)

# Modules that are never imported (IMP-006).
BANNED_MODULES = frozenset(
    {"pickle", "marshal", "shelve", "telnetlib", "ftplib"}
)

# The module names of Python 3.12 (IMP-004, NAME-006).
STANDARD_LIBRARY = frozenset(
    {
        "__future__", "_abc", "_aix_support", "_ast", "_asyncio",
        "_bisect", "_blake2", "_bz2", "_codecs", "_codecs_cn",
        "_codecs_hk", "_codecs_iso2022", "_codecs_jp", "_codecs_kr",
        "_codecs_tw", "_collections", "_collections_abc", "_compat_pickle",
        "_compression", "_contextvars", "_crypt", "_csv", "_ctypes",
        "_curses", "_curses_panel", "_datetime", "_dbm", "_decimal",
        "_elementtree", "_frozen_importlib", "_frozen_importlib_external",
        "_functools", "_gdbm", "_hashlib", "_heapq", "_imp", "_io",
        "_json", "_locale", "_lsprof", "_lzma", "_markupbase", "_md5",
        "_msi", "_multibytecodec", "_multiprocessing", "_opcode",
        "_operator", "_osx_support", "_overlapped", "_pickle",
        "_posixshmem", "_posixsubprocess", "_py_abc", "_pydatetime",
        "_pydecimal", "_pyio", "_pylong", "_queue", "_random", "_scproxy",
        "_sha1", "_sha2", "_sha3", "_signal", "_sitebuiltins", "_socket",
        "_sqlite3", "_sre", "_ssl", "_stat", "_statistics", "_string",
        "_strptime", "_struct", "_symtable", "_thread", "_threading_local",
        "_tkinter", "_tokenize", "_tracemalloc", "_typing", "_uuid",
        "_warnings", "_weakref", "_weakrefset", "_winapi", "_wmi",
        "_zoneinfo", "abc", "aifc", "antigravity", "argparse", "array",
        "ast", "asyncio", "atexit", "audioop", "base64", "bdb", "binascii",
        "bisect", "builtins", "bz2", "cProfile", "calendar", "cgi",
        "cgitb", "chunk", "cmath", "cmd", "code", "codecs", "codeop",
        "collections", "colorsys", "compileall", "concurrent",
        "configparser", "contextlib", "contextvars", "copy", "copyreg",
        "crypt", "csv", "ctypes", "curses", "dataclasses", "datetime",
        "dbm", "decimal", "difflib", "dis", "doctest", "email",
        "encodings", "ensurepip", "enum", "errno", "faulthandler", "fcntl",
        "filecmp", "fileinput", "fnmatch", "fractions", "ftplib",
        "functools", "gc", "genericpath", "getopt", "getpass", "gettext",
        "glob", "graphlib", "grp", "gzip", "hashlib", "heapq", "hmac",
        "html", "http", "idlelib", "imaplib", "imghdr", "importlib",
        "inspect", "io", "ipaddress", "itertools", "json", "keyword",
        "lib2to3", "linecache", "locale", "logging", "lzma", "mailbox",
        "mailcap", "marshal", "math", "mimetypes", "mmap", "modulefinder",
        "msilib", "msvcrt", "multiprocessing", "netrc", "nis", "nntplib",
        "nt", "ntpath", "nturl2path", "numbers", "opcode", "operator",
        "optparse", "os", "ossaudiodev", "pathlib", "pdb", "pickle",
        "pickletools", "pipes", "pkgutil", "platform", "plistlib",
        "poplib", "posix", "posixpath", "pprint", "profile", "pstats",
        "pty", "pwd", "py_compile", "pyclbr", "pydoc", "pydoc_data",
        "pyexpat", "queue", "quopri", "random", "re", "readline",
        "reprlib", "resource", "rlcompleter", "runpy", "sched", "secrets",
        "select", "selectors", "shelve", "shlex", "shutil", "signal",
        "site", "smtplib", "sndhdr", "socket", "socketserver", "spwd",
        "sqlite3", "sre_compile", "sre_constants", "sre_parse", "ssl",
        "stat", "statistics", "string", "stringprep", "struct",
        "subprocess", "sunau", "symtable", "sys", "sysconfig", "syslog",
        "tabnanny", "tarfile", "telnetlib", "tempfile", "termios",
        "textwrap", "this", "threading", "time", "timeit", "tkinter",
        "token", "tokenize", "tomllib", "trace", "traceback",
        "tracemalloc", "tty", "turtle", "turtledemo", "types", "typing",
        "unicodedata", "unittest", "urllib", "uu", "uuid", "venv",
        "warnings", "wave", "weakref", "webbrowser", "winreg", "winsound",
        "wsgiref", "xdrlib", "xml", "xmlrpc", "zipapp", "zipfile",
        "zipimport", "zlib", "zoneinfo"
    }
)


# The builtin names of Python 3.12 (SCOPE-003).
BUILTINS_3_12 = frozenset(
    {
        "ArithmeticError", "AssertionError", "AttributeError",
        "BaseException", "BaseExceptionGroup", "BlockingIOError",
        "BrokenPipeError", "BufferError", "BytesWarning",
        "ChildProcessError", "ConnectionAbortedError", "ConnectionError",
        "ConnectionRefusedError", "ConnectionResetError",
        "DeprecationWarning", "EOFError", "Ellipsis", "EncodingWarning",
        "EnvironmentError", "Exception", "ExceptionGroup", "False",
        "FileExistsError", "FileNotFoundError", "FloatingPointError",
        "FutureWarning", "GeneratorExit", "IOError", "ImportError",
        "ImportWarning", "IndentationError", "IndexError",
        "InterruptedError", "IsADirectoryError", "KeyError",
        "KeyboardInterrupt", "LookupError", "MemoryError",
        "ModuleNotFoundError", "NameError", "None", "NotADirectoryError",
        "NotImplemented", "NotImplementedError", "OSError",
        "OverflowError", "PendingDeprecationWarning", "PermissionError",
        "ProcessLookupError", "RecursionError", "ReferenceError",
        "ResourceWarning", "RuntimeError", "RuntimeWarning",
        "StopAsyncIteration", "StopIteration", "SyntaxError",
        "SyntaxWarning", "SystemError", "SystemExit", "TabError",
        "TimeoutError", "True", "TypeError", "UnboundLocalError",
        "UnicodeDecodeError", "UnicodeEncodeError", "UnicodeError",
        "UnicodeTranslateError", "UnicodeWarning", "UserWarning",
        "ValueError", "Warning", "ZeroDivisionError", "__build_class__",
        "__debug__", "__doc__", "__import__", "__loader__", "__name__",
        "__package__", "__spec__", "abs", "aiter", "all", "anext", "any",
        "ascii", "bin", "bool", "breakpoint", "bytearray", "bytes",
        "callable", "chr", "classmethod", "compile", "complex",
        "copyright", "credits", "delattr", "dict", "dir", "divmod",
        "enumerate", "eval", "exec", "exit", "filter", "float", "format",
        "frozenset", "getattr", "globals", "hasattr", "hash", "help",
        "hex", "id", "input", "int", "isinstance", "issubclass", "iter",
        "len", "license", "list", "locals", "map", "max", "memoryview",
        "min", "next", "object", "oct", "open", "ord", "pow", "print",
        "property", "quit", "range", "repr", "reversed", "round", "set",
        "setattr", "slice", "sorted", "staticmethod", "str", "sum",
        "super", "tuple", "type", "vars", "zip"
    }
)


# The union of the builtin names of Python 3.12 to 3.14 (NAME-004).
BUILTINS_UNION = frozenset(
    {
        "ArithmeticError", "AssertionError", "AttributeError",
        "BaseException", "BaseExceptionGroup", "BlockingIOError",
        "BrokenPipeError", "BufferError", "BytesWarning",
        "ChildProcessError", "ConnectionAbortedError", "ConnectionError",
        "ConnectionRefusedError", "ConnectionResetError",
        "DeprecationWarning", "EOFError", "Ellipsis", "EncodingWarning",
        "EnvironmentError", "Exception", "ExceptionGroup", "False",
        "FileExistsError", "FileNotFoundError", "FloatingPointError",
        "FutureWarning", "GeneratorExit", "IOError", "ImportError",
        "ImportWarning", "IndentationError", "IndexError",
        "InterruptedError", "IsADirectoryError", "KeyError",
        "KeyboardInterrupt", "LookupError", "MemoryError",
        "ModuleNotFoundError", "NameError", "None", "NotADirectoryError",
        "NotImplemented", "NotImplementedError", "OSError",
        "OverflowError", "PendingDeprecationWarning", "PermissionError",
        "ProcessLookupError", "PythonFinalizationError", "RecursionError",
        "ReferenceError", "ResourceWarning", "RuntimeError",
        "RuntimeWarning", "StopAsyncIteration", "StopIteration",
        "SyntaxError", "SyntaxWarning", "SystemError", "SystemExit",
        "TabError", "TimeoutError", "True", "TypeError",
        "UnboundLocalError", "UnicodeDecodeError", "UnicodeEncodeError",
        "UnicodeError", "UnicodeTranslateError", "UnicodeWarning",
        "UserWarning", "ValueError", "Warning", "ZeroDivisionError",
        "_IncompleteInputError", "__build_class__", "__debug__", "__doc__",
        "__import__", "__loader__", "__name__", "__package__", "__spec__",
        "abs", "aiter", "all", "anext", "any", "ascii", "bin", "bool",
        "breakpoint", "bytearray", "bytes", "callable", "chr",
        "classmethod", "compile", "complex", "copyright", "credits",
        "delattr", "dict", "dir", "divmod", "enumerate", "eval", "exec",
        "exit", "filter", "float", "format", "frozenset", "getattr",
        "globals", "hasattr", "hash", "help", "hex", "id", "input", "int",
        "isinstance", "issubclass", "iter", "len", "license", "list",
        "locals", "map", "max", "memoryview", "min", "next", "object",
        "oct", "open", "ord", "pow", "print", "property", "quit", "range",
        "repr", "reversed", "round", "set", "setattr", "slice", "sorted",
        "staticmethod", "str", "sum", "super", "tuple", "type", "vars",
        "zip"
    }
)
