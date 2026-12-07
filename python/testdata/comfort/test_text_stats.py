# python-kind: test
import pytest
import text_stats


def test_measure_counts_lines_words_and_characters():
    stats = text_stats.measure("one two\nthree\n")
    assert stats == text_stats.TextStats(lines=2, words=3, characters=14)


def test_count_words_ignores_punctuation():
    assert text_stats.count_words("well, well; very well.") == 4


def test_describe_gives_one_line():
    stats = text_stats.TextStats(lines=2, words=3, characters=14)
    assert text_stats.describe(stats) == "2 lines, 3 words, 14 characters"


def test_preview_cuts_a_long_text():
    assert text_stats.preview("abcdefghij", limit=4) == "abcd..."


def test_preview_keeps_a_short_text():
    assert text_stats.preview("abc", limit=4) == "abc"


def test_count_words_needs_text():
    with pytest.raises(TypeError, match="expected string"):
        text_stats.count_words(None)
