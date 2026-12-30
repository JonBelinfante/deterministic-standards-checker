# python-kind: test
"""The trail is deterministic and holds nothing that varies.

Java decision 016, PRD F11, AC22 and section 10. The same inputs give
the same trail byte for byte; each input file, the catalogue and the
thresholds are recorded; and no time, host, user, environment value,
absolute path or value from a file is in it.
"""

import hashlib
import json
import os
from pathlib import Path
import pkgutil
import random
import shutil
import socket
import tempfile

from javacheck import trail, verdict
from tests.test_trail_support import MARKER, NAMES, RULES, WithTrail

OUTCOME = "outcome"


class TheTrailIsDeterministic(WithTrail):
    """The same inputs give the same trail, byte for byte."""

    def trail_of(self, names=NAMES, form="json") -> str:
        """Run with a trail and give its text.

        Args:
            names: The file names.
            form: The form of the verdict.

        Returns:
            The text of the trail.
        """
        self.trailed(names, form)
        return self.text()

    def test_two_runs_give_the_same_bytes(self):
        first = self.trail_of()
        self.trail.unlink()
        self.assertEqual(first, self.trail_of())

    def test_the_form_of_the_verdict_changes_nothing(self):
        as_json = self.trail_of(form="json")
        self.assertEqual(as_json, self.trail_of(form="text"))

    def test_the_order_of_the_names_changes_nothing(self):
        first = self.trail_of()
        shuffled = list(NAMES)
        random.Random(7).shuffle(shuffled)
        self.assertNotEqual(shuffled, NAMES)
        self.assertEqual(first, self.trail_of([*shuffled, shuffled[0]]))

    def test_the_working_folder_changes_nothing(self):
        first = self.trail_of()
        os.chdir(tempfile.gettempdir())
        self.assertEqual(first, self.trail_of())

    def test_the_place_of_the_root_and_of_the_trail_change_nothing(self):
        first = self.trail_of()
        with tempfile.TemporaryDirectory() as other:
            moved = Path(other) / "elsewhere" / "tree"
            shutil.copytree(self.root, moved)
            out = Path(other) / "moved.trail"
            self.run_check(NAMES, root=moved, extra=["--trail", str(out)])
            self.assertEqual(first, out.read_text(encoding="utf-8"))

    def test_the_thresholds_in_force_are_recorded(self):
        settings = self.write("settings.cfg", "max_file_lines = 100\n")
        self.trailed(extra=["--config", str(settings)])
        self.assertEqual(
            self.records()[0]["thresholds"],
            {
                "max_class_fields": 10,
                "max_class_methods": 15,
                "max_file_lines": 100,
            },
        )


class TheLineage(WithTrail):
    """What produced the result: the files and the catalogue."""

    def test_each_file_has_its_hash_and_size(self):
        self.trailed()
        for record in self.records():
            if record["record"] == "file":
                data = (self.root / record["path"]).read_bytes()
                digest = hashlib.sha256(data).hexdigest()
                self.assertEqual(record["sha256"], digest)
                self.assertEqual(record["bytes"], len(data))

    def test_the_catalogue_has_its_hash(self):
        self.trailed()
        raw = pkgutil.get_data("javacheck", "data/rules.json")
        digest = hashlib.sha256(raw).hexdigest()
        self.assertEqual(self.records()[0]["catalogueSha256"], digest)
        self.assertEqual(digest, RULES.sha256)


class TheTrailHoldsNothingThatVaries(WithTrail):
    """No time, host, user, environment value or absolute path."""

    def test_no_time_host_user_environment_or_absolute_path(self):
        self.trailed()
        text = self.text()
        for forbidden in (
            str(self.root),
            str(self.keep),
            str(self.root.resolve()),
            str(self.keep.resolve()),
            os.getcwd(),
            str(Path.home()),
            "out.trail",
        ):
            self.assertNotIn(forbidden, text, forbidden)
        for name in (
            os.environ.get("USER", "-user-"),
            socket.gethostname(),
            str(os.getpid()),
        ):
            self.assertNotIn(f'"{name}"', text, name)
            self.assertNotIn(f":{name},", text, name)

    def test_no_value_from_a_file_is_in_the_trail(self):
        self.assertEqual(self.trailed()[0], 1)
        self.assertIn(MARKER, (self.root / "e/Run.java").read_text("utf-8"))
        self.assertNotIn(MARKER, self.text())

    def test_only_the_documented_keys_occur(self):
        self.trailed()
        keys = set()
        for record in self.records():
            keys |= set(record)
        documented = {"path", "rule", "stage", OUTCOME, "at", "reason"}
        for names in trail.RECORD_KEYS.values():
            documented |= set(names)
        self.assertEqual(keys, documented | {"findings"})


class TheRenderFunction(WithTrail):
    """A verdict made by hand is rendered with its defaults."""

    def test_a_result_with_no_state_or_reason_is_still_rendered(self):
        header = {
            "checker": "javacheck",
            "checkerVersion": "0.1.0",
            "constitutionVersion": 1,
            "standard": "Java standard",
            "standardVersion": 1,
            "rulesInStandard": 2,
            "rulesChecked": 2,
            "thresholds": {},
            "inputs": ["A.java"],
        }
        judged = verdict.FileResult(
            "A.java", None, (), ("JAV-A-001",), ("JAV-A-002",)
        )
        lineage = trail.Lineage(
            "x", {"JAV-A-001": 1, "JAV-A-002": 2}, {"A.java": b""}
        )
        text = trail.render(verdict.Verdict(header, (judged,)), lineage)
        records = [json.loads(line) for line in text.splitlines()]
        self.assertEqual(records[1]["state"], "parsed")
        self.assertEqual(records[2][OUTCOME], "clean")
        self.assertEqual(records[3]["reason"], "nothing-to-check")
        digest = hashlib.sha256(b"").hexdigest()
        self.assertEqual(records[1]["sha256"], digest)
