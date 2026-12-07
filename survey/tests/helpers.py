# python-kind: library
"""Helpers of the survey tests: write sources to a folder, read them."""

__all__ = ["Folder", "lines_of"]

from pathlib import Path
import tempfile
import textwrap

from survey import files


class Folder:
    """A temporary root that holds the files of one test.

    Attributes:
        holder: The temporary folder, removed by `close`.
        root: The path of the folder.
    """

    def __init__(self) -> None:
        """Make the folder."""
        self.holder = tempfile.TemporaryDirectory()
        self.root = Path(self.holder.name)

    def write(self, path: str, source: str) -> None:
        """Write a source, without its common indent, under the root.

        Args:
            path: The path relative to the root.
            source: The text.
        """
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(source), encoding="utf-8")

    def load(
        self, measured: list[str], context: list[str] | None = None
    ) -> tuple[files.Module, ...]:
        """Read the files under some paths of the root.

        Args:
            measured: The paths whose files are measured.
            context: The paths read only for references.

        Returns:
            The modules.
        """
        return files.load(self.root, measured, context or [])

    def close(self) -> None:
        """Remove the folder."""
        self.holder.cleanup()


def lines_of(*rows: str) -> str:
    """Join the rows of a source with newlines.

    Args:
        *rows: The lines.

    Returns:
        The source, with a final newline.
    """
    return "".join(f"{row}\n" for row in rows)
