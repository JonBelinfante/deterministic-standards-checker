# python-kind: library
"""What each import of a file is: used, redundant, in place or not.

For each import declaration this gives three facts and judges none of
them: a rule says what is allowed. An import is used when its simple
name is an identifier token outside the import lines, or an identifier
of a `{@link}`, `{@linkplain}`, `@see`, `@throws` or `@exception` target
in a Javadoc comment (standard, "Used import"). It is redundant when it
repeats an earlier import, names a type of `java.lang`, or names a type
of the file's own package. It is out of place when the two blocks, the
blank lines or the ASCII order of IMP-004 do not hold. Nothing here
reads another file or knows what a package holds.
"""

__all__ = [
    "BLANK_BETWEEN_BLOCKS",
    "BLANK_INSIDE_BLOCK",
    "ImportFact",
    "NO_BLANK_BETWEEN_BLOCKS",
    "OWN_PACKAGE",
    "REPEATED",
    "OTHER_AFTER_STATIC",
    "UNSORTED",
    "first_out_of_place",
    "read",
]

from collections.abc import Sequence
from dataclasses import dataclass, replace

from javacheck import javadoc
from javacheck.jdk import JAVA_LANG
from javacheck.syntax.decode import Decoded
from javacheck.syntax.tokens import Comment, Token
from javacheck.syntax.tree_decls import CompilationUnit, ImportDecl

REPEATED = "repeated"
OWN_PACKAGE = "own-package"
OTHER_AFTER_STATIC = "other-after-static"
UNSORTED = "unsorted"
BLANK_INSIDE_BLOCK = "blank-inside-block"
NO_BLANK_BETWEEN_BLOCKS = "no-blank-between-blocks"
BLANK_BETWEEN_BLOCKS = "several-blanks-between-blocks"
_BLANKS = " \t\f"


@dataclass(frozen=True)
class ImportFact:
    """One import declaration and what is true of it.

    Attributes:
        node: The declaration.
        name: The dotted name as written, with a final `.*` when the
            import is on demand.
        simple: The simple name: the last identifier. None for an
            import on demand, which has none.
        is_static: True for `import static`.
        on_demand: True when the name ends in `.*`.
        used: Whether the simple name is used (see the module); None
            for an import on demand, which has no simple name.
        redundant: Why the import changes nothing: "repeated" (an
            earlier import is the same), "java.lang" (a single-type
            import of a type of `java.lang`) or "own-package" (a
            single-type import of a type of the file's own package);
            None when it is not redundant.
        order: Why the import is out of place: "other-after-static",
            "blank-inside-block", "no-blank-between-blocks",
            "several-blanks-between-blocks" or "unsorted"; None when it
            is in place.
    """

    node: ImportDecl
    name: str
    simple: str | None
    is_static: bool
    on_demand: bool
    used: bool | None
    redundant: str | None
    order: str | None


def first_out_of_place(facts: Sequence[ImportFact]) -> ImportFact | None:
    """Find the first import that is out of place.

    Args:
        facts: The facts of the imports, in file order.

    Returns:
        The first fact whose order is not None, or None.
    """
    return next((fact for fact in facts if fact.order is not None), None)


def _line_is_blank(decoded: Decoded, line: int) -> bool:
    lines = decoded.lines
    start = lines.starts[line - 1]
    stop = (
        lines.starts[line] - len(lines.ends[line - 1])
        if line < len(lines.starts)
        else len(decoded.text)
    )
    return all(char in _BLANKS for char in decoded.text[start:stop])


def _blank_lines(
    previous: ImportDecl,
    current: ImportDecl,
    tokens: Sequence[Token],
    decoded: Decoded,
) -> int:
    after = decoded.lines.position(tokens[previous.last].start)[0]
    before = decoded.lines.position(tokens[current.first].start)[0]
    return sum(
        _line_is_blank(decoded, line) for line in range(after + 1, before)
    )


