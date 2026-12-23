# python-kind: test
"""The expression grammar with stand-ins for later parts, and ways to read it."""

from javacheck.syntax import tree
from javacheck.syntax.cursor import Refusal
from javacheck.syntax.grammar_expressions import ExpressionGrammar
from javacheck.syntax.lexer import lex


class Grammar(ExpressionGrammar):
    """The expression grammar, with small stand-ins for later parts."""

    def parse_lambda(self):
        first = self.pos
        if self.at("("):
            depth = 0
            while True:
                depth += 1 if self.at("(") else -1 if self.at(")") else 0
                self.advance()
                if depth == 0:
                    break
        else:
            self.advance()
        self.expect("->")
        body = self.parse_expression()
        return tree.Lambda(first, body.last, (), self.tokens[first].text == "(", body)

    def parse_method_reference(self, target):
        self.expect("::")
        if self.at("<"):
            self.parse_type_arguments()
        name = self.advance()
        return tree.MethodReference(target.first, name, target, None, name)

    def parse_switch_expression(self):
        first = self.advance()
        self.expect("(")
        selector = self.parse_expression()
        self.expect(")")
        self.expect("{")
        return tree.SwitchExpression(first, self.expect("}"), selector, ())

    def parse_pattern(self):
        first = self.pos
        modifiers = self.advance() if self.at("final") else None
        found = self.parse_reference_type()
        if self.at("("):
            self.advance()
            self.expect(")")
            return tree.RecordPattern(first, self.pos - 1, found, ())
        assert modifiers is None or True
        return tree.TypePattern(first, self.pos, None, found, self.expect_name())

    def parse_class_body(self):
        self.expect("{")
        self.expect("}")
        return ()


def grammar(text):
    lexed = lex(text)
    assert lexed.error is None, text
    return Grammar(lexed.tokens)


def read(text, method="parse_expression"):
    g = grammar(text)
    found = getattr(g, method)()
    assert g.pos == len(g.tokens), (text, g.pos)
    return found


def refused(test, text, method="parse_expression", kind="syntax"):
    g = grammar(text)
    with test.assertRaises(Refusal) as caught:
        getattr(g, method)()
        if g.pos != len(g.tokens):
            raise Refusal("syntax")
    test.assertEqual(caught.exception.kind, kind)


def shape(found):
    """A short text for an expression, with the operators in brackets."""
    kind = type(found)
    if isinstance(found, tree.BinaryChain):
        text = " ".join(shape(o) for o in found.operands)
        return f"({kind.__name__[:-5]} {text})"
    simple = {
        tree.Literal: lambda n: f"L{n.kind}",
        tree.NameExpression: lambda n: f"N{n.name}",
        tree.ThisExpression: lambda n: "this",
        tree.SuperExpression: lambda n: "super",
    }
    if kind in simple:
        return simple[kind](found)
    if isinstance(found, tree.MemberChain):
        return f"{shape(found.root)}" + "".join(link_shape(k) for k in found.links)
    names = {
        tree.Parenthesized: ("expression",),
        tree.PrefixExpression: ("operand",),
        tree.PostfixExpression: ("operand",),
        tree.Cast: ("operand",),
        tree.Conditional: ("condition", "when_true", "when_false"),
        tree.Assignment: ("target", "value"),
        tree.InstanceOf: ("operand",),
    }
    if kind in names:
        parts = " ".join(shape(getattr(found, n)) for n in names[kind])
        return f"({kind.__name__} {parts})"
    return kind.__name__


def link_shape(link):
    if isinstance(link, tree.FieldLink):
        return f".F{link.name}"
    if isinstance(link, tree.CallLink):
        return f".C{link.name}({len(link.arguments)})"
    if isinstance(link, tree.IndexLink):
        return f"[{shape(link.index)}]"
    if isinstance(link, tree.KeywordLink):
        return f".{link.word}"
    return type(link).__name__
