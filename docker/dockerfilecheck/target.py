"""Is this file a Linux or a Windows Dockerfile? (decision 006; design 4.4). Judges nothing."""
from typing import Optional, Tuple

from .images import resolve
from .parser.tree import Dockerfile
from .stages import global_args
from .standard import WINDOWS_PREFIX


def windows_location(dockerfile: Dockerfile) -> Optional[Tuple[int, int]]:
    """Where the file shows it is a Windows file (line, column): a backtick `escape` directive, else the first `FROM`
    whose reference, with the `ARG` defaults, starts with the Windows prefix. None for a Linux file."""
    for directive in dockerfile.directives:
        if directive.name == "escape" and directive.value == "`":
            return directive.line, 1
    defaults = global_args(dockerfile)
    for stage in dockerfile.stages:
        if resolve(stage.base, defaults)[0].lower().startswith(WINDOWS_PREFIX):
            return stage.from_instruction.args_line, stage.from_instruction.args_column
    return None


def target_of(dockerfile: Dockerfile) -> str:
    """"windows" when `windows_location` finds one, else "linux"."""
    return "linux" if windows_location(dockerfile) is None else "windows"
