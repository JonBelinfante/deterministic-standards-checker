# python-kind: test
"""A small builder of declarations and tokens, for the type facts."""

from javacheck.syntax import tree_decls, tree_stmts, tree_types
from javacheck.syntax.tokens import Token


class MemberBuilder:
    """Makes tokens and the nodes that point at them.

    Attributes:
        tokens: The tokens made so far.
        count: The number of spans handed out so far.
    """

    def __init__(self):
        self.tokens = []
        self.count = 0

    def word(self, text):
        """Add an identifier token and give its place.

        Args:
            text: The text of the identifier.

        Returns:
            The index of the new token.
        """
        self.tokens.append(Token("ident", text, 0, 0))
        return len(self.tokens) - 1

    def span(self):
        """Hand out the next span, so that no two nodes share one.

        Returns:
            A pair of equal numbers, new at each call.
        """
        self.count += 1
        return self.count, self.count

    def modifiers(self, *words, annotations=()):
        """Make the modifiers of a declaration.

        Args:
            *words: The keywords, such as `public`.
            annotations: The names of the annotations.

        Returns:
            The modifiers node, or None when there are none.
        """
        if not words and not annotations:
            return None
        found = tuple(self.word(text) for text in words)
        notes = tuple(self.annotation(name) for name in annotations)
        return tree_types.Modifiers(*self.span(), notes, found, found)

    def annotation(self, name):
        """Make an annotation without arguments.

        Args:
            name: The dotted name of the annotation.

        Returns:
            The annotation node.
        """
        parts = tuple(self.word(part) for part in name.split("."))
        return tree_types.Annotation(
            *self.span(),
            tree_types.QualifiedName(*self.span(), parts),
            (),
            False,
        )

    def primitive(self):
        """Make the node of the type `int`, which every member uses.

        Returns:
            A primitive type node.
        """
        return tree_types.PrimitiveType(*self.span(), (), self.word("int"))

    def declarator(self, name):
        """Make the declarator of one variable.

        Args:
            name: The name of the variable.

        Returns:
            The declarator node, with no dimensions and no initialiser.
        """
        return tree_types.VariableDeclarator(
            *self.span(), self.word(name), 0, None
        )

    def field(self, *names, words=()):
        """Make a field declaration of type `int`.

        Args:
            *names: The names of the variables.
            words: The modifier keywords.

        Returns:
            The field node.
        """
        return tree_decls.FieldDecl(
            *self.span(),
            self.modifiers(*words),
            self.primitive(),
            tuple(self.declarator(name) for name in names),
        )

    def parameter(self, name):
        """Make a parameter of type `int`.

        Args:
            name: The name of the parameter.

        Returns:
            The parameter node.
        """
        return tree_types.Parameter(
            *self.span(), None, self.primitive(), False, self.word(name), 0
        )

    def method(
        self, name, *words, params=0, statements=1, annotations=(), body=True
    ):
        """Make a method declaration of type `int`.

        Args:
            name: The name of the method.
            *words: The modifier keywords.
            params: How many parameters it has.
            statements: How many empty statements its body holds.
            annotations: The names of the annotations.
            body: Whether the method has a body.

        Returns:
            The method node.
        """
        block = tree_stmts.Block(
            *self.span(),
            tuple(
                tree_stmts.EmptyStatement(*self.span())
                for _ in range(statements)
            ),
        )
        return tree_decls.MethodDecl(
            *self.span(),
            self.modifiers(*words, annotations=annotations),
            (),
            self.primitive(),
            self.word(name),
            tuple(self.parameter(f"p{index}") for index in range(params)),
            0,
            (),
            block if body else None,
            None,
        )

    def constructor(self, name, *words):
        """Make a constructor with an empty body.

        Args:
            name: The name of the constructor.
            *words: The modifier keywords.

        Returns:
            The constructor node.
        """
        return tree_decls.ConstructorDecl(
            *self.span(),
            self.modifiers(*words),
            (),
            self.word(name),
            (),
            (),
            tree_stmts.Block(*self.span(), ()),
        )

    def compact(self, name, *words):
        """Make the compact constructor of a record.

        Args:
            name: The name of the record.
            *words: The modifier keywords.

        Returns:
            The compact constructor node.
        """
        return tree_decls.CompactConstructorDecl(
            *self.span(),
            self.modifiers(*words),
            self.word(name),
            tree_stmts.Block(*self.span(), ()),
        )

    def constant(self, name, members=None):
        """Make a constant of an enum.

        Args:
            name: The name of the constant.
            members: The members of its body, or None.

        Returns:
            The enum constant node.
        """
        return tree_decls.EnumConstant(
            *self.span(), (), self.word(name), None, members
        )

    def unit(self, *types):
        """Make a compilation unit with no package and no imports.

        Args:
            *types: The type declarations of the file.

        Returns:
            The compilation unit node.
        """
        return tree_decls.CompilationUnit(
            *self.span(), None, (), tuple(types), ()
        )


class Builder(MemberBuilder):
    """Makes the declarations of types, on top of the members.

    Attributes:
        tokens: The tokens made so far.
        count: The number of spans handed out so far.
    """

    def decl(self, kind, name, *words, members=(), **more):
        """Make a type declaration of the given node class.

        Args:
            kind: The node class to build.
            name: The name of the type.
            *words: The modifier keywords.
            members: The member declarations.
            **more: The other fields of the node class.

        Returns:
            The type declaration node.
        """
        return kind(
            *self.span(),
            self.modifiers(*words),
            self.word(name),
            (),
            tuple(members),
            **more,
        )

    def cls(self, name, *words, members=()):
        """Make a class declaration with no parent and no interfaces.

        Args:
            name: The name of the class.
            *words: The modifier keywords.
            members: The member declarations.

        Returns:
            The class node.
        """
        return self.decl(
            tree_decls.ClassDecl,
            name,
            *words,
            members=members,
            extends=None,
            implements=(),
            permits=(),
        )

    def interface(self, name, *words, members=()):
        """Make an interface declaration with no parents.

        Args:
            name: The name of the interface.
            *words: The modifier keywords.
            members: The member declarations.

        Returns:
            The interface node.
        """
        return self.decl(
            tree_decls.InterfaceDecl,
            name,
            *words,
            members=members,
            extends=(),
            permits=(),
        )

    def annotation_type(self, name, *words, members=()):
        """Make an annotation type declaration.

        Args:
            name: The name of the annotation type.
            *words: The modifier keywords.
            members: The member declarations.

        Returns:
            The annotation type node.
        """
        return self.decl(
            tree_decls.AnnotationTypeDecl, name, *words, members=members
        )

    def enum(self, name, *words, constants=(), members=()):
        """Make an enum declaration with no interfaces.

        Args:
            name: The name of the enum.
            *words: The modifier keywords.
            constants: The enum constants.
            members: The member declarations.

        Returns:
            The enum node.
        """
        return self.decl(
            tree_decls.EnumDecl,
            name,
            *words,
            members=members,
            implements=(),
            constants=tuple(constants),
        )

    def record(self, name, *words, components=(), members=()):
        """Make a record declaration with no interfaces.

        Args:
            name: The name of the record.
            *words: The modifier keywords.
            components: The names of the components.
            members: The member declarations.

        Returns:
            The record node.
        """
        return self.decl(
            tree_decls.RecordDecl,
            name,
            *words,
            members=members,
            components=tuple(
                self.parameter(component) for component in components
            ),
            implements=(),
        )
