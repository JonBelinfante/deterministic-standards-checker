# python-kind: test
"""A small builder of declarations with their tokens, for the facts of a type."""

from javacheck.syntax import tree
from javacheck.syntax.tokens import Token


class Builder:
    """Makes tokens and the nodes that point at them."""

    def __init__(self):
        self.tokens = []
        self.count = 0

    def word(self, text):
        self.tokens.append(Token("ident", text, 0, 0))
        return len(self.tokens) - 1

    def span(self):
        self.count += 1
        return self.count, self.count

    def modifiers(self, *words, annotations=()):
        if not words and not annotations:
            return None
        found = tuple(self.word(text) for text in words)
        notes = tuple(self.annotation(name) for name in annotations)
        return tree.Modifiers(*self.span(), notes, found, found)

    def annotation(self, name):
        parts = tuple(self.word(part) for part in name.split("."))
        return tree.Annotation(*self.span(), tree.QualifiedName(*self.span(), parts), (), False)

    def type(self):
        return tree.PrimitiveType(*self.span(), (), self.word("int"))

    def declarator(self, name):
        return tree.VariableDeclarator(*self.span(), self.word(name), 0, None)

    def field(self, *names, words=()):
        return tree.FieldDecl(
            *self.span(), self.modifiers(*words), self.type(),
            tuple(self.declarator(name) for name in names),
        )

    def parameter(self, name):
        return tree.Parameter(*self.span(), None, self.type(), False, self.word(name), 0)

    def method(self, name, *words, params=0, statements=1, annotations=(), body=True):
        block = tree.Block(*self.span(), tuple(
            tree.EmptyStatement(*self.span()) for _ in range(statements)
        ))
        return tree.MethodDecl(
            *self.span(), self.modifiers(*words, annotations=annotations), (),
            self.type(), self.word(name),
            tuple(self.parameter(f"p{n}") for n in range(params)), 0, (),
            block if body else None, None,
        )

    def constructor(self, name, *words):
        return tree.ConstructorDecl(
            *self.span(), self.modifiers(*words), (), self.word(name), (),
            (), tree.Block(*self.span(), ()),
        )

    def compact(self, name, *words):
        return tree.CompactConstructorDecl(
            *self.span(), self.modifiers(*words), self.word(name),
            tree.Block(*self.span(), ()),
        )

    def constant(self, name, members=None):
        return tree.EnumConstant(*self.span(), (), self.word(name), None, members)

    def decl(self, kind, name, *words, members=(), **more):
        return kind(
            *self.span(), self.modifiers(*words), self.word(name), (), tuple(members), **more,
        )

    def cls(self, name, *words, members=()):
        return self.decl(tree.ClassDecl, name, *words, members=members,
                         extends=None, implements=(), permits=())

    def interface(self, name, *words, members=()):
        return self.decl(tree.InterfaceDecl, name, *words, members=members,
                         extends=(), permits=())

    def annotation_type(self, name, *words, members=()):
        return self.decl(tree.AnnotationTypeDecl, name, *words, members=members)

    def enum(self, name, *words, constants=(), members=()):
        return self.decl(tree.EnumDecl, name, *words, members=members,
                         implements=(), constants=tuple(constants))

    def record(self, name, *words, components=(), members=()):
        return self.decl(tree.RecordDecl, name, *words, members=members,
                         components=tuple(self.parameter(c) for c in components),
                         implements=())

    def unit(self, *types):
        return tree.CompilationUnit(*self.span(), None, (), tuple(types), ())
