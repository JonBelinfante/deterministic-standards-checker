# python-kind: test
"""What the tests of the last branches share (A-5).

A few guards in the rules cannot be reached by a file that parses, such
as a type that is not a class type in a `throws` list. The tests for
them call the helper with a node cut from a parsed file.
"""

from javacheck import nodes
from javacheck.sources import Source
from javacheck.syntax import parse, tree_base


def source_of(body: str, kind: str = "library") -> Source:
    """Parse a file and wrap it as a source.

    Args:
        body: The text after the kind line.
        kind: The kind of the file.

    Returns:
        The source, named `A.java`.
    """
    data = f"// java-kind: {kind}\n{body}\n".encode("utf-8")
    return Source("A.java", data, parse.parse(data))


def first_of(source: Source, kind: type[tree_base.Node]) -> tree_base.Node:
    """Find the first node of a kind in a parsed file.

    Args:
        source: A source that parsed.
        kind: The class of the node.

    Returns:
        The first node of that class, in document order.
    """
    unit = source.parsed.unit
    for found in nodes.below(unit) if unit is not None else ():
        if isinstance(found, kind):
            return found
    raise LookupError(kind.__name__)
