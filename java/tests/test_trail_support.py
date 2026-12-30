# python-kind: test
"""What the trail tests share: files of every state, and a trail folder.

Java decision 016. The files cover the three kinds, a file with no kind,
a file that does not parse, a Java 22 file and a file that is not UTF-8.
"""

from collections.abc import Sequence
import json
from pathlib import Path
import tempfile

from javacheck import catalogue
from tests.test_system_support import WithFolder

MARKER = "TheValueThatMustNeverBeInATrail"
APPLICATION = (
    "// java-kind: application\n"
    "package e;\n"
    "\n"
    "public final class Run {\n"
    f'  static final String NOTE = "{MARKER}";\n'
    "}\n"
)
TEST_KIND = (
    "// java-kind: test\npackage f;\n\nfinal class RunTest { void f() {} }\n"
)
NEWER = (
    "// java-kind: library\n"
    "package g;\n"
    "\n"
    "class Newer { void f() { int _ = 1; } }\n"
)
NAMES = [
    "a/Faulty.java",
    "b/Broken.java",
    "c/NoKind.java",
    "d/NotText.java",
    "com/example/comfort/Currency.java",
    "e/Run.java",
    "f/RunTest.java",
    "g/Newer.java",
]
RULES = catalogue.Catalogue.load()


class WithTrail(WithFolder):
    """A root with a file of every state and kind, and a trail folder.

    Attributes:
        keep: The folder that the trail is written in.
        trail: The trail file in it.
    """

    def setUp(self):
        """Write the files and make the folder of the trail."""
        super().setUp()
        self.write("e/Run.java", APPLICATION)
        self.write("f/RunTest.java", TEST_KIND)
        self.write("g/Newer.java", NEWER)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.keep = Path(folder.name)
        self.trail = self.keep / "out.trail"

    def trailed(
        self,
        names: Sequence[str] = NAMES,
        form: str = "json",
        extra: Sequence[str] = (),
        trail: Path | str | None = None,
    ) -> tuple[int, str, str]:
        """Run the whole checker with a trail.

        Args:
            names: The file names, relative to the root.
            form: `json` or `text`.
            extra: More options.
            trail: The trail file, by default `self.trail`.

        Returns:
            The exit code, the standard output and the standard error.
        """
        named = str(trail if trail is not None else self.trail)
        return self.run_check(
            names, form, extra=["--trail", named, *extra]
        )

    def text(self) -> str:
        """Give the trail that was written.

        Returns:
            The text of the trail.
        """
        return self.trail.read_text(encoding="utf-8")

    def records(self) -> list[dict[str, object]]:
        """Give the records of the trail that was written.

        Returns:
            The records, in order.
        """
        return [json.loads(line) for line in self.text().splitlines()]
