# python-kind: library
"""The exit codes (PRD section 11), the same as in the other checkers."""

__all__ = [
    "DidNotRunError",
    "EXIT_CONFORMS",
    "EXIT_DID_NOT_RUN",
    "EXIT_DOES_NOT_CONFORM",
    "EXIT_INPUT_ERROR",
]

EXIT_CONFORMS = 0
EXIT_DOES_NOT_CONFORM = 1
EXIT_INPUT_ERROR = 2
EXIT_DID_NOT_RUN = 3


class DidNotRunError(Exception):
    """The checker did not finish, so it gives no verdict (exit 3).

    The cause is a rule that raised, or the time limit.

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
