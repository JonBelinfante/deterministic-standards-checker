# python-kind: library
"""Exit codes and the two errors that stop a run (PRD section 11; the same codes as the Bash checker)."""

from __future__ import annotations

EXIT_CONFORMS = 0
EXIT_DOES_NOT_CONFORM = 1
EXIT_INPUT_ERROR = 2
EXIT_DID_NOT_RUN = 3


class InputError(Exception):
    """A usage or input error (exit 2). No report is written."""


class DidNotRun(Exception):
    """The checker did not finish (exit 3): a rule failed, or the time limit was reached. No verdict is given."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason
