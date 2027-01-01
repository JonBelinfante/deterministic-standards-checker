# python-kind: test
"""Every built rule gives the recorded result on every golden sample.

Samples are written before their rule is built, so a golden folder must
belong to a rule that Jon has approved, and only a built rule is run.
A rule judges a sample under its own file name, or under the path that
`paths.json` gives (Java decision 011), and a whole run must agree with
the rule run alone.
"""

import io
import json
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue, cli
from javacheck.rules import registry
from javacheck.sources import Source
from javacheck.syntax import parse

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "testdata" / "golden"
APPROVED = ROOT / "docs" / "rules-approved.json"
SUFFIX = ".java"
KINDS = ("pass", "fail")
PATHS = "paths.json"
DEPTH = 3


def _expected(path: Path) -> list[tuple[int, ...]]:
    text = path.with_suffix(".expected").read_text(encoding="utf-8")
    return [
        tuple(int(number) for number in word.split(":"))
        for word in text.split()
    ]


def judged_path(folder: Path, name: str) -> str:
    """Give the path a sample is judged under.

    Args:
        folder: The rule's golden folder.
        name: The file name of the sample.

    Returns:
        The path in `paths.json` when it lists the sample's name
        (the file name without its suffix, Java decision 011), else
        the file name.
    """
    listing = folder / PATHS
    if not listing.is_file():
        return name
    found = json.loads(listing.read_text(encoding="utf-8"))
    return found.get(Path(name).stem, name)


def stray_files(golden: Path) -> list[str]:
    """List every `.java` file that is not a sample.

    Args:
        golden: The golden folder.

    Returns:
        The paths, relative to it, of each `.java` file that is not
        directly in a `pass` or `fail` folder of a rule's folder.
    """
    found = []
    for path in sorted(golden.rglob(f"*{SUFFIX}")):
        parts = path.relative_to(golden).parts
        if len(parts) != DEPTH or parts[1] not in KINDS:
            found.append("/".join(parts))
    return found


def _samples(rule_id: str) -> list[Path]:
    folder = GOLDEN / rule_id
    return sorted(folder.glob(f"pass/*{SUFFIX}")) + sorted(
        folder.glob(f"fail/*{SUFFIX}")
    )


def _alone(rule, path: Path) -> list[tuple[int, ...]]:
    data = path.read_bytes()
    name = judged_path(GOLDEN / rule.rule_id, path.name)
    outcome = rule.check(Source(name, data, parse.parse(data, None, name)))
    return sorted((found.line, found.column) for found in outcome.findings)


def _whole(rule, path: Path) -> list[tuple[int, ...]]:
    name = judged_path(GOLDEN / rule.rule_id, path.name)
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
        out, err = io.StringIO(), io.StringIO()
        cli.main(
            ["check", "--root", folder, "--format", "json", name],
            data=catalogue.Catalogue.load(),
            rules=registry.all_rules(),
            out=out,
            err=err,
        )
    files = json.loads(out.getvalue())["files"]
    return sorted(
        (item["location"]["line"], item["location"]["column"])
        for item in files[0]["findings"]
        if item["rule"] == rule.rule_id
    )


def _folders() -> list[str]:
    return sorted(path.name for path in GOLDEN.glob("*") if path.is_dir())


class TheGoldenSamples(unittest.TestCase):
    def test_every_folder_belongs_to_an_approved_rule(self):
        folders = _folders()
        approved = set()
        if folders:
            data = json.loads(APPROVED.read_text(encoding="utf-8"))
            approved = {rule["id"] for rule in data["rules"]}
        unknown = [name for name in folders if name not in approved]
        self.assertEqual(unknown, [])

    def test_no_java_file_is_a_stray(self):
        self.assertEqual(stray_files(GOLDEN), [])

    def test_every_family_has_its_own_class_of_slow_tests(self):
        built = {
            rule.rule_id.rsplit("-", 1)[0] for rule in registry.all_rules()
        }
        classes = {kind.family for kind in _OneFamily.__subclasses__()}
        self.assertEqual(built, classes)

    def test_every_built_rule_has_both_kinds_of_sample(self):
        for rule in registry.all_rules():
            for kind in KINDS:
                folder = GOLDEN / rule.rule_id / kind
                with self.subTest(rule=rule.rule_id, kind=kind):
                    self.assertTrue(list(folder.glob(f"*{SUFFIX}")))

    def test_every_built_rule_has_clauses(self):
        for rule in registry.all_rules():
            path = GOLDEN / rule.rule_id / "clauses.txt"
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(path.is_file())

    def test_every_sample_has_an_expected_file(self):
        for rule in registry.all_rules():
            for path in _samples(rule.rule_id):
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertTrue(path.with_suffix(".expected").is_file())

    def test_only_a_failing_sample_expects_a_finding(self):
        for rule in registry.all_rules():
            for path in _samples(rule.rule_id):
                fails = path.parent.name == "fail"
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(bool(_expected(path)), fails)


