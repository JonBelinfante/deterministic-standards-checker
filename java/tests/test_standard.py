# python-kind: test
"""Each list and number of the standard agrees with its rule text.

The lists are in `standard.py` and `standard_verbs.py`. The rule text in
`docs/rules-approved.json` is the authority. A list that no rule text
spells out (the 43 interfaces, the verbs) is compared with the pinned
lists of `docs/java-standard.md`.
"""

import inspect
import json
from pathlib import Path
import re
import unittest

from javacheck import standard, standard_verbs

DOCS = Path(__file__).resolve().parent.parent / "docs"
RULES = {
    row["id"]: row["text"]
    for row in json.loads(
        (DOCS / "rules-approved.json").read_text(encoding="utf-8")
    )["rules"]
}
STANDARD = (DOCS / "java-standard.md").read_text(encoding="utf-8")


def quoted(short: str) -> list[str]:
    """List the code spans of a rule's text.

    Args:
        short: The short identifier of the rule.

    Returns:
        The code spans, in order.
    """
    return re.findall(r"`([^`]+)`", RULES[f"JAV-{short}"])


def contains_run(tokens: list[str], run: tuple[str, ...]) -> bool:
    """Whether `run` is a contiguous run of `tokens`.

    Args:
        tokens: The tokens.
        run: The run.

    Returns:
        The result.
    """
    size = len(run)
    return any(
        tuple(tokens[start : start + size]) == run
        for start in range(len(tokens) - size + 1)
    )


def pinned(label: str, stop: str) -> list[str]:
    """The code spans of a bullet of the pinned lists, up to `stop`.

    Args:
        label: The label.
        stop: The stop.

    Returns:
        The result.
    """
    for line in STANDARD.split("\n"):
        if line.startswith(f"- **{label}"):
            return re.findall(r"`([^`]+)`", line.split(stop)[0])
    raise AssertionError(f"no pinned list {label}")


# (name, list, rule short ID): the list is a run of that rule's code
# spans.
RUNS = [
    ("CONCRETE_COLLECTIONS", standard.CONCRETE_COLLECTIONS, "TYPE-001"),
    ("RAW_TYPES", standard.RAW_TYPES, "TYPE-002"),
    ("STATIC_COLLECTIONS", standard.STATIC_COLLECTIONS, "IMM-004"),
    ("COLLECTION_TYPES", standard.COLLECTION_TYPES, "IMM-005"),
    ("COLLECTION_TYPES", standard.COLLECTION_TYPES, "OPT-001"),
    ("LEGACY_TYPES", standard.LEGACY_TYPES, "API-001"),
    ("OPTIONAL_TYPES", standard.OPTIONAL_TYPES, "IMM-006"),
    ("CONSTANT_NAMED_TYPES", standard.CONSTANT_NAMED_TYPES, "NAME-004"),
    ("EXCEPTION_TYPES", standard.EXCEPTION_TYPES[:2], "ERR-002"),
    ("EXCEPTION_TYPES", standard.EXCEPTION_TYPES[2:], "ERR-005"),
    ("LAMBDA_INTERFACES", standard.LAMBDA_INTERFACES[-3:], "LAMBDA-001"),
    (
        "CLOSEABLE",
        standard.CLOSEABLE_SUFFIXES + standard.CLOSEABLE_NAMES,
        "ERR-006",
    ),
    (
        "IMMUTABLE_FACTORY_PREFIXES",
        standard.IMMUTABLE_FACTORY_PREFIXES,
        "IMM-005",
    ),
    ("TODO_WORDS", standard.TODO_WORDS, "CMT-002"),
    ("SUPPRESSION_MARKERS", standard.SUPPRESSION_MARKERS, "CMT-003"),
    ("SUPPRESSION_ANNOTATIONS", standard.SUPPRESSION_ANNOTATIONS, "CMT-004"),
    ("INTERNAL_PACKAGES", standard.INTERNAL_PACKAGES, "IMP-005"),
    ("UTILITY_WORDS", standard.UTILITY_WORDS, "CLS-004"),
    (
        "NAME_011_UNJUDGED_FIRST_WORDS",
        standard.NAME_011_UNJUDGED_FIRST_WORDS,
        "NAME-011",
    ),
]

# (name, list, prefix, rule short ID): qualified in the rule text.
QUALIFIED = [("DATE_TYPES", standard.DATE_TYPES, "java.util.", "API-002")]

