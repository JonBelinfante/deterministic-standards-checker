# python-kind: library
"""The modular compilation unit of `module-info.java` (JLS 7.3, 7.7)."""

__all__ = [
    "ExportsDirective",
    "ModularUnit",
    "ModuleDecl",
    "OpensDirective",
    "ProvidesDirective",
    "RequiresDirective",
    "UsesDirective",
]

from javacheck.syntax.tree_base import Node, node
from javacheck.syntax.tree_decls import CommentRef, ImportDecl
from javacheck.syntax.tree_types import Annotation, QualifiedName


@node
class RequiresDirective(Node):
    """A `requires` directive.

    Attributes:
        is_transitive: True when `transitive` is a modifier.
        is_static: True when `static` is a modifier.
        name: The module required.
    """

    is_transitive: bool
    is_static: bool
    name: QualifiedName


@node
class ExportsDirective(Node):
    """An `exports` directive.

    Attributes:
        name: The package exported.
        targets: The modules after `to`, empty when there is no `to`.
    """

    name: QualifiedName
    targets: tuple[QualifiedName, ...]


@node
class OpensDirective(Node):
    """An `opens` directive.

    Attributes:
        name: The package opened.
        targets: The modules after `to`, empty when there is no `to`.
    """

    name: QualifiedName
    targets: tuple[QualifiedName, ...]


@node
class UsesDirective(Node):
    """A `uses` directive.

    Attributes:
        name: The service type.
    """

    name: QualifiedName


@node
class ProvidesDirective(Node):
    """A `provides` directive.

    Attributes:
        name: The service type.
        providers: The types after `with`, at least one.
    """

    name: QualifiedName
    providers: tuple[QualifiedName, ...]


@node
class ModuleDecl(Node):
    """The module declaration.

    Attributes:
        annotations: The annotations before the module.
        is_open: True for `open module`.
        name: The name of the module.
        directives: The directives of the body in order.
    """

    annotations: tuple[Annotation, ...]
    is_open: bool
    name: QualifiedName
    directives: tuple[Node, ...]


@node
class ModularUnit(Node):
    """A whole `module-info.java`: imports, then one module declaration.

    Attributes:
        imports: The import declarations in order.
        module: The module declaration.
        comments: Every comment of the file, in order.
    """

    imports: tuple[ImportDecl, ...]
    module: ModuleDecl
    comments: tuple[CommentRef, ...]
