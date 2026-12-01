# python-kind: test
from l05_tokens import Token, tokenise


def test_numbers_and_symbols_are_split():
    assert tokenise("12 + 3.5") == [
        Token("number", "12"),
        Token("symbol", "+"),
        Token("number", "3.5"),
    ]


def test_white_space_is_dropped():
    assert tokenise("  ") == []
