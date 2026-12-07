# python-kind: library
"""The exit codes and the two errors that stop a run.

See PRD section 11. The codes are those of the Bash checker.
"""

from __future__ import annotations

__all__ = [
    "DidNotRunError",
    "EXIT_CONFORMS",
    "EXIT_DID_NOT_RUN",
    "EXIT_DOES_NOT_CONFORM",
    "EXIT_INPUT_ERROR",
    "InputError",
]

EXIT_CONFORMS = 0
EXIT_DOES_NOT_CONFORM = 1
EXIT_INPUT_ERROR = 2
EXIT_DID_NOT_RUN = 3


class InputError(Exception):
    """A usage or input error.

    The exit code is 2, and no report is written.
    """


class DidNotRunError(Exception):
    """The checker did not finish (exit 3), so it gives no verdict.

    A rule failed, or the time limit was reached.

    Attributes:
        reason: A sentence that says why.
    """

    def __init__(self, reason: str) -> None:
        """Keep the reason.

        Args:
            reason: A sentence that says why the run stopped.
        """
        super().__init__(reason)
        self.reason = reason
