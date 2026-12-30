# python-kind: library
"""The rules of the first structure family: STRUCT-001 to STRUCT-003.

They read the state of the file that the syntax module gives (Java
decision 005): STRUCT-001 judges a file that is "parsed" or
"not-parsed", STRUCT-002 one that is "parsed" or "newer", and STRUCT-003
one that is "parsed". The reading of a file's own text is done by the
syntax module, so these rules only report where it found a fault.
"""

__all__ = ["RULES", "Struct001", "Struct002", "Struct003"]

from typing import override

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import errors, parse

_NEWER = (
    "the file uses a form newer than Java 21: an unnamed variable or "
    "pattern, a string template, a compact source file, an `import module`, "
    "a statement before a constructor call, or a primitive type pattern"
)
_NOT_A_MODULE = (
    "the file is named module-info.java but holds no module declaration"
)
_NO_KIND = "line 1 is not a java-kind declaration of a known kind"


class Struct001(base.Rule):
    """JAV-STRUCT-001: the file parses as Java 21."""

    rule_id = "JAV-STRUCT-001"
    states = (parse.PARSED, parse.NOT_PARSED, parse.MODULE)

    @override
    def check_source(self, source: Source) -> base.Outcome:
        error = source.parsed.error
        if error is None:
            return base.report(self._unread_module(source))
        return base.report((base.Finding(1, 1, errors.describe(error)),))

    @staticmethod
    def _unread_module(source: Source) -> tuple[base.Finding, ...]:
        # A file named exactly `module-info.java` that parses only as an
        # ordinary unit did not read as a module declaration.
        name = source.path.rpartition("/")[2]
        if name == parse.MODULE_INFO and source.parsed.state == parse.PARSED:
            return (base.Finding(1, 1, _NOT_A_MODULE),)
        return ()


class Struct002(base.Rule):
    """JAV-STRUCT-002: no syntax newer than Java 21.

    This is a plain rule and not a tree rule: a file with a newer form
    has no tree, only the places the syntax module found.
    """

    rule_id = "JAV-STRUCT-002"
    states = (parse.PARSED, parse.NEWER)

    @override
    def check_source(self, source: Source) -> base.Outcome:
        lines = source.parsed.decoded.lines
        found = []
        for offset in source.parsed.newer_reports:
            line, column = lines.position(offset)
            found.append(base.Finding(line, column, _NEWER))
        return base.report(found)


class Struct003(base.Rule):
    """JAV-STRUCT-003: line 1 declares the kind of the file."""

    rule_id = "JAV-STRUCT-003"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        if source.profile is None:
            return base.report((base.Finding(1, 1, _NO_KIND),))
        return base.report(())


RULES: tuple[type[base.Rule], ...] = (Struct001, Struct002, Struct003)
