# python-kind: library
"""What the labels of a `switch` name: a default or enum constants.

An answer says what is there and judges nothing. A name in the tree is
the index of a token, so each question that compares names takes
`spelling`, a function from a token index to the text of that token.
IDIOM-006 and FLOW-009 each apply their own reading to these facts.
"""

__all__ = [
    "all_constants_of",
    "constant_name",
    "covers",
    "has_default",
    "labels",
]

from collections.abc import Callable, Iterator

from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_stmts

_SECOND_LAST = -2

type Spelling = Callable[[int], str]
type Constant = tuple[str | None, str]


def has_default(switch: tree_base.Node) -> bool:
    """Say whether a switch has a `default` label.

    The label may stand alone or in `case null, default`.

    Args:
        switch: A switch statement or a switch expression.

    Returns:
        True when any case is the `default` or has a default label.
    """
    return any(
        case.is_default
        or any(
            isinstance(label, tree_stmts.DefaultLabel) for label in case.labels
        )
        for case in switch.cases
    )


def labels(switch: tree_base.Node) -> Iterator[tree_base.Node]:
    """Give the labels of the cases that have no guard.

    Args:
        switch: A switch statement or a switch expression.

    Yields:
        Each label, in the order of the source.
    """
    for case in switch.cases:
        if case.guard is None:
            yield from case.labels


def _is_field_path(label: tree_base.Node) -> bool:
    # Say whether a label is a name followed by field links only.
    return (
        isinstance(label, tree_exprs.MemberChain)
        and isinstance(label.root, tree_exprs.NameExpression)
        and all(isinstance(link, tree_exprs.FieldLink) for link in label.links)
    )


def constant_name(
    label: tree_base.Node, spelling: Spelling
) -> Constant | None:
    """Give the qualifier and the name an enum label names.

    Args:
        label: A label of a case.
        spelling: The text of a token, from its index.

    Returns:
        `(None, "RED")` for `RED`, `("Color", "RED")` for `Color.RED` or
        `pkg.Color.RED`, and None for any other label.
    """
    if isinstance(label, tree_exprs.NameExpression):
        return None, spelling(label.name)
    if not _is_field_path(label):
        return None
    names = [label.root.name] + [link.name for link in label.links]
    return spelling(names[_SECOND_LAST]), spelling(names[-1])


def _all_labels(switch: tree_base.Node) -> Iterator[tree_base.Node]:
    # Give the labels of every case, guarded or not.
    for case in switch.cases:
        yield from case.labels


def _is_null(label: tree_base.Node) -> bool:
    return isinstance(label, tree_exprs.Literal) and label.kind == "null"


def _wanted(enum: tree_decls.EnumDecl, spelling: Spelling) -> set[str]:
    return {spelling(item.name) for item in enum.constants}


def covers(
    switch: tree_base.Node, enum: tree_decls.EnumDecl, spelling: Spelling
) -> bool:
    """Say whether the labels of a switch name every enum constant.

    Args:
        switch: A switch statement or a switch expression.
        enum: An enum declared in the file.
        spelling: The text of a token, from its index.

    Returns:
        True when the enum has constants and each is named by an
        unguarded label, plain or qualified by the enum's own name.
    """
    own = spelling(enum.name)
    named = set()
    for label in labels(switch):
        found = constant_name(label, spelling)
        if found is not None and found[0] in (None, own):
            named.add(found[1])
    wanted = _wanted(enum, spelling)
    return bool(wanted) and wanted <= named


def all_constants_of(
    switch: tree_base.Node, enum: tree_decls.EnumDecl, spelling: Spelling
) -> bool:
    """Say whether every label of a switch is a constant of an enum.

    Args:
        switch: A switch statement or a switch expression.
        enum: An enum declared in the file.
        spelling: The text of a token, from its index.

    Returns:
        True when the switch has a label other than `null`, and every
        label of every case names a constant of the enum, plain or
        qualified by its name. A default label, a pattern, a literal or
        any other name is not one, so a switch with one is False.
    """
    own = spelling(enum.name)
    wanted = _wanted(enum, spelling)
    found = [
        constant_name(label, spelling)
        for label in _all_labels(switch)
        if not _is_null(label)
    ]
    return bool(found) and all(
        item is not None and item[0] in (None, own) and item[1] in wanted
        for item in found
    )