# (rule short ID, phrase): the number written into the rule text.
THRESHOLD_PHRASES = [
    ("FUNC-001", f"is at most {standard.THRESHOLDS['complexity']}. It"),
    ("STRUCT-010", f"at most {standard.THRESHOLDS['file_lines']} lines."),
    ("FUNC-002", f"at most {standard.THRESHOLDS['method_lines']} lines,"),
    ("FUNC-003", f"at most {standard.THRESHOLDS['parameters']} parameters."),
    ("FUNC-004", f"No more than {standard.THRESHOLDS['nesting']} control"),
    ("FUNC-005", f"at most {standard.THRESHOLDS['returns']} `return`"),
    ("CLS-001", f"at most {standard.THRESHOLDS['class_methods']} distinct"),
    ("CLS-002", f"at most {standard.THRESHOLDS['class_fields']} instance"),
    ("LAY-005", f"longer than {standard.THRESHOLDS['line_length']} char"),
    ("FLOW-007", f"of {standard.THRESHOLDS['literal_chain']} or more"),
    ("IDIOM-007", f"of {standard.THRESHOLDS['instanceof_chain']} or more"),
]


class TheListsAgreeWithTheRuleTexts(unittest.TestCase):
    def test_each_list_is_a_run_of_the_code_spans_of_its_rule(self):
        for name, items, short in RUNS:
            with self.subTest(name=name, rule=short):
                self.assertTrue(contains_run(quoted(short), tuple(items)))

    def test_a_qualified_list_is_written_with_its_package(self):
        for name, items, prefix, short in QUALIFIED:
            with self.subTest(name=name):
                run = tuple(prefix + item for item in items)
                self.assertTrue(contains_run(quoted(short), run))

    def test_the_modifier_order_is_the_one_span_of_lay_011(self):
        spans = quoted("LAY-011")
        self.assertIn(" ".join(standard.MODIFIER_ORDER), spans)

    def test_the_bidirectional_ranges_are_those_of_lay_006(self):
        text = RULES["JAV-LAY-006"]
        after = text.split("bidirectional-override character (")[1]
        found = re.findall(
            r"U\+([0-9A-F]{4}) to U\+([0-9A-F]{4})", after.split(")")[0]
        )
        ranges = tuple((int(low, 16), int(high, 16)) for low, high in found)
        self.assertEqual(ranges, standard.BIDI_RANGES)

    def test_the_control_ranges_are_those_named_by_lay_006(self):
        text = RULES["JAV-LAY-006"]
        named = text.split("A control character is")[1].split(".")[0]
        self.assertIn(
            "Unicode category Cc: U+0000 to U+001F, U+007F"
            " and U+0080 to U+009F",
            named,
        )
        found = re.findall(r"U\+([0-9A-F]{4}) to U\+([0-9A-F]{4})", named)
        ranges = tuple((int(low, 16), int(high, 16)) for low, high in found)
        self.assertEqual(ranges, ((0, 31), (128, 159)))
        self.assertIn("U+007F", named)

    def test_the_numbers_allowed_are_those_of_num_001(self):
        text = RULES["JAV-NUM-001"]
        self.assertIn("is not -1, 0, 1 or 2 ", text)
        self.assertEqual(standard.NUMBERS_ALLOWED, (-1, 0, 1, 2))

    def test_the_primitive_and_boxed_types_pair_up(self):
        self.assertEqual(len(standard.PRIMITIVE_TYPES), 8)
        self.assertEqual(len(standard.BOXED_TYPES), 8)
        for primitive, boxed in zip(
            standard.PRIMITIVE_TYPES, standard.BOXED_TYPES, strict=False
        ):
            with self.subTest(primitive=primitive):
                self.assertEqual(boxed.lower()[:3], primitive[:3])
        self.assertIn(
            "a primitive, or a JDK name (Definitions) of a boxed"
            " primitive,",
            RULES["JAV-NAME-004"],
        )

    def test_no_list_repeats_a_name(self):
        for name, value in inspect.getmembers(standard):
            if name in standard.__all__ and isinstance(value, tuple):
                with self.subTest(name=name):
                    self.assertEqual(len(set(value)), len(value))