def _between_blocks(blanks: int) -> str | None:
    if blanks == 0:
        return NO_BLANK_BETWEEN_BLOCKS
    return BLANK_BETWEEN_BLOCKS if blanks > 1 else None


def _pair_fault(
    previous: ImportFact, current: ImportFact, blanks: int
) -> str | None:
    if previous.is_static != current.is_static:
        return _between_blocks(blanks)
    if blanks:
        return BLANK_INSIDE_BLOCK
    return UNSORTED if current.name < previous.name else None


def _order_fault(
    previous: ImportFact | None,
    current: ImportFact,
    *,
    static_before: bool,
    blanks: int,
) -> str | None:
    if not current.is_static and static_before:
        return OTHER_AFTER_STATIC
    if previous is None:
        return None
    return _pair_fault(previous, current, blanks)


def _identifiers_outside(
    unit: CompilationUnit, tokens: Sequence[Token]
) -> set[str]:
    inside: set[int] = set()
    for item in unit.imports:
        inside.update(range(item.first, item.last + 1))
    return {
        token.text
        for index, token in enumerate(tokens)
        if token.kind == "ident" and index not in inside
    }


def _identifiers_in_javadoc(comments: Sequence[Comment]) -> set[str]:
    names: set[str] = set()
    for comment in comments:
        if comment.kind == "javadoc":
            for reference in javadoc.read(comment).references:
                names.update(reference.identifiers)
    return names


def _parts(item: ImportDecl, tokens: Sequence[Token]) -> tuple[str, ...]:
    return tuple(tokens[part].text for part in item.name.parts)


def _redundant(
    item: ImportDecl,
    parts: tuple[str, ...],
    seen: set[tuple[bool, tuple[str, ...], bool]],
    package: tuple[str, ...] | None,
) -> str | None:
    key = (item.is_static, parts, item.on_demand)
    repeated = key in seen
    seen.add(key)
    if repeated:
        return REPEATED
    if item.is_static or item.on_demand:
        return None
    if parts[:-1] == (*JAVA_LANG.split("."),):
        return JAVA_LANG
    return (
        OWN_PACKAGE if package is not None and parts[:-1] == package else None
    )


def _facts(
    unit: CompilationUnit, tokens: Sequence[Token], comments: Sequence[Comment]
) -> list[ImportFact]:
    used = _identifiers_outside(unit, tokens) | _identifiers_in_javadoc(
        comments
    )
    package = (
        _parts(unit.package, tokens) if unit.package is not None else None
    )
    seen: set[tuple[bool, tuple[str, ...], bool]] = set()
    facts = []
    for item in unit.imports:
        parts = _parts(item, tokens)
        simple = None if item.on_demand else parts[-1]
        facts.append(
            ImportFact(
                item,
                ".".join(parts) + (".*" if item.on_demand else ""),
                simple,
                item.is_static,
                item.on_demand,
                None if simple is None else simple in used,
                _redundant(item, parts, seen, package),
                None,
            )
        )
    return facts


def read(
    unit: CompilationUnit,
    tokens: Sequence[Token],
    comments: Sequence[Comment],
    decoded: Decoded,
) -> tuple[ImportFact, ...]:
    """Say what is true of each import of a file.

    Args:
        unit: The compilation unit.
        tokens: The tokens of the file.
        comments: The comments of the file, as the lexer lists them.
        decoded: The decoded text, for the blank lines between imports.

    Returns:
        One fact for each import, in file order.
    """
    facts = _facts(unit, tokens, comments)
    placed: list[ImportFact] = []
    for index, fact in enumerate(facts):
        previous = placed[-1] if placed else None
        blanks = (
            _blank_lines(facts[index - 1].node, fact.node, tokens, decoded)
            if index
            else 0
        )
        static_before = any(earlier.is_static for earlier in placed)
        order = _order_fault(
            previous, fact, static_before=static_before, blanks=blanks
        )
        placed.append(replace(fact, order=order))
    return tuple(placed)