class _OneFamily(unittest.TestCase):
    """The slow golden tests for the rules of one family.

    The coverage tool shares work by test class, so the samples are
    judged in a class for each family, not in one class for all of
    them. One long class would set the time of the whole run.
    """

    family = ""

    def _rules(self):
        return [
            rule
            for rule in registry.all_rules()
            if rule.rule_id.rsplit("-", 1)[0] == self.family
        ]

    def test_every_built_rule_gives_the_recorded_findings(self):
        for rule in self._rules():
            for path in _samples(rule.rule_id):
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(_alone(rule, path), _expected(path))

    def test_a_whole_run_agrees_with_the_rule_alone(self):
        for rule in self._rules():
            for path in _samples(rule.rule_id):
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(_whole(rule, path), _alone(rule, path))


class TheGoldenSamplesAnn(_OneFamily):
    """The slow golden tests of the ANN rules."""

    family = "JAV-ANN"


class TheGoldenSamplesApi(_OneFamily):
    """The slow golden tests of the API rules."""

    family = "JAV-API"


class TheGoldenSamplesCls(_OneFamily):
    """The slow golden tests of the CLS rules."""

    family = "JAV-CLS"


class TheGoldenSamplesCmt(_OneFamily):
    """The slow golden tests of the CMT rules."""

    family = "JAV-CMT"


class TheGoldenSamplesConc(_OneFamily):
    """The slow golden tests of the CONC rules."""

    family = "JAV-CONC"


class TheGoldenSamplesDoc(_OneFamily):
    """The slow golden tests of the DOC rules."""

    family = "JAV-DOC"


class TheGoldenSamplesErr(_OneFamily):
    """The slow golden tests of the ERR rules."""

    family = "JAV-ERR"


class TheGoldenSamplesFlow(_OneFamily):
    """The slow golden tests of the FLOW rules."""

    family = "JAV-FLOW"


class TheGoldenSamplesFunc(_OneFamily):
    """The slow golden tests of the FUNC rules."""

    family = "JAV-FUNC"


class TheGoldenSamplesIdiom(_OneFamily):
    """The slow golden tests of the IDIOM rules."""

    family = "JAV-IDIOM"


class TheGoldenSamplesImm(_OneFamily):
    """The slow golden tests of the IMM rules."""

    family = "JAV-IMM"


class TheGoldenSamplesImp(_OneFamily):
    """The slow golden tests of the IMP rules."""

    family = "JAV-IMP"


class TheGoldenSamplesLambda(_OneFamily):
    """The slow golden tests of the LAMBDA rules."""

    family = "JAV-LAMBDA"


class TheGoldenSamplesLay(_OneFamily):
    """The slow golden tests of the LAY rules."""

    family = "JAV-LAY"


class TheGoldenSamplesName(_OneFamily):
    """The slow golden tests of the NAME rules."""

    family = "JAV-NAME"


class TheGoldenSamplesNum(_OneFamily):
    """The slow golden tests of the NUM rules."""

    family = "JAV-NUM"


class TheGoldenSamplesOpt(_OneFamily):
    """The slow golden tests of the OPT rules."""

    family = "JAV-OPT"


class TheGoldenSamplesSec(_OneFamily):
    """The slow golden tests of the SEC rules."""

    family = "JAV-SEC"


class TheGoldenSamplesStruct(_OneFamily):
    """The slow golden tests of the STRUCT rules."""

    family = "JAV-STRUCT"


class TheGoldenSamplesTest(_OneFamily):
    """The slow golden tests of the TEST rules."""

    family = "JAV-TEST"


class TheGoldenSamplesType(_OneFamily):
    """The slow golden tests of the TYPE rules."""

    family = "JAV-TYPE"


class _Folder(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = Path(holder.name)

    def put(self, name: str, text: str = "class A {}\n") -> None:
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class ThePathOfASample(_Folder):
    """A helper class for the tests: thepathofasample."""

    def test_a_sample_not_listed_is_judged_under_its_own_name(self):
        self.assertEqual(judged_path(self.folder, "A.java"), "A.java")
        self.put(PATHS, '{"B": "x/B.java"}')
        self.assertEqual(judged_path(self.folder, "A.java"), "A.java")

    def test_a_sample_listed_is_judged_under_its_path(self):
        self.put(PATHS, '{"A": "com/example/orders/Order.java"}')
        self.assertEqual(
            judged_path(self.folder, "A.java"), "com/example/orders/Order.java"
        )


class AStrayFile(_Folder):
    """A helper class for the tests: astrayfile."""

    def test_a_sample_is_not_a_stray(self):
        self.put("JAV-X-001/pass/A.java")
        self.put("JAV-X-001/fail/B.java")
        self.assertEqual(stray_files(self.folder), [])

    def test_a_file_beside_the_folders_is_a_stray(self):
        self.put("JAV-X-001/A.java")
        self.assertEqual(stray_files(self.folder), ["JAV-X-001/A.java"])

    def test_a_file_in_a_nested_folder_is_a_stray(self):
        self.put("JAV-X-001/pass/com/A.java")
        self.put("JAV-X-001/other/B.java")
        self.put("C.java")
        self.assertEqual(len(stray_files(self.folder)), 3)

    def test_a_record_that_is_not_java_is_not_a_stray(self):
        self.put("JAV-X-001/paths.json", "{}")
        self.put("JAV-X-001/clauses.txt", "")
        self.assertEqual(stray_files(self.folder), [])