class TheListsAgreeWithThePinnedLists(unittest.TestCase):
    def test_there_are_43_function_interfaces_as_the_standard_lists_them(self):
        listed = pinned("The 43", "LAMBDA-001 adds")[1:]
        self.assertEqual(len(standard.FUNCTION_INTERFACES), 43)
        self.assertEqual(list(standard.FUNCTION_INTERFACES), listed)
        self.assertIn(
            "one of the 43 interfaces of `java.util.function`",
            RULES["JAV-LAMBDA-001"],
        )

    def test_the_verbs_are_those_of_the_standard_in_its_order(self):
        listed = pinned("Verbs", ". It holds")
        self.assertEqual(list(standard_verbs.VERBS), listed)

    def test_the_verbs_added_after_the_last_proxy_test_are_there(self):
        for verb in (
            "chat",
            "embed",
            "score",
            "deserialize",
            "moderate",
            "access",
            "guess",
            "ingest",
        ):
            with self.subTest(verb=verb):
                self.assertIn(verb, standard_verbs.VERBS)

    def test_the_other_pinned_lists_are_those_of_the_standard(self):
        pairs = [
            (
                "Concrete JDK collections",
                ". IMM-004",
                standard.CONCRETE_COLLECTIONS,
            ),
            ("Raw types", "\n", standard.RAW_TYPES),
            ("Optional types", "\n", standard.OPTIONAL_TYPES),
            ("Exception types", "\n", standard.EXCEPTION_TYPES),
        ]
        for label, stop, listed in pairs:
            with self.subTest(label=label):
                self.assertEqual(tuple(pinned(label, stop)), listed)

    def test_the_modifier_order_is_that_of_the_pinned_list(self):
        listed = pinned("Modifier order", "\n")
        self.assertEqual(" ".join(standard.MODIFIER_ORDER), listed[0])

    def test_the_collection_types_are_those_of_the_pinned_list(self):
        line = pinned("Collection types", "\n")
        self.assertEqual(tuple(line), standard.COLLECTION_TYPES)

    def test_the_closeable_types_are_those_of_the_pinned_list(self):
        listed = pinned("Closeable types", "\n")
        self.assertEqual(
            tuple(listed[1:8]),
            standard.CLOSEABLE_SUFFIXES + standard.CLOSEABLE_NAMES,
        )


class TheThresholds(unittest.TestCase):
    def test_each_number_is_written_in_its_rule_text(self):
        for short, phrase in THRESHOLD_PHRASES:
            with self.subTest(rule=short):
                self.assertIn(phrase, RULES[f"JAV-{short}"])

    def test_each_number_is_in_the_table_of_the_standard(self):
        rows = {}
        for line in STANDARD.split("\n"):
            cells = [cell.strip(" ") for cell in line.split("|")[1:-1]]
            if len(cells) == 4 and cells[2][:1].isupper():
                rows[cells[2]] = (cells[1], cells[3])
        expected = {
            "FUNC-001": ("complexity", "no"),
            "STRUCT-010": ("file_lines", "yes"),
            "FUNC-002": ("method_lines", "no"),
            "FUNC-003": ("parameters", "no"),
            "FUNC-004": ("nesting", "no"),
            "FUNC-005": ("returns", "no"),
            "CLS-001": ("class_methods", "yes"),
            "CLS-002": ("class_fields", "yes"),
            "LAY-005": ("line_length", "no"),
            "FLOW-007": ("literal_chain", "no"),
            "IDIOM-007": ("instanceof_chain", "no"),
        }
        for short, (key, tunable) in expected.items():
            with self.subTest(rule=short):
                number, flag = rows[short]
                self.assertEqual(
                    int(number.split(" ")[0]), standard.THRESHOLDS[key]
                )
                self.assertEqual(flag, tunable)
        self.assertEqual(len(expected), len(standard.THRESHOLDS))

    def test_the_tunable_keys_and_defaults(self):
        self.assertEqual(
            standard.TUNABLE_KEYS,
            ("max_file_lines", "max_class_methods", "max_class_fields"),
        )
        self.assertEqual(
            standard.TUNABLE_DEFAULTS,
            {
                "max_file_lines": 500,
                "max_class_methods": 15,
                "max_class_fields": 10,
            },
        )
        self.assertIn(
            "`max_file_lines` (STRUCT-010), `max_class_methods` "
            "(CLS-001) and `max_class_fields` (CLS-002)",
            STANDARD,
        )

    def test_a_list_that_disagrees_with_its_text_is_caught(self):
        wrong = standard.CONCRETE_COLLECTIONS[:-1] + ("ArrayDeque",)
        self.assertFalse(contains_run(quoted("TYPE-001"), wrong))
