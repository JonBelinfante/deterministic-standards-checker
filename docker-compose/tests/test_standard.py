# python-kind: test
"""The house lists (F-1) match the rule texts.

Each list in composecheck/standard.py appears in its rule's text in
rules.json, in the same order, so a change to one without the other
fails here.
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from composecheck import standard

RULES = json.loads(
    (
        Path(__file__).resolve().parent.parent
        / "composecheck"
        / "data"
        / "rules.json"
    ).read_text(encoding="utf-8")
)["rules"]


def text_of(rule_id: str) -> str:
    """Give the text of a rule.

    Args:
        rule_id: The full ID.

    Returns:
        The text from rules.json.
    """
    return next(rule["text"] for rule in RULES if rule["id"] == rule_id)


def in_order(text: str, names: tuple[str, ...]) -> bool:
    """Say whether a text names things in an order.

    Args:
        text: The text.
        names: The names, which the text puts in backquotes.

    Returns:
        True when each follows the one before.
    """
    position = -1
    for name in names:
        found = text.find(f"`{name}`", position + 1)
        if found == -1:
            return False
        position = found
    return True


class TheEnvironmentLists(unittest.TestCase):
    def test_the_sensitive_words_are_in_the_secret_005_text(self):
        text = text_of("CMP-SECRET-005")
        position = -1
        for word in standard.SENSITIVE_WORDS:
            found = text.find(word, position + 1)
            self.assertNotEqual(found, -1, word)
            position = found

    def test_the_user_names_are_in_the_secret_006_text(self):
        text = text_of("CMP-SECRET-006")
        for word in standard.USER_NAMES:
            self.assertIn(word, text)

    def test_the_host_and_name_suffixes_are_in_the_env_002_text(self):
        self.assertTrue(
            in_order(
                text_of("CMP-ENV-002"), standard.ENVIRONMENT_NAME_SUFFIXES
            )
        )

    def test_the_port_range_is_in_the_env_005_text(self):
        text = text_of("CMP-ENV-005")
        self.assertIn(str(standard.PORT_RANGE[0]), text)
        self.assertIn(str(standard.PORT_RANGE[1]), text)

    def test_the_reserved_prefix_is_in_the_naming_003_text(self):
        self.assertIn("com.docker.compose.", text_of("CMP-NAMING-003"))


class TheHouseLists(unittest.TestCase):
    def test_the_top_level_order_is_in_the_layout_001_text(self):
        self.assertTrue(
            in_order(text_of("CMP-LAYOUT-001"), standard.TOP_LEVEL_ORDER)
        )

    def test_the_service_order_is_in_the_layout_002_text(self):
        self.assertTrue(
            in_order(text_of("CMP-LAYOUT-002"), standard.SERVICE_ORDER)
        )

    def test_the_extension_prefix_is_in_the_layout_001_text(self):
        self.assertIn("`x-`", text_of("CMP-LAYOUT-001"))
