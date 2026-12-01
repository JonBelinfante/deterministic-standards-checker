# python-kind: test
from l03_slugs import slugify


def test_words_are_joined_by_dashes():
    assert slugify("Hello, World") == "hello-world"


def test_accents_are_dropped():
    assert slugify("Crème brûlée") == "creme-brulee"


def test_the_slug_is_cut_at_the_limit():
    assert slugify("one two three", limit=7) == "one-two"


def test_a_title_of_symbols_gives_nothing():
    assert slugify("!!!") == ""
