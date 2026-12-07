# python-kind: library
"""Whether a file is a Linux or a Windows Dockerfile.

See decision 006 and design 4.4. The module judges nothing.
"""

from __future__ import annotations

__all__ = ["target_of", "windows_location"]

from dockerfilecheck.images import resolve
from dockerfilecheck.parser.tree import Dockerfile
from dockerfilecheck.stages import global_args
from dockerfilecheck.standard import WINDOWS_PREFIX

WINDOWS = "windows"
LINUX = "linux"


def windows_location(dockerfile: Dockerfile) -> tuple[int, int] | None:
    """Find where the file shows that it is a Windows file.

    That is a backtick `escape` directive, else the first `FROM` whose
    reference, with the `ARG` defaults, starts with the Windows prefix.

    Args:
        dockerfile: The parsed file.

    Returns:
        The line and column, or None for a Linux file.
    """
    for directive in dockerfile.directives:
        if directive.name == "escape" and directive.value == "`":
            return directive.line, 1
    defaults = global_args(dockerfile)
    for stage in dockerfile.stages:
        base = resolve(stage.base, defaults)[0].lower()
        if base.startswith(WINDOWS_PREFIX):
            return (
                stage.from_instruction.args_line,
                stage.from_instruction.args_column,
            )
    return None


def target_of(dockerfile: Dockerfile) -> str:
    """Name the target of a file.

    Args:
        dockerfile: The parsed file.

    Returns:
        "windows" when `windows_location` finds one, else "linux".
    """
    if windows_location(dockerfile) is None:
        return LINUX
    return WINDOWS
