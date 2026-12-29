# python-kind: test
"""A small builder of declarations and tokens, for the type facts."""

from javacheck.syntax import tree
from javacheck.syntax.tokens import Token


class Builder:
    """Makes tokens and the nodes that point at them."""

    def __init__(self):
        self.tokens = []
        self.count = 0

    def word(self, text):
        """Give the word.

        Args:
            text: The text.

        Returns:
            The result.
        """
        self.tokens.append(Token("ident", text, 0, 0))
        return len(self.tokens) - 1

    def span(self):
        """Give the span.

        Returns:
            The result.
        """
        self.count += 1
        return self.count, self.count

    def modifiers(self, *words, annotations=()):
        """Give the modifiers.

        Args:
            *words: The words.
            annotations: The annotations.

        Returns:
            The result.
        """
        if not words and not annotations:
            return None
        found = tuple(self.word(text) for text in words)
        notes = tuple(self.annotation(name) for name in annotations)
        return tree.Modifiers(*self.span(), notes, found, found)

    def annotation(self, name):
        """Give the annotation.

        Args:
            name: The name.

        Returns:
            The result.
        """
        parts = tuple(self.word(part) for part in name.split("."))
        return tree.Annotation(
            *self.span(), tree.QualifiedName(*self.span(), parts), (), False
        )

    def type(self):
        """Give the type.

        Returns:
            The result.
        """
        return tree.PrimitiveType(*self.span(), (), self.word("int"))

    def declarator(self, name):
        """Give the declarator.

        Args:
            name: The name.

        Returns:
            The result.
        """
        return tree.VariableDeclarator(*self.span(), self.word(name), 0, None)

    def field(self, *names, words=()):
        """Give the field.

        Args:
            *names: The names.
            words: The words.

        Returns:
            The result.
        """
        return tree.FieldDecl(
            *self.span(),
            self.modifiers(*words),
            self.type(),
            tuple(self.declarator(name) for name in names),
        )

    def parameter(self, name):
        """Give the parameter.

        Args:
            name: The name.

        Returns:
            The result.
        """
        return tree.Parameter(
            *self.span(), None, self.type(), False, self.word(name), 0
        )

    def method(
        self, name, *words, params=0, statements=1, annotations=(), body=True
    ):
        """Give the method.

        Args:
            name: The name.
            *words: The words.
            params: The params.
            statements: The statements.
            annotations: The annotations.
            body: The body.

        Returns:
            The result.
        """
        block = tree.Block(
            *self.span(),
            tuple(
                tree.EmptyStatement(*self.span()) for _ in range(statements)
            ),
        )
        return tree.MethodDecl(
            *self.span(),
            self.modifiers(*words, annotations=annotations),
            (),
            self.type(),
            self.word(name),
            tuple(self.parameter(f"p{index}") for index in range(params)),
            0,
            (),
            block if body else None,
            None,
        )

    def constructor(self, name, *words):
        """Give the constructor.

        Args:
            name: The name.
            *words: The words.

        Returns:
            The result.
        """
        return tree.ConstructorDecl(
            *self.span(),
            self.modifiers(*words),
            (),
            self.word(name),
            (),
            (),
            tree.Block(*self.span(), ()),
        )

    def compact(self, name, *words):
        """Give the compact.

        Args:
            name: The name.
            *words: The words.

        Returns:
            The result.
        """
        return tree.CompactConstructorDecl(
            *self.span(),
            self.modifiers(*words),
            self.word(name),
            tree.Block(*self.span(), ()),
        )

    def constant(self, name, members=None):
        """Give the constant.

        Args:
            name: The name.
            members: The members.

        Returns:
            The result.
        """
        return tree.EnumConstant(
            *self.span(), (), self.word(name), None, members
        )

    def decl(self, kind, name, *words, members=(), **more):
        """Give the decl.

        Args:
            kind: The kind.
            name: The name.
            *words: The words.
            members: The members.
            **more: The more.

        Returns:
            The result.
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
        """Give the cls.

        Args:
            name: The name.
            *words: The words.
            members: The members.

        Returns:
            The result.
        """
        return self.decl(
            tree.ClassDecl,
            name,
            *words,
            members=members,
            extends=None,
            implements=(),
            permits=(),
        )

    def interface(self, name, *words, members=()):
        """Give the interface.

        Args:
            name: The name.
            *words: The words.
            members: The members.

        Returns:
            The result.
        """
        return self.decl(
            tree.InterfaceDecl,
            name,
            *words,
            members=members,
            extends=(),
            permits=(),
        )

    def annotation_type(self, name, *words, members=()):
        """Give the annotation type.

        Args:
            name: The name.
            *words: The words.
            members: The members.

        Returns:
            The result.
        """
        return self.decl(
            tree.AnnotationTypeDecl, name, *words, members=members
        )

    def enum(self, name, *words, constants=(), members=()):
        """Give the enum.

        Args:
            name: The name.
            *words: The words.
            constants: The constants.
            members: The members.

        Returns:
            The result.
        """
        return self.decl(
            tree.EnumDecl,
            name,
            *words,
            members=members,
            implements=(),
            constants=tuple(constants),
        )

    def record(self, name, *words, components=(), members=()):
        """Give the record.

        Args:
            name: The name.
            *words: The words.
            components: The components.
            members: The members.

        Returns:
            The result.
        """
        return self.decl(
            tree.RecordDecl,
            name,
            *words,
            members=members,
            components=tuple(
                self.parameter(component) for component in components
            ),
            implements=(),
        )

    def unit(self, *types):
        """Give the unit.

        Args:
            *types: The types.

        Returns:
            The result.
        """
        return tree.CompilationUnit(*self.span(), None, (), tuple(types), ())
