# python-kind: library
"""Compare the checksum built here with the CI build's.

`dockerfile-test.yml` builds the checker from the same tree that
is about to be tagged, and keeps it, with its checksum, as the artifact
`dockerfilecheck`. If the two checksums differ, the build is not
the same everywhere and a tag made now could not be trusted. A tag is
never moved, so this is checked before it is made.
"""

__all__ = ["check_against_ci"]

from collections.abc import Callable
from pathlib import Path

from tools.release_common import ENCODING, ReleaseError

WORKFLOW = "dockerfile-test.yml"
ARTIFACT = "dockerfilecheck"
CHECKSUM_FILE = "dockerfilecheck.pyz.sha256"


def _first_word(path: Path) -> str:
    return path.read_text(encoding=ENCODING).split()[0]


def _green_run(run: Callable[..., str]) -> str:
    head = run(["git", "rev-parse", "HEAD"], capture=True)
    found = run(
        [
            "gh", "run", "list", "--workflow", WORKFLOW, "--commit", head,
            "--status", "success", "--json", "databaseId",
            "--jq", ".[0].databaseId",
        ],
        capture=True,
    )
    if not found or found == "null":
        message = f"no green {WORKFLOW} run for commit {head}"
        raise ReleaseError(message)
    return found


def check_against_ci(
    local: Path,
    folder: Path,
    run: Callable[..., str],
) -> str:
    """Refuse a release whose checksum differs from the CI build's.

    Args:
        local: The checksum file of the build made here.
        folder: An empty folder to download the CI artifact into.
        run: Runs a command and returns what it printed. It raises
            ReleaseError when the command fails.

    Returns:
        The checksum, which both builds agree on.

    Raises:
        ReleaseError: No green CI run exists for this commit, or the
            checksums differ.
    """
    found = _green_run(run)
    run(["gh", "run", "download", found, "--name", ARTIFACT,
         "--dir", str(folder)])
    here = _first_word(local)
    there = _first_word(folder / CHECKSUM_FILE)
    if here != there:
        message = (
            f"the checksum here ({here}) is not the checksum of the "
            f"CI build ({there}, run {found})"
        )
        raise ReleaseError(message)
    return here
