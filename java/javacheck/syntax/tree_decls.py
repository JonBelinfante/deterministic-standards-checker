# python-kind: library
"""The compilation unit and the declarations in it."""

__all__ = [
    "AnnotationTypeDecl",
    "ClassDecl",
    "CommentRef",
    "CompactConstructorDecl",
    "CompilationUnit",
    "ConstructorDecl",
    "EnumConstant",
    "EnumDecl",
    "FieldDecl",
    "ImportDecl",
    "Initializer",
    "InterfaceDecl",
    "MethodDecl",
    "PackageDecl",
    "RecordDecl",
    "TypeDecl",
]

from javacheck.syntax.tree_base import Node, node
from javacheck.syntax.tree_stmts import Block
from javacheck.syntax.tree_types import (
    Annotation,
    Modifiers,
    Parameter,
    QualifiedName,
    TypeParameter,
    VariableDeclarator,
)


@node
class PackageDecl(Node):
    """The package declaration.

    Attributes:
        annotations: The annotations before "package".
        name: The package name.
    """

    annotations: tuple[Annotation, ...]
    name: QualifiedName


@node
class ImportDecl(Node):
    """An import declaration.

    Attributes:
        is_static: True for "import static".
        name: The name imported, without a final star.
        on_demand: True when the name ends in ".*".
    """

    is_static: bool
    name: QualifiedName
    on_demand: bool


@node
class TypeDecl(Node):
    """What every type declaration has.

    Attributes:
        modifiers: The modifiers, or None.
        name: The token of the identifier.
        type_parameters: The type parameters, empty if none.
        members: The members of the body in order.
    """

    modifiers: Modifiers | None
    name: int
    type_parameters: tuple[TypeParameter, ...]
    members: tuple[Node, ...]


@node
class ClassDecl(TypeDecl):
    """A class.

    Attributes:
        extends: The superclass, or None.
        implements: The interfaces after "implements".
        permits: The types after "permits".
    """

    extends: Node | None
    implements: tuple[Node, ...]
    permits: tuple[Node, ...]


@node
class InterfaceDecl(TypeDecl):
    """An interface.

    Attributes:
        extends: The interfaces after "extends".
        permits: The types after "permits".
    """

    extends: tuple[Node, ...]
    permits: tuple[Node, ...]


@node
class EnumConstant(Node):
    """One constant of an enum.

    Attributes:
        annotations: The annotations before the name.
        name: The token of the identifier.
        arguments: The arguments, None when there are no brackets.
        members: The members of its own body, None when it has none.
    """

    annotations: tuple[Annotation, ...]
    name: int
    arguments: tuple[Node, ...] | None
    members: tuple[Node, ...] | None


@node
class EnumDecl(TypeDecl):
    """An enum.

    Attributes:
        implements: The interfaces after "implements".
        constants: The constants before the first member.
    """

    implements: tuple[Node, ...]
    constants: tuple[EnumConstant, ...]


@node
class RecordDecl(TypeDecl):
    """A record.

    Attributes:
        components: The record components.
        implements: The interfaces after "implements".
    """

    components: tuple[Parameter, ...]
    implements: tuple[Node, ...]


@node
class AnnotationTypeDecl(TypeDecl):
    """An annotation interface, written with "@interface"."""


@node
class FieldDecl(Node):
    """A field, or the constant of an interface.

    Attributes:
        modifiers: The modifiers, or None.
        type: The type.
        declarators: The names declared, in order.
    """

    modifiers: Modifiers | None
    type: Node
    declarators: tuple[VariableDeclarator, ...]


@node
class MethodDecl(Node):
    """A method.

    Attributes:
        modifiers: The modifiers, or None.
        type_parameters: The type parameters, empty if none.
        return_type: The result type, possibly void.
        name: The token of the identifier.
        parameters: The parameters.
        dimensions: The pairs of brackets after the parameters.
        throws: The types after "throws".
        body: The body, None when it ends in a semicolon.
        default_value: The value after "default" in an annotation
            interface, or None.
    """

    modifiers: Modifiers | None
    type_parameters: tuple[TypeParameter, ...]
    return_type: Node
    name: int
    parameters: tuple[Parameter, ...]
    dimensions: int
    throws: tuple[Node, ...]
    body: Block | None
    default_value: Node | None


@node
class ConstructorDecl(Node):
    """A constructor.

    Attributes:
        modifiers: The modifiers, or None.
        type_parameters: The type parameters, empty if none.
        name: The token of the identifier.
        parameters: The parameters.
        throws: The types after "throws".
        body: The body.
    """

    modifiers: Modifiers | None
    type_parameters: tuple[TypeParameter, ...]
    name: int
    parameters: tuple[Parameter, ...]
    throws: tuple[Node, ...]
    body: Block


@node
class CompactConstructorDecl(Node):
    """The constructor of a record that has no parameter list.

    Attributes:
        modifiers: The modifiers, or None.
        name: The token of the identifier.
        body: The body.
    """

    modifiers: Modifiers | None
    name: int
    body: Block


@node
class Initializer(Node):
    """An initialiser block of a class.

    Attributes:
        is_static: True for a static initialiser.
        body: The block.
    """

    is_static: bool
    body: Block


@node
class CommentRef(Node):
    """A comment, which is not a token.

    Both indexes are the index of the first token after the comment,
    which is the number of tokens for a comment at the end.

    Attributes:
        comment: The index in the list of comments of the lexer.
    """

    comment: int


@node
class CompilationUnit(Node):
    """A whole file.

    An empty file has first 0 and last -1.

    Attributes:
        package: The package declaration, or None.
        imports: The import declarations in order.
        types: The type declarations in order.
        comments: Every comment of the file, in order.
    """

    may_be_empty = True
    package: PackageDecl | None
    imports: tuple[ImportDecl, ...]
    types: tuple[TypeDecl, ...]
    comments: tuple[CommentRef, ...]
