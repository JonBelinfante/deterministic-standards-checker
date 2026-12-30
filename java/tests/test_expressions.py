# python-kind: test
"""The expression grammar with stand-ins for later parts."""

from javacheck.syntax import tree_exprs, tree_stmts, tree_types
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_expressions import ExpressionGrammar
from javacheck.syntax.lexer import lex


class Grammar(ExpressionGrammar):
    """The expression grammar, with small stand-ins for later parts."""

    def parse_lambda(self):
        """Read a lambda by skipping its parameters, then read its body.

        Returns:
            The lambda node, with no parameters recorded.
        """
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
        return tree_exprs.Lambda(
            first, body.last, (), self.tokens[first].text == "(", body
        )

    def parse_method_reference(self, target):
        """Read what follows the target of a method reference.

        Args:
            target: The expression before the `::`.

        Returns:
            The method reference node.
        """
        self.expect("::")
        if self.at("<"):
            self.parse_type_arguments()
        name = self.advance()
        return tree_exprs.MethodReference(
            target.first, name, target, None, name
        )

    def parse_switch_expression(self):
        """Read a switch expression that has an empty body.

        Returns:
            The switch expression node, with no cases.
        """
        first = self.advance()
        self.expect("(")
        selector = self.parse_expression()
        self.expect(")")
        self.expect("{")
        return tree_stmts.SwitchExpression(
            first, self.expect("}"), selector, ()
        )

    def parse_pattern(self):
        """Read a type or record pattern, which may start with `final`.

        Returns:
            The pattern node; a record pattern has no components.
        """
        first = self.pos
        if self.at("final"):
            self.advance()
        found = self.parse_reference_type()
        if self.at("("):
            self.advance()
            self.expect(")")
            return tree_types.RecordPattern(first, self.pos - 1, found, ())
        return tree_types.TypePattern(
            first, self.pos, None, found, self.expect_name()
        )

    def parse_class_body(self):
        """Read an empty class body, which is all the tests need.

        Returns:
            No members.
        """
        self.expect("{")
        self.expect("}")
        return ()


def grammar(text):
    """Lex a text and give the expression grammar over its tokens.

    Args:
        text: Java source that must lex without an error.

    Returns:
        The grammar, ready to parse.
    """
    lexed = lex(text)
    if lexed.error is not None:
        raise AssertionError(text)
    return Grammar(lexed.tokens)


PRODUCTIONS = {
    "parse_expression": Grammar.parse_expression,
    "parse_array_initializer": Grammar.parse_array_initializer,
    "parse_variable_initializer": Grammar.parse_variable_initializer,
}


def read(text, method="parse_expression"):
    """Read a text with one production, to its last token.

    Args:
        text: Java source that must lex without an error.
        method: The name of the production, a key of `PRODUCTIONS`.

    Returns:
        The node read.
    """
    parser = grammar(text)
    found = PRODUCTIONS[method](parser)
    if parser.pos != len(parser.tokens):
        raise AssertionError((text, parser.pos))
    return found


def refused(text, method="parse_expression", kind="syntax"):
    """Check that a production refuses a text, and with which kind.

    Args:
        text: Java source that the production must refuse.
        method: The name of the production, a key of `PRODUCTIONS`.
        kind: The kind of refusal expected.
    """
    parser = grammar(text)
    try:
        PRODUCTIONS[method](parser)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    except RefusalError as caught:
        found = caught.kind
    else:
        raise AssertionError(f"not refused: {text!r}")
    if found != kind:
        raise AssertionError(f"{text!r} refused as {found!r}, not {kind!r}")


SIMPLE = {
    tree_exprs.Literal: lambda node: f"L{node.kind}",
    tree_exprs.NameExpression: lambda node: f"N{node.name}",
    tree_exprs.ThisExpression: lambda node: "this",
    tree_exprs.SuperExpression: lambda node: "super",
}

PARTS = {
    tree_exprs.Parenthesized: lambda node: (node.expression,),
    tree_exprs.PrefixExpression: lambda node: (node.operand,),
    tree_exprs.PostfixExpression: lambda node: (node.operand,),
    tree_exprs.Cast: lambda node: (node.operand,),
    tree_exprs.Conditional: lambda node: (
        node.condition,
        node.when_true,
        node.when_false,
    ),
    tree_exprs.Assignment: lambda node: (node.target, node.value),
    tree_exprs.InstanceOf: lambda node: (node.operand,),
}


def shape(found):
    """Write a short text for an expression, with operators in brackets.

    Args:
        found: The expression node.

    Returns:
        The text, which names the operands of each kind of node.
    """
    kind = type(found)
    simple = SIMPLE.get(kind)
    parts = PARTS.get(kind)
    if isinstance(found, tree_exprs.BinaryChain):
        text = " ".join(shape(operand) for operand in found.operands)
        result = f"({kind.__name__[:-5]} {text})"
    elif simple is not None:
        result = simple(found)
    elif isinstance(found, tree_exprs.MemberChain):
        result = f"{shape(found.root)}" + "".join(
            link_shape(link) for link in found.links
        )
    elif parts is not None:
        text = " ".join(shape(part) for part in parts(found))
        result = f"({kind.__name__} {text})"
    else:
        result = kind.__name__
    return result


LINKS = {
    tree_exprs.FieldLink: lambda link: f".F{link.name}",
    tree_exprs.CallLink: lambda link: f".C{link.name}({len(link.arguments)})",
    tree_exprs.IndexLink: lambda link: f"[{shape(link.index)}]",
    tree_exprs.KeywordLink: lambda link: f".{link.word}",
}


def link_shape(link):
    """Write a short text for one link of a member chain.

    Args:
        link: The link node.

    Returns:
        The text for its kind, or the name of its class.
    """
    result = type(link).__name__
    for kind, write in LINKS.items():
        if isinstance(link, kind):
            result = write(link)
            break
    return result
